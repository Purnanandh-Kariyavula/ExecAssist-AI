"""
One-time script to generate a fresh token.json for Google Calendar.
Run this once, then upload the result to the IAM Dashboard.

Usage:
  cd Agent-Application/backend
  source venv/bin/activate
  python3 generate_token.py

A browser window will open → sign in → click Allow → token.json is saved.
"""

import json
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/calendar"]

# Path to your OAuth Client ID JSON (downloaded from Google Cloud Console)
CREDENTIALS_FILE = "credentials.json"
TOKEN_OUTPUT = "token.json"

if not Path(CREDENTIALS_FILE).exists():
    print(f"❌  {CREDENTIALS_FILE} not found!")
    print("    Download it from: https://console.cloud.google.com → APIs & Services → Credentials")
    print("    Click your OAuth 2.0 Client ID → Download JSON → save as credentials.json here")
    exit(1)

print("🌐  Opening browser for Google authorization...")
print("    Sign in and click 'Allow' to grant Calendar access.\n")

flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
creds = flow.run_local_server(port=0)

with open(TOKEN_OUTPUT, "w") as f:
    f.write(creds.to_json())

# Pretty-print what was saved
token_data = json.loads(creds.to_json())
print(f"\n✅  token.json saved!")
print(f"    refresh_token: {token_data.get('refresh_token', 'N/A')[:20]}...")
print(f"    expiry:        {token_data.get('expiry', 'N/A')}")
print(f"\n📋  Next step: copy the contents of token.json")
print(f"    and paste it into the IAM Dashboard → Google Calendar → Token JSON field")
