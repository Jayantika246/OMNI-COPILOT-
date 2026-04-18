"""
Quick test script to verify Google OAuth configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("GOOGLE OAUTH CONFIGURATION CHECK")
print("=" * 60)

client_id = os.getenv("GOOGLE_CLIENT_ID")
client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

print(f"\n✓ Client ID: {client_id[:30]}..." if client_id else "✗ Client ID: NOT SET")
print(f"✓ Client Secret: {client_secret[:15]}..." if client_secret else "✗ Client Secret: NOT SET")
print(f"✓ Redirect URI: {redirect_uri}" if redirect_uri else "✗ Redirect URI: NOT SET")

print("\n" + "=" * 60)
print("REQUIRED REDIRECT URIs IN GOOGLE CLOUD CONSOLE:")
print("=" * 60)
print("1. http://localhost:8000/auth/google/callback")
print("2. http://localhost:8000/api/integrations/callback/gmail")
print("3. http://localhost:8000/api/integrations/callback/drive")
print("4. http://localhost:8000/api/integrations/callback/calendar")

print("\n" + "=" * 60)
print("NEXT STEPS:")
print("=" * 60)
print("1. Go to: https://console.cloud.google.com/apis/credentials")
print("2. Find your OAuth 2.0 Client ID")
print("3. Click Edit")
print("4. Add ALL 4 redirect URIs above")
print("5. Save changes")
print("6. Restart your backend server")
print("\n" + "=" * 60)
