"""每 15 分鐘執行：把「已核准」且時間已到的貼文發出去，結果寫回佇列檔。

只發 status == "approved" 的貼文。草稿（draft）永遠不會被發出。
"""
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import meta_api  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue" / "posts.json"
TPE = ZoneInfo("Asia/Taipei")
RAW_BASE = "https://raw.githubusercontent.com/{repo}/main/"


def to_url(path: str, repo: str) -> str:
    return path if path.startswith("http") else RAW_BASE.format(repo=repo) + path.lstrip("/")


def image_urls(post: dict, repo: str) -> list[str]:
    urls = []
    for img in post.get("images", []):
        urls.append(img if img.startswith("http") else RAW_BASE.format(repo=repo) + img.lstrip("/"))
    return urls


def main():
    import os
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    dry_run = os.environ.get("DRY_RUN") == "1"
    posts = json.loads(QUEUE.read_text(encoding="utf-8"))
    now = datetime.now(TPE)
    changed = False

    for p in posts:
        if p.get("status") != "approved":
            continue
        when = datetime.fromisoformat(p["publish_at"])
        if when.tzinfo is None:
            when = when.replace(tzinfo=TPE)
        if when > now:
            continue
        results = p.setdefault("results", {})
        for platform in p["platforms"]:
            if results.get(platform, {}).get("id"):
                continue  # 這個平台已經發過
            try:
                imgs = image_urls(p, repo)
                ai = p.get("made_with_ai", True)
                if dry_run:
                    media_id = "DRY_RUN"
                elif platform == "threads" and p.get("video"):
                    media_id = meta_api.threads_publish_video(p["account"], p["text"], to_url(p["video"], repo), ai)
                    if p.get("reply"):
                        try:
                            time.sleep(5)
                            meta_api.threads_publish(p["account"], p["reply"], [], ai, reply_to_id=media_id)
                        except Exception as e:
                            print(f"[第二則失敗] {p['id']}: {e}")
                elif platform == "threads":
                    media_id = meta_api.threads_publish(p["account"], p["text"], imgs, ai)
                    if p.get("reply"):  # 第二則：串在第一則底下；失敗也不重發主貼文
                        try:
                            time.sleep(5)
                            meta_api.threads_publish(p["account"], p["reply"], [], ai, reply_to_id=media_id)
                        except Exception as e:
                            print(f"[第二則失敗] {p['id']}: {e}")
                elif platform == "instagram" and p.get("video"):
                    cover = p.get("ig_cover")
                    media_id = meta_api.ig_publish_reel(p["account"], p.get("ig_caption") or p["text"],
                                                        to_url(p["video"], repo), ai,
                                                        to_url(cover, repo) if cover else None)
                    if p.get("ig_comment"):
                        try:
                            time.sleep(5)
                            meta_api.ig_comment(p["account"], media_id, p["ig_comment"])
                        except Exception as e:
                            print(f"[留言失敗] {p['id']}: {e}")
                elif platform == "instagram":
                    ig_imgs = image_urls({"images": p.get("ig_images") or p.get("images", [])}, repo)  # IG 只收 JPEG、比例 4:5～1.91:1
                    media_id = meta_api.ig_publish(p["account"], p.get("ig_caption") or p["text"], ig_imgs, ai)
                    if p.get("ig_comment"):  # IG 沒有串文，用第一則留言代替；失敗也不重發主貼文
                        try:
                            time.sleep(5)
                            meta_api.ig_comment(p["account"], media_id, p["ig_comment"])
                        except Exception as e:
                            print(f"[留言失敗] {p['id']}: {e}")
                else:
                    raise RuntimeError(f"未知平台 {platform}")
                results[platform] = {"id": media_id,
                                     "published_at": datetime.now(timezone.utc).isoformat()}
                print(f"[成功] {p['id']} → {platform} ({media_id})")
            except Exception as e:  # 單篇失敗不影響其他篇
                results[platform] = {"error": str(e)[:500],
                                     "failed_at": datetime.now(timezone.utc).isoformat()}
                print(f"[失敗] {p['id']} → {platform}: {e}")
                traceback.print_exc()
            changed = True
        if all(results.get(pf, {}).get("id") for pf in p["platforms"]):
            p["status"] = "published"
        elif any(results.get(pf, {}).get("error") for pf in p["platforms"]):
            p["status"] = "failed"

    if changed:
        QUEUE.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
