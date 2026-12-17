# advmeds-prototype

Advmeds 的原型（prototype）展示 repo。每個原型都是**可獨立開啟的靜態 HTML**，
push 到 `main` 後由 GitHub Actions 原樣部署到 GitHub Pages，**沒有任何 build / 套件管理 / 測試流程**。

- 線上網址：`https://arthurhsuadvmeds.github.io/advmeds-prototype/{資料夾}/`
- 部署、網址規則、從零設定 Pages 的完整步驟見 [README.md](README.md)，本文件只記開發時要遵守的規則與目前狀況。

> **這個 repo 是公開的。** API Key、Token、帳密、內網 IP、真實病患資料一律不可進 repo；
> 展示資料一律用虛構的 mock data。

---

## 1. 專案地圖

根目錄 [index.html](index.html) 是所有原型的總覽頁，依客戶分區塊列出卡片。

| 資料夾 | 客戶 | 內容 | 技術 | 詳細文件 |
| --- | --- | --- | --- | --- |
| `tsghb-dashboard/` | 三總北投 | 精神健康個案通報管理儀表板，`v1/`–`v8/` 各版並存；入口 `index.html` 自動轉址到最新版；`release-note/` 為 V2 以後的版本說明；`db_desc/` 為資料庫規劃（DBML＋規格頁） | 單檔 HTML + D3 / topojson（CDN） | [CLAUDE.md](tsghb-dashboard/CLAUDE.md) |
| `tsghb-landing-page/` | 三總北投 | 各角色登入後的入口頁，一個角色一個子資料夾（`doctor/`、`orgMag/`），共用 `assets/`，另附規格下載 zip | dc-runtime + React | [CLAUDE.md](tsghb-landing-page/CLAUDE.md)、各角色資料夾內 CLAUDE.md |
| `tsghb-quick-report/` | 三總北投 | 快速通報頁面（無追蹤需求的網絡通報前臺）：選通報類型 → 登入 → 比對身分證字號 → 新增個案 → 填寫表單，五個畫面都在同一份 `index.html`、用網址 `#` 切換；設計稿與流程在 `design/` | dc-runtime + React | [CLAUDE.md](tsghb-quick-report/CLAUDE.md) |
| `tsghb-doctor-landing-page/` | 三總北投 | **舊版**醫師入口頁，僅保留對照，**不要再改**（改 `tsghb-landing-page/doctor/`） | dc-runtime + React | [CLAUDE.md](tsghb-doctor-landing-page/CLAUDE.md) |
| `tsghb-flow-test/` | 三總北投 | 通報流程測試導引（緊急醫療、優化計畫測試情境清單） | 單檔 HTML | — |
| `tsghb-middleware/` | 三總北投 | HIS 整合示範（HIS 門診畫面開啟個案紀錄） | 單檔 HTML | — |
| `tsghb-ppt/` | 三總北投 | 平台網頁版簡報，圖片在 `assets/` | 單檔 HTML | — |
| `spec/tsghb_doctor_sub/` | 三總北投 | 醫師次專科欄位：帳號資料新增「次專科」多選下拉與市話分機，通報前臺的編輯帳號（`front/`）與後臺的基本資料（`back/`）各一頁、共用 `assets/form.css`／`form.js`；入口 `index.html` 是切換瀏覽頁（iframe 切前後臺與電腦／手機寬度）；設計稿在 `design/` | HTML + 共用 CSS／JS | [CLAUDE.md](spec/tsghb_doctor_sub/CLAUDE.md) |
| `spec/tsghb_commend/` | 三總北投 | 個案備註：`back/` 照正式系統截圖仿製後臺個案頁（個案資料卡＋通報史及處遇歷程），下方分頁最右側新增「備註」（檢視／新增／編輯／移除，存 sessionStorage；列表只顯示備註內容／備註人／最後更新時間，內容的換行在列表顯示成空白（照正式系統），點整列等於檢視，只能編輯／移除自己建立的（前後臺都一樣）；檢視另有備註時間，換行照原樣顯示；新增／編輯的對話框照正式系統的「個案追蹤紀錄」，只留內容、備註時間），`back/#note` 直接開備註；`front/` 是照截圖仿製的通報前臺「緊急醫療通報」頁，個案資料卡多了「查看個案備註」（對話框：新增、檢視、編輯、移除，跟後臺同一份 sessionStorage 資料；備註程式前後臺各一份，改規則要兩邊一起改）；入口 `index.html` 是切換瀏覽頁（iframe 切前後臺與電腦／手機寬度，舊網址 `#note` 轉到後臺備註），前後臺有改要換它的 `?v=`。參考截圖含個資，不進 repo，畫面資料一律虛構 | 單檔 HTML（前後臺各一份，共用院徽） | [CLAUDE.md](spec/tsghb_commend/CLAUDE.md) |
| `spec/flow_que/` | 三總北投 | 填寫紀錄「進度」欄：照截圖仿製後臺「通報者平台滿意度回饋 填寫紀錄」，表格改成填寫日期／受測者／進度／操作（拿掉分數、填寫者、訊息），進度照「全部案件」的進度欄：一步一個圓點，沒填完時已填的步驟橘色、標「尚未填寫 下一步」，全部填完綠色「已完成」；另外拿掉已完成／未完成分頁（全部列在同一個列表）、共照群組下拉、匯入／匯出紀錄。可搜尋受測者；≤760px 表格改卡片。參考截圖在 `ref/`（含個資，已列入 `.gitignore`），畫面資料一律虛構 | 單檔 HTML + Font Awesome 6（CDN） | [CLAUDE.md](spec/flow_que/CLAUDE.md) |
| `spec/nhri_ms/` | 國衛院 | 肌少症評估量表（AWGS 2025），`write/` 填寫頁、`result/` 結果頁 | dc-runtime + React | [CLAUDE.md](spec/nhri_ms/CLAUDE.md) |
| `spec/nhri_elearing_room/` | 國衛院 | ICOPE 學習小教室 | 單檔 HTML | — |
| `spec/nhri_elearing/` | 國衛院 | ICOPE 衛教推播邏輯一覽（給 PM 對照） | 單檔 HTML | — |
| `spec/SSEGSC_dashboard/` | 沙崙智慧健康照護站 | 智慧健康成果儀表板的**復刻版**（原站 `https://shalun-care.docloop.pro/`），作為開調整規格給功能師的現況基準；畫面、互動與指標算法照原站移植，資料改由 `assets/mock-data.js` 以固定種子產生虛構資料（原站的 user.json **不可進 repo**）。指標定義、判定門檻、原站已知問題見子文件 | React 18 + htm + Recharts 2（皆 UMD／CDN，不需編譯） | [CLAUDE.md](spec/SSEGSC_dashboard/CLAUDE.md) |
| `spec/sc_app_transfer/` | 未分類（總覽頁暫放「工具與其他」） | Health Go 健康夠 App 下載轉址頁：手機依裝置自動轉到 App Store／Google Play，電腦顯示兩個商店的 QR Code（`assets/qr-*.png`，內容即商店網址，改網址要換圖）；網址加 `?preview=ios`、`android` 或 `desktop` 可預覽該畫面且不跳轉 | 單檔 HTML | — |
| `thai/qc-model/` | 泰國 | QC 品質管制模組（Levey-Jennings 管制圖，EN / ไทย / 中） | 單檔 HTML | — |
| `flow-chart/` | 內部工具 | FlowScript 文字語法流程圖：說明頁、`edit/`、`view/`，共用 `flowchart.js` | HTML + 共用 JS | [README.md](flow-chart/README.md) |
| `map_center/` | 內部工具 | 地圖半徑工具：輸入地址／座標／Google 地圖連結或點地圖決定圓心，給半徑畫出範圍；可多圓、匯出 KML、複製分享連結（狀態存在網址 `#` 與 localStorage），另有「我的位置」定位按鈕。手機（≤760px）版面是搜尋列／地圖／底部面板，DOM 只有一份，靠 `.panel`、`.sheet` 互換 `display:contents` 重排。地圖來源預設是 Leaflet + 免金鑰圖資；Google Maps 模式的 API 金鑰由使用者在頁面上輸入、只存 localStorage，**不可寫進檔案** | 單檔 HTML + Leaflet（CDN） | — |
| `small_tool/` | 內部工具 | 開發用小工具，一個工具一個子資料夾，入口 `index.html` 列出卡片：`json_format/` JSON 美化、`jsonString_to_json/` 把被跳脫成字串的 JSON 解回來、`url_encode_decode/` URL 編碼／解碼、`unicode_convert/` 文字與 `\uXXXX` 互轉、`url_check/` 網址偽裝字元檢查。共用 `assets/tool.css`（設計 token、兩欄版面）與 `assets/tool.js`（`SmallTool.mount()` 畫面接線：即時轉換、狀態列、複製、選項記憶，新工具頁只要給 `convert()`）；兩個 JSON 頁另外共用 `assets/json.js`（解析／排版）。`url_check/` 是例外：結果是一張張卡片，只用 `tool.css`（頁內覆寫 `.app`、`#input` 高度改成整頁捲動），不走 `mount()`。改共用檔後要把各頁 `?v=` 一起換掉（同一天改第二次就在日期後加字母）。JSON 排版**不可改成 `JSON.parse` → `JSON.stringify`**：自寫的解析器會保留數字與字串的原始寫法（`40.0` 不變成 `40`、大整數不失真、重複的鍵留著）。URL 解碼一律全部解開，「編碼範圍」只影響編碼（**解碼不要用 `decodeURI`**：它會留著 `%3A`、`%2F` 不解，整段網址裡的 `{"type"%3A2}` 解不乾淨，使用者回報過）；也刻意寬鬆（不完整的 `%XX` 原樣保留並指出位置），不要換回會整段丟錯的 `decodeURIComponent(整段)`。網址偽裝字元檢查的仿冒字表 `LOOKALIKE`／`VARIANT` **只寫十六進位碼位、不放字元本身**（原始碼裡和英文分不出來），範例同樣用 `String.fromCodePoint` 組；「實際網域」一律用瀏覽器的 `new URL().hostname` 算，不自己實作 IDNA（Punycode 只實作解碼）。範例資料一律虛構，貼上的內容不存 localStorage（只存選項） | HTML + 共用 CSS／JS | — |
| `mphr-line-generator/` | 內部工具（享健康平台） | mPHR LINE 連結產生器：給行銷同仁把 mPHR 後台查到的參數填進去，產生 LINE LIFF 連結，右欄連結下方再做成 QR Code。「LIFF 類型」下拉選單對應 `redirect` 的值（選項在 `PAGES`），一律用通用入口 LIFF（`/liff-login`）：`redirect` + URL 編碼的 `redirectProps` JSON；授權子機構、入群一列一個連結，可複製全部。連結規則（ID 是數字不加引號、不帶 `patientGroupId` 只授權不入群等）見子文件。QR Code 照 qr.ioi.tw 的客製功能（點／角落樣式、顏色、透明背景、圖片或文字 LOGO、容錯率、版本），下載 PNG／JPG／WEBP／SVG 或複製圖片，多個連結可全部下載；黑白格用 qrcode-generator 算、樣式自己畫成 SVG，改完自動用 jsQR 試掃（一格 5、8、12px 各讀一次）。圓點樣式的對齊圖形要畫成實心、角落外框內框形狀要相配，否則讀不出來，細節見子文件。輸入與 LOGO 不存 localStorage，範例資料虛構 | 單檔 HTML + qrcode-generator、jsQR（CDN，有 SRI） | [CLAUDE.md](mphr-line-generator/CLAUDE.md) |
| `ops_qrcode/` | 內部工具 | QR Code SVG 轉 PNG：SVG 轉 90 度（預設順時針，可切逆時針或不旋轉；角度在 `DIRS`，不旋轉時改用原方向算縮放），等比縮放置中到白底 1424 × 1200 的 PNG（RGB、不帶透明）並自動下載；可多檔、拖放、貼上原始碼。使用者要求**單檔 HTML**：樣式與程式全內嵌，設計 token 抄自 `small_tool/assets/tool.css` 但不引用。原本放在 `small_tool/ops_qrcode/`，使用者決定純搬家：舊位置不留轉址頁，舊網址會 404 | 單檔 HTML | — |
| `mjk/` | 非醫療 | 魔術道具報價單產生器，品項在 `item.csv` | 單檔 HTML | — |

