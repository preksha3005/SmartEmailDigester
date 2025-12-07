# 🎯 Setup Guide for Judges

This guide will help you set up and run Inbox Whisperer on your computer in **under 15 minutes**.

---

## ⚡ Quick Setup (TL;DR)

```bash
# 1. Install Ollama from https://ollama.com
ollama pull llama3.2

# 2. Clone and setup
git clone <your-repo-url>
cd inbox-whisperer
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure
copy config\config.example.yaml config\config.yaml
# Edit config.yaml with your email credentials

# 4. Run backend
python -m src.backend.main --limit 10

# 5. Run frontend
cd src\frontend
npm install
npm run dev

# 6. Open browser
# http://localhost:5173
```

---

## 📋 Prerequisites

- **Python 3.9+** - [Download](https://www.python.org/downloads/)
- **Node.js 20+** - [Download](https://nodejs.org/)
- **Ollama** - [Download](https://ollama.com/download)
- **Gmail account** (or any IMAP email)

---

## 🔧 Detailed Setup

### Step 1: Install Ollama (5 minutes)

1. Download Ollama from [ollama.com/download](https://ollama.com/download)
2. Install it (it will start automatically)
3. Open terminal and run:
   ```bash
   ollama pull llama3.2
   ```
4. Wait for download (~1.3 GB)

### Step 2: Clone Repository (1 minute)

```bash
git clone <your-repo-url>
cd inbox-whisperer
```

### Step 3: Setup Backend (3 minutes)

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Configure Email (2 minutes)

```bash
# Copy example config
copy config\config.example.yaml config\config.yaml
```

Edit `config\config.yaml`:

```yaml
imap:
  server: imap.gmail.com
  port: 993
  email: your-email@gmail.com
  password: your-app-password  # See note below
  use_ssl: true

llm:
  api_key: ollama
  model: llama3.2
  temperature: 0.3
  max_tokens: 150
```

**📧 Gmail App Password:**
1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Create app password for "Mail"
3. Copy the 16-character password
4. Use it in config.yaml

### Step 5: Run Backend (2 minutes)

```bash
# Process 10 emails (quick test)
python -m src.backend.main --limit 10
```

You should see:
```
[INFO] Found X unread emails
[INFO] Limiting to 10 most recent emails
[INFO] Classifying emails...
[INFO] Summarizing emails...
[SUCCESS] Digest saved!
```

### Step 6: Setup Frontend (2 minutes)

```bash
cd src\frontend
npm install
npm run dev
```

### Step 7: View Dashboard

Open browser to: **http://localhost:5173**

You should see your email digest! 🎉

---

## 🎬 Demo Workflow

### Generate a Digest

```bash
# In project root
venv\Scripts\activate
python -m src.backend.main --limit 20
```

### View in Browser

```bash
# In src/frontend
npm run dev
```

Open: http://localhost:5173

### Features to Try

1. **Click category cards** to expand/collapse
2. **Toggle dark/light mode** (top right)
3. **View statistics** (top panel)
4. **Select past digests** (dropdown)

---

## 📊 Test Data

If you don't want to use your real email, you can:

1. **Use demo digests** - Already included in `digest/` folder
2. **Create test emails** - Send yourself a few test emails
3. **Use --limit flag** - Process only a few emails: `--limit 5`

---

## 🆘 Troubleshooting

### "ollama: command not found"
- Ollama isn't installed or not in PATH
- Restart terminal after installing Ollama

### "IMAP authentication failed"
- Check email and password in config.yaml
- For Gmail, you MUST use App Password, not regular password
- Enable IMAP in Gmail settings

### "No unread emails found"
- You don't have unread emails
- Mark some emails as unread to test
- Or use demo digests already in the project

### Frontend shows demo data
- Run the backend first to generate real digest
- Refresh browser after backend completes

### Port 5173 already in use
- Frontend will automatically use port 5174
- Check terminal output for the correct port

---

## 💡 Quick Tips

**Process fewer emails (faster):**
```bash
python -m src.backend.main --limit 5
```

**See detailed logs:**
```bash
python -m src.backend.main --limit 10 --verbose
```

**Test without saving:**
```bash
python -m src.backend.main --limit 10 --dry-run
```

---

## 📁 Project Structure

```
inbox-whisperer/
├── src/
│   ├── backend/           # Python backend
│   │   ├── main.py        # Entry point
│   │   ├── email_fetcher.py
│   │   ├── llm_classifier.py
│   │   ├── summarizer.py
│   │   └── digest_generator.py
│   └── frontend/          # React frontend
│       ├── src/
│       │   ├── App.tsx
│       │   ├── components/
│       │   └── utils/
│       └── package.json
├── config/
│   └── config.example.yaml
├── digest/                # Generated digests
├── tests/                 # Test files
├── requirements.txt       # Python dependencies
└── README.md
```

---

## ✅ Verification Checklist

- [ ] Ollama installed and llama3.2 downloaded
- [ ] Python virtual environment created
- [ ] Dependencies installed
- [ ] Config file created with email credentials
- [ ] Backend runs successfully
- [ ] Digest files generated in `digest/` folder
- [ ] Frontend starts without errors
- [ ] Dashboard loads in browser
- [ ] Can see email categories and summaries

---

## 🎯 Expected Results

After setup, you should see:

1. **Backend output:**
   - "Found X unread emails"
   - "Classifying emails..."
   - "Summarizing emails..."
   - "SUCCESS! Digest saved"

2. **Frontend dashboard:**
   - Email statistics (total, urgent, distribution)
   - Category cards (Work, Personal, Newsletters, etc.)
   - Email summaries when you expand categories
   - Dark/light theme toggle

3. **Digest files:**
   - JSON file in `digest/` folder
   - Markdown file in `digest/` folder

---

## 📞 Support

If you encounter any issues:

1. Check the troubleshooting section above
2. Review logs in `logs/audit.log`
3. Run with `--verbose` flag for detailed output
4. Check that all prerequisites are installed

---

## ⏱️ Time Estimates

- **Setup:** 10-15 minutes
- **First digest generation:** 1-2 minutes (for 10 emails)
- **Subsequent runs:** 30 seconds - 2 minutes

---

**Thank you for reviewing Inbox Whisperer!** 🙏

We hope you find it useful and innovative. The combination of local AI (Ollama) with email automation makes this a truly free and privacy-focused solution.
