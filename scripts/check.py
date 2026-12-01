"""檢查每組授權碼能不能用（只讀取帳號名稱，不發文）。沒設定的授權碼會略過。"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import meta_api  # noqa: E402

ok = True
for account in meta_api.ACCOUNTS:
    for platform, url in (("threads", f"{meta_api.THREADS_BASE}/me"), ("ig", f"{meta_api.IG_BASE}/me")):
        name = f"{'THREADS' if platform == 'threads' else 'IG'}_TOKEN_{account.upper()}"
        if not os.environ.get(name):
            print(f"[未設定] {name}")
            continue
        try:
            r = meta_api.get(url, {"fields": "username", "access_token": meta_api.token(platform, account)})
            print(f"[可用] {name} → @{r.get('username')}")
        except Exception as e:
            ok = False
            print(f"[失敗] {name}: {e}")
sys.exit(0 if ok else 1)
