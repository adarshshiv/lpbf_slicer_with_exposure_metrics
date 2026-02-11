# LPBF Slicer - Deployment Guide

## 🚀 Quick Deployment Options

Choose the option that works best for you and your mentor:

---

## Option 1: Local Sharing (Easiest - 5 minutes)

**Best for:** Showing to someone in the same network or via screen share

### Steps:

1. **Start the server** (you're already doing this):
   ```bash
   cd /Users/adarshshiv/projects/10:2:26/lpbf-slicer/backend
   python run.py
   ```

2. **Find your local IP address**:
   ```bash
   ifconfig | grep "inet " | grep -v 127.0.0.1
   ```
   
   Example output: `inet 192.168.1.100`

3. **Share with your mentor**:
   - If on same WiFi: `http://192.168.1.100:8000`
   - Via screen share: Just share your screen with `localhost:8000`

**Pros:** Instant, no setup  
**Cons:** Only works when your computer is running, same network only

---

## Option 2: Render.com (Recommended - 10 minutes)

**Best for:** Easy cloud deployment, free tier available

### Setup Instructions:

1. **Prepare your project**:
   
   Create `render.yaml` in project root:
   ```yaml
   services:
     - type: web
       name: lpbf-slicer
       env: python
       buildCommand: "cd backend && pip install -r requirements.txt"
       startCommand: "cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT"
       envVars:
         - key: PYTHON_VERSION
           value: 3.9
   ```

2. **Create Git repository** (if not already):
   ```bash
   cd /Users/adarshshiv/projects/10:2:26/lpbf-slicer
   git init
   git add .
   git commit -m "Initial commit"
   ```

3. **Push to GitHub**:
   - Create new repo on GitHub: https://github.com/new
   - Follow instructions to push code

4. **Deploy on Render**:
   - Go to https://render.com
   - Sign up (free account)
   - Click "New +" → "Web Service"
   - Connect your GitHub repo
   - Render auto-detects Python and deploys
   - **Your app will be live at:** `https://your-app-name.onrender.com`

**Pros:** Free tier, auto-deploys on git push, SSL included  
**Cons:** Cold starts (first load takes ~30 seconds), 750 free hours/month

---

## Option 3: Railway.app (Alternative - 10 minutes)

**Best for:** Similar to Render, different free tier

### Setup:

1. **Push code to GitHub** (same as Option 2)

2. **Deploy on Railway**:
   - Go to https://railway.app
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repo
   - Railway auto-detects and deploys

3. **Configure start command** (in Railway dashboard):
   ```
   cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

**Your app will be live at:** `https://your-app.railway.app`

**Pros:** $5 free credit monthly, faster cold starts  
**Cons:** Costs after free tier

---

## Option 4: Docker + Any Cloud (Advanced - 20 minutes)

**Best for:** Professional deployment, any cloud provider

### Dockerfile:

Create `Dockerfile` in backend folder:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Expose port
EXPOSE 8000

# Run app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and run:
```bash
docker build -t lpbf-slicer .
docker run -p 8000:8000 lpbf-slicer
```

Can deploy to: AWS ECS, Google Cloud Run, Azure Container Instances, DigitalOcean, etc.

---

## Option 5: Share Package (For Mentor's Local Setup)

**Best for:** Mentor wants to run it themselves

### Create setup script:

Create `SETUP_GUIDE.md`:

```markdown
# LPBF Slicer - Setup Guide

## Requirements
- Python 3.9+
- pip

## Installation

1. Extract the ZIP file
2. Open terminal in the extracted folder
3. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python run.py
   ```

5. Open browser to: http://localhost:8000

## Stopping the App
Press Ctrl+C in the terminal
```

### Package and send:
```bash
cd /Users/adarshshiv/projects/10:2:26
zip -r lpbf-slicer.zip lpbf-slicer/ \
  -x "*.pyc" "*__pycache__*" "*.git*" "*backend/static/uploads/*" "*backend/static/masks/*"
```

Send the ZIP file via email/drive to your mentor.

---

## 🎯 My Recommendation

**For quick demo to your mentor:**
- **Option 1** (Local Sharing) - if same network
- **Option 2** (Render.com) - if you want a live URL they can access anytime

**For production/presentation:**
- **Option 2** (Render.com) - best free option with real URL

---

## 📋 Pre-Deployment Checklist

Before sharing with your mentor:

- [ ] Test with at least 2-3 different STL files
- [ ] Verify masks are displaying centered (after our fix)
- [ ] Check all analytics display correctly
- [ ] Test layer navigation
- [ ] Verify overhang detection works
- [ ] Test on different browsers (Chrome, Firefox, Safari)

---

## 🐛 Common Issues

### "Connection Refused"
- Check if server is running: `curl http://localhost:8000`
- Verify port 8000 is not in use: `lsof -i :8000`

### "ModuleNotFoundError"
- Reinstall dependencies: `pip install -r requirements.txt`

### "Upload fails"
- Check `backend/static/uploads/` folder exists and is writable
- Increase file size limit in FastAPI if needed

---

## 🎓 For Your Mentor

Once deployed, your mentor can:
1. Upload STL files (drag & drop)
2. View mesh quality assessment ⭐
3. Slice with custom layer thickness
4. Analyze overhang areas
5. Download individual CAD masks
6. View exposure progression charts

**No installation needed on their end if you use Option 2 or 3!**

---

Need help deploying? Let me know which option you choose and I can guide you through it step-by-step!
