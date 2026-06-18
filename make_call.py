"""
Outbound dialer — places a real call and connects it to the Ayesha agent.

Prereq: server.py is running AND publicly reachable (PUBLIC_SERVER_URL set,
e.g. via ngrok), and Twilio credentials are in .env.

Usage:
    python make_call.py +923001234567
"""

import os
import sys

from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()


def main():
    if len(sys.argv) < 2:
        print("Usage: python make_call.py +923001234567")
        sys.exit(1)

    to_number = sys.argv[1]
    public_url = os.getenv("PUBLIC_SERVER_URL", "").rstrip("/")
    if not public_url:
        print("Set PUBLIC_SERVER_URL in .env (your public https server URL).")
        sys.exit(1)

    client = Client(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_AUTH_TOKEN"),
    )

    call = client.calls.create(
        to=to_number,
        from_=os.getenv("TWILIO_PHONE_NUMBER"),
        url=f"{public_url}/twiml",
    )
    print(f"Calling {to_number} ... call SID: {call.sid}")


if __name__ == "__main__":
    main()
