# tsghb-dashboard

三軍總醫院北投分院「精神健康個案通報管理儀表板」原型。每一版都是一份可獨立開啟的單檔 HTML（D3 / topojson 走 CDN），
push 到 `main` 後原樣部署到 `https://arthurhsuadvmeds.github.io/advmeds-prototype/tsghb-dashboard/`。
repo 通用規則（不可編譯、相對路徑、公開 repo 不放真實資料、commit 格式）見根目錄 [CLAUDE.md](../CLAUDE.md)，本文件只記儀表板本身。

---

## 1. 資料夾地圖

| 路徑 | 內容 | 進版控 |
| --- | --- | --- |
| `index.html` | 轉址頁：導到最新版（目前 `LATEST = 8`），見第 5 節 | ✓ |
| `v1/`–`v8/` | 各版原型，全部並存、可個別開啟；**最新是 `v8/`** | ✓ |
| `release-note/` | V2 以後每版相對前一版的差異與點選路徑（給客戶會議對照） | ✓ |
| `real-data/20261103/` | 以 v7 為基礎的**真實資料版**，只保留緊急醫療，數字由 `data.json` 即時計算；細節見其 [CLAUDE.md](real-data/20261103/CLAUDE.md) | ✓ |
| `db_desc/` | 把 v6 落地成 PostgreSQL 的資料庫規劃：`pgsql.dbml`（35 張表，以它為準）＋規格頁 `index.html` | ✓ |
| `kpi/` | `kpi.csv` 指標清單、`original_list.xlsx` 客戶原始指標清單。**整個資料夾不進版控**（`.gitignore`），不要 `git add -f` | ✗ |
| `test_data.json` | 測試資料，目前沒有頁面引用 | ✓ |

---

## 2. 版本沿革

| 版本 | 日期 | 相對前一版 |
| --- | --- | --- |
| v1 | — | 最早的原型（約 2.5 MB），版本說明不涵蓋 |
| v2 | 2026-09-06 | **基準版本**：九個頁面的架構到此定型，之後沒有再增刪主頁面（約 2.7 MB） |
| v3 | 2026-09-06～08 | 改動最大：效率頁整頁重做成四頁籤、全站補上 RWD、區域分布圖由面量圖改為個案 GPS 點位；單檔壓到約 0.8 MB |
| v4 | 2026-09-25 | 會議修改意見：緊醫處理流程依受理方式拆兩張、效率頁籤與圖表位置對調、指標定義對齊官方清單、區域分布圖加初評風險過濾 |
| v5 | 2026-09-25 | 點位加大並合併同址、字級以 1920×1080 為基準放大、模擬資料補到 2026/09/25、SNQ 轉介比例 dialog、醫療機構端無法收案原因收成卡片＋dialog、同期比較改比效率指標並可篩通報類別 |
| v6 | 2026-09-29 | 手機 RWD（≤899px）：主選單改下拉、子頁籤換行、長條圖改橫向、指揮板直式、熱點地圖觸控；可點擊卡片的提示改按鈕 |
| v7 | 2026-10-16 | 各頁過濾器按鈕文字放大（版面不位移），修兩處手機過濾器排版 |
| v8 | 2026-11-05 | 指揮儀表板新增「平台使用率」子頁籤；修正結案率圓環數字超出內圈 |

---

## 3. 頁面結構（v8）

主選單九頁（`.tabs` 內的 `.tab[data-page]`，對應 `<section class="page" id="…">`）：

| 頁面 id | 名稱 | 子頁籤／重點 |
| --- | --- | --- |
| `basic` | 基本資料 | 五張數值卡、行政區、年齡、性別、案件熱點地圖（彈窗 `#districtMapDialog`） |
| `risk` | 通報案件風險分析 | 四種量表風險占比 |
| `efficiency` | 案件處理效率指標 | `data-eff-view`：總覽／緊急醫療處置效率／優化計畫醫院端處置效率／優化計畫衛生局處置效率 |
| `outcome` | 精神症狀改善成效指標 | `data-outcome-tab`：改善情況／評估表填寫狀況／後續醫療資源使用狀況（明細彈窗 `#outcomeDetailDialog`） |
| `ai` | AI模型預測準確率 | 唯一沒有過濾器的頁 |
| `reporter` | 通報者基本資料分析 | 轉介單位占比、七大網絡轉介數、滿意度回收率／分數 |
| `hospital` | 醫療機構端處理成效分析 | 無法收案原因卡片＋dialog |
| `snq` | 醫院內控指標(SNQ) | 結案後轉介比例 dialog |
| `command` | 指揮儀表板 | `data-command-view`：指揮板（`flow`）／結案率（`closure`）／同期比較（`comparison`）／平台使用率（`usage`，v8） |

