---
name: new-prototype
description: 在 advmeds-prototype 新增原型、工具頁、子頁或新版本：決定放哪與命名、用樣板建單檔 index.html、在根目錄總覽頁（使用者叫「總目錄」）補卡片或 chips、在根目錄 CLAUDE.md 地圖補一列、寫該資料夾的 CLAUDE.md、含個資的參考圖列入 .gitignore。使用者說「做一個新的原型／頁面／工具」「新增一頁」「開 v9」「放到 small tool 裡」「搬到別的資料夾」，或問「總目錄有更新嗎」時使用。
---

# 新增原型

## 1. 放哪、叫什麼

| 情況 | 位置 |
| --- | --- |
| 照客戶正式系統改的規格原型 | `spec/<客戶>_<功能>/`（spec 底下沿用底線，如 `spec/tsghb_commend/`） |
| 獨立的新原型 | 根目錄 `<客戶>-<功能>/`，小寫英數＋連字號 |
| 開發用小工具 | `small_tool/<工具>/`，照既有工具頁用共用 `assets/tool.css`／`tool.js`（使用者要求單檔的例外寫進文件） |
| 既有原型的新版本 | 該資料夾下 `vN/`；儀表板照 `tsghb-dashboard/CLAUDE.md` §5 的檢查清單 |
| 同一原型多頁 | 子資料夾各放一份 `index.html`，頁間連結用 `./detail/` 這種相對路徑 |

- 每層網址都要有 `index.html`；網址分大小寫。既有的大寫或底線資料夾（`orgMag/`、`nhri_ms`…）不要改名，已發出的連結會斷。
- 圖片等資產放自己資料夾的 `assets/`；別的原型有的（院徽 `logo-tsghb.png` 等）**複製過來**，不要跨資料夾引用。
- 搬資料夾：總覽頁、根目錄 CLAUDE.md、該資料夾文件裡的路徑一起改；舊網址若已發給別人，先問使用者要不要在舊位置留轉址頁（可參考 `tsghb-dashboard/index.html`）。

## 2. 建頁面

- 從 [templates/page.html](templates/page.html) 開始：單檔、`lang="zh-Hant"`、Noto Sans TC、設計 token、≤760px 手機版、IIFE 腳本。
- 不可編譯：沒有 JSX／TypeScript／SCSS／npm。外部套件只走 `https://` CDN（jsDelivr、Google Fonts）。
- 一律相對路徑；`file://` 直接開檔也要能用（file:// 不會自動開資料夾裡的 `index.html`，iframe 等路徑要寫到 `index.html`）。
- 資料一律虛構（repo 公開）：放腳本開頭的常數，文件記下常數名。API Key 這類由使用者在頁面輸入、只存 localStorage，不寫進檔案。
- 照截圖或設計稿做 → 先讀 screenshot-replica skill；要前臺／後臺或電腦／手機對照 → 它的切換瀏覽頁樣板。

## 3. 登記（和頁面同一個 commit，使用者會檢查）

1. **總覽頁**＝根目錄 `index.html`：在對應客戶的 `<section>` → `<div class="grid">` 裡複製一張 `.card`（[templates/card.html](templates/card.html)），改圖示、標題、說明、`foot` 路徑；多頁加 `chips`。原型數量會自動算。
   - 分區：三總北投 `tsghb`、國衛院 `nhri`、沙崙 `shalun`、泰國 `thai`、工具與其他 `tools`；新客戶就新增一個 `<section>`。
   - 新增子頁或版本、改名、搬家，也要改卡片與 chips。
2. **根目錄 CLAUDE.md** §1：地圖表加一列（資料夾｜客戶｜內容｜技術｜詳細文件）；使用者對它有特別叫法就補進「口語對照」。
3. **該資料夾 CLAUDE.md**：有不明顯的規則（判定邏輯、兩頁要同步的程式、資料關聯、打包、使用者定的規則）就寫，照 [templates/doc-template.md](templates/doc-template.md) 的章節。
4. 參考截圖含個資 → 放 `<資料夾>/ref/`，根目錄 `.gitignore` 加一行並附一行註解說明為什麼不進版控。

## 4. 收尾

- verify-page：各寬度、console、`file://` 直接開。
- `find-content/scripts/repo_map.py 資料夾名`：新頁的「總覽」欄要有 ✓、文件欄正確。
- push-live：commit 訊息開頭寫資料夾，例 `spec/flow_que 新增填寫紀錄「進度」欄原型`。
