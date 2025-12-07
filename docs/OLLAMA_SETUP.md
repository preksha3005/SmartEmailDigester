# 🆓 Free Setup Guide - Using Ollama (No API Keys Required!)

This guide shows you how to run Inbox Whisperer completely FREE using Ollama, which runs AI models locally on your computer.

## Why Ollama?

- ✅ **100% Free** - No API costs, no subscriptions
- ✅ **Privacy** - Everything runs on your computer, no data sent to cloud
- ✅ **No Internet Required** - Works offline after initial model download
- ✅ **Fast** - No network latency, instant responses
- ✅ **Easy** - Simple one-time setup

## Step 1: Install Ollama

### Windows
1. Download Ollama from [ollama.com/download](https://ollama.com/download)
2. Run the installer
3. Ollama will start automatically in the background

### macOS
```bash
# Download and install
curl -fsSL https://ollama.com/install.sh | sh

# Or use Homebrew
brew install ollama
```

### Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

## Step 2: Download an AI Model

Open your terminal and run:

```bash
# Download Llama 3.2 (recommended - good balance of speed and quality)
ollama pull llama3.2
```

**Other model options:**
```bash
# Smaller/faster models (if you have limited RAM)
ollama pull llama3.2:1b    # Very fast, 1GB RAM
ollama pull phi3           # Fast, good quality, 2GB RAM

# Larger/better models (if you have more RAM)
ollama pull llama3.1       # Better quality, 4GB RAM
ollama pull mistral        # Good alternative, 4GB RAM
```

**Verify it's working:**
```bash
ollama list
```

You should see your downloaded model listed.

## Step 3: Configure Inbox Whisperer

1. **Copy the example config:**
```bash
copy config\config.example.yaml config\config.yaml
```

2. **Edit `config\config.yaml`:**

```yaml
# Email configuration (same as before)
imap:
  server: imap.gmail.com
  port: 993
  email: your-email@gmail.com
  password: your-app-password-here  # Gmail app password
  use_ssl: true

# LLM configuration - USE OLLAMA (FREE!)
llm:
  api_key: ollama              # Set to "ollama" for free local AI
  model: llama3.2              # The model you downloaded
  temperature: 0.3
  max_tokens: 150
  # base_url: http://localhost:11434/v1  # Optional, auto-detected

# Optional features (same as before)
telegram:
  enabled: false

auto_archive:
  enabled: false

output:
  directory: digest
```

## Step 4: Run the App!

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Generate your first digest (completely free!)
python -m src.backend.main
```

That's it! No API keys, no costs, no cloud services needed.

## Troubleshooting

### "Connection refused" error

**Problem:** Ollama isn't running

**Solution:**
```bash
# Start Ollama
ollama serve
```

Or on Windows, just restart the Ollama application from the Start menu.

### "Model not found" error

**Problem:** You haven't downloaded the model yet

**Solution:**
```bash
ollama pull llama3.2
```

### Slow performance

**Problem:** Model is too large for your computer

**Solution:** Try a smaller model:
```bash
ollama pull llama3.2:1b
```

Then update your config:
```yaml
llm:
  model: llama3.2:1b
```

## Model Comparison

| Model | Size | RAM Needed | Speed | Quality | Best For |
|-------|------|------------|-------|---------|----------|
| llama3.2:1b | 1.3GB | 2GB | ⚡⚡⚡ | ⭐⭐ | Low-end PCs, very fast |
| llama3.2 | 2GB | 4GB | ⚡⚡ | ⭐⭐⭐ | **Recommended** - good balance |
| phi3 | 2.3GB | 4GB | ⚡⚡ | ⭐⭐⭐ | Alternative to llama3.2 |
| llama3.1 | 4.7GB | 8GB | ⚡ | ⭐⭐⭐⭐ | High-end PCs, best quality |
| mistral | 4.1GB | 8GB | ⚡ | ⭐⭐⭐⭐ | Alternative to llama3.1 |

## Switching Between Ollama and OpenAI

You can easily switch between free (Ollama) and paid (OpenAI) options:

**For Ollama (Free):**
```yaml
llm:
  api_key: ollama
  model: llama3.2
```

**For OpenAI (Paid):**
```yaml
llm:
  api_key: sk-your-openai-key-here
  model: gpt-4
```

Just edit your config file and restart the app!

## Performance Tips

1. **First run is slower** - Ollama loads the model into memory on first use
2. **Keep Ollama running** - Subsequent runs will be faster
3. **Close other apps** - Free up RAM for better performance
4. **Use smaller models** - If speed is more important than quality

## Need Help?

- **Ollama Documentation:** [ollama.com/docs](https://ollama.com/docs)
- **Available Models:** [ollama.com/library](https://ollama.com/library)
- **Ollama GitHub:** [github.com/ollama/ollama](https://github.com/ollama/ollama)

---

**Enjoy your free, private, local AI email assistant! 🎉**
