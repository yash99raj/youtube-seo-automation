import json
import os
from datetime import datetime
from openai import OpenAI

INPUT_JSON = "output/analysis_summary.json"
OUTPUT_DIR = "output"

def load_analysis():
    if not os.path.exists(INPUT_JSON):
        raise FileNotFoundError("Run analyse.py first.")
    with open(INPUT_JSON, encoding="utf-8") as f:
        return json.load(f)

def build_prompt(findings):
    overview       = findings.get("channel_overview", {})
    top_videos     = findings.get("top_videos_by_views", {}).get("data", [])
    weak_eng       = findings.get("high_views_low_engagement", {}).get("data", [])
    hidden_gems    = findings.get("hidden_gems", {}).get("data", [])
    recent         = findings.get("recent_videos", {}).get("data", [])
    title_patterns = findings.get("top_title_patterns", {}).get("data", [])
    channel_name   = overview.get("channel_name", "the channel")

    return f"""You are a YouTube SEO consultant writing a weekly performance report for "{channel_name}".

YouTube SEO context: video titles = keywords, views = traffic, engagement rate = CTR.

Data from last {overview.get('videos_analysed', 50)} videos:

CHANNEL OVERVIEW:
{json.dumps(overview, indent=2)}

TOP 10 VIDEOS BY VIEWS:
{json.dumps(top_videos[:10], indent=2)}

HIGH VIEWS LOW ENGAGEMENT:
{json.dumps(weak_eng[:5], indent=2)}

HIDDEN GEMS:
{json.dumps(hidden_gems[:5], indent=2)}

RECENT VIDEOS:
{json.dumps(recent, indent=2)}

Write a professional YouTube SEO report in Markdown with these sections:
# YouTube SEO Report — {channel_name}
**Generated:** {datetime.today().strftime("%B %d, %Y")}
**Videos analysed:** {overview.get('videos_analysed')}

## Executive Summary
## Key Findings
## Content Opportunities (Hidden Gems)
## Underperforming Content
## Top 3 SEO Recommendations
## Performance Summary Table (top 10 videos)

Be specific, use real numbers and actual video titles from the data."""

def call_grok(prompt):
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError("GROQ_API_KEY not set. Run: $env:GROQ_API_KEY='your_key'")

    from groq import Groq
    client = Groq(api_key=api_key)

    print("Sending data to Groq AI...")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a professional YouTube SEO consultant."},
            {"role": "user",   "content": prompt}
        ]
    )
    return response.choices[0].message.content

def save_report(report_text):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = f"{OUTPUT_DIR}/seo_report.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"Report saved → {out_path}")
    return out_path

def main():
    print("Loading analysis...")
    findings = load_analysis()
    prompt   = build_prompt(findings)
    report   = call_grok(prompt)
    save_report(report)
    print("\nOpen output/seo_report.md to read the full report.")

if __name__ == "__main__":
    main()