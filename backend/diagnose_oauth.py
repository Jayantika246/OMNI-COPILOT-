"""
Comprehensive OAuth diagnostic tool
"""
import os
import sys
from dotenv import load_dotenv
import httpx
import asyncio

load_dotenv()

def check_env_vars():
    """Check if all required environment variables are set"""
    print("\n" + "="*60)
    print("1. ENVIRONMENT VARIABLES CHECK")
    print("="*60)
    
    required_vars = {
        "GOOGLE_CLIENT_ID": os.getenv("GOOGLE_CLIENT_ID"),
        "GOOGLE_CLIENT_SECRET": os.getenv("GOOGLE_CLIENT_SECRET"),
        "GOOGLE_REDIRECT_URI": os.getenv("GOOGLE_REDIRECT_URI"),
        "JWT_SECRET": os.getenv("JWT_SECRET"),
    }
    
    all_set = True
    for var, value in required_vars.items():
        if value:
            if "SECRET" in var:
                print(f"✓ {var}: {value[:10]}...")
            else:
                print(f"✓ {var}: {value}")
        else:
            print(f"✗ {var}: NOT SET")
            all_set = False
    
    return all_set

def check_redirect_uri():
    """Check redirect URI format"""
    print("\n" + "="*60)
    print("2. REDIRECT URI CHECK")
    print("="*60)
    
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")
    
    if not redirect_uri:
        print("✗ Redirect URI not set")
        return False
    
    if redirect_uri.endswith("/"):
        print(f"⚠ Warning: Redirect URI has trailing slash: {redirect_uri}")
        print("  This might cause issues. Remove the trailing slash.")
        return False
    
    if not redirect_uri.startswith("http://localhost:8000"):
        print(f"⚠ Warning: Redirect URI doesn't start with http://localhost:8000")
        print(f"  Current: {redirect_uri}")
        return False
    
    print(f"✓ Redirect URI format looks good: {redirect_uri}")
    return True

async def check_backend_running():
    """Check if backend is running"""
    print("\n" + "="*60)
    print("3. BACKEND SERVER CHECK")
    print("="*60)
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=2.0)
            if response.status_code == 200:
                print("✓ Backend is running on http://localhost:8000")
                return True
            else:
                print(f"⚠ Backend responded with status {response.status_code}")
                return False
    except Exception as e:
        print(f"✗ Backend is not running: {e}")
        print("  Start it with: python -m uvicorn app.main:app --reload")
        return False

async def check_oauth_endpoint():
    """Check if OAuth endpoint works"""
    print("\n" + "="*60)
    print("4. OAUTH ENDPOINT CHECK")
    print("="*60)
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:8000/auth/google", timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                if "url" in data:
                    print("✓ OAuth endpoint is working")
                    print(f"  OAuth URL: {data['url'][:80]}...")
                    return True
                else:
                    print("⚠ OAuth endpoint returned unexpected response")
                    return False
            else:
                print(f"✗ OAuth endpoint returned status {response.status_code}")
                print(f"  Response: {response.text}")
                return False
    except Exception as e:
        print(f"✗ Failed to call OAuth endpoint: {e}")
        return False

def print_google_cloud_instructions():
    """Print instructions for Google Cloud Console"""
    print("\n" + "="*60)
    print("5. GOOGLE CLOUD CONSOLE SETUP")
    print("="*60)
    print("\nYou need to configure these in Google Cloud Console:")
    print("\n1. Go to: https://console.cloud.google.com/apis/credentials")
    print(f"\n2. Find OAuth client starting with: {os.getenv('GOOGLE_CLIENT_ID', '')[:20]}...")
    print("\n3. Add these Authorized redirect URIs:")
    print("   - http://localhost:8000/auth/google/callback")
    print("   - http://localhost:8000/api/integrations/callback/gmail")
    print("   - http://localhost:8000/api/integrations/callback/drive")
    print("   - http://localhost:8000/api/integrations/callback/calendar")
    print("\n4. Add these Authorized JavaScript origins:")
    print("   - http://localhost:5173")
    print("   - http://localhost:8000")
    print("\n5. Go to: https://console.cloud.google.com/apis/credentials/consent")
    print("   - Add yourself as a test user")
    print("\n6. Enable these APIs:")
    print("   - Gmail API")
    print("   - Google Drive API")
    print("   - Google Calendar API")
    print("   - Google People API")

def print_test_instructions():
    """Print test instructions"""
    print("\n" + "="*60)
    print("6. TESTING INSTRUCTIONS")
    print("="*60)
    print("\nIf all checks passed, test the sign-in flow:")
    print("\n1. Make sure backend is running:")
    print("   cd backend")
    print("   python -m uvicorn app.main:app --reload")
    print("\n2. Make sure frontend is running:")
    print("   cd frontend")
    print("   npm run dev")
    print("\n3. Open browser: http://localhost:5173")
    print("\n4. Click 'Sign in with Google'")
    print("\n5. Sign in with your Google account")
    print("\n6. You should be redirected back to the app")

async def main():
    """Run all diagnostic checks"""
    print("\n" + "="*60)
    print("GOOGLE OAUTH DIAGNOSTIC TOOL")
    print("="*60)
    
    checks = []
    
    # Run checks
    checks.append(("Environment Variables", check_env_vars()))
    checks.append(("Redirect URI", check_redirect_uri()))
    checks.append(("Backend Server", await check_backend_running()))
    checks.append(("OAuth Endpoint", await check_oauth_endpoint()))
    
    # Print summary
    print("\n" + "="*60)
    print("DIAGNOSTIC SUMMARY")
    print("="*60)
    
    for name, passed in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(passed for _, passed in checks)
    
    if all_passed:
        print("\n✓ All checks passed! Your OAuth setup looks good.")
        print("\nNext: Configure Google Cloud Console (see instructions below)")
    else:
        print("\n✗ Some checks failed. Fix the issues above and try again.")
    
    # Always print Google Cloud instructions
    print_google_cloud_instructions()
    
    # Print test instructions if backend checks passed
    if checks[2][1] and checks[3][1]:
        print_test_instructions()
    
    print("\n" + "="*60)

if __name__ == "__main__":
    asyncio.run(main())