- 各頁大多有時間篩選（開始／結束日期、本日／本月／本季／本年度）與通報類別（全部／緊急醫療／優化計畫）。
- 模擬資料的「今天」是 **2026-09-25**，本年度總數 420 件；畫面數字多半直接寫在 HTML 或各段腳本的常數裡，沒有共用資料層。
- 七大網絡的名稱與順序沿用 `reporterNetworkData`：民政、社政、消防、教育、勞政、警察、衛政。

---

## 4. 修改方式

### 4.1 檔案是逐版疊加的

- 每份 `v*/index.html` 約 0.8–2.7 MB、兩萬多行。**不要整份 Read**，先 Grep 區段（`<style id="v…">`、`<script id="v…">`、常數 `GEO_*`／`EFF_*`／`OUTCOME_*`／`BASIC_*`）再局部讀。
- 新版做法：複製上一版成 `vN/`，改 `<title>` 與 `<!-- Prototype Version: vN -->`，**新的修改集中在檔尾的 `<style id="vN-…">`／`<script id="vN-…">`**，
  不回頭改前面的層。內部還有 `v41`～`v87` 等歷史區塊名，那是開發過程的流水號，跟資料夾版本無關。
- 改功能前先確認最後生效的是哪一段：同一個選擇器常被五、六層 `!important` 覆寫，最後一層才算數。

### 4.2 CSS 權重

舊層最高到 `(2,4,0)`＋`!important`，新規則要壓得過才有效：

- ≤899px 的規則一律以 `html body .dashboard #頁面.page …` 起頭（舊層是 `.dashboard .page:is(#…) :is(.…)`）。
- 過濾器：`html body .dashboard .page.active:is(頁面 id)` 再接容器 id（如 `#riskTimeFilter`、`#reporterTypeFilter`）。
- 彈窗在 `.dashboard` 外，用 `html body #彈窗id #容器`。
- 指揮儀表板子頁籤：`html body .dashboard #command #檢視id …`（v8 用這個）。

### 4.3 各尺寸基準

- **≥1200px**：多數頁面高度鎖在視窗內（`calc(100vh - Npx)`、`overflow:hidden`），內容要能縮進去；v5 的字級層 `v5-typography-1920` 只在這個範圍生效，以 125% 縮放的 **1536px** 視窗為主要驗證尺寸。
- **900–1199px**：平板，頁面改為依內容撐高。
- **≤899px**：手機版（v6），主選單變黏頂下拉。

### 4.4 各版補丁的注意事項

**v5**
- 修改都在檔尾 `<style id="v5-…">` 與地圖、SNQ 的 JS。

**v6（手機 RWD）**
- 主選單下拉的選項由 `.tabs` 內按鈕自動產生，切頁一律觸發對應 `.tab` 的 click。**新增的控制項不可帶 `tab` class**，否則會被 `querySelectorAll('.tab')` 當成頁籤。
- 長條圖在手機上改橫向：圖表只寫行內 `height:%`，由 `v6-mobile-rwd-behavior` 同步成 `--v6-bar`（MutationObserver 監看 `#basic`、`#reporter`）。**新增直條圖要把元素加進 `BAR_SELECTOR`**，否則手機上長條寬度是 0。
- 熱點地圖：`geoCanvasBox()` 在 ≤899px 依地圖框比例決定畫布高度；未放大時單指觸控不交給 d3（`geoZoomBehavior.filter`），讓手指能捲動彈窗。
- `v84-responsive-release` 在 ≤1199px 用 `[class*="-shell"]` 把頁面內所有 `*-shell` 的 `max-height` 清成 none，會波及放在頁面裡的彈窗外框；新彈窗的外框避免用 `-shell` 結尾，或比照補回。

**v7（過濾器字級）**
- 只有檔尾 `<style id="v7-filter-text">`。字級集中在 `:root` 的 `--v7-filter-btn`／`-input`／`-label`／`-cap`／`--v7-geo-btn`：
  - ≥1200px 為 `clamp(15px,1.05vw,16px)`；
  - 900–1199px 與 ≤899px 為 15px；
  - ≤899px 的日期欄位維持 16px，避免 iOS 聚焦時放大整頁。