**有子文件的資料夾，動手前先讀該資料夾的 CLAUDE.md / README.md**，裡面有判定邏輯、版面規格、打包方式等細節，以子文件為準。

根目錄另有 `精神醫療通報平台-醫師院會demo簡報0907.pdf`（總覽頁有連結）、`參考暫存.csv` 與 `picture/`（單張圖片寄放，repo 內沒有頁面引用），都會被公開部署。

### 口語對照

使用者的說法 → 位置。對不上或不確定時用 `find-content` skill（`repo_map.py 關鍵字` 會即時列出頁面與規格文件裡的相關行）。

| 說法 | 指的是 |
| --- | --- |
| 總目錄、總覽頁 | 根目錄 `index.html`；新增原型、子頁、版本或搬家都要補卡片或 chips |
| 北投、三總 | 三軍總醫院北投分院：`tsghb-*/` 與 `spec/tsghb_*/` |
| 儀表板 | 三總北投 `tsghb-dashboard/`（最新 `v8/`，真實資料版 `real-data/20261103/`）；沙崙的是 `spec/SSEGSC_dashboard/`（復刻版） |
| 入口頁、Landing page | `tsghb-landing-page/<role>/`（舊的 `tsghb-doctor-landing-page/` 不改）；快速通報的入口頁是 `tsghb-quick-report/` 的 `#/` |
| 通報前臺／後臺 | `spec/tsghb_doctor_sub/`（次專科、市話分機）與 `spec/tsghb_commend/`（備註）的 `front/`、`back/`；資料夾根的 `index.html` 是切換瀏覽頁 |
| 進度欄、填寫紀錄 | `spec/flow_que/` |
| 快速通報 | `tsghb-quick-report/`（流程 `design/.flow`） |
| 肌少症、ICOPE | `spec/nhri_ms/`、`spec/nhri_elearing*/` |
| QR code | 兩個不同的工具：`mphr-line-generator/` 產生 LINE 連結並做成可客製的 QR Code（commit 叫它「QR CODE 產生器」）；`ops_qrcode/` 是維運用的 QR Code SVG 轉 PNG。先確認是哪個 |
| 小工具 | `small_tool/`（JSON、URL、Unicode、網址偽裝字元） |
| 流程圖、FlowScript | `flow-chart/`；快速通報的流程檔是 `tsghb-quick-report/design/.flow` |
| 附圖、參考圖 | 使用者給的正式系統截圖，含個資：放 `ref/` 並列入 `.gitignore`，不進 repo |
| 爆版、跑版 | 左右捲、文字被切、元素重疊 → `verify-page` skill |
| 推、push、commit | commit 並推上 `main`、確認線上 → `push-live` skill |

