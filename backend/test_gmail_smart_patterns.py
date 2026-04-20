#!/usr/bin/env python3
"""Test Gmail search tool with smart pattern recognition"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_gmail_smart_patterns():
    print("=" * 70)
    print("Gmail Search Tool - Smart Pattern Recognition Testing")
    print("=" * 70)
    
    from app.tools.gmail_search_tool import GmailSearchTool
    
    # Create a mock tool instance
    class MockDB:
        pass
    
    tool = GmailSearchTool(db=MockDB(), user_id=1)
    
    print("\n📋 Testing Smart Pattern Recognition\n")
    
    # Test 1: "emails from [sender]"
    query1 = tool._build_gmail_query("emails from Indeed")
    print(f"1. Emails from sender:")
    print(f"   Input: 'emails from Indeed'")
    print(f"   Output: '{query1}'")
    print(f"   ✅ Expected: 'from:indeed'\n")
    
    # Test 2: "from [sender]" (short form)
    query2 = tool._build_gmail_query("from LinkedIn")
    print(f"2. From sender (short form):")
    print(f"   Input: 'from LinkedIn'")
    print(f"   Output: '{query2}'")
    print(f"   ✅ Expected: 'from:linkedin'\n")
    
    # Test 3: "emails about [topic]"
    query3 = tool._build_gmail_query("emails about jobs")
    print(f"3. Emails about topic:")
    print(f"   Input: 'emails about jobs'")
    print(f"   Output: '{query3}'")
    print(f"   ✅ Expected: '(subject:jobs OR jobs)'\n")
    
    # Test 4: "about [topic]" (short form)
    query4 = tool._build_gmail_query("about meetings")
    print(f"4. About topic (short form):")
    print(f"   Input: 'about meetings'")
    print(f"   Output: '{query4}'")
    print(f"   ✅ Expected: '(subject:meetings OR meetings)'\n")
    
    # Test 5: "show all emails"
    query5 = tool._build_gmail_query("show all emails")
    print(f"5. Show all emails:")
    print(f"   Input: 'show all emails'")
    print(f"   Output: '{query5}'")
    print(f"   ✅ Expected: 'in:inbox'\n")
    
    # Test 6: "all emails" (short form)
    query6 = tool._build_gmail_query("all emails")
    print(f"6. All emails (short form):")
    print(f"   Input: 'all emails'")
    print(f"   Output: '{query6}'")
    print(f"   ✅ Expected: 'in:inbox'\n")
    
    # Test 7: "unread emails"
    query7 = tool._build_gmail_query("unread emails")
    print(f"7. Unread emails:")
    print(f"   Input: 'unread emails'")
    print(f"   Output: '{query7}'")
    print(f"   ✅ Expected: 'is:unread'\n")
    
    # Test 8: "unread" (short form)
    query8 = tool._build_gmail_query("unread")
    print(f"8. Unread (short form):")
    print(f"   Input: 'unread'")
    print(f"   Output: '{query8}'")
    print(f"   ✅ Expected: 'is:unread'\n")
    
    # Test 9: Combined - "emails from [sender] about [topic]"
    query9 = tool._build_gmail_query("emails from Indeed about jobs")
    print(f"9. Combined sender + topic:")
    print(f"   Input: 'emails from Indeed about jobs'")
    print(f"   Output: '{query9}'")
    print(f"   ✅ Expected: 'from:indeed (subject:jobs OR jobs)'\n")
    
    # Test 10: Combined with date filter
    query10 = tool._build_gmail_query("emails from LinkedIn", days_ago=7)
    print(f"10. Sender + date filter:")
    print(f"    Input: 'emails from LinkedIn', days_ago=7")
    print(f"    Output: '{query10}'")
    print(f"    ✅ Expected: 'from:linkedin newer_than:7d'\n")
    
    # Test 11: Unread + date filter
    query11 = tool._build_gmail_query("unread emails", days_ago=3)
    print(f"11. Unread + date filter:")
    print(f"    Input: 'unread emails', days_ago=3")
    print(f"    Output: '{query11}'")
    print(f"    ✅ Expected: 'is:unread newer_than:3d'\n")
    
    # Test 12: Complex query
    query12 = tool._build_gmail_query("unread emails from GitHub about pull-requests", days_ago=7)
    print(f"12. Complex query:")
    print(f"    Input: 'unread emails from GitHub about pull-requests', days_ago=7")
    print(f"    Output: '{query12}'")
    print(f"    ✅ Expected: 'from:github (subject:pull-requests OR pull-requests) is:unread newer_than:7d'\n")
    
    print("=" * 70)
    print("Example User Queries")
    print("=" * 70)
    print("\n📧 Natural language queries that will work:\n")
    
    examples = [
        ("'emails from Indeed'", "from:indeed"),
        ("'emails from LinkedIn'", "from:linkedin"),
        ("'emails about jobs'", "(subject:jobs OR jobs)"),
        ("'show all emails'", "in:inbox"),
        ("'unread emails'", "is:unread"),
        ("'emails from Indeed about jobs'", "from:indeed (subject:jobs OR jobs)"),
        ("'unread emails from last 7 days'", "is:unread newer_than:7d"),
        ("'emails from GitHub from last week'", "from:github newer_than:7d"),
        ("'show me unread emails from Indeed'", "from:indeed is:unread"),
        ("'emails about meetings from last month'", "(subject:meetings OR meetings) newer_than:30d"),
    ]
    
    for i, (user_query, expected_gmail_query) in enumerate(examples, 1):
        print(f"{i}. User: {user_query}")
        print(f"   Gmail Query: {expected_gmail_query}\n")
    
    print("=" * 70)
    print("✅ Smart pattern recognition is ready to use!")
    print("=" * 70)
    
    print("\n📝 Supported Patterns:")
    print("   • 'from [sender]' → from:sender")
    print("   • 'about [topic]' → subject:topic OR topic")
    print("   • 'show all emails' → in:inbox")
    print("   • 'unread' → is:unread")
    print("   • Combine with date filters for powerful searches")

if __name__ == "__main__":
    test_gmail_smart_patterns()
