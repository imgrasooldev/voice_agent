"""
FREE local test mode — talk to the property agent through your PC mic + speakers.
No phone, no telephony cost. Use this to tune the voice and the sales script.

Run:  python bot_local.py
Speak into your mic; the agent (Ayesha) replies in a female Pakistani voice.
Press Ctrl+C to stop.
"""

import asyncio

from dotenv import load_dotenv

from pipecat.pipeline.runner import PipelineRunner
from pipecat.transports.local.audio import (
    LocalAudioTransport,
    LocalAudioTransportParams,
)

from agent import build_task, make_vad, queue_greeting

load_dotenv()


async def main():
    transport = LocalAudioTransport(
        LocalAudioTransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            vad_analyzer=make_vad(),
        )
    )

    task, context_aggregator, tts = build_task(transport)

    # Queue the opening greeting; it's spoken after the pipeline initializes.
    await queue_greeting(task)

    # handle_sigint=False: Windows asyncio can't add_signal_handler (Ctrl+C still works)
    runner = PipelineRunner(handle_sigint=False)
    await runner.run(task)


if __name__ == "__main__":
    asyncio.run(main())
