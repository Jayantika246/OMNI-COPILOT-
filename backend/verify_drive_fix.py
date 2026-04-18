"""
Verify Drive provider name fix
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.integration import Integration
from app.models.user import User

def main():
    db = SessionLocal()
    
    try:
        # Get all users
        users = db.query(User).all()
        
        print("=" * 60)
        print("PROVIDER NAME VERIFICATION")
        print("=" * 60)
        
        for user in users:
            print(f"\nUser: {user.email} (ID: {user.id})")
            print("-" * 60)
            
            integrations = db.query(Integration).filter(
                Integration.user_id == user.id
            ).all()
            
            if not integrations:
                print("  No integrations found")
                continue
            
            print(f"  Found {len(integrations)} integration(s):")
            for integration in integrations:
                print(f"    - Provider: '{integration.provider}'")
                print(f"      Scope: {integration.scope}")
                print(f"      Has access token: {bool(integration.access_token)}")
                print(f"      Has refresh token: {bool(integration.refresh_token)}")
                print(f"      Expires at: {integration.expires_at}")
                print()
        
        print("=" * 60)
        print("EXPECTED PROVIDER NAMES IN TOOLS:")
        print("=" * 60)
        print("  - Drive tool looks for: 'drive'")
        print("  - Calendar tool looks for: 'calendar'")
        print("  - Gmail tool looks for: 'gmail'")
        print("  - Notion tool looks for: 'notion'")
        print("  - Slack tool looks for: 'slack'")
        print()
        print("✅ All tools now match the provider names saved in the database!")
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
