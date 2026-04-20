#!/usr/bin/env python3
"""Check Gmail integration tokens in the database"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from sqlalchemy import text

def check_gmail_tokens():
    db = SessionLocal()
    try:
        # Query Gmail integrations
        result = db.execute(text("""
            SELECT id, user_id, provider, scope, expires_at, 
                   LENGTH(access_token) as token_len,
                   LENGTH(refresh_token) as refresh_len
            FROM integrations 
            WHERE provider = 'gmail'
        """))
        
        rows = result.fetchall()
        
        if not rows:
            print("❌ No Gmail integrations found in database")
            return
        
        print(f"Found {len(rows)} Gmail integration(s):\n")
        
        for row in rows:
            print(f"Integration ID: {row[0]}")
            print(f"User ID: {row[1]}")
            print(f"Provider: {row[2]}")
            print(f"Scope: {row[3]}")
            print(f"Expires At: {row[4]}")
            print(f"Access Token Length: {row[5]}")
            print(f"Refresh Token Length: {row[6]}")
            
            # Check if scope includes gmail.send
            if row[3] and 'gmail.send' in row[3]:
                print("✅ Scope includes gmail.send")
            else:
                print("❌ Scope MISSING gmail.send - THIS IS THE PROBLEM!")
            print("-" * 60)
    
    finally:
        db.close()

if __name__ == "__main__":
    check_gmail_tokens()
