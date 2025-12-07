# ⚡ Quick Start Guide - Process Limited Emails

## Problem
You have 1249 unread emails and processing all of them takes 20-40 minutes!

## Solution
Use the new `--limit` option to only process recent emails.

---

## 🚀 Quick Commands

### Process Only Last 50 Emails (Recommended)
```bash
python -m src.backend.main --limit 50
```
**Time: ~2-3 minutes**

### Process Only Last 100 Emails
```bash
python -m src.backend.main --limit 100
```
**Time: ~5-7 minutes**

### Process Only Last 20 Emails (Super Fast)
```bash
python -m src.backend.main --limit 20
```
**Time: ~1 minute**

### Process ALL Emails (Original Behavior)
```bash
python -m src.backend.main
```
**Time: ~20-40 minutes for 1249 emails**

---

## 📝 Step-by-Step

### 1. Stop Current Run (If Running)
Press **`Ctrl + C`** in your terminal

### 2. Activate Virtual Environment
```bash
.\venv\Scripts\activate
```

### 3. Run with Limit
```bash
python -m src.backend.main --limit 50
```

### 4. Wait for Completion
You'll see:
```
[INFO] Found 1249 unread emails
[INFO] Limiting to 50 most recent emails
[INFO] Classifying emails...
[INFO] Classification complete
[INFO] Summarizing emails...
[INFO] Summarization complete
[INFO] Digest saved to: digest/digest_TIMESTAMP.json
[SUCCESS] Digest generation complete!
```

### 5. View in Browser
```bash
cd src\frontend
npm run dev
```

Open: http://localhost:5173/

---

## 💡 Recommended Workflow

### Daily Use (Fast)
```bash
# Process only recent emails
python -m src.backend.main --limit 50
```

### Weekly Cleanup (Medium)
```bash
# Process more emails
python -m src.backend.main --limit 200
```

### Full Inbox Cleanup (Slow)
```bash
# Process everything (do this once, then use limits)
python -m src.backend.main
```

---

## 🎯 Pro Tips

### 1. Mark Old Emails as Read
If you don't care about old emails, mark them as read in Gmail:
1. Go to Gmail
2. Select all emails older than X days
3. Click "Mark as read"
4. Now the script will only see recent unread emails!

### 2. Use Filters
Set up Gmail filters to auto-archive newsletters:
1. Gmail Settings → Filters
2. Create filter for newsletters
3. Auto-mark as read or archive
4. Less emails to process!

### 3. Combine with Dry Run
Test without saving:
```bash
python -m src.backend.main --limit 10 --dry-run
```

### 4. Use Verbose Mode
See detailed progress:
```bash
python -m src.backend.main --limit 50 --verbose
```

---

## ⏱️ Time Estimates

| Emails | Time (Ollama) | Time (OpenAI) |
|--------|---------------|---------------|
| 10     | 30 seconds    | 15 seconds    |
| 20     | 1 minute      | 30 seconds    |
| 50     | 2-3 minutes   | 1-2 minutes   |
| 100    | 5-7 minutes   | 3-4 minutes   |
| 500    | 20-30 minutes | 10-15 minutes |
| 1249   | 40-60 minutes | 20-30 minutes |

---

## 🆘 Troubleshooting

### "No unread emails found"
- You marked them all as read
- Or the limit is too small
- Try: `python -m src.backend.main --limit 100`

### Still Too Slow?
1. Use smaller model: `ollama pull llama3.2:1b`
2. Update config: `model: llama3.2:1b`
3. Or switch to OpenAI (faster but paid)

### Want to Process Specific Date Range?
Currently not supported, but you can:
1. Mark old emails as read in Gmail
2. Only unread emails will be processed

---

## ✅ Recommended First Run

```bash
# Stop any running process
Ctrl + C

# Process just 50 recent emails
python -m src.backend.main --limit 50

# Start frontend
cd src\frontend
npm run dev

# Open browser
http://localhost:5173/
```

**This will give you a working digest in ~2-3 minutes!** 🎉

---

## 🔄 Future Runs

After your first successful run, you can:

1. **Mark processed emails as read** in Gmail
2. **Run daily** with `--limit 20` (only new emails)
3. **Automate** with Task Scheduler

This way you'll never have 1249 unread emails again! 😊
