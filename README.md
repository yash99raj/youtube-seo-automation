# YouTube SEO Automation — AI-Powered Insight System

An end-to-end automation that fetches real YouTube channel data, analyses it for SEO patterns, and generates an AI-written report using Groq AI — running automatically every week via n8n.

---

## What This Does

```
n8n Scheduler (Every Monday 9am)
        ↓
fetch_youtube_data.py   → pulls last 50 videos from YouTube API
        ↓                  saves: output/seo_data.csv + seo_data.json
analyse.py              → finds keywords, CTR, impressions, ranking positions
        ↓                  saves: output/analysis_summary.json
generate_report.py      → sends findings to Groq AI
        ↓                  saves: output/seo_report.md
visualize.py            → creates matplotlib charts
        ↓                  saves: output/seo_charts.png
generate_dashboard.py   → builds interactive HTML dashboard
        ↓                  saves: output/seo_dashboard.html
```

---

## SEO Metrics Collected

| Assignment Metric | Our Implementation |
|---|---|
| Keywords | Video tags — actual SEO keywords creators use |
| Impressions | View count — how many people saw the video |
| Clicks | Likes + Comments — audience actions |
| CTR | Engagement Rate % — clicks / impressions × 100 |
| Ranking Position | View count rank (1 = highest) |

---

## Project Structure

```
youtube-seo-automation/
├── scripts/
│   ├── fetch_youtube_data.py    ← Step 1: YouTube API → CSV + JSON
│   ├── analyse.py               ← Step 2: pandas analysis → JSON
│   ├── generate_report.py       ← Step 3: Groq AI → Markdown report
│   ├── visualize.py             ← Step 4: matplotlib → PNG charts
│   └── generate_dashboard.py   ← Step 5: HTML dashboard
├── n8n/
│   └── workflow.json            ← Import into n8n to automate
├── output/                      ← All generated files appear here
│   ├── seo_data.csv
│   ├── seo_data.json
│   ├── analysis_summary.json
│   ├── seo_report.md
│   ├── seo_charts.png
│   └── seo_dashboard.html
├── server.py                    ← HTTP server — n8n trigger point
├── server.example.py            ← Template — copy and add your keys
├── run_pipeline.py              ← Runs all 5 steps in sequence
├── Dockerfile                   ← Docker container setup
├── docker-compose.yml           ← Run everything with one command
├── requirements.txt             ← Python dependencies
└── README.md
```

---

## Setup Option 1 — Docker (Recommended)

### Prerequisites
- Docker Desktop installed

### Steps

**1. Clone the repository:**
```bash
git clone https://github.com/your_username/youtube-seo-automation.git
cd youtube-seo-automation
```

**2. Copy server template and add your keys:**
```bash
cp server.example.py server.py
```
Open `server.py` and replace:
- `your_youtube_api_key_here` → your YouTube Data API v3 key
- `your_groq_api_key_here` → your Groq API key

Also update `docker-compose.yml`:
```yaml
environment:
  - YOUTUBE_API_KEY=your_actual_youtube_key
  - GROQ_API_KEY=your_actual_groq_key
```

**3. Run everything:**
```bash
docker-compose up -d
```

**4. Open n8n:**
```
http://localhost:5678
```
Import `n8n/workflow.json` → Activate workflow.

**5. Test manually:**
```bash
curl http://localhost:8000/run
```

---

## Setup Option 2 — Manual (Windows)

### Prerequisites
- Python 3.11+
- pip

### Steps

**1. Install dependencies:**
```bash
pip install -r requirements.txt
```

**2. Get API keys (both free):**

YouTube Data API v3:
1. Go to https://console.cloud.google.com/
2. Create project → Enable YouTube Data API v3
3. Create Credentials → API Key

Groq API:
1. Go to https://console.groq.com/keys
2. Create API Key

**3. Copy and configure server:**
```bash
cp server.example.py server.py
```
Add your actual keys in `server.py`

**4. Run pipeline manually:**
```bash
python run_pipeline.py
```

**5. Start server for n8n:**
```bash
python server.py
```

**6. Install and run n8n:**
```bash
npm install -g n8n
n8n start
```
Open http://localhost:5678 → Import `n8n/workflow.json`

---

## How to Get API Keys

### YouTube Data API v3 (Free)
1. Go to **https://console.cloud.google.com/**
2. Create new project
3. APIs & Services → Library → Search "YouTube Data API v3" → Enable
4. APIs & Services → Credentials → Create Credentials → API Key
5. Copy the key

### Groq API (Free — no credit card)
1. Go to **https://console.groq.com/keys**
2. Sign up → Create API Key
3. Copy the key

---

## Output Files

| File | Description |
|---|---|
| `seo_data.csv` | Raw YouTube data — 50 videos |
| `seo_data.json` | Same data in JSON format |
| `analysis_summary.json` | Structured SEO findings |
| `seo_report.md` | AI-generated SEO report |
| `seo_charts.png` | Matplotlib visualization |
| `seo_dashboard.html` | Interactive browser dashboard |

---

## Tools Used

| Task | Tool |
|---|---|
| Automation | n8n (Docker) |
| Data Source | YouTube Data API v3 |
| Data Analysis | Python + pandas |
| AI Summary | Groq AI (Llama 3.3 70B) — Free |
| Visualization | matplotlib + Chart.js |
| Dashboard | HTML + CSS + JavaScript |

---

## Demo

Channel analysed: **MrBeast** (UCX6OQ3DkcsbYNE6H8uQQuVA)

Sample output:
- 50 videos analysed
- 13.1B total impressions
- 312M total clicks
- 2.37% average CTR
- 10 hidden gem opportunities identified
- 3 specific SEO recommendations generated