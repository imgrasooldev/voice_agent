import os
import sys
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()
c = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))

sid = sys.argv[1] if len(sys.argv) > 1 else None
if sid:
    call = c.calls(sid).fetch()
    print("Status:", call.status, "| Duration:", call.duration, "| AnsweredBy:", call.answered_by)
    print("To:", call.to, "| From:", call._from)
    print("Price:", call.price)

print("--- Recent alerts (errors) ---")
for a in c.monitor.v1.alerts.list(limit=8):
    print(a.error_code, "|", a.alert_text[:200])
