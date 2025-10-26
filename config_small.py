"""
Configuration for QUICK TESTING with small projects
Use this for fast testing (5-15 minutes total)
"""
import os

# Apache Jira Base URL
JIRA_BASE_URL = "https://issues.apache.org/jira"
JIRA_API_BASE = f"{JIRA_BASE_URL}/rest/api/2"

# SMALL PROJECTS for quick testing (< 1000 issues total)
# Total: ~350 issues, scrape time: ~5-10 minutes
PROJECTS = [
    "SAMOA",    # 83 issues - Apache SAMOA (distributed ML)
    "MRQL",     # 102 issues - Apache MRQL (query language)
    "TWILL",    # 271 issues - Apache Twill (YARN apps)
]

# Alternative options:
# VERY SMALL (~1-2 minutes each):
#   - SAMOA (83 issues)
#
# SMALL (~3-10 minutes each):
#   - MRQL (102 issues)
#   - TWILL (271 issues)
#   - MYRIAD (325 issues)
#   - GRIFFIN (380 issues)
#
# MEDIUM (~10-20 minutes each):
#   - BROOKLYN (633 issues)
#   - GORA (667 issues)
#   - CRUNCH (697 issues)
#   - LIVY (919 issues)

# Scraping Configuration
MAX_RESULTS_PER_PAGE = 100
MAX_CONCURRENT_REQUESTS = 5
REQUEST_TIMEOUT = 30
MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 1

# Rate Limiting
RATE_LIMIT_DELAY = 0.5
RATE_LIMIT_429_DELAY = 60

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

