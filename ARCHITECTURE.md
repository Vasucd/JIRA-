# System Architecture

## Overview

This document provides detailed architectural information about the Jira scraper and transformer system.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Main Script                          │
│                        (main.py)                            │
└───────────────┬─────────────────────┬───────────────────────┘
                │                     │
        ┌───────▼────────┐    ┌──────▼──────────┐
        │  Scraper       │    │  Transformer    │
        │  Pipeline      │    │  Pipeline       │
        └───────┬────────┘    └──────┬──────────┘
                │                    │
        ┌───────▼────────┐    ┌──────▼──────────┐
        │  JiraClient    │    │  Task Generator │
        └───────┬────────┘    └─────────────────┘
                │
        ┌───────▼────────────────────────────┐
        │    Apache Jira REST API            │
        │  https://issues.apache.org/jira    │
        └────────────────────────────────────┘
```

## Component Details

### 1. JiraClient (HTTP Layer)

**Location**: `scraper/jira_client.py`

**Responsibilities**:
- Manage HTTP session lifecycle
- Make authenticated requests to Jira API
- Handle retries and exponential backoff
- Manage rate limiting
- Parse and validate responses

**Key Methods**:
```python
async def search_issues(jql, start_at, max_results, fields)
async def get_issue(issue_key)
async def get_issue_comments(issue_key)
```

**Error Handling**:
- HTTP 429: Wait 60s + retry
- 5xx errors: Exponential backoff (1s → 2s → 4s → 8s → 16s)
- Timeouts: Retry with same backoff
- Network failures: Automatic retry via tenacity

**Rate Limiting Strategy**:
```
Request 1 → Wait 0.5s → Request 2 → Wait 0.5s → Request 3 ...

On 429:
  Wait 60s → Retry with exponential backoff
```

### 2. JiraScraper (Business Logic)

**Location**: `scraper/scraper.py`

**Responsibilities**:
- Orchestrate scraping across projects
- Manage pagination
- Integrate with checkpoint system
- Extract and structure issue data
- Write data to disk

**Scraping Flow**:
```
1. Check if project already completed (checkpoint)
2. If yes: Skip
3. If no or partial:
   a. Get total issue count
   b. Resume from checkpoint offset
   c. Fetch issues in batches (100 per request)
   d. Extract and structure data
   e. Write to JSONL file
   f. Update checkpoint
   g. Repeat until all issues fetched
4. Mark project as completed
```

**Data Extraction**:
- Flattens nested JSON structures
- Extracts user information (assignee, reporter)
- Parses dates and timestamps
- Collects all comments
- Normalizes status/priority/type values

### 3. CheckpointManager (State Management)

**Location**: `utils/checkpoint.py`

**Responsibilities**:
- Persist scraping progress
- Enable resumability
- Atomic file writes

**Checkpoint Data Structure**:
```json
{
  "project_key": "KAFKA",
  "issues_scraped": 1500,
  "last_issue_key": "KAFKA-1500",
  "start_at": 1500,
  "completed": false,
  "last_updated": "2024-10-25T10:30:00.123456"
}
```

**Write Strategy**:
```python
1. Write to temporary file (.tmp)
2. Flush to disk
3. Atomic rename (os.replace)
```

This ensures checkpoint integrity even if process crashes during write.

### 4. JiraTransformer (Data Processing)

**Location**: `transformer/transformer.py`

**Responsibilities**:
- Read raw JSONL data
- Generate multiple training examples per issue
- Clean and normalize text
- Add metadata
- Write to output JSONL

**Transformation Pipeline**:
```
Raw Issue → Task Generator → [10 different task types]
                           ↓
                    Clean & Normalize Text
                           ↓
                    Add Metadata
                           ↓
                    Write to JSONL
```

**Task Generation Logic**:
Each issue is analyzed for available data:
- Has description? → Generate summarization task
- Has issuetype? → Generate classification task
- Has priority? → Generate priority prediction task
- Has comments? → Generate Q&A and discussion tasks
- Has resolution? → Generate resolution prediction task
- Etc.

### 5. Logger (Observability)

**Location**: `utils/logger.py`

**Responsibilities**:
- Centralized logging
- Multi-destination output (console + file)
- Structured log format

**Log Levels**:
- DEBUG: Detailed API calls, checkpoint operations
- INFO: Progress updates, statistics
- WARNING: Retries, rate limits, non-critical issues
- ERROR: Failed requests, data issues

## Data Flow

### Scraping Phase

```
┌──────────┐     ┌────────────┐     ┌──────────┐
│  Jira    │────▶│ JiraClient │────▶│ Scraper  │
│   API    │     │  (HTTP)    │     │ (Logic)  │
└──────────┘     └────────────┘     └─────┬────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │  Checkpoint  │
                                    │   Manager    │
                                    └──────┬───────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │ Raw JSONL    │
                                    │ output/raw/  │
                                    └──────────────┘
```

### Transformation Phase

```
┌──────────────┐     ┌──────────────┐     ┌────────────────┐
│  Raw JSONL   │────▶│ Transformer  │────▶│ LLM Training   │
│ output/raw/  │     │  (Process)   │     │   JSONL        │
└──────────────┘     └──────────────┘     │ output/trans/  │
                                           └────────────────┘
```

## Concurrency Model

### Async I/O with Semaphore Control

```python
# Limit concurrent requests
semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

async def fetch_with_limit():
    async with semaphore:
        await make_request()
