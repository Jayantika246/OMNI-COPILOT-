"""
Check if required Google APIs are enabled.
This script attempts to verify API access using your credentials.
"""
import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

async def check_google_apis():
    """Check if Google APIs are accessible."""
    print("=" * 70)
    print("GOOGLE API ENABLEMENT CHECK")
    print("=" * 70)
    
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        print("\n❌ ERROR: Google credentials not found in .env")
        print("Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET")
        return False
    
    print(f"\n✓ Using Client ID: {GOOGLE_CLIENT_ID[:20]}...")
    print(f"✓ Using Client Secret: {GOOGLE_CLIENT_SECRET[:10]}...")
    
    print("\n" + "=" * 70)
    print("CHECKING API ENDPOINTS")
    print("=" * 70)
    
    # We can't directly check if APIs are enabled without a valid access token
    # But we can check if the OAuth endpoints are accessible
    
    print("\n1. Checking Google OAuth endpoint...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://accounts.google.com/.well-known/openid-configuration",
                timeout=10.0
            )
            if response.status_code == 200:
                print("   ✓ Google OAuth endpoint is accessible")
            else:
                print(f"   ✗ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n2. Checking Gmail API endpoint...")
    try:
        async with httpx.AsyncClient() as client:
            # This will return 401 without auth, but confirms the API exists
            response = await client.get(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                timeout=10.0
            )
            if response.status_code == 401:
                print("   ✓ Gmail API endpoint is accessible (401 = needs auth)")
            elif response.status_code == 403:
                print("   ⚠️  Gmail API might not be enabled (403 = forbidden)")
                print("      Enable it at: https://console.cloud.google.com/apis/library/gmail.googleapis.com")
            else:
                print(f"   ? Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n3. Checking Google Drive API endpoint...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://www.googleapis.com/drive/v3/files",
                timeout=10.0
            )
            if response.status_code == 401:
                print("   ✓ Drive API endpoint is accessible (401 = needs auth)")
            elif response.status_code == 403:
                print("   ⚠️  Drive API might not be enabled (403 = forbidden)")
                print("      Enable it at: https://console.cloud.google.com/apis/library/drive.googleapis.com")
            else:
                print(f"   ? Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n4. Checking Google Calendar API endpoint...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                timeout=10.0
            )
            if response.status_code == 401:
                print("   ✓ Calendar API endpoint is accessible (401 = needs auth)")
            elif response.status_code == 403:
                print("   ⚠️  Calendar API might not be enabled (403 = forbidden)")
                print("      Enable it at: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com")
            else:
                print(f"   ? Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n" + "=" * 70)
    print("MANUAL VERIFICATION REQUIRED")
    print("=" * 70)
    print("\nTo fully verify your setup, you need to:")
    print("\n1. Go to: https://console.cloud.google.com/apis/dashboard")
    print("   - Select your project")
    print("   - Check if these APIs are enabled:")
    print("     • Gmail API")
    print("     • Google Drive API")
    print("     • Google Calendar API")
    print("     • Google+ API (for user profile)")
    
    print("\n2. Go to: https://console.cloud.google.com/apis/credentials")
    print("   - Find your OAuth 2.0 Client ID")
    print("   - Verify it matches: " + GOOGLE_CLIENT_ID[:30] + "...")
    print("   - Check that ALL these redirect URIs are added:")
    print("     • http://localhost:8000/auth/google/callback")
    print("     • http://localhost:8000/api/integrations/callback/gmail")
    print("     • http://localhost:8000/api/integrations/callback/drive")
    print("     • http://localhost:8000/api/integrations/callback/calendar")
    
    print("\n3. Go to: https://console.cloud.google.com/apis/credentials/consent")
    print("   - Check that your email is added as a test user")
    print("   - Verify all required scopes are added")
    
    print("\n" + "=" * 70)
    print("QUICK LINKS")
    print("=" * 70)
    print("\nEnable APIs:")
    print("• Gmail:    https://console.cloud.google.com/apis/library/gmail.googleapis.com")
    print("• Drive:    https://console.cloud.google.com/apis/library/drive.googleapis.com")
    print("• Calendar: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com")
    print("• Google+:  https://console.cloud.google.com/apis/library/plus.googleapis.com")
    
    print("\nManage OAuth:")
    print("• Credentials: https://console.cloud.google.com/apis/credentials")
    print("• Consent:     https://console.cloud.google.com/apis/credentials/consent")
    
    print("\n" + "=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("\n1. Visit the links above and verify your setup")
    print("2. Enable any missing APIs")
    print("3. Add all redirect URIs to your OAuth client")
    print("4. Add yourself as a test user")
    print("5. Run: python verify_oauth_setup.py")
    print("6. Test login: http://localhost:5173")
    
    return True

if __name__ == "__main__":
    asyncio.run(check_google_apis())
