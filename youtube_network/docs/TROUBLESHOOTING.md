# Troubleshooting Guide

## Common Issues and Solutions

### 🔴 Application Won't Start

#### Error: `ModuleNotFoundError: No module named 'flask'`

**Solution:**
```bash
# Make sure you're in the virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Error: `Address already in use` or `Port 5000 is already in use`

**Solution:**
```bash
# Option 1: Kill process using port 5000
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Option 2: Change port in config.yaml
server:
  port: 8000
```

### 🔴 Ollama Issues

#### Error: `Connection refused` to `localhost:11434`

**Solution:**
```bash
# Start Ollama service
ollama serve

# In a new terminal, verify it's running
curl http://localhost:11434/api/tags
```

#### Error: `Model not found: llama3.2:3b`

**Solution:**
```bash
# Pull the model
ollama pull llama3.2:3b

# Verify
ollama list
```

#### Ollama is slow or timing out

**Solution:**
```bash
# Use a smaller model
ollama pull llama3.2:1b

# Update config.yaml
llm:
  model: "llama3.2:1b"
```

### 🔴 FFmpeg Issues

#### Error: `ffmpeg: command not found` or `'ffmpeg' is not recognized`

**Solution:**
1. Download FFmpeg: https://www.ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add to PATH:
   - Search "Environment Variables" in Windows
   - Edit "Path" variable
   - Add `C:\ffmpeg\bin`
   - Restart terminal

**Verify:**
```bash
ffmpeg -version
```

#### Video creation fails with codec errors

**Solution:**
```bash
# Update FFmpeg to latest version
# Or use fallback video mode (no stock footage)
```

### 🔴 Database Issues

#### Error: `database is locked`

**Solution:**
```bash
# Stop the application
# Delete lock file
del data\database.db-journal

# Restart application
python app.py
```

#### Database corrupted or need fresh start

**Solution:**
```bash
# Reset database (WARNING: deletes all data)
python scripts/reset_db.py

# Restart application
python app.py
```

### 🔴 Content Generation Issues

#### Topics are too similar / duplicates not caught

**Solution:**
Edit `config.yaml`:
```yaml
deduplication:
  similarity_threshold: 0.90  # Increase from 0.85 (stricter)
```

#### Script generation produces poor quality

**Solution:**
1. Make sure Ollama model is fully downloaded
2. Try a larger model:
```bash
ollama pull llama3:8b
```

Update `config.yaml`:
```yaml
llm:
  model: "llama3:8b"
```

#### TTS audio not generating

**Solution:**
```bash
# Reinstall edge-tts
pip uninstall edge-tts
pip install edge-tts

# Test TTS directly
python -c "import edge_tts; print('OK')"
```

### 🔴 Pexels / Stock Footage Issues

#### Error: `401 Unauthorized` or `Invalid API key`

**Solution:**
1. Verify API key in `.env` file
2. Get new key: https://www.pexels.com/api/
3. Restart application after updating `.env`

#### No footage found for niche

**Solution:**
- System will use fallback (black background)
- Or try more generic search terms
- Edit niche to be more searchable (e.g., "lions" instead of "African Male Lions")

### 🔴 Execution / Pipeline Issues

#### Channel execution starts but never completes

**Check logs:**
```bash
# View last 50 lines of log
tail -n 50 logs/app.log

# Windows
Get-Content logs/app.log -Tail 50
```

**Common causes:**
- Ollama not responding (check Ollama logs)
- Out of disk space
- FFmpeg error (check video creation step)

#### Execution fails with "Topic generation failed"

**Solution:**
1. Verify Ollama is running
2. Check Ollama has enough RAM (needs 4GB+)
3. Try smaller model
4. Check network connection (Ollama downloads models on demand)

#### All executions fail immediately

**Solution:**
```bash
# Test pipeline manually
python scripts/test_pipeline.py

# This will show exactly where it fails
```

### 🔴 Dashboard / Web Interface Issues

#### Dashboard shows "Loading..." forever

**Solution:**
1. Check browser console (F12) for errors
2. Verify API is accessible:
```bash
curl http://localhost:5000/api/system/health
```
3. Check CORS settings in `app.py`

#### WebSocket not connecting / no real-time updates

**Solution:**
- This is a nice-to-have feature
- System works without it
- Check if port 5000 is blocked by firewall

#### Can't add channels / buttons don't work

**Solution:**
1. Clear browser cache
2. Hard refresh (Ctrl+F5)
3. Try different browser
4. Check browser console for JavaScript errors

### 🔴 Performance Issues

#### Video generation is very slow (>10 minutes)

**Causes:**
- Large FFmpeg operations
- Slow internet (downloading footage)
- Underpowered CPU

**Solutions:**
1. Use smaller resolution:
```yaml
content:
  resolution: "1280x720"
```

2. Reduce video duration:
```yaml
content:
  video_duration_seconds: [45, 60]
```

3. Disable stock footage (use black background)

#### System uses too much RAM

**Solution:**
1. Reduce concurrent channels:
```yaml
scheduler:
  max_concurrent_channels: 1
```

2. Use smaller Ollama model:
```bash
ollama pull llama3.2:1b
```

#### Disk space filling up quickly

**Solution:**
- Videos accumulate in `data/videos/`
- Archive or delete old videos periodically
- Reduce video duration
- Lower resolution

### 🔴 Windows-Specific Issues

#### PowerShell execution policy errors

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Permission denied errors

**Solution:**
- Run terminal as Administrator
- Or change directory to somewhere with write permissions

#### Virtual environment activation fails

**Solution:**
```bash
# Use full path
C:\path\to\project\venv\Scripts\activate.bat
```

### 📋 Diagnostic Commands

Run these to diagnose issues:

```bash
# 1. Check Python
python --version

# 2. Check virtual environment
where python

# 3. Check installed packages
pip list

# 4. Check Ollama
curl http://localhost:11434/api/tags

# 5. Check FFmpeg
ffmpeg -version

# 6. Test database
python -c "from backend.models.database import init_db; init_db()"

# 7. Test API
curl http://localhost:5000/api/system/health

# 8. Check logs
type logs\app.log
```

### 🆘 Still Having Issues?

1. **Check Logs**: `logs/app.log` has detailed error messages
2. **Test Pipeline**: `python scripts/test_pipeline.py`
3. **Verify Setup**: `python scripts/setup.py`
4. **Fresh Start**: Delete `data/` folder and run setup again

### 📊 Expected Behavior

**Normal execution timeline:**
- Topic generation: 5-10 seconds
- Script generation: 10-30 seconds
- TTS audio: 5-10 seconds
- Video creation: 30-90 seconds
- Subtitles: <1 second
- Thumbnail: <1 second
- **Total: 2-5 minutes per video**

If any step takes significantly longer, there's likely an issue.

---

**Last Resort:**
```bash
# Complete reset
rm -rf data/
rm -rf venv/
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/setup.py
```
