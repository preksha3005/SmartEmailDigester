# Inbox Whisperer 📬

> **AI for Bharat Hackathon Submission**

A lazy-automation tool that generates a clean, one-page TL;DR of all unread emails using **FREE local AI** (Ollama).

🎥 **[Demo Video](#)** | 📸 **[Screenshots](#screenshots)** | 🚀 **[Quick Start](#quick-start)**

---

## 🌟 Highlights

- ✅ **100% FREE** - Uses Ollama (local AI), no API costs
- ✅ **Privacy First** - All data stays on your computer
- ✅ **Smart Categorization** - Automatically sorts emails (Work, Personal, Urgent, etc.)
- ✅ **AI Summaries** - Concise summaries of each email
- ✅ **Beautiful Dashboard** - Modern React UI with dark/light themes
- ✅ **Easy Setup** - Works with Gmail, Outlook, Yahoo, and any IMAP email

---

## 📸 Screenshots

### Dashboard - Light Mode
![Dashboard Light](docs/screenshots/dashboard-light.png)

### Dashboard - Dark Mode  
![Dashboard Dark](docs/screenshots/dashboard-dark.png)

### Email Categories
![Categories](docs/screenshots/categories.png)

---

## 🎯 Problem Statement

Email overload is real! Most people have hundreds of unread emails and spend hours trying to catch up. Inbox Whisperer solves this by:

1. **Fetching** all your unread emails
2. **Categorizing** them automatically using AI
3. **Summarizing** each email in 2-3 sentences
4. **Presenting** everything in a beautiful, organized dashboard

All of this happens **locally on your computer** with **zero cost** using Ollama!

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User                                  │
└────────────┬────────────────────────────────┬───────────────┘
             │                                 │
             │ CLI                             │ Browser
             │                                 │
┌────────────▼─────────────┐      ┌───────────▼──────────────┐
│   Python Backend         │      │   React Frontend         │
│   - Email Fetcher        │      │   - Digest Viewer        │
│   - Ollama Classifier    │──────│   - Category Cards       │
│   - Ollama Summarizer    │      │   - Statistics           │
│   - Digest Generator     │      │   - Theme Toggle         │
└──────────────────────────┘      └──────────────────────────┘
             │                                 │
             │ Writes                          │ Reads
             │                                 │
        ┌────▼─────────────────────────────────┴────┐
        │         Digest Files (JSON/MD)            │
        └───────────────────────────────────────────┘
```

---

## 🚀 Quick Start

## Overview

Inbox Whisperer helps you stay on top of your inbox without reading every email. It automatically fetches your unread emails, classifies them into meaningful categories, generates concise summaries using AI, and presents everything in a beautiful web dashboard.

**Components:**
- **Python Backend**: Fetches emails via IMAP, classifies and summarizes them using an LLM, and generates digest files
- **React Frontend**: Beautiful web dashboard for viewing email digests with category organization and statistics

## Features

- 📧 **Automatic Email Fetching** - Connects to any IMAP-enabled email account
- 🤖 **AI-Powered Classification** - Automatically categorizes emails (Work, Personal, Newsletters, Urgent, etc.)
- 📝 **Smart Summaries** - Generates concise summaries highlighting key information and action items
- 📊 **Beautiful Dashboard** - Modern web interface with statistics and category organization
- 🌓 **Dark/Light Theme** - Comfortable viewing in any lighting condition
- 📱 **Responsive Design** - Works seamlessly on desktop, tablet, and mobile
- 🔔 **Telegram Notifications** - Optional alerts when your digest is ready
- 📁 **Auto-Archive** - Automatically archive low-priority emails to keep your inbox clean
- 🔒 **Privacy-Focused** - All data stored locally, encrypted connections to LLM services

## Project Structure

```
inbox-whisperer/
├── src/
│   ├── backend/              # Python backend modules
│   │   ├── main.py           # CLI entry point
│   │   ├── email_fetcher.py  # IMAP email fetching
│   │   ├── llm_classifier.py # Email classification
│   │   ├── summarizer.py     # Email summarization
│   │   ├── digest_generator.py # Digest file generation
│   │   ├── notification_service.py # Telegram notifications
│   │   ├── archive_service.py # Email archiving
│   │   ├── config.py         # Configuration management
│   │   ├── models.py         # Data models
│   │   └── security.py       # Security utilities
│   └── frontend/             # React frontend application
│       ├── src/
│       │   ├── App.tsx       # Main application component
│       │   └── components/   # UI components
│       └── package.json
├── config/                   # Configuration files
│   └── config.example.yaml   # Example configuration
├── digest/                   # Generated digest files (JSON/Markdown)
├── logs/                     # Application logs
├── tests/                    # Test files
├── requirements.txt          # Python dependencies
└── README.md
```

## Requirements

- **Python 3.9+**
- **Node.js 20.19+ or 22.12+** (for frontend)
- **OpenAI API key** (or compatible LLM service)
- **IMAP-enabled email account**
- **Telegram bot** (optional, for notifications)

## Quick Start

### Prerequisites

Before you begin, ensure you have:
- Python 3.9 or higher installed
- Node.js 20.19+ or 22.12+ installed
- An IMAP-enabled email account (Gmail, Outlook, Yahoo, etc.)
- An OpenAI API key (get one at [platform.openai.com](https://platform.openai.com/api-keys))

### Installation

#### 1. Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd inbox-whisperer

# Or download and extract the ZIP file
```

#### 2. Backend Setup

**Step 1: Create Python Virtual Environment**

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows (Command Prompt):
venv\Scripts\activate

# On Windows (PowerShell):
venv\Scripts\Activate.ps1
```

**Step 2: Install Python Dependencies**

```bash
pip install -r requirements.txt
```

**Step 3: Configure the Application**

```bash
# Copy the example configuration
# On macOS/Linux:
cp config/config.example.yaml config/config.yaml

# On Windows:
copy config\config.example.yaml config\config.yaml
```

**Step 4: Edit Configuration File**

Open `config/config.yaml` in your text editor and fill in your credentials:

```yaml
imap:
  server: imap.gmail.com          # Your IMAP server
  port: 993                        # IMAP SSL port
  email: your-email@gmail.com      # Your email address
  password: your-app-password      # Your email password or app password
  use_ssl: true                    # Use SSL encryption

llm:
  api_key: sk-your-openai-api-key  # Your OpenAI API key
  model: gpt-4                     # Model to use (gpt-4 or gpt-3.5-turbo)
  temperature: 0.3                 # Lower = more consistent
  max_tokens: 150                  # Max tokens per summary

telegram:
  enabled: false                   # Set to true to enable notifications
  bot_token: ""                    # Your Telegram bot token (optional)
  chat_id: ""                      # Your Telegram chat ID (optional)

auto_archive:
  enabled: false                   # Set to true to enable auto-archiving
  categories:                      # Categories to auto-archive
    - Low Priority
    - Newsletters

output:
  directory: digest                # Where to save digest files
```

**Email Provider Configuration Examples:**

| Provider | IMAP Server | Port | Notes |
|----------|-------------|------|-------|
| Gmail | `imap.gmail.com` | 993 | Requires [app password](https://myaccount.google.com/apppasswords) |
| Outlook/Office 365 | `outlook.office365.com` | 993 | Use your regular password |
| Yahoo Mail | `imap.mail.yahoo.com` | 993 | Requires [app password](https://help.yahoo.com/kb/generate-third-party-passwords-sln15241.html) |
| iCloud | `imap.mail.me.com` | 993 | Requires [app-specific password](https://support.apple.com/en-us/HT204397) |
| Custom | Your server | 993 | Check with your email provider |

**Gmail Setup (Detailed):**

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable 2-Step Verification if not already enabled
3. Go to [App Passwords](https://myaccount.google.com/apppasswords)
4. Select "Mail" and your device
5. Copy the generated 16-character password
6. Use this password in your `config.yaml` file

**OpenAI API Key Setup:**

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. Paste it into your `config.yaml` file
6. Note: API usage is billed separately. Check [pricing](https://openai.com/pricing)

**Optional: Telegram Notifications Setup**

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts to create your bot
3. Copy the bot token provided
4. Search for [@userinfobot](https://t.me/userinfobot) and send `/start`
5. Copy your chat ID
6. Update `config.yaml` with both values and set `enabled: true`

#### 3. Frontend Setup

**Step 1: Navigate to Frontend Directory**

```bash
cd src/frontend
```

**Step 2: Install Node Dependencies**

```bash
npm install
```

**Step 3: Configure Environment (Optional)**

The frontend works out of the box, but you can customize settings:

```bash
# Copy environment file
cp .env.example .env

# Edit .env if needed (usually not required)
```

**Step 4: Start Development Server**

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

### First Run

#### Generate Your First Digest

1. Make sure your virtual environment is activated
2. Run the backend script:

```bash
# From the project root directory
python -m src.backend.main
```

3. You should see output like:
```
[INFO] Loading configuration from config/config.yaml
[INFO] Connecting to IMAP server...
[INFO] Connected successfully
[INFO] Fetching unread emails...
[INFO] Found 15 unread emails
[INFO] Classifying emails...
[INFO] Summarizing emails...
[INFO] Generating digest...
[INFO] Digest saved to: digest/digest_20241206_143022.json
[INFO] Digest saved to: digest/digest_20241206_143022.md
[SUCCESS] Digest generation complete!
```

#### View Your Digest

1. Open your browser to `http://localhost:5173`
2. You should see your email digest with categories and summaries
3. Click on category cards to expand/collapse email lists
4. Try the theme toggle to switch between dark and light modes

### Verify Installation

Run these commands to verify everything is set up correctly:

```bash
# Check Python version
python --version  # Should be 3.9 or higher

# Check Node version
node --version    # Should be 20.19+ or 22.12+

# Test backend configuration
python -m src.backend.main --help

# Test frontend build
cd src/frontend
npm run build
```

## Usage

### Basic Usage

1. **Generate a digest** by running the backend script:
   ```bash
   python -m src.backend.main
   ```

2. **View the digest** by opening the frontend dashboard in your browser

3. **Explore your emails** organized by category with AI-generated summaries

### CLI Commands

#### Basic Command

```bash
# Run with default configuration
python -m src.backend.main
```

#### Command-Line Options

```bash
# Use a custom configuration file
python -m src.backend.main --config /path/to/config.yaml

# Enable verbose output for debugging
python -m src.backend.main --verbose

# Dry run (fetch and classify but don't save or archive)
python -m src.backend.main --dry-run

# Show help and all available options
python -m src.backend.main --help
```

#### CLI Options Reference

| Option | Description | Default |
|--------|-------------|---------|
| `--config PATH` | Path to configuration file | `config/config.yaml` |
| `--verbose` | Enable verbose output with debug logging | `false` |
| `--dry-run` | Fetch and classify emails but don't save digest or archive | `false` |
| `--help` | Show help message and exit | - |

### Example Workflows

#### Daily Digest Automation

Set up automatic digest generation using your system's scheduler:

**Linux/macOS (cron):**

```bash
# Edit your crontab
crontab -e

# Add this line to run every morning at 8 AM
0 8 * * * cd /path/to/inbox-whisperer && /path/to/venv/bin/python -m src.backend.main >> /path/to/inbox-whisperer/logs/cron.log 2>&1

# Or run every 4 hours during work hours
0 8,12,16 * * * cd /path/to/inbox-whisperer && /path/to/venv/bin/python -m src.backend.main
```

**Windows (Task Scheduler):**

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., Daily at 8:00 AM)
4. Action: Start a program
5. Program: `C:\path\to\inbox-whisperer\venv\Scripts\python.exe`
6. Arguments: `-m src.backend.main`
7. Start in: `C:\path\to\inbox-whisperer`

