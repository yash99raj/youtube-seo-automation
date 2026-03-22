"""
visualize.py — Real data se charts banata hai
"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import os

INPUT_CSV  = "output/seo_data.csv"
OUTPUT_DIR = "output"

def main():
    df = pd.read_csv(INPUT_CSV)
    df = df.sort_values("views", ascending=False).head(10)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor('#0a0a0f')

    # Chart 1 — Top 10 Videos by Views
    colors = ['#4ade80' if e >= 2.45 else '#ff3c3c' 
              for e in df['engagement_rate']]
    axes[0].barh(
        [t[:35]+'...' if len(t)>35 else t for t in df['title']][::-1],
        df['views'][::-1] / 1e6,
        color=colors[::-1]
    )
    axes[0].set_facecolor('#13131c')
    axes[0].tick_params(colors='white', labelsize=8)
    axes[0].set_xlabel('Views (Millions)', color='white')
    axes[0].set_title('Top 10 Videos by Views\n🟢 Good Engagement  🔴 Low Engagement',
                      color='white', fontsize=11)
    axes[0].spines['bottom'].set_color('#2a2a3a')
    axes[0].spines['left'].set_color('#2a2a3a')
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    # Chart 2 — Engagement Rate
    eng_colors = ['#4ade80' if e >= 2.45 else '#ff3c3c' 
                  for e in df['engagement_rate']]
    axes[1].bar(range(len(df)), df['engagement_rate'], color=eng_colors)
    axes[1].axhline(y=2.45, color='#fbbf24', linestyle='--',
                    linewidth=1.5, label='Channel Avg 2.45%')
    axes[1].set_facecolor('#13131c')
    axes[1].tick_params(colors='white')
    axes[1].set_xticks(range(len(df)))
    axes[1].set_xticklabels(
        [f"V{i+1}" for i in range(len(df))],
        color='white', fontsize=9
    )
    axes[1].set_ylabel('Engagement Rate %', color='white')
    axes[1].set_title('Engagement Rate — Top 10 Videos',
                      color='white', fontsize=11)
    axes[1].legend(facecolor='#13131c', labelcolor='white')
    axes[1].spines['bottom'].set_color('#2a2a3a')
    axes[1].spines['left'].set_color('#2a2a3a')
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    plt.tight_layout(pad=3)
    out_path = f"{OUTPUT_DIR}/seo_charts.png"
    plt.savefig(out_path, dpi=150, bbox_inches='tight',
                facecolor='#0a0a0f')
    plt.close()
    print(f"Charts saved → {out_path}")

if __name__ == "__main__":
    main()