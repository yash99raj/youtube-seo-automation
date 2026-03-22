"""
STEP 2 — analyse.py
====================
Reads seo_data.csv and produces structured SEO findings.

SEO METRICS MAPPING:
    Video Title       → Primary Keyword (what people search for)
    Tags              → Keywords (actual SEO tags creator uses)
    Views             → Impressions (how many people saw the video)
    Likes + Comments  → Clicks (people who took action)
    Engagement Rate   → CTR (clicks / impressions × 100)
    View Count Rank   → Ranking Position (1 = highest ranked)

WHAT IT OUTPUTS:
    output/analysis_summary.json — structured findings sent to Groq AI
"""

import json
import os
from collections import Counter

import pandas as pd

INPUT_CSV  = "output/seo_data.csv"
INPUT_JSON = "output/seo_data.json"
OUTPUT_DIR = "output"


def load_data():
    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError("Run fetch_youtube_data.py first.")

    df = pd.read_csv(INPUT_CSV)

    # Fill empty tags
    df["tags"] = df["tags"].fillna("")

    # Calculate CTR equivalent = engagement rate
    df["ctr"] = df["engagement_rate"]

    # Calculate ranking position (1 = most views = rank 1)
    df["ranking_position"] = df["views"].rank(ascending=False).astype(int)

    # Calculate impressions equivalent = views
    df["impressions"] = df["views"]

    # Calculate clicks equivalent = likes + comments
    df["clicks"] = df["likes"] + df["comments"]

    print(f"Loaded {len(df)} videos.")

    with open(INPUT_JSON, encoding="utf-8") as f:
        raw = json.load(f)
    channel_info = raw.get("channel_info", {})

    return df, channel_info


def extract_keywords(df):
    """
    Extract top keywords from video tags.
    Tags are the actual SEO keywords creators use on YouTube.
    """
    all_tags = []
    for tags_str in df["tags"]:
        if tags_str and tags_str != "nan":
            tags = [t.strip().lower() for t in str(tags_str).split(",") if t.strip()]
            all_tags.extend(tags)

    # Count keyword frequency
    keyword_counts = Counter(all_tags)
    top_keywords = [
        {"keyword": kw, "frequency": count}
        for kw, count in keyword_counts.most_common(20)
        if len(kw) > 2  # skip very short tags
    ]

    return top_keywords