**macOS (launchd):**

Create `~/Library/LaunchAgents/com.inboxwhisperer.digest.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.inboxwhisperer.digest</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/venv/bin/python</string>
        <string>-m</string>
        <string>src.backend.main</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/inbox-whisperer</string>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>8</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>
```

Then load it: `launchctl load ~/Library/LaunchAgents/com.inboxwhisperer.digest.plist`

#### Quick Check

```bash
# Fetch and preview without saving
python -m src.backend.main --dry-run --verbose
```

This is useful for:
- Testing your configuration
- Previewing what emails would be processed
- Debugging classification issues
- Checking IMAP connection without making changes

#### Multiple Email Accounts

Manage multiple email accounts with separate configurations:

```bash
# Create separate config files
cp config/config.yaml config/work.yaml
cp config/config.yaml config/personal.yaml

# Edit each with different credentials
nano config/work.yaml
nano config/personal.yaml

# Run with specific configs
python -m src.backend.main --config config/work.yaml
python -m src.backend.main --config config/personal.yaml
```

#### Integration with Other Tools

**Send digest to Slack:**

```bash
# After generating digest, send to Slack
python -m src.backend.main && \
  curl -X POST -H 'Content-type: application/json' \
  --data '{"text":"New email digest ready!"}' \
  YOUR_SLACK_WEBHOOK_URL
```

