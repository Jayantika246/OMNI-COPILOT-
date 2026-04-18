"""
Verify Google OAuth setup is correct.
Run this before testing the login flow.
"""
import os
from dotenv import load_dotenv

load_dotenv()

def verify_oauth_setup():
    """Verify all OAuth configuration is present."""
    print("=" * 60)
    print("GOOGLE OAUTH SETUP VERIFICATION")
    print("=" * 60)
    
    # Check environment variables
    client_id = os.getenv("GOOGLE_CLIENT_ID")
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")
    frontend_url = os.getenv("FRONTEND_URL")
    
    issues = []
    
    print("\n1. Environment Variables:")
    print("-" * 60)
    
    if client_id:
        print(f"✓ GOOGLE_CLIENT_ID: {client_id[:20]}...")
    else:
        print("✗ GOOGLE_CLIENT_ID: NOT SET")
        issues.append("GOOGLE_CLIENT_ID is missing")
    
    if client_secret:
        print(f"✓ GOOGLE_CLIENT_SECRET: {client_secret[:10]}...")
    else:
        print("✗ GOOGLE_CLIENT_SECRET: NOT SET")
        issues.append("GOOGLE_CLIENT_SECRET is missing")
    
    if redirect_uri:
        print(f"✓ GOOGLE_REDIRECT_URI: {redirect_uri}")
    else:
        print("✗ GOOGLE_REDIRECT_URI: NOT SET")
        issues.append("GOOGLE_REDIRECT_URI is missing")
    
    if frontend_url:
        print(f"✓ FRONTEND_URL: {frontend_url}")
    else:
        print("✗ FRONTEND_URL: NOT SET (will use default)")
    
    # Check redirect URIs
    print("\n2. Required Redirect URIs:")
    print("-" * 60)
    print("Make sure these are added in Google Cloud Console:")
    print("  1. http://localhost:8000/auth/google/callback")
    print("  2. http://localhost:8000/api/integrations/callback/gmail")
    print("  3. http://localhost:8000/api/integrations/callback/drive")
    print("  4. http://localhost:8000/api/integrations/callback/calendar")
    
    # Check APIs
    print("\n3. Required Google APIs:")
    print("-" * 60)
    print("Make sure these are enabled in Google Cloud Console:")
    print("  1. Gmail API")
    print("  2. Google Drive API")
    print("  3. Google Calendar API")
    print("  4. Google+ API (for user profile)")
    
    # Check OAuth consent screen
    print("\n4. OAuth Consent Screen:")
    print("-" * 60)
    print("Make sure you have:")
    print("  1. Added your email as a test user")
    print("  2. Added required scopes:")
    print("     - openid")
    print("     - email")
    print("     - profile")
    print("     - https://www.googleapis.com/auth/gmail.readonly")
    print("     - https://www.googleapis.com/auth/drive.readonly")
    print("     - https://www.googleapis.com/auth/calendar.readonly")
    
    # Summary
    print("\n" + "=" * 60)
    if issues:
        print("✗ SETUP INCOMPLETE")
        print("=" * 60)
        print("\nIssues found:")
        for issue in issues:
            print(f"  - {issue}")
        print("\nPlease fix these issues before testing OAuth.")
        print("See GOOGLE_OAUTH_COMPLETE_SETUP.md for detailed instructions.")
        return False
    else:
        print("✓ ENVIRONMENT VARIABLES CONFIGURED")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Verify redirect URIs in Google Cloud Console")
        print("2. Verify APIs are enabled")
        print("3. Verify test users are added")
        print("4. Start the backend: python -m uvicorn app.main:app --reload")
        print("5. Start the frontend: cd ../frontend && npm run dev")
        print("6. Test login: http://localhost:5173")
        return True

if __name__ == "__main__":
    success = verify_oauth_setup()
    exit(0 if success else 1)