def analyse(df, channel_info):
    findings = {}

    # ── Overall channel stats ──────────────────────────────────────
    findings["channel_overview"] = {
        **channel_info,
        "videos_analysed":    len(df),
        "total_impressions":  int(df["impressions"].sum()),   # views = impressions
        "total_clicks":       int(df["clicks"].sum()),        # likes+comments = clicks
        "avg_ctr":            round(df["ctr"].mean(), 2),     # engagement rate = CTR
        "avg_ranking":        round(df["ranking_position"].mean(), 1),
        "total_views":        int(df["views"].sum()),
        "date_range":         f"{df['published_date'].min()} to {df['published_date'].max()}",
    }

    # ── Top Keywords from Tags ─────────────────────────────────────
    # These are ACTUAL keywords — tags creators add for YouTube SEO
    top_keywords = extract_keywords(df)
    findings["top_keywords"] = {
        "label": "Top Keywords (from video tags)",
        "why_it_matters": (
            "Video tags are the actual SEO keywords YouTube uses to "
            "categorise and rank content. High-frequency tags = proven "
            "keywords driving impressions on this channel."
        ),
        "data": top_keywords,
    }

    # ── Top 10 videos — like GSC 'top queries by clicks' ──────────
    top_by_clicks = (
        df.sort_values("clicks", ascending=False)
        .head(10)[["title", "clicks", "impressions", "ctr",
                   "ranking_position", "published_date", "tags"]]
        .to_dict(orient="records")
    )
    findings["top_videos_by_clicks"] = {
        "label": "Top 10 videos by clicks (likes + comments)",
        "why_it_matters": "These titles/keywords drive the most audience action — equivalent to top GSC queries by clicks.",
        "data": top_by_clicks,
    }

    # ── High impressions, low CTR — opportunity keywords ──────────
    # Same concept as GSC: lots of views but low engagement = title problem
    median_impressions = df["impressions"].median()
    median_ctr         = df["ctr"].median()

    opportunity = df[
        (df["impressions"] >= median_impressions) &
        (df["ctr"] <= median_ctr)
    ].sort_values("impressions", ascending=False).head(10)

    findings["high_impressions_low_ctr"] = {
        "label": "High impressions, low CTR (opportunity keywords)",
        "why_it_matters": (
            "These videos get many views (impressions) but low engagement (CTR). "
            "Title or content improvement could significantly boost performance — "
            "same as high-impression, low-CTR keywords in Google Search Console."
        ),
        "data": opportunity[["title", "impressions", "ctr",
                              "ranking_position", "tags"]].to_dict(orient="records"),
    }

    # ── Ranking positions — like GSC position data ─────────────────
    # Top ranked = positions 1-10, Near top = 11-20
    top_ranked = df[df["ranking_position"] <= 10].sort_values("ranking_position")
    near_top   = df[(df["ranking_position"] > 10) &
                    (df["ranking_position"] <= 20)].sort_values("ranking_position")

    findings["ranking_positions"] = {
        "label": "Video ranking positions (by view count)",
        "top_10_positions": top_ranked[["title", "ranking_position",
                                         "impressions", "ctr"]].to_dict(orient="records"),
        "positions_11_20":  near_top[["title", "ranking_position",
                                       "impressions", "ctr"]].to_dict(orient="records"),
        "why_it_matters": (
            "Ranking position shows which videos dominate the channel. "
            "Videos in positions 11-20 are near the top — small improvements "
            "could push them to top 10, increasing impressions significantly."
        ),
    }

    # ── Hidden gems — high CTR, lower impressions ─────────────────
    hidden_gems = df[
        (df["impressions"] < median_impressions) &
        (df["ctr"] > median_ctr)
    ].sort_values("ctr", ascending=False).head(10)

    findings["hidden_gems"] = {
        "label": "Hidden gems — high CTR, lower impressions",
        "why_it_matters": (
            "Great CTR but low impressions = strong content, weak keyword targeting. "
            "Improving title keywords could dramatically increase impressions."
        ),
        "data": hidden_gems[["title", "impressions", "ctr",
                              "ranking_position", "tags"]].to_dict(orient="records"),
    }

    # ── Recent videos performance ──────────────────────────────────
    recent = (
        df.sort_values("published_date", ascending=False)
        .head(10)[["title", "impressions", "ctr",
                   "ranking_position", "published_date"]]
        .to_dict(orient="records")
    )
    findings["recent_videos"] = {
        "label": "10 most recent videos",
        "why_it_matters": "Shows whether new content is gaining traction — like checking GSC for newly indexed pages.",
        "data": recent,
    }

    return findings


def save_and_print(findings):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = f"{OUTPUT_DIR}/analysis_summary.json"

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(findings, f, indent=2, ensure_ascii=False)

    print(f"Analysis saved → {out_path}")

    overview = findings["channel_overview"]
    print(f"""
SEO Metrics Summary:
  Videos analysed  : {overview['videos_analysed']}
  Total impressions: {overview['total_impressions']:,}
  Total clicks     : {overview['total_clicks']:,}
  Avg CTR          : {overview['avg_ctr']}%
  Avg ranking pos  : {overview['avg_ranking']}
""")

    keywords = findings["top_keywords"]["data"]
    if keywords:
        print(f"Top keywords found: {len(keywords)}")
        for kw in keywords[:5]:
            print(f"  → '{kw['keyword']}' — {kw['frequency']}x used")

    opp = findings["high_impressions_low_ctr"]["data"]
    if opp:
        print(f"\nHigh impressions, low CTR: {len(opp)} videos")
        for v in opp[:3]:
            print(f"  → '{v['title'][:50]}' — CTR: {v['ctr']}%")


def main():
    df, channel_info = load_data()
    findings = analyse(df, channel_info)
    save_and_print(findings)


if __name__ == "__main__":
    main()