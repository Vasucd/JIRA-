# Edge Cases Documentation

This document details all edge cases handled by the system and how they are managed.

## Network & API Edge Cases

### 1. HTTP 429 - Rate Limiting

**Scenario**: Too many requests sent to Jira API

**Detection**: 
```python
if response.status == 429:
    # Handle rate limit
```

**Handling**:
1. Log warning message
2. Wait 60 seconds
3. Raise retriable exception
4. Exponential backoff kicks in
5. Retry request

**Configuration**:
```python
RATE_LIMIT_429_DELAY = 60  # seconds
```

**Prevention**:
- `RATE_LIMIT_DELAY = 0.5s` between requests
- `MAX_CONCURRENT_REQUESTS = 5` limit

---

### 2. HTTP 5xx - Server Errors

**Scenario**: Jira server experiencing issues

**Detection**:
```python
if 500 <= response.status < 600:
    # Server error
```

**Handling**:
1. Log error with status code
2. Raise retriable exception
3. Retry with exponential backoff: 1s, 2s, 4s, 8s, 16s
4. Max 5 attempts
5. Return empty result if all retries fail

**Example**: Server returns 503 Service Unavailable
- Attempt 1: Wait 1s, retry
- Attempt 2: Wait 2s, retry
- Attempt 3: Wait 4s, retry
- Success or continue...

---

### 3. HTTP 4xx - Client Errors

**Scenario**: Invalid request (except 429)

**Detection**:
```python
if 400 <= response.status < 500 and response.status != 429:
    # Client error
```

