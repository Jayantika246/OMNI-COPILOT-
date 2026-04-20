"""
Diagnostic script for Notion OAuth configuration
"""
import os
from dotenv import load_dotenv
from urllib.parse import urlencode

load_dotenv()

print("=" * 60)
print("NOTION OAUTH CONFIGURATION DIAGNOSTIC")
print("=" * 60)

# Check environment variables
notion_client_id = os.getenv("NOTION_CLIENT_ID")
notion_client_secret = os.getenv("NOTION_CLIENT_SECRET")

print("\n1. Environment Variables:")
print(f"   NOTION_CLIENT_ID: {notion_client_id}")
print(f"   NOTION_CLIENT_SECRET: {'*' * 20 if notion_client_secret else 'NOT SET'}")

if not notion_client_id:
    print("\n   ❌ ERROR: NOTION_CLIENT_ID is not set!")
    print("   Fix: Add NOTION_CLIENT_ID to your .env file")
elif not notion_client_secret:
    print("\n   ❌ ERROR: NOTION_CLIENT_SECRET is not set!")
    print("   Fix: Add NOTION_CLIENT_SECRET to your .env file")
else:
    print("\n   ✅ Environment variables are set")

# Check redirect URI
redirect_uri = "http://localhost:8000/api/integrations/callback/notion"
print(f"\n2. Expected Redirect URI:")
print(f"   {redirect_uri}")

# Generate OAuth URL
if notion_client_id:
    params = {
        "client_id": notion_client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "owner": "user",
        "state": "test123"
    }
    query_string = urlencode(params)
    auth_url = f"https://api.notion.com/v1/oauth/authorize?{query_string}"
    
    print(f"\n3. Generated OAuth URL:")
    print(f"   {auth_url}")
    
    print(f"\n4. URL Parameters:")
    for key, value in params.items():
        print(f"   {key}: {value}")

print("\n" + "=" * 60)
print("NEXT STEPS:")
print("=" * 60)
print("\n1. Copy the OAuth URL above and paste it in your browser")
print("2. If it works in browser, the issue is in your app's integration flow")
print("3. If it fails in browser too, check your Notion integration settings")
print("\n" + "=" * 60)