---

## 2. 開發規則

### 通用

- **不能用需要編譯的寫法**（JSX、TypeScript、SCSS、npm 套件…）。瀏覽器直接開得起來才算完成。
- **單檔優先**：CSS / JS 盡量內嵌在同一份 `index.html`；外部套件只能走 `https://` CDN（目前用 jsDelivr、Google Fonts）。
- **一律用相對路徑**（`./detail/`、`../assets/…`），不要寫 `/detail/`，否則在 `/advmeds-prototype/` 子路徑下會壞；
  也要讓本機 `file://` 直接開檔能運作。
- 每層網址都要有 `index.html`；資料夾名稱用小寫英數 + 連字號（既有的 `orgMag/`、`nhri_ms` 等例外不要改名，會斷掉已發出的連結）。
- 圖片等資產放在該原型資料夾底下，**不要跨專案資料夾引用檔案**（`tsghb-landing-page/` 內各角色共用 `assets/` 是例外）。
- 同一原型的新版本用子資料夾（`v1/`、`v2/`…），不要開新的專案資料夾。
- 改完用瀏覽器實際開啟確認畫面，並檢查 console 無錯誤（`verify-page` skill 的 `check_page.py` 一次看多種寬度）。

### 新增原型

1. 根目錄開新資料夾，放 `index.html`。
2. 在根目錄 [index.html](index.html) 對應客戶的 `<section>` 裡複製一張 `.card`，改標題、說明與路徑（頁首原型數量會自動計算）。
3. 在本文件第 1 節的地圖加一列。
4. 若原型有非顯而易見的規則（判定邏輯、門檻、打包流程），在該資料夾寫一份 CLAUDE.md。