**Email the digest:**

```bash
# Generate and email the markdown digest
python -m src.backend.main && \
  mail -s "Daily Email Digest" you@example.com < digest/digest_*.md
```

**Archive old digests:**

```bash
# Keep only last 30 days of digests
find digest/ -name "digest_*.json" -mtime +30 -delete
find digest/ -name "digest_*.md" -mtime +30 -delete
```

## Frontend Usage

### Dashboard Overview

The Inbox Whisperer dashboard provides a clean, intuitive interface for viewing your email digests:

![Dashboard Screenshot](docs/screenshots/dashboard-light.png)
*Light mode dashboard showing categorized emails*

![Dashboard Dark Mode](docs/screenshots/dashboard-dark.png)
*Dark mode for comfortable viewing in low light*

### Key Features

#### 1. Viewing Digests

- **Latest Digest** - Automatically loads the most recent digest when you open the dashboard
- **Category Cards** - Click on any category card to expand/collapse the email list
- **Email Details** - Each email shows sender, subject, AI-generated summary, and timestamp
- **Statistics Panel** - View total emails, urgent count, and category distribution at a glance

#### 2. Past Digests

Use the digest selector dropdown in the header to view previous digests:
- All past digests are listed with timestamps
- Click to switch between different digest views
- Statistics update automatically when you switch digests
- Perfect for tracking email patterns over time

