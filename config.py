"""
Configuration settings for Jira scraper
"""
import os
from typing import List

# Apache Jira Base URL
JIRA_BASE_URL = "https://issues.apache.org/jira"
JIRA_API_BASE = f"{JIRA_BASE_URL}/rest/api/2"

# Projects to scrape
# DEFAULT: Small projects for quick testing (~5-10 minutes)
# For full assignment, see config_full.py
PROJECTS = [
    "SAMOA",    # 83 issues - Apache SAMOA (~1 min)
    "MRQL",     # 102 issues - Apache MRQL (~2 min)
    "TWILL",    # 271 issues - Apache Twill (~5 min)
]

# To use large projects for submission, uncomment below:
# PROJECTS = ["KAFKA", "SPARK", "ARROW"]  # ~70K issues, 2-6 hours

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