樣板與完整檢查見 `new-prototype` skill；照正式系統截圖仿製的見 `screenshot-replica` skill。

### 大檔案

`tsghb-dashboard/v*/index.html`（約 0.8–2.7 MB、兩萬多行）、dc-runtime 系列頁面（約 0.35–0.7 MB）都很大：

- **不要整份 Read**，先用 `find-content` skill 的 `outline.py` 列出 `<style>`／`<script>` 區塊與起訖行號，或 Grep 找到區段（例如常數 `GEO_*`、`EFF_*`、`OUTCOME_*`、`BASIC_*`，或 `<script id="v…">` 補丁區塊），再局部讀取與 Edit。
- dashboard 各版是逐版疊加修改而來，後段有多個 `<script id="vNN-…">` 覆寫前面的行為；改功能時要確認最後生效的是哪一段。

### dc-runtime 頁面

`tsghb-landing-page/`、`tsghb-doctor-landing-page/`、`tsghb-quick-report/`、`spec/nhri_ms/` 使用 `<x-dc>` 樣板 + `dc-runtime.js` 以 React 渲染：

- `window.__resources` 不可移除（React 靠它從本地 `assets/js/` 載入）。
- `{{ 變數 }}` 只能綁 `renderVals()` 回傳的頂層鍵；顏色一律用 `:root` 設計 token，不寫死色碼。
- 這些頁面原本是匯出工具產生的 base64 單檔 bundle，已拆成資產資料夾；若重新匯出會蓋回打包版，需要再拆一次。
- 樣板陷阱（`sc-camel-src`、布林屬性、`<sc-raw-select>`…）與規格下載包 zip 的重打方式見 `dc-runtime` skill。

