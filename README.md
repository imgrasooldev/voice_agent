# Property Voice Agent (cheap stack) 🏠📞

An AI sales representative that calls customers about property, speaking in a
**realistic female Pakistani voice** (Urdu + English mix).

## The stack (cheapest that still sounds human)
| Layer | Service | Cost |
|---|---|---|
| Orchestrator | **Pipecat** (open-source) | Free |
| Speech-to-text | **Groq Whisper** | ~free |
| Brain (LLM) | **Groq Llama 3.3** | free tier |
| Voice (TTS) | **Azure `ur-PK-UzmaNeural`** (female) | 500k chars/mo free |
| Phone calls | Twilio, or cheaper local SIP trunk | pay-per-minute |

## Files
| File | Purpose |
|---|---|
| `prompts.py` | Agent persona + **your sales script** (edit prices/project here) |
| `agent.py` | Shared brain+voice pipeline (used by both modes) |
| `bot_local.py` | **FREE** mic test — talk to the agent, no phone |
| `server.py` | Phone-call server (Twilio Media Streams / SIP) |
| `make_call.py` | Places an outbound call to a number |

---

## ⚠️ Step 0 — Install Python 3.12 (REQUIRED)

You currently have Python 3.14, which **Pipecat does not support**. Install 3.12:

1. Download: https://www.python.org/downloads/release/python-3128/
   (pick **Windows installer 64-bit**)
2. During install, tick **"Add python.exe to PATH"**.
3. Verify: `py -3.12 --version` → should print `Python 3.12.x`

All commands below use `py -3.12` so they target the right version.

## Step 1 — Install dependencies (one time)

In this folder:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Step 2 — Get your free keys

1. **Groq** (LLM + speech-to-text): https://console.groq.com/keys
2. **Azure Speech** (the voice): https://portal.azure.com → create a
   *Speech service* resource → copy **Key** and **Region**.

Then:
```powershell
copy .env.example .env
```
Open `.env` and paste your keys.

## Step 3 — Test it for FREE (no phone) 🎤

```powershell
python bot_local.py
```
Talk into your mic. Ayesha greets you and pitches the property in a Pakistani
female voice. Tune the script in `prompts.py` until it sounds right.

## Step 4 — Make real phone calls

1. Get a phone number:
   - **Easiest:** Twilio (`+1`/global; works to +92 but pricier).
   - **Cheapest for Pakistan:** a **local SIP trunk** (few ₨/min). Point its
     media stream / WebSocket at this server's `/ws` endpoint, or bridge via
     Asterisk. Bot logic is identical.
2. Put Twilio creds + number in `.env`.
3. Start the server:
   ```powershell
   uvicorn server:app --host 0.0.0.0 --port 8000
   ```
4. Make it public (new terminal):
   ```powershell
   ngrok http 8000
   ```
   Copy the `https://...ngrok...` URL into `PUBLIC_SERVER_URL` in `.env`.
5. Place a call:
   ```powershell
   python make_call.py +923001234567
   ```

---

## Customize your pitch
Everything the agent says — company, project, prices, installments, objection
handling — lives in **`prompts.py`**. Edit that file.

## Upgrade the voice later (optional)
At "cheap," the voice is Azure Uzma. For **even more realism**, swap just the
`AzureTTSService` line in `agent.py` for **ElevenLabs** (clone a real Pakistani
woman's voice). Nothing else changes.

## ⚠️ Legal note
Outbound marketing calls in Pakistan are regulated (PTA + Do-Not-Call). Only
call people who consented, honor "stop / don't call" immediately, and identify
your business. The script already handles opt-outs and "are you AI?" honestly.
