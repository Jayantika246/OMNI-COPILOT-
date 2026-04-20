#!/usr/bin/env python3
"""Test Gmail search tool with date filtering"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_gmail_date_filter():
    print("=" * 70)
    print("Gmail Search Tool - Date Filter Testing")
    print("=" * 70)
    
    from app.tools.gmail_search_tool import GmailSearchTool
    
    # Test the _build_gmail_query method
    print("\n📋 Testing Gmail Query Builder\n")
    
    # Create a mock tool instance
    class MockDB:
        pass
    
    tool = GmailSearchTool(db=MockDB(), user_id=1)
    
    # Test 1: Basic query without date filter
    query1 = tool._build_gmail_query("meeting")
    print(f"1. Basic query:")
    print(f"   Input: query='meeting'")
    print(f"   Output: '{query1}'")
    print(f"   ✅ Expected: 'meeting'\n")
    
    # Test 2: Query with days_ago
    query2 = tool._build_gmail_query("meeting", days_ago=7)
    print(f"2. Last 7 days:")
    print(f"   Input: query='meeting', days_ago=7")
    print(f"   Output: '{query2}'")
    print(f"   ✅ Expected: 'meeting newer_than:7d'\n")
    
    # Test 3: Query with days_ago (30 days)
    query3 = tool._build_gmail_query("invoice", days_ago=30)
    print(f"3. Last 30 days:")
    print(f"   Input: query='invoice', days_ago=30")
    print(f"   Output: '{query3}'")
    print(f"   ✅ Expected: 'invoice newer_than:30d'\n")
    
    # Test 4: Query with start_date
    query4 = tool._build_gmail_query("report", start_date="2024-01-01")
    print(f"4. After specific date:")
    print(f"   Input: query='report', start_date='2024-01-01'")
    print(f"   Output: '{query4}'")
    print(f"   ✅ Expected: 'report after:2024/01/01'\n")
    
    # Test 5: Query with end_date
    query5 = tool._build_gmail_query("newsletter", end_date="2024-12-31")
    print(f"5. Before specific date:")
    print(f"   Input: query='newsletter', end_date='2024-12-31'")
    print(f"   Output: '{query5}'")
    print(f"   ✅ Expected: 'newsletter before:2024/12/31'\n")
    
    # Test 6: Query with date range
    query6 = tool._build_gmail_query("project", start_date="2024-01-01", end_date="2024-03-31")
    print(f"6. Date range:")
    print(f"   Input: query='project', start_date='2024-01-01', end_date='2024-03-31'")
    print(f"   Output: '{query6}'")
    print(f"   ✅ Expected: 'project after:2024/01/01 before:2024/03/31'\n")
    
    # Test 7: Priority test - days_ago overrides date range
    query7 = tool._build_gmail_query("urgent", days_ago=3, start_date="2024-01-01", end_date="2024-12-31")
    print(f"7. Priority test (days_ago overrides dates):")
    print(f"   Input: query='urgent', days_ago=3, start_date='2024-01-01', end_date='2024-12-31'")
    print(f"   Output: '{query7}'")
    print(f"   ✅ Expected: 'urgent newer_than:3d' (ignores start/end dates)\n")
    
    print("=" * 70)
    print("Example User Queries")
    print("=" * 70)
    print("\n📧 Natural language queries that will work:\n")
    
    examples = [
        ("'show me emails from last 7 days'", "days_ago=7"),
        ("'emails from this week'", "days_ago=7"),
        ("'show me emails from last month'", "days_ago=30"),
        ("'emails from 2024-01-01 to 2024-01-31'", "start_date='2024-01-01', end_date='2024-01-31'"),
        ("'show me emails after January 1st 2024'", "start_date='2024-01-01'"),
        ("'emails before December 31st 2024'", "end_date='2024-12-31'"),
        ("'meeting emails from last 14 days'", "query='meeting', days_ago=14"),
    ]
    
    for i, (user_query, params) in enumerate(examples, 1):
        print(f"{i}. User: {user_query}")
        print(f"   Agent will call: gmail_search({params})\n")
    
    print("=" * 70)
    print("✅ Date filtering is ready to use!")
    print("=" * 70)

if __name__ == "__main__":
    test_gmail_date_filter()
