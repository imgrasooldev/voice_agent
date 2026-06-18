"""
Phone-call server. A telephony provider streams the live call audio to this
server over a websocket; we run the same Ayesha agent on it.

Supports TWO providers (set TELEPHONY_PROVIDER in .env to "twilio" or "telnyx"):
  - twilio  -> TwiML <Connect><Stream> + Media Streams
  - telnyx  -> TeXML <Connect><Stream> + Media Streaming (cheaper, supports +92)

Run:   uvicorn server:app --host 0.0.0.0 --port 8000
Expose publicly (so the provider can reach it):  cloudflared tunnel --url http://localhost:8000
Then set PUBLIC_SERVER_URL in .env to that https URL.
"""

import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

from pipecat.pipeline.runner import PipelineRunner
from pipecat.transports.websocket.fastapi import (
    FastAPIWebsocketTransport,
    FastAPIWebsocketParams,
)

from agent import build_task, make_vad, queue_greeting

load_dotenv()

PROVIDER = os.getenv("TELEPHONY_PROVIDER", "twilio").lower()

app = FastAPI()


@app.get("/")
async def health():
    return {"status": "ok", "agent": "Ayesha - property sales", "provider": PROVIDER}


@app.api_route("/twiml", methods=["GET", "POST"])
async def call_markup():
    """Returned to the provider when a call connects; tells it to stream audio
    to our /ws endpoint. TwiML (Twilio) and TeXML (Telnyx) share this format."""
    public_url = (
        os.getenv("PUBLIC_SERVER_URL", "")
        .replace("https://", "")
        .replace("http://", "")
        .rstrip("/")
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <Stream url="wss://{public_url}/ws" />
  </Connect>
</Response>"""
    return HTMLResponse(content=xml, media_type="application/xml")


def _build_serializer(start_event: dict):
    """Create the right serializer based on the provider + the call's start event."""
    if PROVIDER == "telnyx":
        from pipecat.serializers.telnyx import TelnyxFrameSerializer

        start = start_event["start"]
        media = start.get("media_format", {})
        encoding = media.get("encoding", "PCMU")
        return TelnyxFrameSerializer(
            stream_id=start["stream_id"],
            call_control_id=start.get("call_control_id"),
            outbound_encoding=encoding,
            inbound_encoding=encoding,
            api_key=os.getenv("TELNYX_API_KEY"),
        )
    else:  # twilio
        from pipecat.serializers.twilio import TwilioFrameSerializer

        start = start_event["start"]
        return TwilioFrameSerializer(
            stream_sid=start["streamSid"],
            call_sid=start["callSid"],
            account_sid=os.getenv("TWILIO_ACCOUNT_SID"),
            auth_token=os.getenv("TWILIO_AUTH_TOKEN"),
        )


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Read the first messages until we get the "start" event (both providers send
    # a "connected"/"start" handshake at the top of the stream).
    messages = websocket.iter_text()
    start_event = None
    for _ in range(5):
        msg = json.loads(await messages.__anext__())
        if msg.get("event") == "start":
            start_event = msg
            break
    if start_event is None:
        await websocket.close()
        return

    serializer = _build_serializer(start_event)

    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            add_wav_header=False,
            # Phone media streams are 8kHz mulaw
            audio_in_sample_rate=8000,
            audio_out_sample_rate=8000,
            vad_analyzer=make_vad(),
            serializer=serializer,
        ),
    )

    task, context_aggregator, tts = build_task(transport)

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        await queue_greeting(task)

    runner = PipelineRunner(handle_sigint=False)
    await runner.run(task)