---

## 3. 目前狀況（2026-11-05）

- **`tsghb-dashboard` 最新版是 `v8/`**（以 v7 為基礎，指揮儀表板新增「平台使用率」子頁籤）。
  版本沿革、頁面結構、疊層 CSS 的權重寫法、各版補丁的注意事項、發佈新版的檢查清單、真實資料版、`kpi/`／`db_desc/`、本機驗證方式都在
  [tsghb-dashboard/CLAUDE.md](tsghb-dashboard/CLAUDE.md)，**改儀表板前先讀它**。
- `tsghb-dashboard/real-data/20261103/data.json` 目前是使用者提供的 14 筆資料（使用者自行 commit 的 `726145f`）；repo 公開，之後換資料要不要 push 由使用者決定。
- **`tsghb-dashboard/kpi/` 整個資料夾不進版控、不部署**（已列入根目錄 `.gitignore`），內容只存在使用者本機；不要 `git add -f` 加回來。
- **`tsghb-quick-report/account.csv` 不進版控、不部署**（已列入根目錄 `.gitignore`）：它是快速通報原型的登入方式與 seed 個案清單，
  內容與該頁 `index.html` 的 `SEED_CASES` 對應，改 seed 時兩邊要一起改；不要 `git add -f` 加回來。
- Landing page 已全部移到 `tsghb-landing-page/<role>/`；該處頁面、規格或插圖有改動時要**重新產生對應的 zip 下載包**（做法見其 CLAUDE.md 第 4 節）。
- `tsghb-landing-page/` 的正式實作採 Vue 3 + .NET Core 8，HTML 只是參考原型。

---

## 4. Git 與部署

- 直接在 `main` 上工作，push 即部署（約 1 分鐘，`cancel-in-progress` 只保留最後一次）；Actions → `Deploy GitHub Pages` 綠燈才算上線。
- **不要修改 `.github/workflows/pages.yml`**，除非使用者明確要求。
- Commit message 用繁體中文，開頭標示專案資料夾與版本，描述改了什麼，例如：
  `tsghb-dashboard v4 區域分布圖新增初評風險等級過濾開關`。
- 只 `git add` 這次自己改的路徑，不要 `git add -A`：可能有其他工作階段同時在改同一個 repo。
- push 後用 `push-live` skill 的 `wait_live.py` 等部署完成並確認線上內容；載入共用 CSS／JS 或 iframe 的頁面，改了先用 `bump_version.py` 換 `?v=`。
- 環境是 Windows；沒有 `zip` 指令，打包用 PowerShell `System.IO.Compression`（zip 內路徑用 `/`，`dc-runtime` skill 有 `make_zip.ps1`）。
- Python 只用 `.tool/` 的 uv 環境（`.tool/.venv/Scripts/python.exe -I`，見 `verify-page` skill），沒有 Node。
- 上線後看到舊畫面時先 `Ctrl` + `F5` 排除快取。

---

## 5. 共用流程（skills，在 `.claude/skills/`）

做這些事之前先載入對應的 skill，裡面有步驟、腳本與樣板：

| skill | 什麼時候用 |
| --- | --- |
| `find-content` | 不確定功能在哪；要改大檔前先列區塊與行號（`repo_map.py`、`outline.py`） |
| `new-prototype` | 新增原型、子頁、版本或搬資料夾：頁面樣板、總覽頁卡片、地圖列、子文件樣板 |
| `screenshot-replica` | 照正式系統截圖或設計稿仿製再改規格：量尺寸與取色（`img_tool.py`）、前後臺切換瀏覽頁樣板 |
| `dc-runtime` | 改 dc-runtime＋React 頁面；重打規格下載包（`make_zip.ps1`） |
| `verify-page` | 改完在本機開頁：多寬度截圖、console、爆版、對照截圖（`check_page.py`） |
| `push-live` | commit、push、等部署、確認線上（`bump_version.py`、`wait_live.py`） |

流程或慣例改了就改對應的 skill（`SKILL.md` 或腳本），不要只留在對話或 memory 裡。
