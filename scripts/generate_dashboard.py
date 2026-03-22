"""
generate_dashboard.py
======================
Real seo_data.csv + seo_report.md padhta hai aur
ek fully interactive HTML dashboard banata hai.

Har baar pipeline run hone ke baad yeh script
latest data ke saath dashboard update karta hai.
"""

import pandas as pd
import json
import os
from datetime import datetime

INPUT_CSV    = "output/seo_data.csv"
INPUT_REPORT = "output/seo_report.md"
OUTPUT_HTML  = "output/seo_dashboard.html"


def load_data():
    df = pd.read_csv(INPUT_CSV)
    df = df.sort_values("views", ascending=False)

    with open(INPUT_REPORT, encoding="utf-8") as f:
        report_md = f.read()

    return df, report_md


def md_to_html(md):
    """Simple markdown to HTML converter."""
    lines = md.split("\n")
    html = []
    in_table = False
    in_ul = False

    for line in lines:
        # Tables
        if line.startswith("|"):
            if not in_table:
                html.append("<table>")
                in_table = True
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if all(set(c.replace("-","").replace(" ","")) == set() or c.strip().replace("-","") == "" for c in cells):
                html.append("<tbody>")
                continue
            tag = "th" if not any("<td>" in h for h in html[-3:]) and in_table else "td"
            row = "".join(f"<{tag}>{c}</{tag}>" for c in cells)
            html.append(f"<tr>{row}</tr>")
            continue
        else:
            if in_table:
                html.append("</tbody></table>")
                in_table = False

        # Lists
        if line.startswith("* ") or line.startswith("- "):
            if not in_ul:
                html.append("<ul>")
                in_ul = True
            content = line[2:]
            content = content.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
            html.append(f"<li>{content}</li>")
            continue
        else:
            if in_ul:
                html.append("</ul>")
                in_ul = False

        # Headings
        if line.startswith("# "):
            html.append(f"<h1>{line[2:]}</h1>")
        elif line.startswith("## "):
            html.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith("### "):
            html.append(f"<h3>{line[4:]}</h3>")
        elif line.startswith("**Generated"):
            html.append(f"<div class='report-meta'>{line.replace('**','')}</div>")
        elif line.strip() == "":
            html.append("<br>")
        else:
            line = line.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
            html.append(f"<p>{line}</p>")

    return "\n".join(html)