#### 3. Generate New Digest

Click the "Generate Digest" button to:
- Run the backend script automatically
- Fetch and process new unread emails
- Generate a fresh digest
- Automatically refresh the UI with new data

The button shows a loading indicator while processing and is disabled to prevent multiple simultaneous runs.

#### 4. Theme Switching

Click the theme toggle button (🌙/☀️) in the header to switch between dark and light modes:
- **Light Mode** - Clean, bright interface for daytime use
- **Dark Mode** - High-contrast dark theme for comfortable viewing in low light
- Your preference is automatically saved to browser local storage
- Theme persists across sessions

#### 5. Responsive Design

The dashboard adapts seamlessly to your screen size:
- **Desktop (1024px+)**: Multi-column grid layout with 2-3 columns
- **Tablet (768px-1023px)**: Two-column layout optimized for tablets
- **Mobile (<768px)**: Single-column layout with touch-friendly controls
- All interactions work smoothly on touch devices
- No horizontal scrolling required

### Navigation Tips

- **Expand All Categories**: Click each category card to see all emails
- **Quick Scan**: Use the statistics panel to identify urgent emails
- **Time Travel**: Use the digest selector to review past email patterns
- **Keyboard Friendly**: Tab through interactive elements, Enter to activate
- **Accessibility**: High contrast ratios and semantic HTML for screen readers

## Email Categories

Emails are automatically classified into these categories using AI:

