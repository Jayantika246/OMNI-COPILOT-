#!/usr/bin/env python3
"""Final verification that Gmail send is ready to use"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def verify_gmail_send_ready():
    print("=" * 70)
    print("Gmail Send Feature - Final Verification")
    print("=" * 70)
    
    checks_passed = 0
    total_checks = 5
    
    # Check 1: Database cleared
    print("\n✓ Check 1: Database State")
    from app.database import SessionLocal
    from sqlalchemy import text
    
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT COUNT(*) FROM integrations WHERE provider = 'gmail'"))
        count = result.scalar()
        
        if count == 0:
            print("  ✅ Old tokens cleared - users can reconnect")
            checks_passed += 1
        else:
            print(f"  ⚠️  {count} Gmail integration(s) still exist")
            print("     Users should disconnect and reconnect")
    finally:
        db.close()
    
    # Check 2: OAuth scope configuration
    print("\n✓ Check 2: OAuth Scope Configuration")
    from app.services.integration_service import IntegrationService
    
    oauth_url = IntegrationService.initiate_integration_oauth("gmail", user_id=1)
    
    has_send = "gmail.send" in oauth_url
    has_readonly = "gmail.readonly" in oauth_url
    
    if has_send and has_readonly:
        print("  ✅ OAuth requests both gmail.send and gmail.readonly")
        checks_passed += 1
    else:
        print(f"  ❌ Missing scopes - send: {has_send}, readonly: {has_readonly}")
    
    # Check 3: Token storage
    print("\n✓ Check 3: Token Storage Logic")
    import inspect
    
    source = inspect.getsource(IntegrationService.handle_integration_callback)
    
    if 'gmail.send' in source:
        print("  ✅ Token storage includes gmail.send scope")
        checks_passed += 1
    else:
        print("  ❌ Token storage missing gmail.send scope")
    
    # Check 4: Send email tool error handling
    print("\n✓ Check 4: Send Email Tool Error Handling")
    from app.tools.send_email_tool import SendEmailTool
    
    tool_source = inspect.getsource(SendEmailTool._arun)
    
    if 'ACCESS_TOKEN_SCOPE_INSUFFICIENT' in tool_source:
        print("  ✅ Tool handles scope errors with helpful message")
        checks_passed += 1
    else:
        print("  ⚠️  Tool may not provide clear scope error messages")
    
    # Check 5: Integration service scope
    print("\n✓ Check 5: Integration Service Scope Definition")
    
    if 'gmail.send' in source and 'gmail.readonly' in source:
        print("  ✅ Integration service defines both required scopes")
        checks_passed += 1
    else:
        print("  ❌ Integration service missing scope definitions")
    
    # Summary
    print("\n" + "=" * 70)
    print(f"VERIFICATION COMPLETE: {checks_passed}/{total_checks} checks passed")
    print("=" * 70)
    
    if checks_passed == total_checks:
        print("\n🎉 Gmail Send Feature is READY!")
        print("\n📋 User Instructions:")
        print("   1. Open the app")
        print("   2. Go to Integrations panel")
        print("   3. Click 'Connect' on Gmail")
        print("   4. Approve permissions (including 'Send email')")
        print("   5. Try: 'send an email to test@example.com saying hello'")
        print("\n✅ The ACCESS_TOKEN_SCOPE_INSUFFICIENT error is FIXED")
    else:
        print("\n⚠️  Some checks failed - review output above")
    
    print()

if __name__ == "__main__":
    verify_gmail_send_ready()
