# F.Y.Studio 社群排程

Allen（yu.ai.cgi）與 Yuki（yuki_f.y.s）的 Threads／IG 自動排程發文與數據收集。全部跑在 GitHub 的免費排程上，電腦不用開。

## 運作方式
1. Claude 每週把貼文寫進 `queue/posts.json`，狀態是 `draft`（草稿）。
2. 你核准後，Claude 把那幾篇改成 `approved`。
3. 每 15 分鐘檢查一次，時間到的 `approved` 貼文自動發出，結果寫回同一個檔案（`published` 或 `failed`）。
4. 每天台北時間 23:17 抓一次數據，存進 `data/insights.csv`。
5. 每月 1 號、15 號自動延長 Threads 授權碼效期（IG 授權碼不會過期）。

**草稿永遠不會被發出，只有 `approved` 才會。**

## 貼文欄位
| 欄位 | 說明 |
|---|---|
| `account` | `allen` 或 `yuki` |
| `platforms` | `["threads"]`、`["instagram"]` 或兩個都放 |
| `pillar` | 內容類別（模型比較、精品產品圖、幕後拆解、工作室日常、粉絲出題） |
| `publish_at` | 台北時間，例如 `2026-12-05T20:00:00+08:00` |
| `text` | Threads 內文（500 字內）；IG 沒有另外寫 `ig_caption` 時也用這段 |
| `ig_images` | IG 專用圖（JPEG、比例 4:5～1.91:1），沒填就用 images |
| `reply` | Threads 第二則（串在第一則底下） |
| `ig_comment` | IG 發文後自動留的第一則留言 |
| `images` | 圖片路徑，放在 `media/` 資料夾，或完整網址；IG 至少要一張，多張會變輪播 |
| `made_with_ai` | 預設 `true`，貼文會顯示官方的 AI 資訊標籤 |

## Secrets（倉庫設定 → Secrets and variables → Actions）
- `THREADS_TOKEN_ALLEN`、`THREADS_TOKEN_YUKI`
- `IG_TOKEN_ALLEN`、`IG_TOKEN_YUKI`
- `GH_PAT`（選填：讓延長後的授權碼能自動寫回）
