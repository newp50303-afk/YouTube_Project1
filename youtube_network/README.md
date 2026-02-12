# YouTube Network Manager

Production-grade automation system for managing 50-100+ YouTube channels from a single web dashboard.

## 🎯 Features

- **Multi-Channel Management**: Manage unlimited channels from one interface
- **Daily Automation**: Scheduled content creation for all active channels
- **Semantic Deduplication**: AI-powered topic uniqueness verification
- **Complete Pipeline**: Topic → Script → TTS → Video → Subtitles → Thumbnail
- **Web Dashboard**: Beautiful, responsive UI for full control
- **Real-time Updates**: WebSocket notifications for execution status
- **Zero Cost**: 100% free and open-source stack

## 🏗️ Architecture

```
YouTube Network Manager
├── Flask REST API (Backend)
├── React-style Dashboard (Frontend)
├── APScheduler (Daily Automation)
├── SQLite Database (Channel & Video History)
├── Ollama (Local LLM for Content Generation)
├── Edge TTS (Free Neural Voices)
├── FFmpeg (Video Processing)
└── Pexels API (Free Stock Footage)
```

## 📋 Prerequisites

### Required Software

1. **Python 3.9+**
   - Download: https://www.python.org/downloads/

2. **Ollama** (Local LLM)
   - Download: https://ollama.ai/download
   - After install, run: `ollama pull llama3.2:3b`

3. **FFmpeg**
   - Download: https://www.ffmpeg.org/download.html
   - Add to system PATH

### Optional (for stock footage)

4. **Pexels API Key** (Free)
   - Sign up: https://www.pexels.com/api/
   - Get free API key (no credit card required)

## 🚀 Quick Start (Windows 11)

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/youtube_network.git
cd youtube_network
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Copy `.env.example` to `.env` and add your Pexels API key:

```bash
copy .env.example .env
```

Edit `.env`:
```
PEXELS_API_KEY=your_api_key_here
```

### Step 5: Initialize Database

```bash
python scripts/setup.py
```

### Step 6: Start Ollama

In a new terminal:
```bash
ollama serve
```

### Step 7: Start Application

```bash
python app.py
```

### Step 8: Open Dashboard

Open browser: http://localhost:5000

## 📖 Usage Guide

### Adding Your First Channel

1. Click **"+ Add Channel"**
2. Enter:
   - **Name**: `Wildlife Lions`
   - **Niche**: `Lions`
   - **Status**: `Active`
3. Click **Save**

### Running Content Creation

**Manual Execution:**
- Click **"▶ Run"** next to any channel
- Wait for completion (2-5 minutes per video)

**Execute All Active Channels:**
- Click **"▶ Execute All Active"**
- System processes channels sequentially

**Automated Daily Execution:**
- Configured in `config.yaml`
- Default: 9:00 AM daily
- Runs automatically for all active channels

### Viewing Logs

1. Click **"Execution Logs"** tab
2. Filter by status (Success/Failed/Running)
3. View execution details and errors

## ⚙️ Configuration

Edit `config.yaml`:

```yaml
scheduler:
  enabled: true
  daily_run_time: "09:00"  # 24-hour format
  max_concurrent_channels: 3

content:
  video_duration_seconds: [60, 90]  # Random between 60-90s
  resolution: "1920x1080"
  fps: 30

deduplication:
  enabled: true
  similarity_threshold: 0.85  # 85% = duplicate
  lookback_videos: 50  # Check last 50 videos
```

## 📁 Project Structure

```
youtube_network/
├── app.py                      # Flask application
├── config.yaml                 # System configuration
├── requirements.txt            # Dependencies
├── .env                        # API keys (create from .env.example)
│
├── backend/
│   ├── api/                    # REST API endpoints
│   ├── core/                   # Execution engine
│   ├── services/               # Content generation services
│   ├── models/                 # Database models
│   └── utils/                  # Utilities
│
├── frontend/
│   ├── index.html              # Dashboard UI
│   ├── css/styles.css          # Styling
│   └── js/                     # Frontend logic
│
├── data/
│   ├── database.db             # SQLite database
│   ├── videos/                 # Generated videos
│   ├── audio/                  # TTS audio files
│   └── thumbnails/             # Thumbnails
│
└── logs/
    └── app.log                 # Application logs
```

## 🎬 Content Pipeline

Each channel execution follows this pipeline:

1. **Topic Generation** (Ollama LLM)
   - Generate topic based on niche
   - Check against channel history
   - Verify semantic uniqueness

2. **Script Writing** (Ollama LLM)
   - 60-90 second documentary script
   - Nature/wildlife tone
   - Optimized for voiceover

3. **Text-to-Speech** (Edge TTS)
   - Neural voice synthesis
   - MP3 audio output
   - Perfect timing

4. **Video Creation** (FFmpeg + Pexels)
   - Download stock footage
   - Concatenate clips
   - Add audio track

5. **Subtitle Generation**
   - Auto-generate SRT file
   - Sentence-level timing
   - Synchronized with audio

6. **Thumbnail Creation** (Pillow)
   - Gradient background
   - Bold text overlay
   - YouTube-optimized

7. **Database Storage**
   - Save topic + embedding
   - Store metadata
   - Update channel stats

## 🔧 Troubleshooting

### Ollama Not Running
```bash
# Start Ollama
ollama serve

# Verify model
ollama list
```

### FFmpeg Not Found
```bash
# Verify installation
ffmpeg -version

# If not found, add to PATH or reinstall
```

### Port 5000 Already in Use
Edit `config.yaml`:
```yaml
server:
  port: 8000  # Change to any available port
```

### Database Locked
```bash
# Reset database
python scripts/reset_db.py
```

## 📊 Scaling to 100+ Channels

The system is designed to scale:

1. **Daily Execution**: Processes channels sequentially
2. **Failure Isolation**: One channel error doesn't stop others
3. **Resource Management**: Configurable concurrency limits
4. **Database Design**: Indexed queries for fast lookups
5. **No Hard Limits**: Add channels dynamically

**Recommended Setup for 100 Channels:**
- RAM: 8GB+
- Storage: 50GB+ (for videos)
- CPU: 4+ cores (for video encoding)

## 🆘 Support

**Issues?**
- Check logs: `logs/app.log`
- View execution logs in dashboard
- Verify all services running (Ollama, FFmpeg)

**Common Questions:**
- Q: Do I need YouTube credentials?
  A: No, system works without uploading. YouTube integration is optional.

- Q: Can I run this 24/7?
  A: Yes, but Windows needs to stay on for scheduled jobs.

- Q: How much does this cost?
  A: $0. Everything is free and open-source.

## 📄 License

MIT License - Free for personal and commercial use

## 🙏 Credits

- Flask (Web Framework)
- Ollama (Local LLM)
- Edge TTS (Neural Voices)
- FFmpeg (Video Processing)
- Pexels (Stock Footage)
- Sentence Transformers (Embeddings)

---

Built for creators who want to scale without breaking the bank. 🚀
