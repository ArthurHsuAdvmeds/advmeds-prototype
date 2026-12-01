---
name: push-live
description: 把 advmeds-prototype 的修改 commit、push 到 main，等 GitHub Pages 部署完成，再到線上確認新內容真的出來了（含換 ?v= 版本號、連續 push 被取消、快取與連線被重設的排查）。使用者說「push」「推」「推上去」「commit」「上線」「改完直接推」，或回報「線上沒看到」「網頁打不開」時使用。在這個 repo，commit 就代表要上線。
---

# 上線：commit → push → 確認線上

## 1. 提交前

- `git status --short` 看清楚，**只 `git add` 這次自己改的路徑**，不要 `git add -A`／`git add .`：
  可能有其他工作階段同時在改，做到一半的檔案（git「新」「改」）會被一起帶走。
- 不可進 repo：`.gitignore` 列的（`tsghb-dashboard/kpi/`、`tsghb-quick-report/account.csv`、`.tool/`、各原型的 `ref/`）不要 `git add -f`；
  真實個資、帳密、Token、API Key、內網 IP 也不行。`git diff --cached` 掃一遍再 commit。
- 改了被 `?v=` 引用的檔（共用 CSS／JS、切換瀏覽頁 iframe 裡的頁、`small_tool/assets/`）→ 先換版本號：
  ```bash
  .tool/.venv/Scripts/python.exe -I .claude/skills/push-live/scripts/bump_version.py spec/tsghb_commend
  ```
  整個資料夾的 `?v=YYYYMMDD[字母]` 換成同一個（當天第一次是日期，同一天再改加 b、c…）；不換的話瀏覽器會拿快取的舊頁配新 JS。
- 新增原型／子頁／版本：總覽頁卡片或 chips、根目錄 CLAUDE.md 地圖、該資料夾 CLAUDE.md 都更新了嗎（new-prototype skill）。
- 改了 landing page 或 `spec/nhri_ms` 的頁面、規格、插圖 → 重打下載包 zip（dc-runtime skill）。
- 沙崙儀表板（`spec/SSEGSC_dashboard/`）每次調整都在它 CLAUDE.md §7 補一列。

## 2. Commit 與 push

- 訊息用繁體中文，開頭是資料夾（與版本），接著寫改了什麼，例：
  - `spec/tsghb_commend 備註只能編輯／移除自己建立的，檢視拿掉備註狀態`
  - `tsghb-dashboard v4 區域分布圖新增初評風險等級過濾開關`
- 結尾照系統提示加 `Co-Authored-By` 行。多行訊息用 heredoc 或 PowerShell 的 `@'…'@`。
- 直接在 `main`：`git push origin main`。被拒（遠端有新的 commit）→ `git pull --rebase origin main` 再推，不要 force。

## 3. 等部署、確認線上

```bash
.tool/.venv/Scripts/python.exe -I .claude/skills/push-live/scripts/wait_live.py --path spec/flow_que/ --expect "這次新加的一段字"
```

- 等這個 commit 的「Deploy GitHub Pages」完成（約 1 分鐘）；連續 push 時舊的部署會被取消，腳本改等包含它的較新部署。
- 接著加時間戳抓線上檔案，直到 `--expect` 的文字出現。挑這次才有的字串（新文案、新常數名、新版本號）。
  `--path`、`--expect` 都可給多次；兩者個數相同時依序配對，例 `--path ops_qrcode/ --expect "原型總覽" --path CLAUDE.md --expect "口語對照"`。
- 回報使用者：部署結果與線上網址 `https://arthurhsuadvmeds.github.io/advmeds-prototype/<資料夾>/`。

## 使用者說線上看不到

1. 先跑 `wait_live.py --path …`：是部署失敗、還沒部署完，還是內容其實已經上去了？
2. 部署成功、線上檔案也是新的 → 瀏覽器快取（Pages 快取 10 分鐘）：請使用者 `Ctrl`+`F5`；有載入共用 CSS／JS 或 iframe 的頁面，檢查 `?v=` 換了沒。
3. 「連線被重設」但其他網站正常 → 曾遇過部分 GitHub Pages IP 的 HTTPS 在 TLS 握手被重設，跟 repo 內容無關：
   `curl -sS -o /dev/null -w "%{http_code}\n" --resolve arthurhsuadvmeds.github.io:443:<IP> https://arthurhsuadvmeds.github.io/advmeds-prototype/`
   逐個 IP（`185.199.108–111.153`）測，細節見 `tsghb-dashboard/CLAUDE.md` §9。

不要修改 `.github/workflows/pages.yml`，除非使用者明確要求。
