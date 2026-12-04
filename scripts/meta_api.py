"""Threads 與 Instagram 官方介面的共用呼叫（只用標準函式庫）。"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

THREADS_BASE = "https://graph.threads.net/v1.0"
# IG 走「統一登入」：授權碼是系統用戶權杖（不會過期），要用 graph.facebook.com 加 IG 帳號編號
IG_BASE = "https://graph.facebook.com/v24.0"
IG_USER_IDS = {"allen": "17841450827211114", "yuki": "17841475936339742"}

ACCOUNTS = ("allen", "yuki")


def token(platform: str, account: str) -> str:
    key = f"{'THREADS' if platform == 'threads' else 'IG'}_TOKEN_{account.upper()}"
    value = os.environ.get(key, "").strip()
    if not value:
        raise RuntimeError(f"缺少 {key}（請到 GitHub 倉庫的 Secrets 設定）")
    return value


def _request(method: str, url: str, params: dict) -> dict:
    data = None
    if method == "GET":
        url = f"{url}?{urllib.parse.urlencode(params)}"
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"{method} {url.split('?')[0]} 失敗 {e.code}: {body}") from None


def get(url, params):
    return _request("GET", url, params)


def post(url, params):
    return _request("POST", url, params)


# ---------- Threads ----------

def threads_publish(account: str, text: str, images: list[str], made_with_ai: bool,
                    reply_to_id: str | None = None) -> str:
    tk = token("threads", account)
    base = f"{THREADS_BASE}/me/threads"
    if len(images) > 1:
        children = []
        for url in images:
            r = post(base, {"media_type": "IMAGE", "image_url": url,
                            "is_carousel_item": "true", "access_token": tk})
            children.append(r["id"])
        time.sleep(30)
        params = {"media_type": "CAROUSEL", "children": ",".join(children),
                  "text": text, "access_token": tk}
    elif len(images) == 1:
        params = {"media_type": "IMAGE", "image_url": images[0], "text": text, "access_token": tk}
    else:
        params = {"media_type": "TEXT", "text": text, "access_token": tk}
    if made_with_ai:
        params["is_made_with_ai"] = "true"
    if reply_to_id:
        params["reply_to_id"] = reply_to_id
    container = post(base, params)["id"]
    time.sleep(30 if images else 3)  # 官方建議圖片容器等約 30 秒再發布
    result = post(f"{THREADS_BASE}/me/threads_publish",
                  {"creation_id": container, "access_token": tk})
    return result["id"]


def threads_publish_video(account: str, text: str, video_url: str, made_with_ai: bool) -> str:
    """Threads 影片貼文：建立容器 → 等處理完成 → 發布。"""
    tk = token("threads", account)
    params = {"media_type": "VIDEO", "video_url": video_url, "text": text, "access_token": tk}
    if made_with_ai:
        params["is_made_with_ai"] = "true"
    container = post(f"{THREADS_BASE}/me/threads", params)["id"]
    for _ in range(40):
        st = get(f"{THREADS_BASE}/{container}", {"fields": "status,error_message", "access_token": tk})
        if st.get("status") == "FINISHED":
            break
        if st.get("status") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Threads 影片處理失敗：{st}")
        time.sleep(10)
    else:
        raise RuntimeError("Threads 影片處理逾時")
    return post(f"{THREADS_BASE}/me/threads_publish",
                {"creation_id": container, "access_token": tk})["id"]


def threads_insights(account: str, media_id: str) -> dict:
    tk = token("threads", account)
    r = get(f"{THREADS_BASE}/{media_id}/insights",
            {"metric": "views,likes,replies,reposts,quotes,shares", "access_token": tk})
    return {m["name"]: m["values"][0]["value"] for m in r.get("data", [])}


def threads_refresh(account: str) -> dict:
    return get("https://graph.threads.net/refresh_access_token",
               {"grant_type": "th_refresh_token", "access_token": token("threads", account)})


# ---------- Instagram ----------

def _ig_wait(container_id: str, tk: str, tries: int = 20):
    for _ in range(tries):
        status = get(f"{IG_BASE}/{container_id}", {"fields": "status_code", "access_token": tk})
        if status.get("status_code") == "FINISHED":
            return
        if status.get("status_code") == "ERROR":
            raise RuntimeError(f"IG 容器處理失敗：{status}")
        time.sleep(6)
    raise RuntimeError("IG 容器處理逾時")


def ig_publish(account: str, caption: str, images: list[str], made_with_ai: bool) -> str:
    if not images:
        raise RuntimeError("IG 不能發純文字貼文，至少要一張圖")
    tk = token("ig", account)
    base = f"{IG_BASE}/{IG_USER_IDS[account]}/media"
    if len(images) > 1:
        children = []
        for url in images:
            r = post(base, {"image_url": url, "is_carousel_item": "true", "access_token": tk})
            _ig_wait(r["id"], tk)
            children.append(r["id"])
        params = {"media_type": "CAROUSEL", "children": ",".join(children),
                  "caption": caption, "access_token": tk}
    else:
        params = {"image_url": images[0], "caption": caption, "access_token": tk}
    if made_with_ai:
        params["is_ai_generated"] = "true"
    container = post(base, params)["id"]
    _ig_wait(container, tk)
    result = post(f"{IG_BASE}/{IG_USER_IDS[account]}/media_publish", {"creation_id": container, "access_token": tk})
    return result["id"]


def ig_publish_reel(account: str, caption: str, video_url: str, made_with_ai: bool,
                    cover_url: str | None = None) -> str:
    """IG Reels（同時分享到動態）：影片要 9:16、MP4、H.264＋AAC。"""
    tk = token("ig", account)
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption,
              "share_to_feed": "true", "access_token": tk}
    if cover_url:
        params["cover_url"] = cover_url
    if made_with_ai:
        params["is_ai_generated"] = "true"
    container = post(f"{IG_BASE}/{IG_USER_IDS[account]}/media", params)["id"]
    _ig_wait(container, tk, tries=60)  # 影片處理較久，最多等約 6 分鐘
    return post(f"{IG_BASE}/{IG_USER_IDS[account]}/media_publish",
                {"creation_id": container, "access_token": tk})["id"]


def ig_comment(account: str, media_id: str, message: str) -> str:
    return post(f"{IG_BASE}/{media_id}/comments",
                {"message": message, "access_token": token("ig", account)})["id"]


def ig_insights(account: str, media_id: str) -> dict:
    tk = token("ig", account)
    r = get(f"{IG_BASE}/{media_id}/insights",
            {"metric": "reach,views,likes,comments,saved,shares", "access_token": tk})
    return {m["name"]: m["values"][0]["value"] for m in r.get("data", [])}


def ig_profile(account: str) -> dict:
    return get(f"{IG_BASE}/{IG_USER_IDS[account]}",
               {"fields": "username", "access_token": token("ig", account)})