- **新增過濾器時要把容器 id 加進該層對應的清單**。
- 熱點地圖工具列在 >820px 是固定高度，換行會被切掉；初評風險鈕在 821–1920px 必須維持一列。

**v8（平台使用率）**
- 子頁籤 `data-command-view="usage"`，內容是 `#commandUsageView`，程式在檔尾 `<style id="v8-platform-usage">`／`<script id="v8-platform-usage-behavior">`。
- 指標定義：平台使用率＝帳號建立後曾登入過的帳號數 ÷ 平台總帳號數（從未登入的帳號算在分母）。統計至 2026/09/25，不受日期篩選影響。
- 數字由腳本裡的 `USAGE_UNITS` 算出（模擬資料，七大網絡＋醫療機構共 8 個單位，依使用率高到低排序）。單位分類待確認。
- 版面直接套用「結案率」的 `closure-v74-*` class。只補了舊層以 `#commandClosureView` 指名的容器規則，並把清單列數改由 `--usage-rows` 決定（結案率各層都寫死 4 列）。
- ≤899px 每列改成兩行（單位＋使用率／長條），結案率維持 v7 的樣子。
- 圓環中間的數字改依圓環寬度縮放（`container-type:inline-size` ＋ `19cqi`），結案率與平台使用率共用。

---

## 5. 發佈新版的檢查清單

1. `cp vN/index.html vN+1/index.html`，改 `<title>` 與版本註記，修改寫在檔尾新區塊。
2. 轉址頁 `index.html`：`LATEST`、canonical、`<noscript>`、手動連結、檔頭註解的版本列表都改成新版。
   - 沒改也會自動往後探測 3 版，但會多一次請求。
   - `file://` 下要連到 `vN/index.html`，因為目錄網址只會列出檔案。
3. 根目錄總覽頁 [../index.html](../index.html) 的儀表板卡片，在 chips 最前面加新版。
4. `release-note/index.html`：頁首版本入口加一筆並把「目前版本」移過去，再新增一個 `<section class="release" id="vN">`。
   - 每項變更寫說明與點選路徑：`crumb nav` 是主選單，`crumb tab` 是子頁籤。
   - 標籤用 `tag new`／`fix`／`move`／`rename`／`pending`。
5. 增刪指標時同步 `kpi/kpi.csv`（見第 7 節）。
6. 更新本文件與根目錄 CLAUDE.md 的地圖列。
7. 驗證（見第 8 節）：新功能在各尺寸都不爆版；其他頁和上一版逐一比對元素位置相同；console 無錯誤。

---

## 6. 真實資料版 `real-data/20261103/`

- 以 v7 為基礎，**只保留緊急醫療**：主選單剩基本資料／風險／效率／通報者／指揮儀表板。成效、AI、醫療機構端、SNQ 四頁與指揮板「同期比較」連同專屬 JS 都刪了。優化計畫、HIS 資料進來後才補回。
- 畫面數字全部由同資料夾的 `data.json` 即時計算：`{"updatedAt": …, "emg": [...]}`，允許註解與結尾逗號。程式在檔尾 `<style id="real-data">`／`<script id="real-data">`（`window.RD`）。
  - 欄位改名或改代碼時，只改 `normalizeCase()` 與檔頭代碼表。
  - 頁首狀態列：`updatedAt` → 資料更新日，再加上總案件數。
  - 「今天」的取值順序：`asOf` → `updatedAt` → 最晚一筆通報日。
- **待確認**：
  - `reporterDepartment` 0–7 對應哪個網絡（目前暫依 `db_desc` 的 `ref_network_unit` 順序，`7` 未對應）；
  - 初評風險暫取 `assess.CTRS`；
  - 沒有縣市欄位（對不到臺北市 12 區就算外縣市）；
  - 滿意度應回收的定義。
- 欄位表、代碼、各指標算法、file:// 開啟方式都在其 [CLAUDE.md](real-data/20261103/CLAUDE.md)，以那份為準。
- 目前的 `data.json` 是使用者提供的 14 筆資料，由使用者自己 commit（`726145f`）。**repo 公開**，換資料要不要 push 由使用者決定。先前的 420 筆虛構範例資料留在 commit `b300075`。
- real-data 另外修了幾個 v7 原有的版面問題，其中兩個**還沒帶進 v8**：
  - 效率頁處理流程的「小時」和數字重疊（`.eff-v79-flow-seg`）；
  - ≥900px 通報者頁長條標籤和上緣重疊（`.reporter-bar-chart` 上方留白）。
  - 結案率圓環數字的修法則兩邊都有。

