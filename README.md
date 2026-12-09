# HKDSE 地理科｜歷屆 MC 互動閃卡（GitHub Pages ＋ Google Sheet 後台同步版）

這套專案讓老師在 **Google Sheet** 管理題目、答案與易錯點，並在 **GitHub Pages** 免費、極速地提供給同學於手機、iPad 及電腦溫習。

## 專案結構
- `index.html`：護眼暖紙松綠配色互動閃卡網頁（共用版面，改一次全科生效）
- `data/topics.json` 及 `data/c1.json`（及日後 `c2.json`–`s1.json`）：按課題自動生成的題庫資料
- `images/`：原卷裁切圖片（例如 `2012_q6_7.jpg`），無 10 MB 限制
- `sheet_config.json`：填入你發佈的 Google Sheet CSV 連結
- `scripts/sync_from_sheet.py`：把 Google Sheet CSV 轉換成 `data/*.json` 的同步腳本
- `.github/workflows/sync-sheets.yml`：GitHub Actions「一鍵同步」自動化設定

---

## 首次啟用步驟（約 5 分鐘）

### 第 1 步：將 Google Sheet 發佈成 CSV 連結
1. 打開 Google Drive 內的 **《HKDSE 地理科 MC 閃卡題庫後台》**。
2. 點選上方選單：**檔案 → 共用 → 發佈到網路**。
3. 第一欄選擇 **`MC題庫`**，第二欄選擇 **`逗號分隔值 (.csv)`**，按 **發佈** 並複製產生的網址。

### 第 2 步：建立 GitHub Repo 並上傳本專案
1. 登入 [GitHub](https://github.com/)，按右上角 **+ → New repository**（例如命名為 `hkdse-geo-flashcards`，設為 **Public**）。
2. 把本壓縮包解壓後的**全部檔案與資料夾**（留意包含隱藏資料夾 `.github/workflows/sync-sheets.yml`）上傳至該 Repo。

### 第 3 步：貼上 Google Sheet CSV 連結
1. 在 GitHub 打開 `sheet_config.json`，按右上角鉛筆圖示編輯。
2. 把 `PASTE_YOUR_PUBLISHED_GOOGLE_SHEET_CSV_URL_HERE` 換成第 1 步複製的 CSV 網址，按 **Commit changes**。

### 第 4 步：啟用 GitHub Pages
1. 到 Repo 上方的 **Settings → Pages**。
2. 在 **Build and deployment → Source** 選 **Deploy from a branch**，Branch 選 **`main`**、資料夾選 **`/(root)`**，按 **Save**。
3. 等待約 1–2 分鐘，頁面頂部就會出現你的專屬網址（`https://<你的帳號>.github.io/hkdse-geo-flashcards/`），可直接分享給同學或做成 QR Code。

---

## 日後新增題目（例如 2027 年新卷或新增 C2–C7）
1. 在 Google Sheet 的 `MC題庫` 最底新增題目列（只要填上對應的 `topic_code` 如 `C2` 及 `topic_name` 如 `C2 動態的地球`，系統會自動建立新課題選單）。
2. 若新題附有原卷圖片，把壓縮好的 `.jpg` 上傳到 GitHub 的 `images/`，並在試算表的 `fig_file` 欄填上檔名（例如 `2027_q7.jpg`）。
3. 到 GitHub Repo 的 **Actions → 一鍵同步 Google Sheet 題庫 → Run workflow** 按一下，約 30 秒後網頁便自動更新！
