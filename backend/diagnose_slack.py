"""
Diagnostic script for Slack OAuth configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("SLACK OAUTH CONFIGURATION DIAGNOSTIC")
print("=" * 60)

# Check environment variables
slack_client_id = os.getenv("SLACK_CLIENT_ID")
slack_client_secret = os.getenv("SLACK_CLIENT_SECRET")

print("\n1. Environment Variables:")
print(f"   SLACK_CLIENT_ID: {slack_client_id}")
print(f"   SLACK_CLIENT_SECRET: {'*' * 20 if slack_client_secret else 'NOT SET'}")

if not slack_client_id:
    print("\n   ❌ ERROR: SLACK_CLIENT_ID is not set!")
    print("   Fix: Add SLACK_CLIENT_ID to your .env file")
elif not slack_client_secret:
    print("\n   ❌ ERROR: SLACK_CLIENT_SECRET is not set!")
    print("   Fix: Add SLACK_CLIENT_SECRET to your .env file")
else:
    print("\n   ✅ Environment variables are set")

# Check redirect URI
redirect_uri = "https://localhost:8000/api/integrations/callback/slack"
print(f"\n2. Expected Redirect URI:")
print(f"   {redirect_uri}")

# Generate OAuth URL
if slack_client_id:
    auth_url = f"https://slack.com/oauth/v2/authorize?client_id={slack_client_id}&redirect_uri={redirect_uri}&scope=search:read channels:history groups:history im:history mpim:history&state=test"
    print(f"\n3. Generated OAuth URL:")
    print(f"   {auth_url}")

print("\n" + "=" * 60)
print("NEXT STEPS:")
print("=" * 60)
print("\n1. Go to: https://api.slack.com/apps")
print("2. Select your app")
print("3. Go to 'OAuth & Permissions' in the left sidebar")
print("4. Under 'Redirect URLs', verify this URL is listed:")
print(f"   {redirect_uri}")
print("\n5. If not listed, click 'Add New Redirect URL' and add it")
print("6. Make sure your Client ID matches:")
print(f"   {slack_client_id}")
print("\n7. Check 'App Credentials' section for:")
print("   - Client ID (should match above)")
print("   - Client Secret (should match your .env)")
print("\n" + "=" * 60)
