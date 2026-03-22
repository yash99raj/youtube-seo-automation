# YouTube SEO Automation — AI-Powered Insight System

An end-to-end automation that fetches real YouTube channel data,
analyses it for SEO patterns, and generates an AI-written report
using Gemini — running automatically every week via n8n.

---

## What This Does

```
n8n Scheduler (Monday 9am)
        ↓
fetch_youtube_data.py   → pulls last 50 videos from YouTube API
        ↓                  saves: output/seo_data.csv + seo_data.json
analyse.py              → finds top videos, hidden gems, weak content
        ↓                  saves: output/analysis_summary.json
generate_report.py      → sends findings to Gemini AI
        ↓                  saves: output/seo_report.md
  seo_report.md         → final deliverable (auto-emailed via n8n)
```

---

## Data Source

**YouTube Data API v3**
- Channel: Google Search Central (YouTube's official SEO education channel)
- Metrics collected: Video title (keyword), Views, Likes, Comments,
  Engagement Rate, Published Date
- Engagement Rate = (likes + comments) / views × 100
  → YouTube equivalent of CTR in Google SEO

---

## Project Structure

```
yt-seo-automation/
├── scripts/
│   ├── fetch_youtube_data.py   ← Step 1: YouTube API → CSV + JSON
│   ├── analyse.py              ← Step 2: pandas analysis → JSON summary
│   └── generate_report.py      ← Step 3: Gemini AI → Markdown report
├── n8n/
│   └── workflow.json           ← import into n8n to automate
├── output/                     ← all generated files appear here
│   ├── seo_data.csv
│   ├── analysis_summary.json
│   └── seo_report.md
├── run_pipeline.py             ← runs all 3 steps in sequence
├── requirements.txt
└── README.md
```

---

## Setup (One-Time, ~10 Minutes)

### 1. Install Python packages

```bash
pip install -r requirements.txt
```

### 2. Get a YouTube Data API key (free)

1. Go to https://console.cloud.google.com/
2. Create a new project (name: `yt-seo-automation`)
3. Go to **APIs & Services → Library**
4. Search **"YouTube Data API v3"** → Enable it
5. Go to **APIs & Services → Credentials**
6. Click **Create Credentials → API Key**
7. Copy the key

Set it as an environment variable:

```bash
# Windows
set YOUTUBE_API_KEY=your_key_here

# Mac / Linux
export YOUTUBE_API_KEY=your_key_here
```

### 3. Get a Gemini API key (free)

1. Go to https://aistudio.google.com/app/apikey
2. Click **Create API Key** → copy it

```bash
# Windows
set GEMINI_API_KEY=your_key_here
```

---

## Run It

```bash
python run_pipeline.py
```

Takes about 30 seconds. Output report: `output/seo_report.md`

---

## Automate with n8n

```bash
# Install Node.js first from https://nodejs.org/
npm install -g n8n
n8n start
```

1. Open http://localhost:5678
2. Workflows → Import → select `n8n/workflow.json`
3. Update the file path in "Run Python Pipeline" node to your actual path
4. Activate — runs every Monday at 9am automatically

---

## Report Contents

The generated `seo_report.md` includes:
- Executive summary of channel SEO health
- Top performing videos with keyword pattern analysis
- Hidden gems — high engagement videos with weak titles (rewrite suggestions)
- Underperforming videos — high views but low engagement (content-title mismatch)
- 3 specific, actionable SEO recommendations with estimated impact
- Full performance summary table