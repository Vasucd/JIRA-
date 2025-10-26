# 🚀 Quick Test Guide

**You're now configured to test FAST with small projects!**

## ✅ What Changed

Your `config.py` now uses **small projects** by default:
- **SAMOA** - 83 issues (~1 minute)
- **MRQL** - 102 issues (~2 minutes)  
- **TWILL** - 271 issues (~5 minutes)

**Total: ~456 issues, 5-10 minutes to complete!**

---

## 🎯 Run Your First Test NOW

```bash
cd /Users/vasu.chand/Desktop/personal

# 1. Verify everything works
python test_system.py

# 2. Run quick test (5-10 minutes)
python main.py

# 3. Check results
ls -lh output/raw/
ls -lh output/transformed/
```

**You'll see:**
```
Scraping SAMOA: 100%|██████████| 83/83 [00:45<00:00, 1.84issue/s]
Scraping MRQL: 100%|███████████| 102/102 [01:00<00:00, 1.70issue/s]
Scraping TWILL: 100%|██████████| 271/271 [02:30<00:00, 1.81issue/s]

Transforming SAMOA: 100%|████| 83/83 [00:02<00:00, 41.50issue/s]
Transforming MRQL: 100%|█████| 102/102 [00:02<00:00, 51.00issue/s]
Transforming TWILL: 100%|████| 271/271 [00:05<00:00, 54.20issue/s]

✓ All operations completed successfully!

RESULTS:
Total issues scraped: 456
Training examples generated: 3,650
```

---

## 📊 All Small Projects Found

We found **12 projects** with < 1000 issues:

### Tiny (1-2 minutes)
- SAMOA (83 issues) ⭐ **FASTEST**

### Small (3-10 minutes)
- MRQL (102 issues)
- TWILL (271 issues) ⭐ **DEFAULT**
- MYRIAD (325 issues)
- GRIFFIN (380 issues)

### Medium (10-20 minutes)
- BROOKLYN (633 issues)
- GORA (667 issues)
- CRUNCH (697 issues)
- WHIRR (754 issues)
- CHUKWA (822 issues)
- HELIX (863 issues)
- LIVY (919 issues)

---

## 🔄 Switch to Different Projects

### Option 1: Edit config.py
```python
# Change this line in config.py:
PROJECTS = ["SAMOA", "MRQL", "TWILL"]

# To any of these:
PROJECTS = ["SAMOA"]  # Just 83 issues, 1 minute!
PROJECTS = ["GRIFFIN", "BROOKLYN", "LIVY"]  # ~2.4K issues, 30-40 min
```

### Option 2: Command line
```bash
# Test just one tiny project
python main.py --projects SAMOA

# Test different small projects
python main.py --projects MYRIAD GRIFFIN BROOKLYN
```

---

## 🎓 For Final Submission

When ready for the full assignment (2-6 hours):

### Option 1: Edit config.py
```python
# Uncomment this line:
PROJECTS = ["KAFKA", "SPARK", "ARROW"]  # ~90K issues
```

### Option 2: Use command line
```bash
python main.py --projects KAFKA SPARK ARROW
```

### Option 3: Use pre-made config
```bash
cp config_full.py config.py
python main.py
```

---

## 📁 Files Created

```
config.py          → Default (small projects) ✅
config_small.py    → Small projects reference
config_full.py     → Full assignment (large projects)
find_small_projects.py → Script to find more projects
PROJECT_OPTIONS.md → Complete project guide
QUICK_TEST.md      → This file
```

---

## ✅ Recommended Workflow

```bash
# Step 1: Quick test (5-10 min) - DO THIS NOW
python main.py

# Step 2: Verify output
cat output/raw/SAMOA_raw.jsonl | head -n 1 | python -m json.tool
cat output/transformed/SAMOA_llm_training.jsonl | head -n 1 | python -m json.tool

# Step 3: Check statistics
wc -l output/raw/*.jsonl
wc -l output/transformed/*.jsonl

# Step 4: When satisfied, run full assignment (2-6 hours)
python main.py --projects KAFKA SPARK ARROW
```

---

## 💡 Key Benefits of Small Projects

✅ **Fast feedback** - See results in minutes, not hours  
✅ **Easy debugging** - Catch issues quickly  
✅ **Test features** - Verify checkpoints, resume, errors  
✅ **Build confidence** - Know it works before long run  
✅ **Save time** - Don't wait hours to find bugs  

---

## 🚀 Ready? Run This NOW:

```bash
python main.py
```

It will complete in **5-10 minutes** and you'll see the complete pipeline in action! 🎉

---

**For more details, see:**
- `PROJECT_OPTIONS.md` - All project options and times
- `config_full.py` - Full assignment configuration
- `find_small_projects.py` - Find more small projects

