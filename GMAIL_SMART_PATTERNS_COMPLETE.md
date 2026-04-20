# Gmail Smart Pattern Recognition ✅

## What's New

Enhanced Gmail search tool with intelligent pattern recognition. The tool now automatically converts natural language queries into Gmail search operators.

## Smart Patterns Supported

### 1. Search by Sender (`from:`)
**Pattern:** "emails from [sender]" or "from [sender]"

**Examples:**
- "emails from Indeed" → `from:indeed`
- "from LinkedIn" → `from:linkedin`
- "emails from GitHub" → `from:github`

### 2. Search by Topic (`subject:` or general search)
**Pattern:** "emails about [topic]" or "about [topic]"

**Examples:**
- "emails about jobs" → `(subject:jobs OR jobs)`
- "about meetings" → `(subject:meetings OR meetings)`
- "emails about invoices" → `(subject:invoices OR invoices)`

### 3. Show All Emails (`in:inbox`)
**Pattern:** "show all emails" or "all emails"

**Examples:**
- "show all emails" → `in:inbox`
- "all emails" → `in:inbox`

### 4. Unread Emails (`is:unread`)
**Pattern:** "unread emails" or "unread"

**Examples:**
- "unread emails" → `is:unread`
- "unread" → `is:unread`

## Combined Queries

You can combine multiple patterns for powerful searches:

| User Query | Gmail Query |
|------------|-------------|
| "emails from Indeed about jobs" | `from:indeed (subject:jobs OR jobs)` |
| "unread emails from LinkedIn" | `from:linkedin is:unread` |
| "emails from GitHub about pull-requests" | `from:github (subject:pull-requests OR pull-requests)` |

## With Date Filters

Combine smart patterns with date filtering:

| User Query | Gmail Query |
|------------|-------------|
| "emails from Indeed from last 7 days" | `from:indeed newer_than:7d` |
| "unread emails from last week" | `is:unread newer_than:7d` |
| "emails about jobs from last month" | `(subject:jobs OR jobs) newer_than:30d` |
| "unread emails from GitHub from last 3 days" | `from:github is:unread newer_than:3d` |

## Real-World Examples

### Job Search Emails
```
User: "show me unread emails from Indeed from last 7 days"
→ Gmail: from:indeed is:unread newer_than:7d
```

### Meeting Invitations
```
User: "emails about meetings from last week"
→ Gmail: (subject:meetings OR meetings) newer_than:7d
```

### GitHub Notifications
```
User: "unread emails from GitHub about pull-requests"
→ Gmail: from:github (subject:pull-requests OR pull-requests) is:unread
```

### LinkedIn Messages
```
User: "emails from LinkedIn from last month"
→ Gmail: from:linkedin newer_than:30d
```

## Technical Implementation

### Pattern Recognition Logic

The `_build_gmail_query()` method uses regex to detect patterns:

1. **Sender Pattern:** `\b(?:emails?\s+)?from\s+([a-zA-Z0-9@._-]+)`
   - Matches: "from Indeed", "emails from LinkedIn"
   - Converts to: `from:sender`

2. **Topic Pattern:** `\b(?:emails?\s+)?about\s+([a-zA-Z0-9_-]+)`
   - Matches: "about jobs", "emails about meetings"
   - Converts to: `(subject:topic OR topic)`

3. **All Emails Pattern:** `\b(?:show\s+)?all\s+emails?\b`
   - Matches: "all emails", "show all emails"
   - Converts to: `in:inbox`

4. **Unread Pattern:** `\bunread\s+emails?\b|\bunread\b`
   - Matches: "unread", "unread emails"
   - Converts to: `is:unread`

### Processing Order

1. Extract and apply sender pattern (`from:`)
2. Extract and apply topic pattern (`subject:` OR general)
3. Apply "all emails" pattern (`in:inbox`)
4. Apply "unread" pattern (`is:unread`)
5. Add date filters (`newer_than:`, `after:`, `before:`)
6. Clean up whitespace

### Gmail Search Operators Used

- `from:sender` - Emails from specific sender
- `subject:text` - Text in subject line
- `in:inbox` - Emails in inbox
- `is:unread` - Unread emails
- `newer_than:Nd` - Emails from last N days
- `after:YYYY/MM/DD` - Emails after date
- `before:YYYY/MM/DD` - Emails before date
- `OR` - Boolean OR operator

## Testing

Run the comprehensive test suite:

```bash
python backend/test_gmail_smart_patterns.py
```

### Test Coverage
✅ Emails from sender
✅ From sender (short form)
✅ Emails about topic
✅ About topic (short form)
✅ Show all emails
✅ All emails (short form)
✅ Unread emails
✅ Unread (short form)
✅ Combined sender + topic
✅ Sender + date filter
✅ Unread + date filter
✅ Complex multi-pattern queries

## Code Changes

### Modified File
- `backend/app/tools/gmail_search_tool.py`

### Changes Made
1. Enhanced `_build_gmail_query()` with regex pattern recognition
2. Added support for `from:`, `subject:`, `in:`, `is:` operators
3. Updated tool description to document smart patterns
4. Preserved all existing functionality (date filters, etc.)
5. Added comprehensive inline documentation

## Benefits

1. **Natural Language** - Users can speak naturally instead of learning Gmail operators
2. **Intelligent** - Automatically converts patterns to optimal Gmail queries
3. **Flexible** - Supports multiple patterns in one query
4. **Powerful** - Combines with date filters for precise searches
5. **User-Friendly** - No need to remember Gmail search syntax

## Usage in Chat

Users can now say:
- ✅ "show me emails from Indeed"
- ✅ "unread emails from last week"
- ✅ "emails about jobs from LinkedIn"
- ✅ "show all emails from last 7 days"

Instead of having to know Gmail operators like:
- ❌ "search Gmail with from:indeed"
- ❌ "use is:unread newer_than:7d"

## Backward Compatibility

All existing queries still work:
- Simple searches: "meeting notes"
- Date filters: "invoice", days_ago=7
- Date ranges: "report", start_date="2024-01-01"

## Status: COMPLETE ✅

Smart pattern recognition is fully implemented, tested, and ready to use. No additional changes needed.
