# Usage Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Pipeline

```bash
python main.py
```

This will:
1. Scrape KAFKA, SPARK, and AIRFLOW projects
2. Transform data into LLM training format
3. Save outputs to `output/` directory

## Common Use Cases

### Scrape Specific Projects

```bash
# Single project
python main.py --projects KAFKA

# Multiple projects
python main.py --projects KAFKA SPARK AIRFLOW HADOOP

# Different projects
python main.py --projects FLINK HBASE CASSANDRA
```

### Scrape Only (No Transformation)

Useful when you want to collect data first, transform later:

```bash
python main.py --mode scrape --projects KAFKA
```

### Transform Only

If you already have raw data:

```bash
python main.py --mode transform --projects KAFKA
```

### Reset and Start Fresh

Delete checkpoints and re-scrape:

```bash
python main.py --reset --projects KAFKA
```

### Resume Interrupted Scraping

Just run the same command again:

```bash
# Start scraping
python main.py --projects KAFKA

# Interrupt with Ctrl+C

# Resume automatically
python main.py --projects KAFKA
```

## Understanding Output

### Directory Structure After Running

```
personal/
├── output/
│   ├── raw/
│   │   ├── KAFKA_raw.jsonl      # Raw scraped data
│   │   ├── SPARK_raw.jsonl
│   │   └── AIRFLOW_raw.jsonl
│   └── transformed/
│       ├── KAFKA_llm_training.jsonl    # LLM training data
│       ├── SPARK_llm_training.jsonl
│       └── AIRFLOW_llm_training.jsonl
├── checkpoints/
│   ├── KAFKA_checkpoint.json    # Resume state
│   ├── SPARK_checkpoint.json
│   └── AIRFLOW_checkpoint.json
└── scraper.log                  # Detailed logs
```

### Examining Raw Data

```bash
# Count total issues
wc -l output/raw/KAFKA_raw.jsonl

# View first issue
head -n 1 output/raw/KAFKA_raw.jsonl | jq

# View specific fields
cat output/raw/KAFKA_raw.jsonl | jq '.key, .summary' | head -20

# Count by status
cat output/raw/KAFKA_raw.jsonl | jq -r '.status' | sort | uniq -c
```

### Examining Transformed Data

```bash
# Count training examples
wc -l output/transformed/KAFKA_llm_training.jsonl

# View first example
head -n 1 output/transformed/KAFKA_llm_training.jsonl | jq

# Count by task type
cat output/transformed/KAFKA_llm_training.jsonl | jq -r '.task_type' | sort | uniq -c

# Extract all summarization tasks
cat output/transformed/KAFKA_llm_training.jsonl | jq 'select(.task_type == "summarization")' > summarization_tasks.jsonl
```

### Reading Logs

```bash
# View all logs
cat scraper.log

# Follow logs in real-time
tail -f scraper.log

# Filter errors
grep ERROR scraper.log

# Filter warnings
grep WARNING scraper.log

# View last 50 lines
tail -n 50 scraper.log
```

## Advanced Configuration

### Modifying Settings

Edit `config.py` to customize behavior:

```python
# Scrape more or fewer issues per request
MAX_RESULTS_PER_PAGE = 50  # Default: 100

# Change concurrency
MAX_CONCURRENT_REQUESTS = 10  # Default: 5

# Adjust rate limiting
RATE_LIMIT_DELAY = 1.0  # Default: 0.5 seconds

# Change timeout
REQUEST_TIMEOUT = 60  # Default: 30 seconds
```

### Changing Projects

```python
# In config.py, modify:
PROJECTS = [
    "HADOOP",
    "HBASE", 
    "CASSANDRA",
    "FLINK"
]
```

Then run:
```bash
python main.py
```

## Troubleshooting

### Issue: Rate Limited

**Symptom**: Seeing many 429 errors in logs

**Solution**: Increase delay between requests

```python
# In config.py
RATE_LIMIT_DELAY = 1.0  # Increase from 0.5
```

### Issue: Timeout Errors

**Symptom**: Requests timing out frequently

**Solution**: Increase timeout

```python
# In config.py
REQUEST_TIMEOUT = 60  # Increase from 30
```

### Issue: Checkpoint Corruption

**Symptom**: Error loading checkpoint

**Solution**: Delete corrupted checkpoint

```bash
rm checkpoints/KAFKA_checkpoint.json
python main.py --projects KAFKA
```

### Issue: Out of Memory

**Symptom**: Process killed due to memory

**Solution**: Reduce concurrency

```python
# In config.py
MAX_CONCURRENT_REQUESTS = 3  # Reduce from 5
```

### Issue: Scraping Stuck

**Symptom**: No progress for long time

**Solution 1**: Check logs for errors
```bash
tail -f scraper.log
```

**Solution 2**: Check network connectivity
```bash
curl "https://issues.apache.org/jira/rest/api/2/serverInfo"
```

**Solution 3**: Restart with lower concurrency

## Performance Tips

### Faster Scraping

1. **Increase Concurrency** (if not rate limited)
```python
MAX_CONCURRENT_REQUESTS = 10
```

2. **Reduce Rate Limit Delay** (risky)
```python
RATE_LIMIT_DELAY = 0.2
```

3. **Use Faster Network**
- Use wired connection instead of WiFi
- Use server with better bandwidth

