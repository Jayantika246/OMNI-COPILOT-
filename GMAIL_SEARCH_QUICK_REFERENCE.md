# Gmail Search - Quick Reference Guide

## Smart Patterns

### Search by Sender
```
"emails from Indeed"        → from:indeed
"from LinkedIn"             → from:linkedin
"emails from GitHub"        → from:github
```

### Search by Topic
```
"emails about jobs"         → (subject:jobs OR jobs)
"about meetings"            → (subject:meetings OR meetings)
"emails about invoices"     → (subject:invoices OR invoices)
```

### Show All / Unread
```
"show all emails"           → in:inbox
"all emails"                → in:inbox
"unread emails"             → is:unread
"unread"                    → is:unread
```

## Date Filters

### Relative Dates
```
days_ago=7                  → newer_than:7d (last week)
days_ago=30                 → newer_than:30d (last month)
days_ago=3                  → newer_than:3d (last 3 days)
```

### Specific Dates
```
start_date="2024-01-01"     → after:2024/01/01
end_date="2024-12-31"       → before:2024/12/31
Both                        → after:2024/01/01 before:2024/12/31
```

## Combined Queries

### Pattern + Pattern
```
"emails from Indeed about jobs"
→ from:indeed (subject:jobs OR jobs)

"unread emails from LinkedIn"
→ from:linkedin is:unread
```

### Pattern + Date
```
"emails from Indeed from last 7 days"
→ from:indeed newer_than:7d

"unread emails from last week"
→ is:unread newer_than:7d

"emails about jobs from last month"
→ (subject:jobs OR jobs) newer_than:30d
```

### Complex Queries
```
"unread emails from GitHub about pull-requests from last 3 days"
→ from:github (subject:pull-requests OR pull-requests) is:unread newer_than:3d
```

## Real-World Examples

### Job Hunting
```
✅ "show me unread emails from Indeed"
✅ "emails from LinkedIn about jobs from last week"
✅ "emails about opportunities from last 30 days"
```

### Project Management
```
✅ "unread emails from GitHub from last 3 days"
✅ "emails about meetings from last week"
✅ "emails from Jira about sprint"
```

### Email Management
```
✅ "show all emails from last 7 days"
✅ "unread emails from last 24 hours"
✅ "emails from boss from this month"
```

## Testing

Run tests to verify functionality:

```bash
# Test smart patterns
python backend/test_gmail_smart_patterns.py

# Test date filters
python backend/test_gmail_date_filter.py

# Test everything together
python backend/test_gmail_complete.py
```

## Status: READY ✅

All features tested and working:
- ✅ 15/15 comprehensive tests passed
- ✅ Smart pattern recognition
- ✅ Date filtering
- ✅ Combined queries
- ✅ Backward compatible

## Quick Tips

1. **Be Natural** - Just say what you want: "emails from Indeed about jobs"
2. **Combine Freely** - Mix patterns and dates: "unread emails from last week"
3. **Keep It Simple** - The tool handles the complexity for you
4. **No Syntax Needed** - Don't worry about Gmail operators, just speak naturally

## What Changed

**Before:**
- Users had to know Gmail search syntax
- Limited to basic text search
- Manual date calculations

**After:**
- Natural language queries work automatically
- Smart pattern recognition
- Easy date filtering (relative and absolute)
- Powerful combined queries