def generate_html(df, report_md):
    avg_eng = round(df["engagement_rate"].mean(), 2)
    top10   = df.head(10)
    gems    = df[df["engagement_rate"] > avg_eng].head(5)
    weak    = df[df["engagement_rate"] < avg_eng].head(5)

    # JSON data for charts
    top10_titles = json.dumps([t[:40]+"..." if len(t)>40 else t for t in top10["title"].tolist()])
    top10_views  = json.dumps((top10["views"] / 1e6).round(1).tolist())
    top10_eng    = json.dumps(top10["engagement_rate"].tolist())
    top10_colors = json.dumps(['#4ade80' if e >= avg_eng else '#ff3c3c' for e in top10["engagement_rate"].tolist()])

    scatter_data = json.dumps([
        {"x": round(row["views"]/1e6, 1),
         "y": round(row["engagement_rate"], 2),
         "title": row["title"][:40],
         "color": "#4ade80" if row["engagement_rate"] >= avg_eng else "#ff3c3c"}
        for _, row in df.iterrows()
    ])

    report_html = md_to_html(report_md)
    generated   = datetime.now().strftime("%B %d, %Y — %H:%M")

    # Gems table rows
    gems_rows = ""
    for i, (_, row) in enumerate(gems.iterrows()):
        diff = round(row["engagement_rate"] - avg_eng, 2)
        gems_rows += f"""
        <tr>
            <td class="rank">{i+1}</td>
            <td class="video-title">{row['title']}<small>{row['published_date']}</small></td>
            <td class="num">{round(row['views']/1e6, 1)}M</td>
            <td class="num" style="color:#4ade80">{row['engagement_rate']}%</td>
            <td><span class="pill green">+{diff}%</span></td>
        </tr>"""

    # Weak table rows
    weak_rows = ""
    for i, (_, row) in enumerate(weak.iterrows()):
        diff = round(row["engagement_rate"] - avg_eng, 2)
        weak_rows += f"""
        <tr>
            <td class="rank">{i+1}</td>
            <td class="video-title">{row['title']}<small>{row['published_date']}</small></td>
            <td class="num">{round(row['views']/1e6, 1)}M</td>
            <td class="num" style="color:#ff3c3c">{row['engagement_rate']}%</td>
            <td><span class="pill red">{diff}%</span></td>
        </tr>"""

    # Top10 table rows
    top10_rows = ""
    for i, (_, row) in enumerate(top10.iterrows()):
        status = '<span class="pill green">Strong</span>' if row["engagement_rate"] >= avg_eng else '<span class="pill red">Weak</span>'
        top10_rows += f"""
        <tr>
            <td class="rank">{i+1}</td>
            <td class="video-title">{row['title']}<small>{row['published_date']}</small></td>
            <td class="num">{round(row['views']/1e6, 1)}M</td>
            <td class="num">{row['engagement_rate']}%</td>
            <td>{status}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>YouTube SEO Dashboard — Live Data</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet"/>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root {{
    --bg:#0a0a0f; --bg2:#111118; --bg3:#1a1a24; --card:#13131c;
    --border:#2a2a3a; --accent:#ff3c3c; --accent2:#ff8c42;
    --accent3:#4ade80; --accent4:#60a5fa; --text:#f0f0f8;
    --muted:#6b6b85; --gold:#fbbf24;
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:var(--bg); color:var(--text); font-family:'DM Sans',sans-serif; }}
  body::before {{
    content:''; position:fixed; inset:0;
    background-image: linear-gradient(rgba(255,60,60,0.03) 1px,transparent 1px),
                      linear-gradient(90deg,rgba(255,60,60,0.03) 1px,transparent 1px);
    background-size:40px 40px; pointer-events:none; z-index:0;
  }}
  .container {{ max-width:1200px; margin:0 auto; padding:0 24px; position:relative; z-index:1; }}
  header {{ padding:40px 0 32px; border-bottom:1px solid var(--border); margin-bottom:32px; }}
  .header-inner {{ display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:16px; }}
  .logo {{ display:flex; align-items:center; gap:14px; }}
  .logo-icon {{ width:48px; height:48px; background:var(--accent); border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:22px; box-shadow:0 0 30px rgba(255,60,60,0.4); }}
  h1 {{ font-family:'Syne',sans-serif; font-size:26px; font-weight:800; }}
  h1 span {{ color:var(--accent); }}
  .subtitle {{ color:var(--muted); font-size:12px; margin-top:3px; font-family:'DM Mono',monospace; }}
  .live-badge {{ background:rgba(74,222,128,0.12); border:1px solid rgba(74,222,128,0.3); color:var(--accent3); padding:6px 14px; border-radius:20px; font-size:12px; font-family:'DM Mono',monospace; }}
  .tabs {{ display:flex; gap:4px; margin-bottom:28px; background:var(--card); padding:5px; border-radius:12px; border:1px solid var(--border); width:fit-content; }}
  .tab {{ padding:8px 18px; border-radius:8px; border:none; background:transparent; color:var(--muted); font-family:'DM Sans',sans-serif; font-size:13px; cursor:pointer; transition:all 0.2s; }}
  .tab.active {{ background:var(--accent); color:white; }}
  .tab:hover:not(.active) {{ color:var(--text); background:var(--bg3); }}
  .section {{ display:none; }}
  .section.active {{ display:block; }}
  .stats-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; margin-bottom:28px; }}
  .stat-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:22px; transition:transform 0.2s; }}
  .stat-card:hover {{ transform:translateY(-2px); }}
  .stat-label {{ font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:1px; font-family:'DM Mono',monospace; }}
  .stat-value {{ font-family:'Syne',sans-serif; font-size:30px; font-weight:800; margin:8px 0 4px; }}
  .stat-sub {{ font-size:11px; color:var(--muted); }}
  .chart-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:28px; }}
  .chart-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:24px; }}
  .chart-card.full {{ grid-column:1/-1; }}
  .chart-title {{ font-family:'Syne',sans-serif; font-size:15px; font-weight:700; margin-bottom:4px; }}
  .chart-desc {{ font-size:11px; color:var(--muted); margin-bottom:16px; }}
  .chart-wrap {{ position:relative; height:280px; }}
  .chart-wrap.tall {{ height:360px; }}
  .table-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; overflow:hidden; margin-bottom:24px; }}
  .table-header {{ padding:18px 22px; border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; }}
  .table-header h3 {{ font-family:'Syne',sans-serif; font-size:15px; font-weight:700; }}
  .table-header span {{ font-size:11px; color:var(--muted); font-family:'DM Mono',monospace; }}
  table {{ width:100%; border-collapse:collapse; }}
  thead th {{ padding:11px 18px; text-align:left; font-size:10px; text-transform:uppercase; letter-spacing:1px; color:var(--muted); font-family:'DM Mono',monospace; border-bottom:1px solid var(--border); background:var(--bg2); }}
  tbody tr {{ border-bottom:1px solid rgba(42,42,58,0.5); transition:background 0.15s; }}
  tbody tr:hover {{ background:var(--bg3); }}
  tbody tr:last-child {{ border-bottom:none; }}
  tbody td {{ padding:13px 18px; font-size:13px; }}
  .rank {{ font-family:'DM Mono',monospace; color:var(--muted); font-size:11px; }}
  .video-title {{ font-weight:500; max-width:320px; }}
  .video-title small {{ display:block; color:var(--muted); font-size:10px; margin-top:2px; font-family:'DM Mono',monospace; }}
  .num {{ font-family:'DM Mono',monospace; }}
  .pill {{ display:inline-block; padding:2px 10px; border-radius:20px; font-size:11px; font-family:'DM Mono',monospace; }}
  .pill.green {{ background:rgba(74,222,128,0.12); color:var(--accent3); border:1px solid rgba(74,222,128,0.2); }}
  .pill.red {{ background:rgba(255,60,60,0.12); color:var(--accent); border:1px solid rgba(255,60,60,0.2); }}
  .report-body {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:36px; line-height:1.8; }}
  .report-body h1 {{ font-family:'Syne',sans-serif; font-size:24px; font-weight:800; margin-bottom:6px; }}
  .report-body h2 {{ font-family:'Syne',sans-serif; font-size:17px; font-weight:700; margin:28px 0 10px; color:var(--accent); border-left:3px solid var(--accent); padding-left:10px; }}
  .report-body p {{ color:#c0c0d0; margin-bottom:12px; font-size:14px; }}
  .report-body ul {{ padding-left:20px; margin-bottom:12px; }}
  .report-body li {{ color:#c0c0d0; margin-bottom:6px; font-size:14px; }}
  .report-body strong {{ color:var(--text); }}
  .report-body table {{ margin:14px 0; font-size:12px; }}
  .report-body thead th {{ background:var(--bg3); }}
  .report-body tbody td {{ color:#c0c0d0; }}
  .report-meta {{ font-family:'DM Mono',monospace; font-size:11px; color:var(--muted); margin-bottom:24px; padding-bottom:16px; border-bottom:1px solid var(--border); }}
  .report-body br {{ display:none; }}
  @media(max-width:768px) {{ .chart-grid {{ grid-template-columns:1fr; }} .stats-grid {{ grid-template-columns:1fr 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="header-inner">
      <div class="logo">
        <div class="logo-icon">📊</div>
        <div>
          <h1>YouTube SEO <span>Dashboard</span></h1>
          <div class="subtitle">Live data · YouTube API v3 + Groq AI · Auto-updated · {generated}</div>
        </div>
      </div>
      <div class="live-badge">LIVE DATA · {len(df)} Videos Analysed</div>
    </div>
  </header>

  <div class="tabs">
    <button class="tab active" onclick="showTab('overview',this)">Overview</button>
    <button class="tab" onclick="showTab('charts',this)">Charts</button>
    <button class="tab" onclick="showTab('gems',this)">Hidden Gems</button>
    <button class="tab" onclick="showTab('report',this)">AI Report</button>
  </div>

  <!-- OVERVIEW -->
  <div class="section active" id="tab-overview">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">Total Views</div>
        <div class="stat-value" style="color:var(--accent)">{round(df['views'].sum()/1e9, 1)}B</div>
        <div class="stat-sub">{int(df['views'].sum()):,} total</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Videos Analysed</div>
        <div class="stat-value" style="color:var(--accent4)">{len(df)}</div>
        <div class="stat-sub">from YouTube API</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Avg Views/Video</div>
        <div class="stat-value" style="color:var(--accent3)">{round(df['views'].mean()/1e6, 0):.0f}M</div>
        <div class="stat-sub">{int(df['views'].mean()):,} average</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Avg Engagement</div>
        <div class="stat-value" style="color:var(--gold)">{avg_eng}%</div>
        <div class="stat-sub">likes + comments / views</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Hidden Gems</div>
        <div class="stat-value" style="color:var(--accent2)">{len(gems)}</div>
        <div class="stat-sub">above avg engagement</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Underperforming</div>
        <div class="stat-value" style="color:var(--accent)">{len(weak)}</div>
        <div class="stat-sub">below avg engagement</div>
      </div>
    </div>
    <div class="table-card">
      <div class="table-header">
        <h3>Top 10 Videos by Views</h3>
        <span>REAL YOUTUBE DATA</span>
      </div>
      <table>
        <thead><tr><th>#</th><th>Title</th><th>Views</th><th>Engagement</th><th>Status</th></tr></thead>
        <tbody>{top10_rows}</tbody>
      </table>
    </div>
  </div>

  <!-- CHARTS -->
  <div class="section" id="tab-charts">
    <div class="chart-grid">
      <div class="chart-card full">
        <div class="chart-title">Top 10 Videos by Views</div>
        <div class="chart-desc">Green = above channel average engagement | Red = below average</div>
        <div class="chart-wrap tall"><canvas id="viewsChart"></canvas></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Engagement Rate</div>
        <div class="chart-desc">Dashed line = channel average ({avg_eng}%)</div>
        <div class="chart-wrap"><canvas id="engChart"></canvas></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Views vs Engagement Scatter</div>
        <div class="chart-desc">Each dot = one video. Hover for details.</div>
        <div class="chart-wrap"><canvas id="scatterChart"></canvas></div>
      </div>
    </div>
  </div>

  <!-- GEMS -->
  <div class="section" id="tab-gems">
    <div class="table-card">
      <div class="table-header">
        <h3>Hidden Gems — High Engagement, Lower Views</h3>
        <span>OPPORTUNITY KEYWORDS</span>
      </div>
      <table>
        <thead><tr><th>#</th><th>Title</th><th>Views</th><th>Engagement</th><th>vs Avg</th></tr></thead>
        <tbody>{gems_rows}</tbody>
      </table>
    </div>
    <div class="table-card">
      <div class="table-header">
        <h3>Underperforming — High Views, Low Engagement</h3>
        <span>TITLE / CONTENT MISMATCH</span>
      </div>
      <table>
        <thead><tr><th>#</th><th>Title</th><th>Views</th><th>Engagement</th><th>vs Avg</th></tr></thead>
        <tbody>{weak_rows}</tbody>
      </table>
    </div>
  </div>

  <!-- REPORT -->
  <div class="section" id="tab-report">
    <div class="report-body">{report_html}</div>
  </div>
</div>

<script>
const AVG = {avg_eng};
const titles  = {top10_titles};
const views   = {top10_views};
const engs    = {top10_eng};
const colors  = {top10_colors};
const scatter = {scatter_data};

// Views chart
new Chart(document.getElementById('viewsChart'), {{
  type:'bar',
  data:{{ labels:titles, datasets:[{{ label:'Views (M)', data:views, backgroundColor:colors, borderRadius:6 }}] }},
  options:{{ responsive:true, maintainAspectRatio:false, indexAxis:'y',
    plugins:{{ legend:{{ display:false }}, tooltip:{{ callbacks:{{ label: c => ' '+c.raw+'M views' }} }} }},
    scales:{{ x:{{ ticks:{{ color:'#6b6b85', callback: v=>v+'M' }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }},
              y:{{ ticks:{{ color:'#6b6b85', font:{{ size:10 }} }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }} }}
  }}
}});

// Engagement chart
new Chart(document.getElementById('engChart'), {{
  type:'bar',
  data:{{ labels:titles.map((_,i)=>'V'+(i+1)),
    datasets:[
      {{ label:'Engagement %', data:engs, backgroundColor:colors, borderRadius:6 }},
      {{ label:'Channel Avg '+AVG+'%', data:titles.map(()=>AVG), type:'line',
         borderColor:'#fbbf24', borderDash:[5,5], pointRadius:0, borderWidth:2 }}
    ]
  }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{ labels:{{ color:'#6b6b85', font:{{ size:11 }} }} }} }},
    scales:{{ x:{{ ticks:{{ color:'#6b6b85' }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }},
              y:{{ ticks:{{ color:'#6b6b85', callback:v=>v+'%' }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }} }}
  }}
}});

// Scatter chart
new Chart(document.getElementById('scatterChart'), {{
  type:'scatter',
  data:{{ datasets:[{{ label:'Videos', data:scatter.map(d=>{{return{{x:d.x,y:d.y}}}}) ,
    backgroundColor:scatter.map(d=>d.color), pointRadius:7, pointHoverRadius:10 }}] }},
  options:{{ responsive:true, maintainAspectRatio:false,
    plugins:{{ legend:{{ display:false }},
      tooltip:{{ callbacks:{{ label: (c) => {{
        const d = scatter[c.dataIndex];
        return [d.title, d.x+'M views · '+d.y+'% engagement'];
      }} }} }}
    }},
    scales:{{ x:{{ title:{{ display:true, text:'Views (Millions)', color:'#6b6b85' }},
                  ticks:{{ color:'#6b6b85', callback:v=>v+'M' }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }},
              y:{{ title:{{ display:true, text:'Engagement Rate %', color:'#6b6b85' }},
                  ticks:{{ color:'#6b6b85', callback:v=>v+'%' }}, grid:{{ color:'rgba(42,42,58,0.5)' }} }} }}
  }}
}});

function showTab(name, btn) {{
  document.querySelectorAll('.section').forEach(s=>s.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  document.getElementById('tab-'+name).classList.add('active');
  btn.classList.add('active');
}}
</script>
</body>
</html>"""

    return html


def main():
    print("Loading real data...")
    df, report_md = load_data()

    print("Generating dynamic dashboard...")
    html = generate_html(df, report_md)

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Dashboard saved → {OUTPUT_HTML}")
    print(f"Open in browser: start {OUTPUT_HTML}")


if __name__ == "__main__":
    main()