### Faster Transformation

1. **Use SSD** for output directory

2. **Parallel Processing** (future enhancement)
```bash
# Transform projects in parallel
python main.py --mode transform --projects KAFKA &
python main.py --mode transform --projects SPARK &
python main.py --mode transform --projects AIRFLOW &
```

### Saving Disk Space

1. **Compress Output**
```bash
gzip output/raw/*.jsonl
gzip output/transformed/*.jsonl
```

2. **Delete Raw Data After Transformation**
```bash
python main.py --mode scrape
python main.py --mode transform
rm output/raw/*.jsonl  # Save space
```

## Integration with ML Pipelines

### Loading Data in Python

```python
import json

# Load raw data
with open('output/raw/KAFKA_raw.jsonl', 'r') as f:
    for line in f:
        issue = json.loads(line)
        print(issue['key'], issue['summary'])

# Load training data
with open('output/transformed/KAFKA_llm_training.jsonl', 'r') as f:
    for line in f:
        example = json.loads(line)
        print(example['task_type'], example['instruction'])
```

### Using with Hugging Face Datasets

```python
from datasets import load_dataset

dataset = load_dataset(
    'json',
    data_files='output/transformed/KAFKA_llm_training.jsonl'
)

print(dataset)
print(dataset['train'][0])
```

### Converting to Parquet (for faster loading)

```python
import pandas as pd

# Read JSONL
df = pd.read_json('output/transformed/KAFKA_llm_training.jsonl', lines=True)

# Save as Parquet
df.to_parquet('output/transformed/KAFKA_llm_training.parquet', compression='snappy')
```

### Training Example (PyTorch)

```python
from torch.utils.data import Dataset, DataLoader
import json

class JiraDataset(Dataset):
    def __init__(self, jsonl_file):
        self.examples = []
        with open(jsonl_file, 'r') as f:
            for line in f:
                self.examples.append(json.loads(line))
    
    def __len__(self):
        return len(self.examples)
    
    def __getitem__(self, idx):
        example = self.examples[idx]
        return {
            'input': example['instruction'] + ' ' + example['input'],
            'output': example['output'],
            'metadata': example['metadata']
        }

# Usage
dataset = JiraDataset('output/transformed/KAFKA_llm_training.jsonl')
dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

for batch in dataloader:
    # Train your model
    pass
```

## Scheduling Regular Scraping

### Using Cron (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add line to run daily at 2 AM
0 2 * * * cd /path/to/personal && /usr/bin/python3 main.py >> cron.log 2>&1
```

### Using Task Scheduler (Windows)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at 2 AM)
4. Action: Start a program
   - Program: `python`
   - Arguments: `main.py`
   - Start in: `C:\path\to\personal`

### Using systemd Timer (Linux)

```bash
# Create service file: /etc/systemd/system/jira-scraper.service
[Unit]
Description=Jira Scraper

[Service]
Type=oneshot
WorkingDirectory=/path/to/personal
ExecStart=/usr/bin/python3 main.py

# Create timer file: /etc/systemd/system/jira-scraper.timer
[Unit]
Description=Run Jira Scraper Daily

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target

# Enable and start
sudo systemctl enable jira-scraper.timer
sudo systemctl start jira-scraper.timer
```

## Monitoring

### Check Progress

```bash
# Watch log updates
tail -f scraper.log

# Check checkpoint status
cat checkpoints/KAFKA_checkpoint.json | jq
```

### Get Statistics

```bash
# Run with transform mode to see stats
python main.py --mode transform --projects KAFKA
```

### Set Up Alerts

```bash
# Send email on completion (Linux)
python main.py && echo "Scraping complete" | mail -s "Jira Scraper" your@email.com

# Slack notification (requires webhook)
python main.py && curl -X POST -H 'Content-type: application/json' \
  --data '{"text":"Jira scraping completed"}' \
  YOUR_SLACK_WEBHOOK_URL
```

## Best Practices

1. **Start Small**: Test with one small project first
2. **Monitor Logs**: Check logs regularly for errors
3. **Backup Data**: Copy output directory periodically
4. **Respect Rate Limits**: Don't be too aggressive
5. **Use Checkpoints**: Let the system resume automatically
6. **Clean Up**: Remove old checkpoints after successful completion
7. **Version Control**: Commit code, not data

## FAQ

**Q: How long does it take to scrape one project?**
A: Depends on project size. ~10K issues takes 30-60 minutes.

**Q: Can I scrape multiple projects in parallel?**
A: Not currently, but you can run multiple instances in different directories.

**Q: What if the script crashes?**
A: Just run it again. It will resume from the last checkpoint.

**Q: Can I scrape non-Apache Jira instances?**
A: Yes, modify `JIRA_BASE_URL` in config.py.

**Q: How do I know if scraping is complete?**
A: Check logs for "SCRAPING COMPLETED" message.

**Q: Can I scrape private projects?**
A: Yes, but you'll need to add authentication to the JiraClient.

**Q: What if I want more/fewer task types?**
A: Modify `_generate_training_examples()` in transformer.py.

## Getting Help

1. Check logs: `scraper.log`
2. Review this guide
3. Check ARCHITECTURE.md for technical details
4. Open an issue on GitHub

