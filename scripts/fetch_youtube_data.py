"""
STEP 1 — fetch_youtube_data.py
================================
Fetches real SEO-relevant data from YouTube Data API v3
for any public YouTube channel.

WHY YOUTUBE FOR SEO:
    YouTube is the world's 2nd largest search engine. Video titles,
    descriptions and tags ARE keywords. Views, likes, and comment
    counts are engagement signals — exactly like CTR and clicks in
    Google SEO. This gives us real, meaningful SEO data without
    needing to own a website.

METRICS WE COLLECT (maps to SEO equivalents):
    Video title       → keyword / search query
    View count        → impressions + clicks combined
    Like count        → engagement signal (like CTR)
    Comment count     → audience interaction signal
    Published date    → content freshness
    Video duration    → content depth signal

WHAT IT OUTPUTS:
    output/seo_data.csv    — raw video metrics
    output/seo_data.json   — same data in JSON (used by n8n)

HOW TO RUN:
    python scripts/fetch_youtube_data.py
"""

import json
import os
from datetime import datetime

import pandas as pd
from googleapiclient.discovery import build

# ─────────────────────────────────────────────────────
# SETTINGS — change CHANNEL_ID to any YouTube channel
# ─────────────────────────────────────────────────────

# HOW TO FIND A CHANNEL ID:
#   1. Go to the YouTube channel page
#   2. Click About → Share → Copy channel ID
#   OR go to: https://commentpicker.com/youtube-channel-id.php
#
# We're using the official Google Search Central YouTube channel
# — perfect for an SEO assignment since it's literally about SEO!
CHANNEL_ID  = "UCX6OQ3DkcsbYNE6H8uQQuVA"  # Google Search Central
MAX_VIDEOS  = 50                             # how many recent videos to fetch
OUTPUT_DIR  = "output"

# Your YouTube Data API key (free — set as environment variable)
# Get it at: https://console.cloud.google.com/
API_KEY = os.environ.get("YOUTUBE_API_KEY")


def build_service():
    """Connect to YouTube Data API using the API key."""
    if not API_KEY:
        raise EnvironmentError(
            "\nYOUTUBE_API_KEY not set.\n"
            "Get a free key at: https://console.cloud.google.com/\n"
            "Then run in your terminal:\n"
            "  Windows : set YOUTUBE_API_KEY=your_key_here\n"
            "  Mac/Linux: export YOUTUBE_API_KEY=your_key_here\n"
        )
    return build("youtube", "v3", developerKey=API_KEY)


def get_channel_info(service):
    """Fetch basic channel statistics."""
    response = service.channels().list(
        part="snippet,statistics",
        id=CHANNEL_ID
    ).execute()

    if not response.get("items"):
        raise ValueError(f"Channel not found: {CHANNEL_ID}")

    channel = response["items"][0]
    return {
        "channel_name":       channel["snippet"]["title"],
        "total_subscribers":  channel["statistics"].get("subscriberCount", "hidden"),
        "total_views":        channel["statistics"].get("viewCount", 0),
        "total_videos":       channel["statistics"].get("videoCount", 0),
    }


def get_video_ids(service):
    """Get the most recent video IDs from the channel."""
    video_ids = []
    next_page_token = None

    while len(video_ids) < MAX_VIDEOS:
        params = {
            "part":       "id",
            "channelId":  CHANNEL_ID,
            "maxResults": min(50, MAX_VIDEOS - len(video_ids)),
            "order":      "date",   # most recent first
            "type":       "video",
        }
        if next_page_token:
            params["pageToken"] = next_page_token

        response = service.search().list(**params).execute()

        for item in response.get("items", []):
            video_ids.append(item["id"]["videoId"])

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    return video_ids


def get_video_details(service, video_ids):
    """
    Fetch full stats for each video.
    YouTube API allows up to 50 IDs per request, so we batch them.
    """
    all_videos = []

    # Process in batches of 50
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]
        response = service.videos().list(
            part="snippet,statistics,contentDetails",
            id=",".join(batch)
        ).execute()

        for item in response.get("items", []):
            snippet    = item.get("snippet", {})
            stats      = item.get("statistics", {})
            content    = item.get("contentDetails", {})

            views    = int(stats.get("viewCount",    0))
            likes    = int(stats.get("likeCount",    0))
            comments = int(stats.get("commentCount", 0))

            # Engagement rate = (likes + comments) / views * 100
            # This is the YouTube equivalent of CTR
            engagement_rate = round((likes + comments) / views * 100, 2) if views > 0 else 0

            all_videos.append({
                "video_id":        item["id"],
                "title":           snippet.get("title", ""),
                "published_date":  snippet.get("publishedAt", "")[:10],
                "views":           views,
                "likes":           likes,
                "comments":        comments,
                "engagement_rate": engagement_rate,   # equivalent to CTR
                "duration":        content.get("duration", ""),
                "tags":            ", ".join(snippet.get("tags", [])),
                "url":             f"https://youtube.com/watch?v={item['id']}",
            })

    return all_videos


def save_outputs(channel_info, videos):
    """Save channel info and video data to CSV and JSON."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = pd.DataFrame(videos)
    df.to_csv(f"{OUTPUT_DIR}/seo_data.csv", index=False)

    output = {
        "fetched_at":    datetime.now().strftime("%Y-%m-%d %H:%M"),
        "channel_info":  channel_info,
        "videos":        videos,
    }
    with open(f"{OUTPUT_DIR}/seo_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(videos)} videos → {OUTPUT_DIR}/seo_data.csv + seo_data.json")
    return df


def main():
    print("Connecting to YouTube Data API...")
    service = build_service()

    print("Fetching channel info...")
    channel_info = get_channel_info(service)
    print(f"Channel: {channel_info['channel_name']}")
    print(f"Subscribers: {channel_info['total_subscribers']}")

    print(f"Fetching last {MAX_VIDEOS} videos...")
    video_ids = get_video_ids(service)

    print("Fetching video details and stats...")
    videos = get_video_details(service, video_ids)

    df = save_outputs(channel_info, videos)

    print("\nTop 5 videos by views:")
    top = df.sort_values("views", ascending=False).head(5)
    for _, row in top.iterrows():
        print(f"  {row['views']:>10,} views | {row['title'][:60]}")


if __name__ == "__main__":
    main()
