# Apache Jira Project Options

Quick reference for choosing which projects to scrape.

## 🚀 Quick Testing (DEFAULT - Recommended First!)

**Time:** ~5-10 minutes total  
**Issues:** ~456 total  
**Config:** Already set in `config.py`

```python
PROJECTS = [
    "SAMOA",    # 83 issues (~1 min)
    "MRQL",     # 102 issues (~2 min)
    "TWILL",    # 271 issues (~5 min)
]
```

**Use this to:**
- ✅ Test that everything works
- ✅ See complete pipeline in action
- ✅ Verify output format
- ✅ Debug any issues quickly

**Run:**
```bash
python main.py
```

---

## 📊 All Small Projects (< 1000 issues)

Found 12 projects with less than 1000 issues:

### Tiny (< 100 issues, ~1-2 min each)
- **SAMOA** - 83 issues - Distributed machine learning

### Small (100-500 issues, ~3-10 min each)
- **MRQL** - 102 issues - Query language for Hadoop
- **TWILL** - 271 issues - YARN application framework
- **MYRIAD** - 325 issues - Mesos + YARN integration
- **GRIFFIN** - 380 issues - Data quality solution

### Medium (500-1000 issues, ~10-20 min each)
- **BROOKLYN** - 633 issues - Cloud application management
- **GORA** - 667 issues - ORM framework
- **CRUNCH** - 697 issues - MapReduce pipelines
- **WHIRR** - 754 issues - Cloud services
- **CHUKWA** - 822 issues - Data collection system
- **HELIX** - 863 issues - Cluster management
- **LIVY** - 919 issues - Spark REST service

### Example Combinations

**Super Quick Test (3 projects, ~3-5 minutes):**
```python
PROJECTS = ["SAMOA", "MRQL", "TWILL"]  # Default
```

**Varied Small Projects (5-10 minutes):**
```python
PROJECTS = ["MRQL", "GRIFFIN", "BROOKLYN"]
```

**All Tiny Projects (2-3 minutes):**
```python
PROJECTS = ["SAMOA"]  # Just 83 issues!
```

---

## 🎯 Assignment Submission (FULL)

**Time:** ~2-6 hours total  
**Issues:** ~70,000+ total  
**Config:** Use `config_full.py` or update `config.py`

### Recommended (Balanced)

```python
PROJECTS = [
    "KAFKA",    # 18,567 issues (~2 hours)
    "SPARK",    # 53,618 issues (~4-5 hours) ⚠️ VERY LARGE!
    "ARROW",    # 18,291 issues (~2 hours)
]
# Total: ~90K issues, 4-8 hours
```

### Alternative: Faster Submission

If time is limited, use these medium-sized projects:

```python
PROJECTS = [
    "PARQUET",   # 2,485 issues (~30 min)
    "AVRO",      # 4,179 issues (~45 min)
    "KNOX",      # 3,204 issues (~40 min)
]
# Total: ~10K issues, ~2 hours
```

### Alternative: Most Impressive

Large, well-known projects:

```python
PROJECTS = [
    "KAFKA",    # 18,567 issues
    "HBASE",    # 29,450 issues
    "FLINK",    # 38,514 issues
]
# Total: ~86K issues, 5-8 hours
```

---

## 📋 How to Switch Configurations

### Method 1: Edit config.py directly

```python
# In config.py, change the PROJECTS list:

# For testing:
PROJECTS = ["SAMOA", "MRQL", "TWILL"]

# For submission:
PROJECTS = ["KAFKA", "SPARK", "ARROW"]
```

### Method 2: Use different config files

```bash
# Copy the config you want
cp config_small.py config.py   # For small projects
# OR
cp config_full.py config.py    # For full assignment
```

### Method 3: Command line override

```bash
# Test with small project
python main.py --projects SAMOA

# Test with multiple small projects
python main.py --projects SAMOA MRQL TWILL

# Run full assignment
python main.py --projects KAFKA SPARK ARROW
```

---

## 🎯 Recommended Workflow

### Step 1: Quick Test (5-10 minutes)
```bash
# Use default small projects
python test_system.py  # Verify setup
python main.py         # Run with SAMOA, MRQL, TWILL
```

**Verify:**
- ✅ Scraping works
- ✅ Transformation works
- ✅ Output files created
- ✅ Checkpoints working
- ✅ No errors

### Step 2: Medium Test (optional, 30-60 minutes)
```bash
# Test with one larger project
python main.py --projects PARQUET
```

**Verify:**
- ✅ Handles larger datasets
- ✅ Checkpoint resume works
- ✅ Performance is acceptable

### Step 3: Full Run (2-6 hours)
```bash
# Edit config.py to use large projects
# Or use command line:
python main.py --projects KAFKA SPARK ARROW

# Can run overnight!
```

---

## 📊 Size Reference Table

| Project | Issues | Est. Time | Category |
|---------|--------|-----------|----------|
| SAMOA | 83 | ~1 min | Tiny |
| MRQL | 102 | ~2 min | Small |
| TWILL | 271 | ~5 min | Small |
| MYRIAD | 325 | ~7 min | Small |
| GRIFFIN | 380 | ~8 min | Small |
| BROOKLYN | 633 | ~15 min | Medium |
| GORA | 667 | ~15 min | Medium |
| CRUNCH | 697 | ~15 min | Medium |
| LIVY | 919 | ~20 min | Medium |
| SLIDER | 1,265 | ~25 min | Large |
| MADLIB | 1,507 | ~30 min | Large |
| PARQUET | 2,485 | ~40 min | Large |
| KNOX | 3,204 | ~50 min | Large |
| AVRO | 4,179 | ~1 hour | Large |
| ZOOKEEPER | 4,792 | ~1.2 hours | Large |
| DRILL | 8,495 | ~2 hours | Very Large |
| KAFKA | 18,567 | ~2-3 hours | Very Large |
| ARROW | 18,291 | ~2-3 hours | Very Large |
| HBASE | 29,450 | ~3-4 hours | Huge |
| FLINK | 38,514 | ~4-5 hours | Huge |
| SPARK | 53,618 | ~5-6 hours | Huge |

**Note:** Times assume ~150-200 issues per minute (varies by network speed, API response time, and comment count)

---

## 💡 Tips

1. **Always test with small projects first** - Catch bugs early
2. **Use checkpoints** - Can interrupt and resume anytime
3. **Run large projects overnight** - They take hours
4. **Monitor logs** - `tail -f scraper.log` in another terminal
5. **Check output sizes** - Make sure data is being written

---

## 🚨 Important Notes

- **AIRFLOW** project doesn't exist in Apache Jira (returns error)
- **SPARK** is VERY large (53K issues) - expect 4-5+ hours
- Use **ARROW** instead of AIRFLOW for similar size
- Small projects are perfect for development and testing
- You can interrupt (Ctrl+C) and resume anytime

---

## ✅ Quick Commands

```bash
# Find all small projects
python find_small_projects.py

# Test with tiny project
python main.py --projects SAMOA

# Test with small projects (default)
python main.py

# Full assignment
python main.py --projects KAFKA SPARK ARROW

# Check what you've scraped
ls -lh output/raw/
wc -l output/raw/*.jsonl
```

---

**Recommendation for Assignment Submission:**

Start with `SAMOA, MRQL, TWILL` (5-10 min) to verify everything works, then run the full assignment with `KAFKA, SPARK, ARROW` (4-8 hours) overnight or while doing other work.

