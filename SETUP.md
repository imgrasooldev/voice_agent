# 🆕 Naye Laptop par Setup Guide — AI Voice Agent (Ayesha)

Yeh guide naye/ghar ke laptop par voice agent chalane ke liye hai.
Har step tarteeb se follow karein.

---

## STEP 1 — Software install karein (ek baar)

| Software | Link | Note |
|---|---|---|
| **Python 3.12** | https://www.python.org/downloads/release/python-3128/ | Install par **"Add python.exe to PATH"** zaroor tick karein |
| **Git** | https://git-scm.com/download/win | Default options theek hain |

Verify (PowerShell mein):
```powershell
py -3.12 --version    # Python 3.12.x aana chahiye
git --version
```

---

## STEP 2 — Code download (clone) karein

```powershell
cd $HOME
git clone https://github.com/imgrasooldev/voice_agent.git
cd voice_agent
```

---

## STEP 3 — Python environment + dependencies

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
(Pehli dafa thora time lega — Pipecat + libraries bari hain.)

> Agar `av` install par error aaye, woh already `requirements.txt` mein pin hai
> (`av==14.2.0`) — phir bhi aaye to: `pip install --only-binary=:all: -r requirements.txt`

---

## STEP 4 — `.env` file banayein (keys daalein)

```powershell
copy .env.example .env
notepad .env
```

`.env` mein yeh keys bharein (purane laptop ki `.env` se copy karein — sab se aasaan):

```
GROQ_API_KEY=gsk_...
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4o
STT_PROVIDER=groq

AZURE_SPEECH_KEY=...
AZURE_SPEECH_REGION=eastus

ELEVENLABS_API_KEY=sk_...
ELEVENLABS_VOICE_ID=aQLnnbQ6J7JYyvxnNgjx
ELEVENLABS_MODEL=eleven_turbo_v2_5

TELEPHONY_PROVIDER=twilio
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=...
TWILIO_PHONE_NUMBER=+1...

PUBLIC_SERVER_URL=        # (Step 6 mein bharenge)
```

> **Sab se aasaan tareeqa:** purane laptop ki `.env` file ko **USB/email** se naye laptop par copy kar dein — saari keys ready milengi.

---

## STEP 5 — cloudflared (public tunnel) download karein

```powershell
curl -L -o cloudflared.exe https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe
.\cloudflared.exe --version
```

---

## STEP 6 — Chalाना (3 terminals/windows)

### Terminal 1 — Voice server
```powershell
cd $HOME\voice_agent
.\venv\Scripts\Activate.ps1
python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

### Terminal 2 — Public tunnel
```powershell
cd $HOME\voice_agent
.\cloudflared.exe tunnel --url http://localhost:8000
```
Yeh ek URL dega jaise: `https://xxxx-xxxx.trycloudflare.com`
- Us URL ko copy karke `.env` ke **`PUBLIC_SERVER_URL`** mein paste karein
- **Terminal 1 wala server band karke dobara chalायें** (taake nayi URL parhe)

### Terminal 3 — Call karein
```powershell
cd $HOME\voice_agent
.\venv\Scripts\Activate.ps1
python make_call.py +923XXXXXXXXX
```
Call uthा kar (trial par) **`1` dabायें** → Ayesha baat karegi! 📞

---

## ⚠️ ZAROORI — reliable calls ke liye

1. **Cloudflare WARP band rakhein** (agar installed ho):
   ```powershell
   warp-cli disconnect
   ```
   (WARP tunnel ko drop karta hai — calls fail hoti hain.)

2. **Stable internet** chahiye — warna tunnel toot ta hai aur call disconnect.

3. **Twilio TRIAL** par: call uthа kar **`1` dabाना** parta hai + sirf **verified numbers**.
   Paid karne par yeh dono khatam (kisi bhi number par seedhi call).

---

## Reference — kaunsa command kya karta hai

| Command | Kaam |
|---|---|
| `python make_call.py +92...` | Diye number par AI call |
| `python check_call.py <SID>` | Call ka status/error check |
| `python bot_local.py` | Mic se test (phone ke baghair, free) |
| `python clone_voice.py "file.mp3" "Name"` | ElevenLabs voice clone banao |

---

## Stack (kya kya use hota hai)
```
👂 Groq Whisper      →  sunna (STT)
🧠 OpenAI gpt-4o     →  sochna/baat (LLM)
🗣️ ElevenLabs turbo  →  bolna (Pakistani voice)
📞 Twilio            →  phone call
🌐 cloudflared       →  server ko internet par lana
```

Masla aaye to `README.md` dekhein ya Claude se poochein. 🎯
