# Gmail Date Filter Feature ✅

## What's New

Added date range filtering to Gmail search tool. Users can now search emails by:
- Relative dates (last 7 days, last month, etc.)
- Specific date ranges (from date X to date Y)
- After/before specific dates

## Features Added

### 1. Relative Date Filtering (`days_ago`)
Search emails from the last N days:
- "show me emails from last 7 days"
- "emails from this week" 
- "show me emails from last month"

### 2. Specific Date Range (`start_date`, `end_date`)
Search emails within a specific date range:
- "emails from 2024-01-01 to 2024-01-31"
- "show me emails after January 1st 2024"
- "emails before December 31st 2024"

### 3. Combined Filtering
Combine date filters with search queries:
- "meeting emails from last 14 days"
- "invoice emails from 2024-01-01 to 2024-03-31"
- "project updates from last week"

## Technical Implementation

### New Parameters

```python
class GmailSearchInput(BaseModel):
    query: str  # Search query
    days_ago: Optional[int]  # Last N days (e.g., 7, 30)
    start_date: Optional[str]  # Start date YYYY-MM-DD
    end_date: Optional[str]  # End date YYYY-MM-DD
```

### Gmail Search Operators

The tool uses Gmail's native search operators:
- `newer_than:Nd` - Emails from last N days
- `after:YYYY/MM/DD` - Emails after specific date
- `before:YYYY/MM/DD` - Emails before specific date

### Priority Logic

If both `days_ago` and date range are provided, `days_ago` takes priority:
```python
# This will use days_ago=7 and ignore the date range
gmail_search(query="meeting", days_ago=7, start_date="2024-01-01")
```

## Example Queries

### User Says → Tool Calls

| User Query | Tool Parameters |
|------------|----------------|
| "show me emails from last 7 days" | `days_ago=7` |
| "emails from this week" | `days_ago=7` |
| "show me emails from last month" | `days_ago=30` |
| "emails from 2024-01-01 to 2024-01-31" | `start_date='2024-01-01', end_date='2024-01-31'` |
| "show me emails after January 1st" | `start_date='2024-01-01'` |
| "emails before December 31st" | `end_date='2024-12-31'` |
| "meeting emails from last 14 days" | `query='meeting', days_ago=14` |

## Testing

Run the test script to verify functionality:

```bash
python backend/test_gmail_date_filter.py
```

### Test Results
✅ Basic query without date filter
✅ Query with days_ago (7 days)
✅ Query with days_ago (30 days)
✅ Query with start_date
✅ Query with end_date
✅ Query with date range (start + end)
✅ Priority test (days_ago overrides dates)

## Code Changes

### Modified File
- `backend/app/tools/gmail_search_tool.py`

### Changes Made
1. Added `days_ago`, `start_date`, `end_date` parameters to `GmailSearchInput`
2. Updated tool description to mention date filtering
3. Added `_build_gmail_query()` method to construct Gmail search queries with date operators
4. Updated `_run()` and `_arun()` methods to accept date parameters
5. All existing functionality preserved - no breaking changes

## Usage Examples

### In Chat
```
User: "show me emails from last 7 days"
→ Agent searches Gmail with newer_than:7d

User: "find meeting emails from January 2024"
→ Agent searches Gmail with after:2024/01/01 before:2024/01/31

User: "show me recent invoices from last 2 weeks"
→ Agent searches Gmail for "invoice" with newer_than:14d
```

### Direct Tool Call
```python
# Last 7 days
tool._run(query="meeting", days_ago=7)

# Specific date range
tool._run(query="invoice", start_date="2024-01-01", end_date="2024-01-31")

# After specific date
tool._run(query="report", start_date="2024-01-01")
```

## Benefits

1. **More Precise Searches** - Users can narrow down results by time period
2. **Natural Language** - Works with conversational queries like "last week" or "this month"
3. **Flexible** - Supports both relative and absolute date filtering
4. **Gmail Native** - Uses Gmail's built-in search operators for optimal performance
5. **Backward Compatible** - Existing queries without dates still work perfectly

## Status: COMPLETE ✅

Date filtering is fully implemented and tested. No additional changes needed.
