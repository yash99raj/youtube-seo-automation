"""
run_pipeline.py
================
Runs all 4 steps in sequence. This is what n8n calls on a schedule.

HOW TO RUN:
    python run_pipeline.py
"""

import subprocess
import sys
from datetime import datetime

STEPS = [
    ("scripts/fetch_youtube_data.py", "Fetching YouTube channel data..."),
    ("scripts/analyse.py",            "Analysing videos with pandas..."),
    ("scripts/generate_report.py",    "Generating AI report with Groq..."),
    ("scripts/visualize.py",          "Creating charts with matplotlib..."),
    ("scripts/generate_dashboard.py", "Building dynamic HTML dashboard..."),
]


def run_step(script, description):
    print(f"\n{'='*55}")
    print(f"  {description}")
    print(f"{'='*55}")
    result = subprocess.run([sys.executable, script])
    if result.returncode != 0:
        print(f"\nERROR: {script} failed. Stopping.")
        sys.exit(1)


def main():
    start = datetime.now()
    print(f"\nYouTube SEO Pipeline starting — {start.strftime('%Y-%m-%d %H:%M')}")

    for script, description in STEPS:
        run_step(script, description)

    elapsed = (datetime.now() - start).seconds
    print(f"\n✅ Done in {elapsed}s — report saved to output/seo_report.md")
    print(f"📊 Charts saved to output/seo_charts.png")


if __name__ == "__main__":
    main()