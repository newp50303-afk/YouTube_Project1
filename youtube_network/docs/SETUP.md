# Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Prerequisites Checklist

- [ ] Python 3.9+ installed
- [ ] Ollama installed and running
- [ ] FFmpeg installed
- [ ] Pexels API key (free)

### Step-by-Step Setup

#### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Setup Environment

```bash
# Windows
copy .env.example .env

# Edit .env and add your Pexels API key
notepad .env
```

#### 3. Run Setup Script

```bash
python scripts/setup.py
```

This will:
- Create all necessary directories
- Initialize the database
- Verify dependencies

#### 4. Start Ollama

Open a new terminal:

```bash
ollama serve
```

If you haven't pulled the model yet:

```bash
ollama pull llama3.2:3b
```

#### 5. Start the Application

```bash
python app.py
```

#### 6. Open Dashboard

Navigate to: **http://localhost:5000**

### Your First Video

1. Click **"+ Add Channel"**
2. Fill in:
   - Name: `Test Channel`
   - Niche: `Lions`
   - Status: `Active`
3. Click **Save**
4. Click **"▶ Run"** next to the channel
5. Wait 2-5 minutes
6. Check `data/videos/Test Channel/` for your video!

### Test the Pipeline

Before running a full execution, test the pipeline:

```bash
python scripts/test_pipeline.py
```

This will:
- Generate a test topic
- Create a script
- Generate TTS audio
- Create a video
- Generate subtitles
- Create a thumbnail

If all tests pass, you're ready to go!

## 🎯 Creating Multiple Channels

```bash
# Add channels through the web interface:
1. Click "+ Add Channel"
2. Enter details for each niche
3. Click "Execute All Active" to run all channels
```

**Example Channel Niches:**
- Lions
- Deep Ocean Creatures
- Birds of Prey
- Wolves
- Elephants
- Sharks
- Dolphins
- Bears
- Tigers
- Whales

## ⚙️ Customization

Edit `config.yaml` to customize:

```yaml
scheduler:
  daily_run_time: "09:00"  # Change execution time

content:
  video_duration_seconds: [45, 120]  # Adjust duration range

deduplication:
  similarity_threshold: 0.90  # Stricter uniqueness (higher = stricter)
```

## 📊 Monitoring

### Dashboard
- Real-time channel status
- Execution logs
- Success/failure rates

### Logs
Check `logs/app.log` for detailed information

### Database
All data stored in `data/database.db`

## 🔧 Common Issues

**Ollama Not Connecting:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags
```

**FFmpeg Errors:**
```bash
# Verify FFmpeg
ffmpeg -version
```

**Port Already in Use:**
Edit `config.yaml`:
```yaml
server:
  port: 8000
```

## 🚀 Next Steps

1. Add 5-10 channels with different niches
2. Test execute all channels
3. Enable daily automation
4. Monitor execution logs
5. Scale to 50+ channels

## 💡 Pro Tips

- Start with 5-10 channels to test
- Review generated videos before scaling
- Adjust `similarity_threshold` if topics too similar
- Use specific niches (not just "animals")
- Monitor disk space (videos accumulate)

## ✅ Success Checklist

- [ ] Application starts without errors
- [ ] Dashboard loads at http://localhost:5000
- [ ] Can create channels
- [ ] Manual execution works
- [ ] Videos generated successfully
- [ ] Logs show no errors
- [ ] Ready to scale!

---

Need help? Check `docs/TROUBLESHOOTING.md`
