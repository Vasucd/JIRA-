"""
Configuration for FULL ASSIGNMENT (large projects)
Use this for final submission (2-6 hours total)

Note: AIRFLOW project key doesn't exist in Apache Jira.
The correct key is AIRFLOW was moved or doesn't have public issues.
Using alternatives: KAFKA, SPARK, ARROW
"""
import os
from typing import List

# Apache Jira Base URL
JIRA_BASE_URL = "https://issues.apache.org/jira"
JIRA_API_BASE = f"{JIRA_BASE_URL}/rest/api/2"

# LARGE PROJECTS for full assignment (~20K-50K issues total)
# Total: ~70K issues, scrape time: 2-6 hours
PROJECTS = [
    "KAFKA",    # Apache Kafka - 18,567 issues (~2 hours)
    "SPARK",    # Apache Spark - 53,618 issues (~4-5 hours) - VERY LARGE!
    "ARROW",    # Apache Arrow - 18,291 issues (~2 hours)
]

# Alternative large project combinations:
# OPTION 1 (Balanced, ~50K issues, 3-5 hours):
#   PROJECTS = ["KAFKA", "ARROW", "BEAM"]
#
# OPTION 2 (Medium, ~25K issues, 1.5-3 hours):
#   PROJECTS = ["HBASE", "DRILL", "ZOOKEEPER"]
#
# OPTION 3 (Smaller but still substantial, ~10K issues, 1-2 hours):
#   PROJECTS = ["PARQUET", "AVRO", "KNOX"]

# Scraping Configuration
MAX_RESULTS_PER_PAGE = 100  # Maximum allowed by Jira API
MAX_CONCURRENT_REQUESTS = 5  # Control parallelism to respect rate limits
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 1  # seconds, will use exponential backoff

# Rate Limiting
RATE_LIMIT_DELAY = 0.5  # seconds between requests to be respectful
RATE_LIMIT_429_DELAY = 60  # seconds to wait on 429 response

# Checkpoint and Data Storage
CHECKPOINT_DIR = "checkpoints"
OUTPUT_DIR = "output"
RAW_DATA_DIR = os.path.join(OUTPUT_DIR, "raw")
TRANSFORMED_DATA_DIR = os.path.join(OUTPUT_DIR, "transformed")

# Ensure directories exist
os.makedirs(CHECKPOINT_DIR, exist_ok=True)
os.makedirs(RAW_DATA_DIR, exist_ok=True)
os.makedirs(TRANSFORMED_DATA_DIR, exist_ok=True)

# Fields to fetch from Jira
ISSUE_FIELDS = [
    "summary",
    "description",
    "status",
    "priority",
    "assignee",
    "reporter",
    "created",
    "updated",
    "resolutiondate",
    "labels",
    "components",
    "versions",
    "fixVersions",
    "issuetype",
    "resolution",
    "comment"
]

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "scraper.log"