---

## 7. 指標清單 `kpi/kpi.csv` 與資料庫規劃 `db_desc/`

**kpi.csv**（只在使用者本機）
- 依 v6 畫面整理，150–153 是 v8 新增的平台使用率。
- 檔案格式：UTF-8 含 BOM、CRLF，給 Excel 直接開；檔尾有一列 `,,,,,` 空白列，新增的列要插在它前面。
- 欄位：項次、主分頁、次分頁、指標名稱、圖表種類、重複項次、計算公式、是否依賴HIS資料。
- 「計算公式」以客戶原始清單 `kpi/original_list.xlsx` 為準，清單沒有的才依儀表板定義補。
  - 句尾【原清單無】＝儀表板有、原清單沒有；【差異】＝兩邊定義不一致。這兩種都是要跟客戶確認的項目。
  - xlsx 可用 Python 標準庫 `zipfile` 讀 `xl/sharedStrings.xml` 查內容。
- 「重複項次」由使用者維護；「是否依賴HIS資料」不依賴就留空。
- 平台使用率的【差異】：原清單是「(平台活躍使用者＆管理者人數/已開通帳號數)*100%」，儀表板依使用者指定改為「曾登入過 ÷ 總帳號數」。「活躍」的定義、分母是否只算已開通帳號，都待確認。

**db_desc/**
- 依 v6 畫面寫，不引用客戶原始清單內容。資料來源是通報平台 API 與醫院 HIS API。
- 表名前綴：`pf_` 平台、`his_` HIS、`ref_` 代碼與設定、`mart_` 衍生表、`sync_` 同步紀錄。
- **字串欄位一律 `text`**（使用者指定），不用 `varchar(n)`、不用 enum，允許值寫在欄位 note。
- 規格頁的連動：
  - 第 4 節資料表明細是依 DBML 產生後貼入的靜態 HTML。改 DBML 時，該節、頁首的表數／欄位數、第 5 節的指標對應要一起改。
  - 第 5 節的「項次」對應 kpi.csv 1–149，要全部涵蓋。
  - 150–153 平台使用率尚未納入，目前也**沒有帳號／登入紀錄的資料表**。
  - 第 9 節是待確認事項（兩邊 API 的實際欄位尚未核對）。

---

## 8. 本機驗證

- 環境沒有 Node；`python` 指令是 WindowsApps 的空殼。改用 repo 根目錄 `.tool/`（本機 uv 虛擬環境，已列入 `.gitignore`）的 uv ＋ Playwright（呼叫系統 Chrome），一律 `uv run python -I`。
- 本機伺服器：`cd .tool && uv run python -I -m http.server 8765 --bind 127.0.0.1 --directory ..`，開 `http://127.0.0.1:8765/tsghb-dashboard/v8/`。
- ≤899px 時主選單按鈕被藏起來，Playwright 要用 `page.evaluate(() => el.click())` 切頁，不能用 `locator.click()`。
- 常用尺寸：
  - 桌機：2560×1440、1920×1080、1536×864／730、1366×657、1280×720；
  - 平板：1024×768、820×1180；
  - 手機：390×844、360×740、320×640。
- 判斷爆版：
  - 文字超出 `overflow:hidden` 的祖先，就是被切掉；
  - 內容底部超出視窗、頁面又不能捲動，就是下緣被切；
  - 跟上一版比對時，逐一比較各元素的 `getBoundingClientRect`。AI 頁有動畫，用截圖 bytes 比對會有假差異。
- 唯一可接受的 console 錯誤是本機伺服器的 `/favicon.ico` 404。

---

## 9. 已知狀況

- **2026-11-05 實測**：從使用者目前的網路連 GitHub Pages 時，`185.199.109.153`、`185.199.110.153` 兩個 IP 的 HTTPS 在 TLS 握手時都被重設；HTTP 80 正常，另外兩個 IP（`.108`、`.111`）也正常。
  - 所有 `*.github.io` 都受影響，跟 repo 內容無關。
  - 瀏覽器出現「連線被重設」時，先用 `curl --resolve 主機:443:IP` 逐個 IP 測，不要先懷疑剛推上去的內容。
  - 暫時解法：在 hosts 檔固定 `.108`，或改用手機熱點。
- 模擬資料各頁不共用，改一個數字不會連動其他頁；要一致得自己對齊。
