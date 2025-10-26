# Quick Start Guide - 5 Minutes to Running

This guide gets you scraping Apache Jira in under 5 minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Internet connection

## Installation (1 minute)

```bash
# Navigate to project directory
cd /Users/vasu.chand/Desktop/personal

# Install dependencies
pip install -r requirements.txt
```

Or use the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

## Verify Installation (30 seconds)

```bash
python test_system.py
```

You should see:
```
✓ PASS - API Connectivity
✓ PASS - Issue Search
✓ PASS - Checkpoint System
✓ PASS - Transformer

🎉 All tests passed! System is ready to use.
```

## Run Your First Scrape (2-6 hours)

```bash
python main.py
```

This will:
1. Scrape 3 Apache projects (KAFKA, SPARK, AIRFLOW)
2. Save raw data to `output/raw/`
3. Transform data to `output/transformed/`

## Check Results (1 minute)

```bash
# View statistics
ls -lh output/raw/
ls -lh output/transformed/

# Count issues scraped
wc -l output/raw/*.jsonl

# Count training examples generated
wc -l output/transformed/*.jsonl

# View a sample
head -n 1 output/transformed/KAFKA_llm_training.jsonl | python -m json.tool
```

## What's Next?

### Scrape Different Projects

```bash
python main.py --projects HADOOP HBASE FLINK
```

### Resume After Interruption

If scraping is interrupted (Ctrl+C or crash), just run again:
```bash
python main.py
```

It will automatically resume from the last checkpoint.

### Scrape Only (No Transform)

```bash
python main.py --mode scrape
```

### Transform Only (Already Have Data)

```bash
python main.py --mode transform
```

### Reset and Start Fresh

```bash
python main.py --reset
```

## Understanding the Output

### Raw Data (`output/raw/PROJECT_raw.jsonl`)

Each line is a JSON object representing one Jira issue:

```json
{
  "key": "KAFKA-1234",
  "summary": "Issue title",
  "description": "Detailed description",
  "status": "Resolved",
  "priority": "Major",
  "comments": [...]
}
```

### Transformed Data (`output/transformed/PROJECT_llm_training.jsonl`)

Each line is a training example for an LLM:

```json
{
  "task_type": "summarization",
  "instruction": "Summarize the following software issue...",
  "input": "Long description...",
  "output": "Short summary...",
  "metadata": {...}
}
```

## Common Issues

### "Rate limit exceeded"
Wait a few minutes, then run again. The system will automatically resume.

### "Connection timeout"
Check your internet connection. The system will retry automatically.

### "No issues found"
The project might be empty or the key is wrong. Check available projects at:
https://issues.apache.org/jira/browse/

### "Import error"
Make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Edit `config.py` to customize:

```python
# Change projects
PROJECTS = ["KAFKA", "SPARK", "AIRFLOW"]

# Adjust rate limiting (if getting 429 errors)
RATE_LIMIT_DELAY = 1.0  # Increase from 0.5

# Change concurrency (if needed)
MAX_CONCURRENT_REQUESTS = 3  # Reduce from 5
```

## Monitoring Progress

### Watch Logs in Real-time

```bash
tail -f scraper.log
```

### Check Checkpoint Status

```bash
cat checkpoints/KAFKA_checkpoint.json
```

### View Progress Bar

The script shows a progress bar automatically:
```
Scraping KAFKA: 45%|████████▌         | 4500/10000 [05:30<06:45, 13.58issue/s]
```

## Getting Help

1. **Read the Logs**: `cat scraper.log | tail -50`
2. **Check README**: Full documentation in `README.md`
3. **Architecture**: Technical details in `ARCHITECTURE.md`
4. **Usage Guide**: Detailed usage in `USAGE_GUIDE.md`
5. **Edge Cases**: Problem solutions in `EDGE_CASES.md`

## Example Commands

```bash
# Small test run
python main.py --projects ARROW

# Multiple projects
python main.py --projects KAFKA SPARK AIRFLOW HADOOP

# Scrape only, transform later
python main.py --mode scrape --projects KAFKA
python main.py --mode transform --projects KAFKA

# Reset and start fresh
python main.py --reset --projects KAFKA

# Run tests
python test_system.py
```

## Expected Performance

| Metric | Value |
|--------|-------|
| Small project (1K issues) | 3-10 minutes |
| Medium project (10K issues) | 30-60 minutes |
| Large project (30K issues) | 2-3 hours |
| Transformation | ~1-5 minutes per project |

## Success Checklist

- ✅ Dependencies installed
- ✅ Tests pass
- ✅ Can run `python main.py`
- ✅ Output files created
- ✅ Can view results
- ✅ Understand basic usage

## You're Ready! 🚀

Run `python main.py` and watch your data pipeline in action!

For more details, see:
- `README.md` - Comprehensive documentation
- `USAGE_GUIDE.md` - Detailed usage instructions
- `PROJECT_SUMMARY.md` - Project overview

