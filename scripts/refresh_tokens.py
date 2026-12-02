"""每兩週執行：延長 Threads 兩組授權碼的效期（官方效期 60 天），並用 gh 寫回 Secrets。
IG 授權碼是系統用戶權杖，不會過期，不用延長。

需要倉庫 Secret「GH_PAT」（只限本倉庫、權限 Secrets: Read and write 的細粒度個人存取權杖）。
沒有 GH_PAT 時只檢查授權碼是否還能用，不會寫回。
"""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import meta_api  # noqa: E402


def main():
    can_write = bool(os.environ.get("GH_TOKEN"))
    failed = []
    for account in meta_api.ACCOUNTS:
        for platform, fn in (("threads", meta_api.threads_refresh),):
            name = f"{'THREADS' if platform == 'threads' else 'IG'}_TOKEN_{account.upper()}"
            try:
                new = fn(account)["access_token"]
            except Exception as e:
                print(f"[失敗] {name}: {e}")
                failed.append(name)
                continue
            if can_write:
                subprocess.run(["gh", "secret", "set", name, "--body", new], check=True)
                print(f"[已延長] {name}")
            else:
                print(f"[可用] {name}（未設定 GH_PAT，未寫回）")
    if failed:
        sys.exit(f"以下授權碼失效，需要重新產生：{', '.join(failed)}")


if __name__ == "__main__":
    main()
