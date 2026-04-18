"""
Test OAuth flow manually
Run this to get the OAuth URL and test the flow
"""
import os
from dotenv import load_dotenv
from urllib.parse import urlencode

load_dotenv()

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"

scopes = [
    "openid",
    "email",
    "profile"
]

params = {
    "client_id": GOOGLE_CLIENT_ID,
    "redirect_uri": GOOGLE_REDIRECT_URI,
    "response_type": "code",
    "scope": " ".join(scopes),
    "access_type": "offline",
    "prompt": "consent"
}

oauth_url = f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

print("=" * 80)
print("GOOGLE OAUTH TEST")
print("=" * 80)
print("\n1. Make sure your backend is running:")
print("   cd backend")
print("   python -m uvicorn app.main:app --reload")
print("\n2. Open this URL in your browser:")
print(f"\n{oauth_url}")
print("\n3. Sign in with your Google account")
print("\n4. You should be redirected to:")
print(f"   {GOOGLE_REDIRECT_URI}")
print("\n5. Check your backend logs for the callback")
print("\n" + "=" * 80)
