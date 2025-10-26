# Apache Jira Issue Scraper & LLM Training Pipeline

A production-grade, fault-tolerant data scraping and transformation pipeline that extracts public issue data from Apache's Jira instance and converts it into structured JSONL format suitable for training Large Language Models.

## 🎯 Overview

This system demonstrates:
- **Efficient scraping** using Jira REST API (not HTML scraping)
- **Fault tolerance** with automatic retries and exponential backoff
- **Resumability** through checkpoint-based state management
- **Rate limiting** to respect server resources
- **Rich data transformation** with 10 different LLM task types
- **Production-ready** async architecture with comprehensive error handling

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Data Format](#data-format)
- [Edge Cases Handled](#edge-cases-handled)
- [Optimization Strategies](#optimization-strategies)
- [Future Improvements](#future-improvements)

## ✨ Features

### Scraping Capabilities
- ✅ Fetches issues, comments, and comprehensive metadata from Apache Jira
- ✅ Automatic pagination handling
- ✅ Rate limiting with configurable delays
- ✅ Resume from last successful state if interrupted
- ✅ Concurrent request handling with semaphore control
- ✅ Comprehensive error handling for network failures

### Data Transformation
- ✅ Converts raw Jira data into structured JSONL format
- ✅ Generates 10 different task types for LLM training:
  1. **Summarization** - Condense issue descriptions
  2. **Classification** - Categorize issue types
  3. **Priority Prediction** - Determine issue priority
  4. **Question Answering** - Extract key information
  5. **Resolution Prediction** - Predict how issues are resolved
  6. **Comment Q&A** - Understanding discussions
  7. **Component Assignment** - Map issues to components
  8. **Label Prediction** - Tag prediction
  9. **Discussion Summary** - Summarize comment threads
  10. **Status Reasoning** - Explain status changes

### Fault Tolerance
- ✅ Exponential backoff retry mechanism
- ✅ Handles HTTP 429 (rate limit) responses
- ✅ Handles 5xx server errors
- ✅ Checkpoint system for resumable scraping
- ✅ Graceful degradation on errors
- ✅ Data validation and sanitization

## 🏗️ Architecture

### System Design

```
┌─────────────────┐
│   main.py       │  Entry point, orchestration
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼────┐ ┌──▼────────┐
│Scraper │ │Transformer│
└───┬────┘ └──┬────────┘
    │         │
┌───▼─────────▼────┐
│  Utils Package   │
│ - Logger         │
│ - Checkpoint Mgr │
└──────────────────┘
```

### Component Breakdown

#### 1. **JiraClient** (`scraper/jira_client.py`)
- **Purpose**: HTTP client wrapper for Jira REST API
- **Key Features**:
  - Async HTTP requests using aiohttp
  - Automatic retry with tenacity library
  - Rate limiting between requests
  - Handles 429, 5xx errors gracefully
  - Request timeout configuration

#### 2. **JiraScraper** (`scraper/scraper.py`)
- **Purpose**: Core scraping logic
- **Key Features**:
  - Project-level scraping orchestration
  - Pagination handling
  - Progress tracking with tqdm
  - Checkpoint integration
  - Batch processing

#### 3. **CheckpointManager** (`utils/checkpoint.py`)
- **Purpose**: State management for resumable scraping
- **Key Features**:
  - JSON-based checkpoint storage
  - Atomic file writes (write to temp, then rename)
  - Project-specific checkpoints
  - Progress tracking (issues scraped, pagination offset)

#### 4. **JiraTransformer** (`transformer/transformer.py`)
- **Purpose**: Convert raw data to LLM training format
- **Key Features**:
  - Multiple task type generation
  - Text cleaning and normalization
  - Metadata preservation
  - Statistics generation

### Data Flow

```
Apache Jira API
      ↓
JiraClient (HTTP layer)
      ↓
JiraScraper (Scraping logic)
      ↓
Raw JSONL (output/raw/)
      ↓
JiraTransformer
      ↓
LLM Training JSONL (output/transformed/)
```

## 🚀 Installation

### Prerequisites
- Python 3.8+
- Internet connection
- ~500MB free disk space (for 3 projects)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd personal

# Install dependencies
pip install -r requirements.txt

# Create necessary directories (done automatically)
python -c "import config"
```

### Verify Installation

```bash
python main.py --help
```

## 💻 Usage

### Basic Usage - Scrape and Transform All Projects

```bash
python main.py
```

This will:
1. Scrape all 3 default projects (KAFKA, SPARK, AIRFLOW)
2. Transform the data into LLM training format
3. Save outputs to `output/` directory

### Scrape Only

```bash
python main.py --mode scrape
```

### Transform Only (requires already scraped data)

```bash
python main.py --mode transform
```

### Custom Projects

```bash
python main.py --projects HADOOP HBASE FLINK
```

### Reset and Start Fresh

```bash
python main.py --reset
```

This deletes checkpoints and starts scraping from scratch.

### Resume After Interruption

Simply run the same command again:
```bash
python main.py
```

The system automatically resumes from the last checkpoint.

## ⚙️ Configuration

All configuration is in `config.py`:

### Key Settings

```python
# Projects to scrape
PROJECTS = ["KAFKA", "SPARK", "AIRFLOW"]

# Performance tuning
MAX_RESULTS_PER_PAGE = 100  # API limit
MAX_CONCURRENT_REQUESTS = 5  # Parallelism
REQUEST_TIMEOUT = 30  # seconds

# Retry configuration
MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 1  # Exponential backoff

# Rate limiting
RATE_LIMIT_DELAY = 0.5  # Between requests
RATE_LIMIT_429_DELAY = 60  # On 429 response
```

### Directory Structure

```
personal/
├── main.py                 # Entry point
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── README.md              # This file
├── scraper/
│   ├── jira_client.py     # HTTP client
│   └── scraper.py         # Scraping logic
├── transformer/
│   └── transformer.py     # Data transformation
├── utils/
│   ├── logger.py          # Logging setup
│   └── checkpoint.py      # State management
├── checkpoints/           # Resume state (auto-created)
├── output/
│   ├── raw/              # Raw scraped data (auto-created)
│   └── transformed/      # LLM training data (auto-created)
└── scraper.log           # Log file
```

## 📊 Data Format

### Raw Data Format (output/raw/)

```jsonl
{
  "key": "KAFKA-1234",
  "summary": "Issue title",
  "description": "Detailed description",
  "status": "Resolved",
  "priority": "Major",
  "issuetype": "Bug",
  "assignee": "John Doe",
  "reporter": "Jane Smith",
  "created": "2023-01-15T10:30:00.000+0000",
  "updated": "2023-02-20T15:45:00.000+0000",
  "labels": ["bug", "performance"],
  "components": ["core", "producer"],
  "comments": [
    {
      "author": "John Doe",
      "body": "Comment text",
      "created": "2023-01-16T09:00:00.000+0000"
    }
  ]
}
```

### LLM Training Format (output/transformed/)

```jsonl
{
  "task_type": "summarization",
  "instruction": "Summarize the following software issue in one concise sentence.",
  "input": "Detailed issue description...",
  "output": "Issue summary...",
  "metadata": {
    "project": "KAFKA",
    "issue_key": "KAFKA-1234",
    "issue_type": "Bug",
    "status": "Resolved",
    "priority": "Major",
    "labels": ["bug", "performance"]
  }
}
```

### Task Types Generated

Each issue generates up to 10 different training examples:

| Task Type | Purpose | Input | Output |
|-----------|---------|-------|--------|
| summarization | Learn to condense descriptions | Full description | Summary |
| classification | Learn issue type categorization | Title + description | Issue type |
| priority_prediction | Learn priority assessment | Title + description | Priority level |
| question_answering | Learn to extract key info | Description | Summary |
| resolution_prediction | Learn resolution patterns | Title + description | Resolution type |
| comment_qna | Learn from discussions | Comment text | Comment purpose |
| component_assignment | Learn component mapping | Title + description | Components |
| label_prediction | Learn tagging | Title + description | Labels |
| discussion_summary | Learn thread summarization | Comment thread | Summary |
| status_reasoning | Learn status logic | Issue + resolution | Reasoning |

## 🛡️ Edge Cases Handled

### Network & API Issues

| Edge Case | Handling Strategy |
|-----------|------------------|
| **HTTP 429 (Rate Limit)** | Wait 60 seconds, then retry with exponential backoff |
| **5xx Server Errors** | Retry up to 5 times with exponential backoff (1s, 2s, 4s, 8s, 16s) |
| **Timeout Errors** | Retry with configurable timeout (default 30s) |
| **Connection Failures** | Automatic retry with tenacity library |
| **Network Interruptions** | Save checkpoint after each batch, resume on restart |

### Data Quality Issues

| Edge Case | Handling Strategy |
|-----------|------------------|
| **Missing Fields** | Use safe `dict.get()` with defaults, validate before access |
| **Null/None Values** | Check existence before processing, skip if critical data missing |
| **Empty Descriptions** | Skip generating certain task types that require description |
| **Malformed JSON** | Try-catch blocks, log error, skip record, continue processing |
| **Very Long Text** | Truncate to 5000 chars with "..." indicator |
| **Special Characters** | Use `ensure_ascii=False` in JSON, handle Unicode properly |

### Operational Issues

| Edge Case | Handling Strategy |
|-----------|------------------|
| **Script Interruption** | Checkpoint after each batch (100 issues), resume from last position |
| **Disk Full** | Flush writes frequently, use atomic file operations |
| **Corrupted Checkpoint** | Detect on load, warn user, start fresh if necessary |
| **Already Completed Project** | Check completion flag, skip if already done |
| **No Issues in Project** | Detect early (total=0), log warning, mark as completed |

### Performance Edge Cases

| Edge Case | Handling Strategy |
|-----------|------------------|
| **Large Projects** | Stream processing, don't load all in memory, batch processing |
| **Memory Constraints** | Process line-by-line, immediate write to disk |
| **Slow API Responses** | Async/await pattern, parallel requests with semaphore limit |

## ⚡ Optimization Strategies

### 1. **Async Architecture**
- **What**: Uses `asyncio` and `aiohttp` for concurrent requests
- **Why**: Dramatically improves I/O-bound scraping performance
- **Impact**: ~5x faster than synchronous scraping

### 2. **Intelligent Rate Limiting**
- **What**: Configurable delays between requests
- **Why**: Respects server resources, avoids getting blocked
- **Tradeoff**: Slower scraping vs. server-friendly behavior

### 3. **Batch Processing**
- **What**: Fetch 100 issues per API call (max allowed)
- **Why**: Reduces API calls, improves efficiency
- **Impact**: 100x fewer requests than individual fetches

### 4. **Checkpoint System**
- **What**: Save progress after each batch
- **Why**: Enables resumability without re-scraping
- **Impact**: Zero wasted work on interruption

### 5. **Stream Processing**
- **What**: Process data line-by-line, don't load all in memory
- **Why**: Handles large datasets efficiently
- **Impact**: Constant memory usage regardless of dataset size

### 6. **Atomic Writes**
- **What**: Write to temp file, then rename
- **Why**: Prevents data corruption on crash
- **Impact**: Guaranteed data integrity

### 7. **Exponential Backoff**
- **What**: Wait progressively longer on repeated failures
- **Why**: Handles temporary server issues gracefully
- **Impact**: High reliability without hammering server

### 8. **Smart Field Selection**
- **What**: Only request needed fields from API
- **Why**: Reduces response size and processing time
- **Impact**: Faster responses, less data transfer

### 9. **Progress Tracking**
- **What**: Real-time progress bars with tqdm
- **Why**: User visibility into long-running operations
- **Impact**: Better UX, easier debugging

### 10. **Parallel Transformation**
- **What**: Generate multiple task types per issue
- **Why**: Maximizes training data from each issue
- **Impact**: 10x more training examples from same raw data

## 🔮 Future Improvements

### Short-term Enhancements

1. **Advanced Filtering**
   - Filter by date range
   - Filter by issue status
   - Filter by priority/labels
   - Custom JQL queries

2. **Enhanced Error Recovery**
   - Automatic retry of failed individual issues
   - Separate error log for failed items
   - Recovery mode to process only failures

3. **Data Quality**
   - Deduplication of issues
   - Language detection (filter non-English)
   - Spam/low-quality issue filtering
   - Markdown to plain text conversion

4. **Performance**
   - Distributed scraping across multiple machines
   - Redis-based distributed checkpoint system
   - Compressed storage (gzip JSONL)
   - Database backend instead of files

### Long-term Features

5. **Advanced Transformations**
   - Code snippet extraction from descriptions
   - Entity recognition (versions, APIs mentioned)
   - Relationship extraction (related issues, duplicates)
   - Timeline construction from issue history

6. **Monitoring & Analytics**
   - Prometheus metrics export
   - Real-time dashboard
   - Email notifications on completion/errors
   - Detailed performance profiling

7. **API Enhancements**
   - REST API to trigger scraping
   - Webhook support for incremental updates
   - GraphQL endpoint for querying results

8. **Cloud Integration**
   - S3/GCS storage backend
   - Lambda/Cloud Functions deployment
   - Scheduled scraping (daily/weekly)
   - Auto-scaling based on load

9. **ML Pipeline Integration**
   - Direct integration with training frameworks
   - Data validation with Great Expectations
   - Feature engineering pipelines
   - Train/val/test split generation

10. **Multi-Source Support**
    - GitHub Issues integration
    - GitLab Issues integration
    - Bugzilla support
    - Generic issue tracker adapter

## 📝 Design Decisions & Tradeoffs

### Why REST API instead of HTML Scraping?

**Decision**: Use Jira REST API  
**Reasoning**:
- ✅ More reliable and structured data
- ✅ Official, documented interface
- ✅ Better performance
- ✅ Less likely to break with UI changes
- ✅ Respects robots.txt and ToS

**Tradeoff**: Requires understanding of API structure, but worth it for stability

### Why Async instead of Threading/Multiprocessing?

**Decision**: asyncio + aiohttp  
**Reasoning**:
- ✅ Perfect for I/O-bound tasks (network requests)
- ✅ Lower memory overhead than threads
- ✅ Simpler to reason about than multiprocessing
- ✅ Native Python 3.7+ support

**Tradeoff**: Doesn't help with CPU-bound tasks, but our bottleneck is network I/O

### Why JSONL instead of JSON/CSV?

**Decision**: JSONL (JSON Lines) format  
**Reasoning**:
- ✅ Streamable (don't need to load entire file)
- ✅ Easy to append (no need to rewrite entire file)
- ✅ Common format for LLM training
- ✅ Each line is valid JSON (easy to debug)

**Tradeoff**: Less human-readable than pretty-printed JSON, but better for machines

### Why File-based Checkpoints instead of Database?

**Decision**: JSON file checkpoints  
**Reasoning**:
- ✅ Simple, no external dependencies
- ✅ Easy to inspect and debug
- ✅ Portable across systems
- ✅ Sufficient for single-machine use

**Tradeoff**: Not suitable for distributed systems, but acceptable for assignment scope

## 🧪 Testing

### Manual Testing

```bash
# Test with a small project
python main.py --projects ARROW --reset

# Test resume functionality
python main.py --projects KAFKA
# Interrupt with Ctrl+C
python main.py --projects KAFKA  # Should resume

# Test transform only
python main.py --mode transform --projects KAFKA
```

### Validation

```bash
# Check output files exist
ls -lh output/raw/
ls -lh output/transformed/

# Count issues scraped
wc -l output/raw/*.jsonl

# Count training examples
wc -l output/transformed/*.jsonl

# Check logs
tail -n 100 scraper.log
```

## 📈 Expected Output

For 3 projects (KAFKA, SPARK, AIRFLOW):

| Metric | Approximate Value |
|--------|------------------|
| Total Issues | 15,000 - 30,000 |
| Total Comments | 50,000 - 150,000 |
| Training Examples | 100,000 - 250,000 |
| Raw Data Size | 100 - 300 MB |
| Transformed Size | 150 - 400 MB |
| Scraping Time | 2 - 6 hours |
| Transform Time | 5 - 15 minutes |

*Note: Times vary based on network speed and API response time*

## 🐛 Troubleshooting

### Issue: Rate Limited (429 errors)

**Solution**: Increase `RATE_LIMIT_DELAY` in `config.py`

```python
RATE_LIMIT_DELAY = 1.0  # Increase from 0.5 to 1.0
```

### Issue: Timeout Errors

**Solution**: Increase timeout value

```python
REQUEST_TIMEOUT = 60  # Increase from 30 to 60
```

### Issue: Corrupted Checkpoint

**Solution**: Reset checkpoint for affected project

```bash
rm checkpoints/KAFKA_checkpoint.json
python main.py --projects KAFKA
```

### Issue: Out of Memory

**Solution**: System uses streaming, shouldn't happen. If it does, reduce concurrency:

```python
MAX_CONCURRENT_REQUESTS = 3  # Reduce from 5 to 3
```

## 📜 License

This project is created for educational/evaluation purposes. Please respect Apache Jira's terms of service and rate limits when using this tool.

## 👥 Contributors

Created for the Salesforce coding assignment.

## 🙏 Acknowledgments

- Apache Software Foundation for public Jira access
- Jira REST API documentation
- Open source libraries: aiohttp, tenacity, tqdm, pydantic

---

**Note**: This is a demonstration project for a coding assignment. It showcases best practices in web scraping, data engineering, and fault-tolerant system design. Always respect website terms of service and rate limits when scraping data.

