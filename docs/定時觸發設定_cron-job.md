# 定時觸發設定（cron-job.org）

GitHub 自己的定時器常常會晚跑或漏跑（12/3～12/5 原本該跑 200 次左右，實際只跑了 3 次）。
解法是請 cron-job.org 這個免費的「鬧鐘服務」每 15 分鐘去敲一次 GitHub 的門，叫它馬上檢查要不要發文。
GitHub 原本的定時器留著當備援，兩個同時存在也不會重複發文（同一時間只會有一個在跑，發過的貼文也會被跳過）。

全部大約 5～10 分鐘。**權杖只會出現在你自己的瀏覽器裡，不用貼給 Claude。**

---

## 第 1 步：建立 GitHub 權杖（只給「觸發排程」的權限）

1. 打開 <https://github.com/settings/personal-access-tokens/new>（GitHub → 右上頭像 → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token）。
2. 照下面填：
   | 欄位 | 填什麼 |
   |---|---|
   | Token name | `cron-job 觸發排程` |
   | Expiration | 選最長的（例如 1 年），記下到期日 |
   | Repository access | **Only select repositories** → 只勾 `fys-social` |
   | Permissions → Repository permissions → **Actions** | **Read and write** |
   | 其他權限 | 全部不要動（Metadata 會自動變成唯讀，正常） |
3. 按 **Generate token**，把 `github_pat_` 開頭的那串複製起來（只會顯示一次）。

> 這把鑰匙只能「按下排程按鈕」，不能改程式、不能看授權碼，就算外流損害也很小。

---

## 第 2 步：註冊 cron-job.org

1. 打開 <https://console.cron-job.org/signup> 註冊、收信驗證後登入。
2. 右上角個人設定把時區設成 **Asia/Taipei**（第 4 步的每日數據要用到）。

---

## 第 3 步：建立「排程發文」鬧鐘（每 15 分鐘）

在主控台按 **Create cronjob**（建立工作），填：

| 欄位 | 填什麼 |
|---|---|
| Title | `fys 排程發文` |
| URL | `https://api.github.com/repos/e2556976-web/fys-social/actions/workflows/publish.yml/dispatches` |
| Execution schedule | Every 15 minutes（每 15 分鐘） |
| 失敗通知 | 打開「失敗時寄信」（cron-job.org 連續失敗 25 次會自動停用，有通知才知道） |

切到進階設定（通常叫 **Advanced**），填：

| 欄位 | 填什麼 |
|---|---|
| Request method | **POST** |
| Request body | `{"ref":"main"}` |
| Headers（新增 3 個） | `Authorization` ＝ `Bearer 你的github_pat_那串` |
| | `Accept` ＝ `application/vnd.github+json` |
| | `X-GitHub-Api-Version` ＝ `2022-11-28` |

按 **Create / Save**。存好之後可以按「Test run」試一次，回應碼是 **204** 就是成功（204 的意思是「收到了，不用回話」）。

---

## 第 4 步：建立「每日數據」鬧鐘（每天 23:17）

同樣的步驟再建一個，只有兩處不同：

| 欄位 | 填什麼 |
|---|---|
| Title | `fys 每日數據` |
| URL | `https://api.github.com/repos/e2556976-web/fys-social/actions/workflows/insights.yml/dispatches` |
| Execution schedule | 每天 23:17（自訂：分鐘 17、小時 23） |

Request method、Request body、3 個 Headers 跟第 3 步一模一樣。

---

## 做完之後

跟 Claude 說「cron 設好了」就可以。Claude 會從 GitHub 的執行紀錄確認接下來 24 小時每 15 分鐘都有跑。

自己想看的話：
- cron-job.org 每個工作可以看最近 50 次執行紀錄。
- GitHub：<https://github.com/e2556976-web/fys-social/actions>，觸發方式會寫 `workflow_dispatch`。

## 常見問題

- **回應碼 401**：權杖貼錯，或前面少了 `Bearer `（Bearer 後面有一個空格）。
- **回應碼 403 / 404**：權杖沒勾到 `fys-social`，或 Actions 權限不是 Read and write。
- **回應碼 422**：Request body 打錯，要剛好是 `{"ref":"main"}`。
- **權杖到期**：照第 1 步重建一把，到 cron-job.org 兩個工作裡把 Authorization 換掉。
