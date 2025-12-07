# 🚀 Deployment Guide - Inbox Whisperer

## Overview

Inbox Whisperer is designed to run **locally** on your computer for privacy and to use free local AI (Ollama). The frontend can be viewed via GitHub Pages, but the backend must run on your machine.

---

## 📦 What's Deployed Where

### GitHub Repository
- ✅ Source code
- ✅ Documentation
- ✅ Example configurations
- ✅ Installation instructions

### GitHub Pages (Optional)
- ✅ Frontend static files (HTML/CSS/JS)
- ✅ Demo with sample data
- ❌ Cannot run backend (Python)
- ❌ Cannot fetch real emails

### Your Computer (Required for Real Use)
- ✅ Backend Python script
- ✅ Ollama (free local AI)
- ✅ Email fetching
- ✅ Digest generation
- ✅ Frontend (can run locally)

---

## 🏠 Local Deployment (Recommended)

This is the **full-featured** setup where everything works.

### Prerequisites
- Python 3.9+
- Node.js 20.19+ or 22.12+
- Ollama installed
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR-USERNAME/inbox-whisperer.git
   cd inbox-whisperer
   ```

2. **Set up backend:**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate it (Windows)
   venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Install Ollama:**
   - Download from [ollama.com](https://ollama.com)
   - Install and run: `ollama pull llama3.2`

4. **Configure:**
   ```bash
   # Copy example config
   copy config\config.example.yaml config\config.yaml
   
   # Edit config.yaml with your email credentials
   ```

5. **Set up frontend:**
   ```bash
   cd src\frontend
   npm install
   ```

6. **Generate first digest:**
   ```bash
   # From project root
   python -m src.backend.main --limit 50
   ```

7. **Start frontend:**
   ```bash
   cd src\frontend
   npm run dev
   ```

8. **Open browser:**
   ```
   http://localhost:5173
   ```

---

## 🌐 GitHub Pages Deployment (Demo Only)

Deploy the frontend to GitHub Pages for demonstration purposes.

### Setup GitHub Pages

1. **Build the frontend:**
   ```bash
   cd src/frontend
   npm run build
   ```

2. **Configure GitHub Pages:**
   - Go to your repo → Settings → Pages
   - Source: Deploy from a branch
   - Branch: `gh-pages` or `main`
   - Folder: `/src/frontend/dist`

3. **Deploy:**
   ```bash
   # Option A: Manual
   # Copy dist folder contents to gh-pages branch
   
   # Option B: GitHub Actions (automated)
   # Use the provided workflow file
   ```

### Limitations of GitHub Pages
- ⚠️ Shows demo data only
- ⚠️ Cannot fetch real emails
- ⚠️ Cannot run backend
- ⚠️ For demonstration purposes only

