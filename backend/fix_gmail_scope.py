#!/usr/bin/env python3
"""Fix Gmail integration scope by removing old tokens"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from sqlalchemy import text

def fix_gmail_scope():
    db = SessionLocal()
    try:
        # Check current state
        result = db.execute(text("""
            SELECT id, user_id, scope
            FROM integrations 
            WHERE provider = 'gmail'
        """))
        
        rows = result.fetchall()
        
        if not rows:
            print("No Gmail integrations found")
            return
        
        print(f"Found {len(rows)} Gmail integration(s) with old scope\n")
        
        for row in rows:
            print(f"Integration ID: {row[0]}, User ID: {row[1]}")
            print(f"Old Scope: {row[2]}")
        
        # Delete old Gmail integrations
        print("\n🔧 Deleting old Gmail integrations...")
        db.execute(text("DELETE FROM integrations WHERE provider = 'gmail'"))
        db.commit()
        
        print("✅ Old Gmail integrations deleted successfully!")
        print("\n📝 Next steps:")
        print("1. Users need to reconnect Gmail in the Integrations panel")
        print("2. The new OAuth flow will request gmail.send scope")
        print("3. Users must approve the new permissions")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Gmail Scope Fix - Removing Old Tokens")
    print("=" * 60)
    
    response = input("\nThis will delete all Gmail integrations. Users will need to reconnect.\nContinue? (yes/no): ")
    
    if response.lower() == 'yes':
        fix_gmail_scope()
    else:
        print("Cancelled")