| Category | Icon | Description | Examples |
|----------|------|-------------|----------|
| **Work** | 💼 | Professional emails, meetings, work-related communications | Meeting invites, project updates, colleague emails |
| **Personal** | 👤 | Personal correspondence, family, friends | Family emails, friend messages, personal invitations |
| **Newsletters** | 📰 | Subscriptions, newsletters, regular updates | Tech newsletters, blog digests, weekly roundups |
| **Promotions** | 🎁 | Marketing emails, sales, promotional content | Sales announcements, discount codes, marketing campaigns |
| **Urgent** | ⚠️ | Time-sensitive emails requiring immediate attention | Deadline reminders, critical alerts, urgent requests |
| **Low Priority** | 📉 | Non-urgent emails, notifications, automated messages | Social media notifications, automated reports, receipts |
| **Uncategorized** | ❓ | Emails that couldn't be classified (fallback) | Ambiguous emails, unusual formats |

The AI classifier analyzes the sender, subject, and email content to determine the most appropriate category. You can customize which categories trigger auto-archiving in your configuration.

## Troubleshooting

### Backend Issues

#### IMAP Connection Failed

**Error:** `[ERROR] IMAP connection failed: [AUTHENTICATIONFAILED]`

**Solutions:**
- Verify your email and password are correct in `config/config.yaml`
- **For Gmail:** You MUST use an [app password](https://myaccount.google.com/apppasswords), not your regular password
  - Enable 2-Step Verification first
  - Generate an app password specifically for this application
- **For Yahoo:** Generate an [app password](https://help.yahoo.com/kb/generate-third-party-passwords-sln15241.html)
- **For iCloud:** Generate an [app-specific password](https://support.apple.com/en-us/HT204397)
- Check that IMAP is enabled in your email provider settings
  - Gmail: Settings → Forwarding and POP/IMAP → Enable IMAP
  - Outlook: Usually enabled by default
- Verify the server address and port are correct (see configuration table above)
- Check your firewall isn't blocking port 993

**Error:** `[ERROR] Connection timed out`

**Solutions:**
- Check your internet connection
- Verify the IMAP server address is correct
- Try disabling VPN temporarily
- Check if your network blocks IMAP connections

#### LLM API Errors

**Error:** `[ERROR] OpenAI API error: Incorrect API key provided`

**Solutions:**
- Verify your OpenAI API key is valid and starts with `sk-`
- Check for extra spaces or quotes in the config file
- Generate a new API key at [platform.openai.com](https://platform.openai.com/api-keys)

**Error:** `[ERROR] Rate limit exceeded`

**Solutions:**
- You've hit OpenAI's rate limits
- Wait a few minutes and try again
- Consider upgrading your OpenAI plan
- Reduce the number of emails being processed at once

**Error:** `[ERROR] Model 'gpt-4' not available`

**Solutions:**
- You may not have access to GPT-4
- Change `model: gpt-3.5-turbo` in your config file
- Check your OpenAI account tier and access

**Error:** `[ERROR] Insufficient credits`

**Solutions:**
- Add credits to your OpenAI account
- Check your billing status at [platform.openai.com/account/billing](https://platform.openai.com/account/billing)

#### No Emails Found

**Issue:** Script runs but says "Found 0 unread emails"

**Solutions:**
- Check that you actually have unread emails in your inbox
- Verify the IMAP connection is working (check logs)
- Some email providers use different folder names
- Use `--verbose` flag to see detailed logs: `python -m src.backend.main --verbose`
- Try marking some emails as unread and run again

#### Permission Errors

**Error:** `[ERROR] Permission denied: 'digest/digest_*.json'`

**Solutions:**
- Ensure the `digest/` directory exists and is writable
- Check file permissions: `chmod 755 digest/` (macOS/Linux)
- On Windows, check folder properties and ensure you have write access
- Run the script from the project root directory

**Error:** `[ERROR] Config file not found`

**Solutions:**
- Ensure `config/config.yaml` exists
- Copy from example: `cp config/config.example.yaml config/config.yaml`
- Use `--config` flag to specify a different path

#### Module Import Errors

**Error:** `ModuleNotFoundError: No module named 'openai'`

**Solutions:**
- Ensure your virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check you're using the correct Python version: `python --version`

### Frontend Issues

#### Digest Not Loading

**Issue:** Frontend shows "No digest available" or blank screen

**Solutions:**
- Ensure you've run the backend script at least once
- Check that digest files exist in the `digest/` directory
- Verify the digest files are valid JSON (not corrupted)
- Check browser console for errors (F12 → Console tab)
- Try refreshing the page (Ctrl+R or Cmd+R)

**Issue:** Old digest showing instead of new one

**Solutions:**
- Hard refresh the browser (Ctrl+Shift+R or Cmd+Shift+R)
- Clear browser cache
- Check that the new digest file was actually created
- Verify the timestamp in the digest selector dropdown

#### Generate Button Not Working

**Issue:** Clicking "Generate Digest" does nothing

**Solutions:**
- Check browser console for errors (F12 → Console tab)
- Ensure the backend script path is correctly configured
- Verify Python is in your system PATH: `python --version`
- Make sure the virtual environment is activated
- Try running the backend manually first: `python -m src.backend.main`

**Issue:** Generate button shows loading forever

**Solutions:**
- The backend script may have crashed
- Check the terminal/console for backend errors
- Try running the backend manually to see error messages
- Check your IMAP and LLM credentials are valid

#### Build or Development Server Issues

**Error:** `npm ERR! code ELIFECYCLE`

**Solutions:**
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again
- Ensure you're using Node.js 20.19+ or 22.12+: `node --version`
- Try using `npm ci` instead of `npm install`

**Error:** Port 5173 already in use

**Solutions:**
- Kill the process using port 5173
- Or change the port in `vite.config.ts`
- On macOS/Linux: `lsof -ti:5173 | xargs kill`
- On Windows: `netstat -ano | findstr :5173` then `taskkill /PID <PID> /F`

### General Issues

#### Slow Performance

**Issue:** Script takes a long time to run

**Solutions:**
- Large number of emails takes longer to process
- LLM API calls are the bottleneck
- Consider using `gpt-3.5-turbo` instead of `gpt-4` (faster, cheaper)
- The script processes emails in parallel where possible
- Check your internet connection speed

#### Summaries Are Poor Quality

**Issue:** Email summaries are not useful or miss key information

**Solutions:**
- Try using `gpt-4` instead of `gpt-3.5-turbo` (better quality)
- Adjust `temperature` in config (lower = more consistent, higher = more creative)
- Increase `max_tokens` if summaries are being cut off
- Some emails may not have enough content to summarize well

#### Categories Are Wrong

**Issue:** Emails are being miscategorized

**Solutions:**
- Try using `gpt-4` for better classification accuracy
- Lower the `temperature` setting for more consistent results
- Some emails may be ambiguous and hard to categorize
- The system learns from patterns in your emails over time

### Getting Help

If you're still experiencing issues:

1. **Check the logs:** Look in `logs/audit.log` for detailed error messages
2. **Run with verbose mode:** `python -m src.backend.main --verbose`
3. **Try a dry run:** `python -m src.backend.main --dry-run` to test without saving
4. **Check your configuration:** Verify all settings in `config/config.yaml`
5. **Test components individually:** Try connecting to IMAP manually, test your API key separately
6. **Open an issue:** If you've found a bug, please report it with:
   - Error messages from logs
   - Your configuration (with credentials removed)
   - Steps to reproduce the issue
   - Your Python and Node.js versions

## Security and Privacy

Inbox Whisperer takes your privacy seriously:

- ✅ **Local Storage** - All digest files are stored locally on your machine
- ✅ **Encrypted Connections** - HTTPS/SSL for all IMAP and LLM API calls
- ✅ **No Third-Party Sharing** - Email content only sent to your configured LLM service
- ✅ **Audit Logging** - All network operations are logged for transparency
- ⚠️ **Secure Your Config** - Keep `config.yaml` secure and never commit it to version control

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/backend

# Run specific test file
pytest tests/test_email_fetcher.py
```

### Frontend Development

```bash
cd src/frontend

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Exit Codes

The backend script returns the following exit codes:

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Error (configuration, IMAP, LLM, or file system error) |
| `130` | Interrupted by user (Ctrl+C) |

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or feature requests, please open an issue on the project repository.

---

**Happy inbox whispering! 📬✨**