```

**Why Async?**
- I/O-bound workload (network requests)
- Single-threaded simplicity
- No GIL issues
- Native Python 3.7+ support

**Concurrency Limits**:
- MAX_CONCURRENT_REQUESTS = 5 (configurable)
- Balances throughput vs. server load
- Too high: Risk rate limiting
- Too low: Suboptimal performance

## Error Handling Strategy

### Three-Tier Approach

1. **Client Level** (jira_client.py)
   - Automatic retries
   - Exponential backoff
   - Rate limit handling

2. **Scraper Level** (scraper.py)
   - Try-catch per issue
   - Log errors but continue
   - Track error count

3. **Main Level** (main.py)
   - Catch fatal errors
   - Report statistics
   - Graceful shutdown

### Error Categories

| Category | Recovery Strategy |
|----------|------------------|
| Network transient | Auto-retry with backoff |
| Rate limit | Wait + retry |
| Server error | Retry with backoff |
| Client error | Log + skip |
| Data validation | Log + skip |
| Fatal error | Save checkpoint + exit |

## Performance Characteristics

### Time Complexity

- Scraping: O(n) where n = total issues
- Transformation: O(n × k) where k = tasks per issue (~10)

### Space Complexity

- Memory: O(1) - streaming processing
- Disk: O(n × m) where m = avg issue size

### Benchmarks

| Operation | Performance |
|-----------|-------------|
| API Request | ~200-500ms per request |
| Batch Fetch (100 issues) | ~1-2 seconds |
| Issue Processing | ~1ms per issue |
| Transformation | ~10ms per issue |
| Total Scraping (10K issues) | ~30-60 minutes |
| Total Transform (10K issues) | ~2-5 minutes |

## Scalability Considerations

### Current Limitations

1. **Single Machine**: No distributed scraping
2. **Sequential Projects**: One project at a time
3. **File Storage**: Not suitable for TB-scale
4. **In-Memory Processing**: Limited by RAM (though streaming helps)

### Scaling Strategies

#### Horizontal Scaling
```
Machine 1: Projects [KAFKA, SPARK]
Machine 2: Projects [AIRFLOW, HADOOP]
Machine 3: Projects [FLINK, HBASE]
```

#### Vertical Scaling
- Increase MAX_CONCURRENT_REQUESTS
- Add more CPU cores for transformation
- Faster disk I/O (SSD)

#### Data Partitioning
```
Date-based: 2020, 2021, 2022, 2023
Status-based: Open, Resolved, Closed
Type-based: Bug, Feature, Task
```

## Security Considerations

### Current Implementation
- ✅ No credentials required (public API)
- ✅ HTTPS only
- ✅ User-Agent identification
- ✅ Rate limiting (respectful)
- ✅ No PII collection

### Best Practices
- Don't store credentials in code
- Use environment variables for secrets
- Respect robots.txt
- Follow API terms of service
- Rate limit to avoid server overload

## Monitoring & Debugging

### Observability

1. **Logs**
   - File: `scraper.log`
   - Format: Timestamp + Level + Message
   - Rotation: Manual (could add logrotate)

2. **Progress Bars**
   - Real-time visual feedback
   - Shows: Current/Total, ETA, Speed

3. **Checkpoints**
   - State snapshots
   - JSON format for inspection

4. **Statistics**
   - Total issues/comments
   - Errors encountered
   - Projects completed

### Debugging Tips

```bash
# Watch logs in real-time
tail -f scraper.log

# Check checkpoint state
cat checkpoints/KAFKA_checkpoint.json | jq

# Count scraped issues
wc -l output/raw/KAFKA_raw.jsonl

# View last error
grep ERROR scraper.log | tail -1

# Check API response
curl "https://issues.apache.org/jira/rest/api/2/search?jql=project=KAFKA&maxResults=1"
```

## Testing Strategy

### Unit Testing (Recommended)
```python
# Test checkpoint save/load
# Test data extraction
# Test text cleaning
# Test error handling
```

### Integration Testing (Recommended)
```python
# Test full scrape of small project
# Test resume from checkpoint
# Test transformation pipeline
```

### Manual Testing (Current)
```bash
# Small project test
python main.py --projects ARROW --reset

# Resume test
python main.py --projects KAFKA
# Ctrl+C
python main.py --projects KAFKA
```

## Future Architecture

### Microservices Approach

```
┌──────────────┐
│  API Gateway │
└──────┬───────┘
       │
   ┌───┴────────────────────┐
   │                        │
┌──▼──────────┐    ┌────────▼──────┐
│  Scraper    │    │  Transformer  │
│  Service    │    │   Service     │
└──────┬──────┘    └────────┬──────┘
       │                    │
   ┌───▼────────────────────▼───┐
   │    Message Queue (RabbitMQ)│
   └────────────┬───────────────┘
                │
        ┌───────▼────────┐
        │   Data Store   │
        │  (PostgreSQL)  │
        └────────────────┘
```

### Event-Driven Architecture

```
Issue Created → Event Bus → [Scraper, Indexer, Notifier]
                              ↓        ↓        ↓
                           Storage  Search   Email
```

## Conclusion

This architecture prioritizes:
- ✅ Simplicity (easy to understand & maintain)
- ✅ Reliability (fault-tolerant, resumable)
- ✅ Efficiency (async I/O, streaming)
- ✅ Observability (logging, progress tracking)

Trade-offs:
- ❌ Not distributed (acceptable for assignment scope)
- ❌ File-based storage (could use DB for production)
- ❌ Limited monitoring (could add metrics/dashboards)

