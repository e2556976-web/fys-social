# -*- coding: utf-8 -*-
"""產生週預覽 HTML（圖片內嵌），用法：python make_preview.py 2026W51 輸出.html"""
import json, os, sys, base64, io, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
prefix, out = sys.argv[1], sys.argv[2]
posts = [p for p in json.load(open(os.path.join(ROOT, "queue/posts.json"), encoding="utf-8")) if p["id"].startswith(prefix)]
posts.sort(key=lambda p: p["publish_at"])
WD = "日一二三四五六"

def img64(path):
    im = Image.open(os.path.join(ROOT, path)).convert("RGB"); im.thumbnail((420, 540))
    b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

cards = []
for p in posts:
    from datetime import datetime
    t = datetime.fromisoformat(p["publish_at"])
    when = f"{t.month}/{t.day}（{WD[(t.weekday()+1)%7]}）{t:%H:%M}"
    imgs = p.get("ig_images") or p.get("images") or []
    if imgs:
        media = "".join(f'<img src="{img64(i)}">' for i in imgs)
    else:
        media = '<div class="ph">素材待製作／待生成</div>'
    reply = p.get("reply") or []
    if isinstance(reply, str): reply = [reply]
    rep = "".join(f'<details><summary>串文 {i+1}</summary><pre>{html.escape(r)}</pre></details>' for i, r in enumerate(reply))
    ready = bool(imgs)
    cards.append(f'''<section class="card">
<div class="meta"><b>{when}</b><span class="acc {p["account"]}">{"Allen" if p["account"]=="allen" else "Yuki"}</span>
<span class="pill">{html.escape(p["pillar"])}</span><span class="st {"ok" if ready else "wait"}">{"素材完成" if ready else "待素材"}</span>
<span class="id">{p["id"]}・{"＋".join(x.capitalize() for x in p["platforms"])}・AI標籤 {"是" if p.get("made_with_ai") else "否"}</span></div>
<div class="media">{media}</div>
<pre class="txt">{html.escape(p["text"])}</pre>{rep}
<p class="note">{html.escape(p.get("note",""))}</p></section>''')

doc = f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>W51 貼文預覽</title><style>
:root{{--bg:#111113;--fg:#ece9e2;--dim:#9a968e;--line:#2c2b29;--gold:#d6b26e}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:"Noto Sans TC","PingFang TC",sans-serif;padding:16px}}
h1{{font-size:22px;margin:8px 0 4px}} .sub{{color:var(--dim);font-size:14px;margin-bottom:16px}}
.card{{border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 auto 16px;max-width:760px}}
.meta{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}}
.acc{{padding:2px 8px;border-radius:99px;background:#2a3b55}} .acc.yuki{{background:#55304a}}
.pill{{color:var(--gold)}} .st{{padding:2px 8px;border-radius:99px;font-size:12px}} .ok{{background:#1f4a32}} .wait{{background:#5a4417}}
.id{{color:var(--dim);font-size:12px;width:100%}}
.media{{display:flex;gap:8px;overflow-x:auto;margin:10px 0}} .media img{{height:260px;border-radius:6px}}
.ph{{height:120px;flex:1;display:flex;align-items:center;justify-content:center;border:1px dashed #5a4417;border-radius:6px;color:var(--dim)}}
pre{{white-space:pre-wrap;font-family:inherit;margin:6px 0;line-height:1.6}} .txt{{font-size:15px}}
details{{color:var(--dim);font-size:13px}} .note{{color:var(--dim);font-size:13px;border-top:1px solid var(--line);padding-top:8px}}
</style></head><body><h1>F.Y.Studio｜2026-W51 貼文預覽（12/6–12/12）</h1>
<div class="sub">全部為草稿（draft），核准前不會發出。圖片為 IG 版本。</div>{"".join(cards)}</body></html>'''
open(out, "w", encoding="utf-8").write(doc)
print(out, os.path.getsize(out))
