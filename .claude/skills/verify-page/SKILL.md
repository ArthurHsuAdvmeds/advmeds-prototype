---
name: verify-page
description: 在本機用瀏覽器實際開啟 advmeds-prototype 的頁面做檢查：多種寬度截圖、console 錯誤與例外、載入失敗、左右捲與文字被切（爆版）、file:// 能不能開、和參考截圖疊圖比對。改完任何頁面後、push 之前，或使用者說「爆版」「跑版」「console 有錯」「手機版怪怪的」「打不開」時使用。不需要 Node：用 uv 環境裡的 Playwright 呼叫系統 Chrome。
---

# 驗證頁面

## 環境

- Python 一律用 repo 根目錄 `.tool/` 的 uv 環境：`.tool/.venv/Scripts/python.exe -I`（`-I` 要加；`.tool/` 已列入 `.gitignore`）。
  不要用 PATH 上的 `python`（Windows 上可能是商店空殼）。
- `.tool/` 不存在時建立（不用 `playwright install`，腳本用 `channel="chrome"` 叫系統的 Chrome）：
  ```bash
  mkdir .tool && cd .tool && uv init --bare --name advmeds-tool -p 3.12 && uv add playwright pillow && cd ..
  ```

## 一次檢查（最常用）

```bash
PY=.tool/.venv/Scripts/python.exe
CHECK=.claude/skills/verify-page/scripts/check_page.py
$PY -I $CHECK spec/flow_que/                                   # 預設 1920、1440、390
$PY -I $CHECK spec/flow_que/ --widths 1440,1024,761,760,390,320
$PY -I $CHECK "spec/tsghb_commend/#back/mobile" --file         # file:// 直接開檔也要能用
$PY -I $CHECK tsghb-dashboard/v8/ --widths 1536,1366,1024,390 --clip
$PY -I $CHECK spec/tsghb_commend/back/#note --eval "document.querySelectorAll('tbody tr').length"
```

- 給 repo 內路徑時自己起本機 http 伺服器（跟 GitHub Pages 一樣走 http）；`--file` 改用 file://；也可以直接給網址（含線上版）。
- 每個寬度回報：console 錯誤／警告、頁面例外、載入失敗、左右捲時超出的元素；`--clip` 另列被 `overflow:hidden` 切掉的文字。
- `--eval` 依序執行 JS（點按鈕、切分頁），有回傳值會印出來；`--full` 另存整頁截圖；`--touch` 讓 ≤760 寬模擬觸控。
- **用 Read 看截圖**（`--out`，預設系統暫存資料夾下 `advmeds-check/`）確認畫面，不要只看數字。
- 結束碼 1＝有問題。`ERR_ABORTED`（切換頁換 iframe）只算警告；本機伺服器的 `/favicon.ico` 404 已排除。

## 寬度怎麼挑

- 照截圖做的：先用截圖的 CSS 寬度比對一次（截圖寬 ÷ 瀏覽器縮放，見 screenshot-replica skill）。
- 該資料夾 CLAUDE.md「修改須知」列的寬度與流程照走（例：儀表板 `tsghb-dashboard/CLAUDE.md` §8 的尺寸表；spec 系列 375、320 不可左右捲）。
- 斷點兩側各一個（例：761／760、1024／1023、900／899）。

## 跟參考截圖比對

```bash
$PY -I .claude/skills/screenshot-replica/scripts/img_tool.py diff spec/flow_que/ref/original.png <截圖> --out <資料夾>
```

輸出差異比例、差最多的橫條，以及 `diff.png`（紅＝不同）、`overlay.png`（錯位會有重影），用 Read 看。
資料不同造成的差異是正常的，看框線、區塊位置與字級。

## 要點擊、填表的流程

`--eval` 不夠時，在 scratchpad 寫一次性的 Playwright 腳本（不要放進 repo）：

- `sys.stdout.reconfigure(encoding="utf-8")`，不然中文輸出在 cp950 會出錯。
- React 控制的 input：用原生 setter 設值再發 `input` 事件（`<select>` 發 `change`），直接設 `value` 不會生效。
- 被 CSS 藏起來的按鈕（例：儀表板 ≤899px 的主選單）用 `page.evaluate("el => el.click()", handle)`，`locator.click()` 會等不到。
- 會用到 sessionStorage 的頁面，每個寬度開新的 context 才是乾淨的初始狀態（`check_page.py` 已這樣做）。

想親手互動、看實際字型渲染時，也可以用 Claude in Chrome 開線上或本機頁面；固定寬度截圖與 console 統計仍以本腳本為準。