**Handling**:
1. Log error with details
2. Raise non-retriable exception
3. Skip and continue (don't retry)

**Rationale**: Client errors (400, 401, 403, 404) won't be fixed by retrying

---

### 4. Request Timeouts

**Scenario**: Request takes too long

**Detection**:
```python
except asyncio.TimeoutError:
    # Timeout
```

**Handling**:
1. Log warning
2. Retry with exponential backoff
3. Max 5 attempts
4. Fail gracefully if all timeout

**Configuration**:
```python
REQUEST_TIMEOUT = 30  # seconds
```

---

### 5. Connection Failures

**Scenario**: Network unavailable, DNS failure, etc.

**Detection**:
```python
except aiohttp.ClientError:
    # Connection failed
```

**Handling**:
1. Automatic retry via tenacity
2. Exponential backoff
3. Max 5 attempts
4. Checkpoint saved before failure
5. Can resume later

---

### 6. Network Interruption During Scraping

**Scenario**: Network drops mid-scrape

**Handling**:
1. Current batch fails
2. Checkpoint contains state before batch
3. Resume from last checkpoint on restart
4. Zero data loss (may re-fetch last batch)

**Recovery**:
```bash
# Just run again
python main.py --projects KAFKA
```

---

## Data Quality Edge Cases

### 7. Missing Required Fields

**Scenario**: Issue missing key, summary, etc.

**Detection**:
```python
issue.get("key", None)  # Safely access
```

**Handling**:
- Use `.get()` with defaults
- Check before processing
- Skip task generation if critical data missing
- Log warning

**Example**:
```python
if not issue.get("description"):
    # Skip summarization task
    pass
```

---

### 8. Null/None Values

**Scenario**: Field exists but value is null

**Detection**:
```python
if not user_data:
    return None
```

**Handling**:
- Explicit null checks
- Return sensible defaults
- Don't crash on null
- Log if unexpected

---

### 9. Empty Strings

**Scenario**: Field present but empty

**Detection**:
```python
if len(text) == 0:
    return ""
```

**Handling**:
- Check length before processing
- Skip text processing on empty
- Don't generate tasks requiring that field

---

### 10. Malformed JSON

**Scenario**: Corrupted JSON in response or file

**Detection**:
```python
except json.JSONDecodeError:
    # Bad JSON
```

**Handling**:
- Try-catch around JSON parsing
- Log error with context
- Skip that record
- Continue processing others
- Track error count

**Example**:
```python
try:
    issue = json.loads(line)
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON: {e}")
    stats["errors"] += 1
    continue  # Skip to next
```

---

### 11. Very Long Text

**Scenario**: Description with 100K+ characters

**Detection**:
```python
if len(text) > 5000:
    # Too long
```

**Handling**:
- Truncate to 5000 chars
- Add "..." indicator
- Prevents memory issues
- Keeps data manageable

**Cleaning**:
```python
if len(text) > 5000:
    text = text[:5000] + "..."
```

---

### 12. Special Characters & Unicode

**Scenario**: Emoji, non-ASCII, control chars

**Handling**:
- Use `ensure_ascii=False` in JSON
- UTF-8 encoding for files
- No character stripping
- Preserve original content

**Example**:
```python
json.dumps(data, ensure_ascii=False)
```

---

### 13. HTML/Markdown in Text

**Scenario**: Issue description contains HTML

**Current**: Preserve as-is

**Future Enhancement**: Convert to plain text
```python
from bs4 import BeautifulSoup
text = BeautifulSoup(html, "html.parser").get_text()
```

---

### 14. Code Blocks in Descriptions

**Scenario**: Large code dumps in description

**Handling**:
- Line length limit (500 chars)
- Overall text limit (5000 chars)
- Truncate with "..."

---

### 15. Duplicate Issues

**Scenario**: Same issue appears twice

**Current**: Not deduplicated (rare in API)

**Detection**: Would check by issue key

**Future**: Track seen keys, skip duplicates

---

## Operational Edge Cases

### 16. Script Interruption (Ctrl+C)

**Scenario**: User stops script

**Detection**:
```python
except KeyboardInterrupt:
    # User stopped
```

**Handling**:
1. Catch KeyboardInterrupt
2. Log graceful shutdown
3. Checkpoint already saved
4. Exit cleanly
5. Safe to resume

**Recovery**: Run same command again

---

### 17. System Crash

**Scenario**: Power loss, kill -9, system reboot

**Handling**:
- Checkpoint written after each batch
- Atomic file writes (temp + rename)
- Last batch may be incomplete
- Re-scrape last batch on resume
- Data integrity maintained

---

### 18. Disk Full

**Scenario**: No space left on device

**Detection**: OS-level error

**Mitigation**:
- Flush writes frequently
- Atomic operations
- Check disk space beforehand

**Recovery**:
1. Free up space
2. Resume from checkpoint

---

### 19. Corrupted Checkpoint

**Scenario**: Checkpoint file damaged

**Detection**:
```python
except json.JSONDecodeError:
    # Corrupted
```

**Handling**:
1. Try to load checkpoint
2. If fails, log warning
3. Start fresh for that project
4. User informed

**Manual Fix**:
```bash
rm checkpoints/PROJECT_checkpoint.json
```

---

### 20. Already Completed Project

**Scenario**: Scraping already done

**Detection**:
```python
if checkpoint.is_completed():
    # Already done
```

**Handling**:
1. Check completion flag
2. Log "already completed"
3. Skip to next project
4. No wasted work

**Override**:
```bash
python main.py --reset  # Start fresh
```

---

### 21. Empty Project (0 Issues)

**Scenario**: Project exists but no issues

**Detection**:
```python
if total_issues == 0:
    # Empty
```

**Handling**:
1. Detect early (total=0)
2. Log warning
3. Mark as completed
4. Skip to next

---

### 22. Invalid Project Key

**Scenario**: Project doesn't exist

**Detection**: API returns 0 issues or error

**Handling**:
1. Log warning
2. Mark as completed (with 0 issues)
3. Continue to next

**Example**:
```bash
python main.py --projects INVALID
# Warning: No issues found for project INVALID
```

---

## Performance Edge Cases

### 23. Very Large Project (100K+ issues)

**Scenario**: Project with massive issue count

**Handling**:
- Stream processing (no memory load)
- Batch processing (100 at a time)
- Checkpoint every batch
- Can pause/resume anytime
- Linear time complexity O(n)

---

### 24. Slow Network

**Scenario**: High latency connection

**Impact**: Scraping takes longer

**Mitigation**:
- Async I/O doesn't block
- Multiple concurrent requests
- Proper timeout handling
- Progress tracking

---

### 25. Memory Constraints

**Scenario**: Limited RAM available

**Handling**:
- Line-by-line processing
- Immediate write to disk
- No large data structures
- Garbage collection friendly
- Constant memory usage

---

### 26. High Concurrency Contention

**Scenario**: Too many concurrent requests

**Handling**:
- Semaphore limit (MAX_CONCURRENT_REQUESTS)
- Rate limiting between requests
- Backpressure handling

**Tuning**:
```python
MAX_CONCURRENT_REQUESTS = 3  # Lower if issues
```

---

## Data Transformation Edge Cases

### 27. No Comments

**Scenario**: Issue has 0 comments

**Handling**:
- Skip comment-related tasks
- Generate other task types
- Still useful for classification, etc.

---

### 28. No Labels/Components

**Scenario**: Fields are empty lists

**Handling**:
- Output "None" or "General"
- Still generate the task
- Teaches model about unlabeled issues

---

### 29. Minimal Issue Data

**Scenario**: Only key and summary exist

**Handling**:
- Generate what tasks possible
- Skip tasks requiring missing data
- May generate 2-3 tasks instead of 10

---

### 30. Comment Spam

**Scenario**: 1000+ comments on issue

**Handling**:
- Limit to first 5 comments for discussion summary
- Prevents memory bloat
- Keeps data manageable

**Configuration**:
```python
comments[:5]  # First 5 only
```

---

## Summary

Total Edge Cases Handled: **30+**

### Categories:
- Network/API: 6 cases
- Data Quality: 9 cases
- Operational: 6 cases  
- Performance: 4 cases
- Transformation: 4 cases

### Key Strategies:
1. **Defensive Programming**: Check before use
2. **Graceful Degradation**: Continue on errors
3. **Automatic Recovery**: Retry with backoff
4. **State Persistence**: Checkpoint frequently
5. **Data Validation**: Validate inputs/outputs
6. **Resource Management**: Limits on concurrency, memory
7. **Observability**: Log everything
8. **User Communication**: Clear error messages

This comprehensive edge case handling ensures the system is:
- ✅ Robust
- ✅ Fault-tolerant
- ✅ Production-ready
- ✅ User-friendly

