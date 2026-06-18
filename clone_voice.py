"""
One-time helper: upload a recording to ElevenLabs, create an Instant Voice
Clone, and print the resulting voice_id (paste it into ELEVENLABS_VOICE_ID).

Usage:
    python clone_voice.py "C:\\path\\to\\recording.mp3" "Ayesha PK"
"""

import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()


def main():
    if len(sys.argv) < 2:
        print('Usage: python clone_voice.py "<audio file>" "[voice name]"')
        sys.exit(1)

    audio_path = sys.argv[1]
    voice_name = sys.argv[2] if len(sys.argv) > 2 else "Ayesha PK"
    api_key = os.getenv("ELEVENLABS_API_KEY")

    if not api_key:
        print("ELEVENLABS_API_KEY missing in .env")
        sys.exit(1)
    if not os.path.exists(audio_path):
        print(f"Audio file not found: {audio_path}")
        sys.exit(1)

    print(f"Uploading '{audio_path}' to ElevenLabs as '{voice_name}' ...")
    with open(audio_path, "rb") as f:
        resp = requests.post(
            "https://api.elevenlabs.io/v1/voices/add",
            headers={"xi-api-key": api_key},
            data={
                "name": voice_name,
                "description": "Native Pakistani female sales voice (cloned)",
            },
            files=[("files", (os.path.basename(audio_path), f, "audio/mp4"))],
        )

    if resp.status_code == 200:
        voice_id = resp.json().get("voice_id")
        print("\n=== SUCCESS ===")
        print(f"VOICE_ID: {voice_id}")
        print("Put this in .env as ELEVENLABS_VOICE_ID")
    else:
        print(f"\n=== FAILED ({resp.status_code}) ===")
        print(resp.text)


if __name__ == "__main__":
    main()
