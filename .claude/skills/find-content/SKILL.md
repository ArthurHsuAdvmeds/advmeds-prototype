---
name: find-content
description: 找出 advmeds-prototype 裡某個功能、畫面、規則、資料或常數在哪個資料夾、哪個檔案、哪幾行，並即時列出全部頁面（大小、技術、規格文件、總覽頁有沒有連、git 狀態）。使用者用口語或功能名稱指某個原型（總目錄、北投儀表板、前臺／後臺、備註、次專科、進度欄、沙崙、肌少症、快速通報、入口頁、QR code、小工具…）而不確定位置時使用；要改 0.3 MB 以上的大檔（tsghb-dashboard 各版、dc-runtime 頁）前，先用它列出區塊與行號，不要整份讀。
---

# 找內容

## 查找順序（由快到慢）

1. 根目錄 CLAUDE.md §1：專案地圖＋「口語對照」，先定位資料夾。
2. 該資料夾的 CLAUDE.md／README.md：規則、資料常數、待確認都在那裡，以它為準。
3. 還是不確定 → `repo_map.py 關鍵字`：列出相關頁面，並找出所有規格文件裡提到關鍵字的行。
4. 大檔 → `outline.py`：列出區塊與起訖行號，再用 Read 的 `offset`／`limit` 只讀那一段。
5. 最後才 Grep 程式本體。

在 repo 根目錄執行（`.tool` 不存在時見 verify-page skill 的「環境」）：

```bash
PY=.tool/.venv/Scripts/python.exe
$PY -I .claude/skills/find-content/scripts/repo_map.py                    # 全部頁面
$PY -I .claude/skills/find-content/scripts/repo_map.py 備註 sessionStorage
$PY -I .claude/skills/find-content/scripts/outline.py tsghb-dashboard/v8/index.html | grep 'id="v8-'
$PY -I .claude/skills/find-content/scripts/outline.py tsghb-quick-report/index.html --js
$PY -I .claude/skills/find-content/scripts/outline.py spec/tsghb_commend/back/index.html --find "NOTE_KEY|CURRENT_USER"
```

- `repo_map.py` 欄位：路徑｜KB｜總覽（根目錄 index.html 有連到＝✓）｜git（新＝未追蹤、改＝已修改、略＝ignore）｜技術｜標題｜最近的規格文件。
  「總覽」空白的新頁＝忘了補卡片；git「新」或「改」的可能是別的工作階段做到一半的東西，不要碰。
- `outline.py` 預設列 `<style>`／`<script>` 區塊（起訖行）、`<x-dc>`、帶 id 的 `<section>`／`<dialog>`、註解分隔標題、全大寫常數；
  `--js` 加列函式與 dc-runtime 元件的方法，`--ids` 列所有 id，`--find 正規式` 列符合的行。

## 大檔的讀法

- **tsghb-dashboard/v\***：逐版疊加，同一個選擇器常被好幾層覆寫，**最後一層才算數**。
  新修改都在檔尾的 `<style id="vN-…">`／`<script id="vN-…">`；先 `outline.py … | grep 'id="v'` 看層次，規則見 `tsghb-dashboard/CLAUDE.md` §4。
- **dc-runtime 頁**（landing page、快速通報、肌少症）：版面在 `<x-dc>`，程式在 `<script type="text/x-dc">` 的 `class Component`；寫法見 dc-runtime skill。
- 單檔 spec 原型：腳本開頭是資料常數，`:root` 是顏色。

## 資料與常數在哪

| 資料夾 | 位置 |
| --- | --- |
| `tsghb-dashboard/v8/` | 平台使用率：`<script id="v8-platform-usage-behavior">` 的 `USAGE_UNITS`；模擬資料散在各段常數，各頁不共用 |
| `tsghb-dashboard/real-data/20261103/` | `data.json`；程式在檔尾 `<script id="real-data">`，欄位改名只改 `normalizeCase()` 與檔頭代碼表 |
| `tsghb-quick-report/` | x-dc 腳本開頭 `TYPES`、`SEED_CASES`（改了要同步本機 `account.csv`）、`entryFor()`、`guard()` |
| `tsghb-landing-page/<role>/` | 各頁 x-dc 腳本的 `state`／`renderVals()`；插圖在共用 `../assets/img/` |
| `spec/tsghb_commend/` | front、back 各一份：`DEFAULT_NOTES`、`NOTE_KEY`、`CURRENT_USER`（兩邊要一模一樣）；後臺另有 `HISTORY` |
| `spec/tsghb_doctor_sub/` | `assets/form.js`：`SUB_SPECIALTIES`、`DEFAULT_PROFILE`、`AREA_CODES`；表單 HTML 在 front、back 各一份 |
| `spec/flow_que/` | 腳本開頭 `STEPS`、`RECORDS` |
| `spec/nhri_ms/` | 門檻 `massT`／`asmBmiT`／`strT`／`calfT`／`waistCalfT`；write、result 兩頁同步 |
| `spec/SSEGSC_dashboard/` | 資料 `assets/mock-data.js`（`DATA_THROUGH`）；`index.html` 分 ①常數與門檻～⑦主頁面 |
| `mphr-line-generator/` | `PAGES`（LIFF 類型與欄位） |
| `small_tool/` | 共用 `assets/tool.js`（`SmallTool.mount()`）、`tool.css`、`json.js`；各工具頁給 `convert()` |
| `flow-chart/` | 解析與排版 `flowchart.js`；語法說明在 `README.md` |

常數改名或搬家時，順手更新這張表。
