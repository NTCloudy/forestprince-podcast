"""Build docs/feed.xml and docs/index.html from episodes.json (MP3s hosted on GitHub Release)."""
import json, os, subprocess, html

BASE = "https://ntcloudy.github.io/forestprince-podcast"
AUDIO = "https://github.com/NTCloudy/forestprince-podcast/releases/download/audio"
EMAIL = os.environ.get("PODCAST_EMAIL", "robinhood126936@gmail.com")
eps = sorted(json.load(open("episodes.json", encoding="utf-8")), key=lambda e: (e["season"], e["n"]))
UPLOADED = json.load(open("uploaded.json", encoding="utf-8")) if os.path.exists("uploaded.json") else {}
desc = (
    "《深林之劍，王座之誓》有聲書。暮霧深林裡的孤身劍士路西恩，救下家破人亡、孤身逃亡的落難貴族千金希爾薇亞。"
    "從雪林木屋相依為命，到鐵面副帥並肩收復西境、朝堂儲君試煉與盛大加冕。"
    "中世紀王國劍術 × 並肩復仇與成長 × 慢熱純情戀愛。"
)
items = []
for e in eps:
    f = f"docs/audio/{e['file']}"
    if not os.path.exists(f) or UPLOADED.get(e['file']) != os.path.getmtime(f):
        continue
    size = os.path.getsize(f)
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
        capture_output=True, text=True,
    ).stdout.strip()
    if not out:
        print("skip unreadable", f)
        continue
    dur = float(out)
    e["duration"] = int(dur)
    items.append(f"""    <item>
      <title>{html.escape(e['title'])}</title>
      <description>{html.escape(e.get('summary', e['title']))}</description>
      <enclosure url="{AUDIO}/{e['file']}" length="{size}" type="audio/mpeg"/>
      <guid isPermaLink="false">forestprince-{e['file']}</guid>
      <pubDate>{e['pub']}</pubDate>
      <itunes:duration>{int(dur)}</itunes:duration>
      <itunes:episode>{e['n']}</itunes:episode>
      <itunes:season>{e['season']}</itunes:season>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>false</itunes:explicit>
      <itunes:image href="{BASE}/img/{e.get('img', 'cover.jpg')}"/>
    </item>""")

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>深林之劍，王座之誓｜有聲書</title>
    <link>{BASE}/</link>
    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>zh-tw</language>
    <description>{html.escape(desc)}</description>
    <itunes:author>NTCloudy</itunes:author>
    <itunes:owner><itunes:name>NTCloudy</itunes:name><itunes:email>{EMAIL}</itunes:email></itunes:owner>
    <itunes:image href="{BASE}/img/cover.jpg"/>
    <itunes:category text="Fiction"/>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>serial</itunes:type>
{chr(10).join(items)}
  </channel>
</rss>
"""
open("docs/feed.xml", "w", encoding="utf-8").write(feed)
rows = "".join(
    f"<li><b>{html.escape(e['title'])}</b><br><audio controls preload='none' src='{AUDIO}/{e['file']}'></audio></li>"
    for e in eps if 'duration' in e
)
open("docs/index.html", "w", encoding="utf-8").write(
    f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>深林之劍，王座之誓｜有聲書</title><style>body{{font-family:sans-serif;max-width:720px;margin:auto;padding:16px;background:#111;color:#eee}}img{{width:100%;max-width:360px}}li{{margin:14px 0}}audio{{width:100%}}a{{color:#f66}}</style>
<img src="img/cover.jpg"><h1>深林之劍，王座之誓｜有聲書</h1><p>{html.escape(desc)}</p><p>RSS：<a href="feed.xml">{BASE}/feed.xml</a></p><ol>{rows}</ol>"""
)
json.dump(eps, open("episodes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("episodes", len(items))
