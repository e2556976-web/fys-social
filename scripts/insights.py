"""每天執行一次：抓已發布貼文的成效數字，寫進 data/insights.csv（每天一行快照）。"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import meta_api  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue" / "posts.json"
OUT = ROOT / "data" / "insights.csv"
FIELDS = ["date", "post_id", "account", "platform", "pillar", "media_id",
          "views", "reach", "likes", "replies", "comments", "reposts", "quotes", "shares", "saved"]


def main():
    posts = json.loads(QUEUE.read_text(encoding="utf-8"))
    today = datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat()
    new_file = not OUT.exists()
    rows = []
    for p in posts:
        for platform, res in p.get("results", {}).items():
            mid = res.get("id")
            if not mid or mid == "DRY_RUN":
                continue
            try:
                m = (meta_api.threads_insights if platform == "threads" else meta_api.ig_insights)(p["account"], mid)
            except Exception as e:
                print(f"[略過] {p['id']} {platform}: {e}")
                continue
            row = {"date": today, "post_id": p["id"], "account": p["account"], "platform": platform,
                   "pillar": p.get("pillar", ""), "media_id": mid}
            row.update({k: m.get(k, "") for k in FIELDS if k in m})
            rows.append(row)
    if not rows:
        print("沒有可抓的數據")
        return
    with OUT.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        w.writerows(rows)
    print(f"寫入 {len(rows)} 筆")


if __name__ == "__main__":
    main()
