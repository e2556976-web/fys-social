# -*- coding: utf-8 -*-
"""2026-W52（12/13–12/19）草稿：W51 的 10 篇都沒被核准、時間已過，原封挪到 W52 重新排期並修正過時字句。
status 一律 draft；W51 舊草稿改 cancelled（note 註明已挪到 W52）。"""
import json, os, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "queue", "posts.json")
q = json.load(open(Q, encoding="utf-8"))
by = {p["id"]: p for p in q}
PLAN = [  # 舊 id, 新 id, 發文時間
 ("2026W51-L01",  "2026W52-L01",  "2026-12-13T21:35:00+08:00"),
 ("2026W51-Y3",   "2026W52-Y3",   "2026-12-14T12:35:00+08:00"),
 ("2026W51-E02",  "2026W52-E02",  "2026-12-14T21:35:00+08:00"),
 ("2026W51-BTS01","2026W52-BTS01","2026-12-15T21:35:00+08:00"),
 ("2026W51-S01",  "2026W52-S01",  "2026-12-16T21:35:00+08:00"),
 ("2026W51-Y4",   "2026W52-Y4",   "2026-12-17T12:35:00+08:00"),
 ("2026W51-E03",  "2026W52-E03",  "2026-12-17T21:35:00+08:00"),
 ("2026W51-L02",  "2026W52-L02",  "2026-12-18T21:35:00+08:00"),
 ("2026W51-Y5",   "2026W52-Y5",   "2026-12-19T12:35:00+08:00"),
 ("2026W51-E04",  "2026W52-E04",  "2026-12-19T21:35:00+08:00"),
]
existing = {p["id"] for p in q}
for old, new, when in PLAN:
    if new in existing:
        continue
    p = copy.deepcopy(by[old])
    p.update(id=new, publish_at=when, status="draft")
    p.pop("results", None)
    q.append(p)
    if by[old]["status"] == "draft":
        by[old]["status"] = "cancelled"
        by[old]["note"] = f"未核准、時間已過，已挪到 {new}。" + by[old].get("note", "")
# 過時字句修正
n = {p["id"]: p for p in q}
b = n["2026W52-BTS01"]
b["text"] = b["text"].replace("昨天那三張《星夜》", "《審美圖鑑 01》那三張《星夜》")
n["2026W52-L01"]["note"] = "素材已完成（免費，沿用 W49 的 A4 兩張 GPT 圖）。若當初取消 A4 是因為內容本身，請直接刪掉這篇。"
n["2026W52-S01"]["note"] = ("卡住：需要公有領域真跡掃描（雲端仍連不到 Wikimedia，12/12 再測一次仍被擋，需在 Allen 電腦下載並記錄網址）"
                           "＋名畫故事模板（待辦 #5 未完成）。週三前沒有真跡就整篇再往後挪。腳本：prompts/2026-W51/S01_珍珠耳環少女_腳本.md")
for k in ("2026W52-E02", "2026W52-E03", "2026W52-E04"):
    n[k]["note"] = n[k]["note"].replace("待生成（付費，需同意）", "待生成（付費，需同意，見週報預算表）")
json.dump(q, open(Q, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("W52 草稿數：", sum(p["id"].startswith("2026W52") for p in q))
