# Autonomous Trending Video Creation Agent 🎥🤖

An AI-powered agent that autonomously discovers trending topics, generates scripts, creates voiceovers, and produces short-form videos ready for YouTube Shorts, TikTok, and Instagram Reels.

## ✨ Features

### Core Capabilities
- **🔍 Trend Discovery**: Scans Reddit, Google Trends, and RSS feeds for emerging topics
- **📝 Smart Script Generation**: Creates engaging, short-form video scripts with LLM
- **🎙️ Voiceover Generation**: Text-to-speech with edge-tts or Google TTS
- **🎬 Automated Video Composition**: Generates vertical MP4 with captions, music, and transitions
- **📊 Metadata Generation**: Creates titles, descriptions, hashtags, and optimization tips
- **🌍 Multi-Language Support**: English, Hindi, Spanish, French, German, Japanese
- **⚙️ Flexible Duration Control**: 15-90 seconds, customizable per video

### Two Modes
1. **Auto Trend Mode**: Agent autonomously picks trending topics
2. **Storytelling Mode**: Create videos from your own story ideas and topics

### Web Dashboard
- 🎨 Modern Next.js UI for easy access
- 📺 Real-time video preview
- 📜 Recent runs history with filtering
- 💾 Download videos and metadata
- 🗑️ Delete old runs
- ⚙️ Settings panel for language and duration

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- FFmpeg (for video composition)

### Installation

1. **Clone and Install Python Dependencies**
```bash
cd path/to/Agent
python -m venv venv
.\venv\Scripts\Activate  # Windows
# or: source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
```

2. **Install Node Dependencies**
```bash
cd web
npm install
```

### Run the System

**Terminal 1: Start Backend**
```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

**Terminal 2: Start Frontend**
```bash
cd web
npm run dev
```

Then open: **http://localhost:3000**

## 📖 Usage Modes

### 1. CLI - Auto Trend Mode
Automatically pick and create a video about what's trending:
```bash
python main.py
```

### 2. CLI - Storytelling Mode
Create a video from your own story idea:
```bash
python main.py --mode story \
  --topic "A lonely robot learning friendship" \
  --story "A small robot wakes up in an abandoned city and follows a music box. Over time, it learns the value of connection."
```

### 3. Web Interface - Any Mode
- Open http://localhost:3000
- Choose **Auto Trend** or **Storytelling**
- (Optional) Enter topic and story details
- Click **Generate Video**
- Watch real-time status updates
- Download or preview your finished MP4

## 🏗️ Project Structure

```
Agent/
├── main.py                 # CLI entry point
├── app.py                  # FastAPI backend
├── pipeline.py             # Video generation pipeline
├── requirements.txt        # Python dependencies
│
├── media_composer/         # Video composition
│   └── composer.py
├── scrapers/              # Trend discovery
│   ├── google_trends.py
│   ├── reddit.py
│   ├── rss.py
│   └── trend_selector.py
├── scripting/             # LLM & TTS
│   ├── llm_client.py
│   └── tts.py
│
├── web/                   # Next.js frontend
│   ├── app/
│   │   ├── page.js       # Main UI
│   │   ├── globals.css   # Styling
│   │   └── api/          # API routes
│   ├── package.json
│   └── next.config.mjs
│
└── output/               # Generated videos
    └── [timestamp]/
        ├── final.mp4
        ├── metadata.json
        ├── script.txt
        ├── trend.json
        └── frames/
```

## 🔧 Configuration

### Environment Variables (Optional)
Create `.env` file in the root:
```
# LLM Configuration (if using OpenRouter or Anthropic)
OPENROUTER_API_KEY=your_key
ANTHROPIC_API_KEY=your_key

# Backend URL for frontend
BACKEND_URL=http://127.0.0.1:8000
NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8000
```

### Default Settings
- Language: English
- Duration: 45 seconds
- Video Format: 1080x1920 (9:16 aspect ratio)
- Frame Rate: 24 fps

## 📊 API Reference

### Video Creation
**POST** `/api/create`
```json
{
  "mode": "trend" | "story",
  "topic": "optional topic",
  "story_prompt": "optional story details",
  "language": "en" | "hi" | "es" | "fr" | "de" | "ja",
  "target_duration_seconds": 45
}
```

### Job Status
**GET** `/api/jobs/{job_id}`
- Returns: Job status, progress, and result

### Recent Runs
**GET** `/api/runs`
- Returns: List of last 20 generated videos

### Statistics
**GET** `/api/stats`
- Returns: Total videos, size, duration stats

### Delete Run
**DELETE** `/api/runs/{run_id}`
- Deletes a specific video run

## 🎯 How It Works

### Trend Discovery Pipeline
1. Fetches Reddit trending posts (r/trending)
2. Polls Google Trends RSS feed
3. Scrapes news RSS feeds
4. Scores topics by velocity, audience, competition
5. Selects best match for video generation

### Video Generation Pipeline
1. **Research**: Pulls reliable sources and key facts
2. **Script**: Generates hook + body + CTA using LLM
3. **Voiceover**: Synthesizes TTS audio with timing
4. **Composition**: 
   - Creates background from trend/theme
   - Overlays animated captions
   - Adds music and transitions
   - Exports as vertical MP4
5. **Metadata**: Generates title, hashtags, description

## 🛠️ Troubleshooting

### FFmpeg not found
Install FFmpeg:
- **Windows**: `choco install ffmpeg` (with Chocolatey)
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg`

### Backend won't start
```bash
# Check port 8000 is not in use
netstat -ano | findstr :8000

# Try different port
python -m uvicorn app:app --host 127.0.0.1 --port 8001
```

### Video generation fails
1. Check logs in terminal running `app:app`
2. Ensure `output/` directory exists and is writable
3. Verify all dependencies: `pip install -r requirements.txt`
4. Check free disk space (videos need ~500MB-1GB)

### Trend sources blocked
The system automatically falls back to RSS feeds if direct APIs are blocked.

## 📈 Next Steps / Future Enhancements

- [ ] YouTube/TikTok direct upload integration
- [ ] Advanced analytics dashboard
- [ ] Custom theme/branding templates
- [ ] Multi-queue concurrent video generation
- [ ] AI-powered thumbnail generation
- [ ] Automated hashtag research
- [ ] Schedule video generation
- [ ] A/B testing for hooks and CTAs

## 📝 License

This project is for educational and portfolio purposes.

## 🤝 Support

For issues or questions:
1. Check logs in running terminals
2. Verify all dependencies are installed
3. Ensure backend and frontend are running
4. Check that output/ directory exists

---

**Built with ❤️ using Python, FastAPI, MoviePy, Next.js, and AI**
