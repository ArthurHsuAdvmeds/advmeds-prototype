---
name: dc-runtime
description: 修改 advmeds-prototype 裡用 dc-runtime＋React 渲染的頁面（tsghb-landing-page/<role>/、tsghb-quick-report/、spec/nhri_ms/write 與 result/；舊版 tsghb-doctor-landing-page/ 不要改）：<x-dc> 樣板、{{ }} 綁定、sc-* 屬性的寫法與已知陷阱，以及改完要重新產生的規格下載包 zip（tsghb-*-spec.zip、nhri-ms-spec.zip）。頁面裡看到 <x-dc>、DCLogic、renderVals、window.__resources，或要更新下載包時使用。
---

# dc-runtime 頁面

這些頁面 0.35–0.7 MB，**不要整份讀**。先列大綱再局部讀：
`.tool/.venv/Scripts/python.exe -I .claude/skills/find-content/scripts/outline.py tsghb-quick-report/index.html --js`

```html
<head>
  <script>window.__resources = { "<CDN 網址>": "./assets/js/<本地檔>" };</script>   <!-- 不可移除 -->
  <script src="./assets/js/dc-runtime.js"></script>
</head>
<body>
  <x-dc>
    <helmet><style>…:root 設計 token；版面樣式在最後一個 <style>（lp-*、qr-*）…</style></helmet>
    …版面，用 {{ 變數 }} 綁定…
  </x-dc>
  <script type="text/x-dc">
    class Component extends DCLogic { state = { … }; renderVals() { return { … }; } }
  </script>
</body>
```

## 規則

- `window.__resources` 不可移除：dc-runtime 靠這張表從本地 `assets/js/` 載入 React，少了離線就開不起來。
- `{{ 變數 }}` 只能綁 `renderVals()` 回傳物件的**頂層**鍵；`style="{{ 樣式物件 }}"` 是動態樣式的統一做法。
- 事件 `sc-camel-on-click="{{ handler }}"`（`sc-camel-xxx-yyy` → React 的 `xxxYyy`）；條件與迴圈 `<sc-if>`、`<sc-for list="{{ items }}" as="item">`；hover 樣式 `style-hover="…"`。
- 顏色一律用 `:root` 的設計 token，不寫死色碼；判定門檻這類常數只定義一處，畫面上的說明與判定都由它推導。
- 子資料夾頁面的資產路徑寫 `../assets/…`（landing page 各角色共用 `tsghb-landing-page/assets/`）。
- 這些頁原本是匯出工具產生的 base64 單檔 bundle，已拆成資產資料夾；從匯出工具重新匯出會蓋回打包版，要再拆一次。
- landing page 的正式實作是 Vue 3＋.NET Core 8，這裡的 HTML 只是參考原型；各角色頁 CLAUDE.md §6 有語法對照與元件拆分，版面或行為改了要一起更新。

## 樣板陷阱（看過 runtime 原始碼確認的）

- `<x-dc>` 裡的原始 HTML 會**先被瀏覽器當一般 DOM 解析**：`<img src="{{ x }}">` 會真的去抓 `{{ x }}`（404），`<input type="date" value="{{ x }}">` 會跳格式警告 → 改寫成 `sc-camel-src`、`sc-camel-value`。
- 布林屬性不能只寫名字：`disabled` 會被當成空字串（false）→ 寫 `disabled="disabled"` 或綁 `{{ 布林值 }}`。
- 文字節點裡的 `{{ 字串 }}` 會包一層 `<span>`，不能放進 `<option>` → 在 `renderVals()` 用 `React.createElement('option', …)` 產生陣列，樣板寫 `<sc-raw-select>{{ cityOptions }}</sc-raw-select>`；空白選項的灰字靠 `required`＋CSS `select:invalid`。
- `<helmet><style>` 也會經過 runtime 的字串處理：「空白＋小寫開頭的駝峰字＋`=`」會被改寫，data URI 裡**不要出現 `viewBox=`** 之類。

## 規格下載包（zip）

頁面、CLAUDE.md 或插圖有改就要重打，否則下載到的是舊版。

| 下載包 | 包內結構 |
| --- | --- |
| `tsghb-landing-page/tsghb-<role小寫>-spec.zip` | `tsghb-<role小寫>/` 下：`CLAUDE.md`（來自 `<role>/CLAUDE.md`）、`<role>/index.html`、`assets/js/*`、`assets/fonts/*`、`assets/img/` 只放該頁用到的 |
| `spec/nhri_ms/nhri-ms-spec.zip` | `nhri-ms/` 下：`CLAUDE.md`、`index.html`、`write/`、`result/`、`assets/**`（不含 zip 自己） |

先產生清單（每行「來源<TAB>zip 內路徑」，UTF-8），再用 `scripts/make_zip.ps1` 打包；`-Verify` 會解壓到暫存資料夾並印出路徑。PowerShell（repo 根目錄）：

```powershell
$role='orgMag'; $name='tsghb-orgmag'; $base='tsghb-landing-page'; $list="$env:TEMP\zip-list.txt"
$imgs = Select-String -Path "$base\$role\index.html" -Pattern 'assets/img/[^"'')\s]+' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
$lines = @("$base\$role\CLAUDE.md`t$name/CLAUDE.md", "$base\$role\index.html`t$name/$role/index.html")
$lines += Get-ChildItem "$base\assets\js","$base\assets\fonts" -File | ForEach-Object { "$base\assets\$($_.Directory.Name)\$($_.Name)`t$name/assets/$($_.Directory.Name)/$($_.Name)" }
$lines += $imgs | ForEach-Object { "$base\$_`t$name/$_" }
# nhri_ms 改成：Get-ChildItem spec\nhri_ms -Recurse -File | Where-Object Extension -ne '.zip' | ForEach-Object { … "nhri-ms/<相對路徑>" }
$lines | Out-File -Encoding utf8 $list
powershell -NoProfile -ExecutionPolicy Bypass -File .claude\skills\dc-runtime\scripts\make_zip.ps1 -Manifest $list -Out "$base\$name-spec.zip" -Verify
```

- 用解壓出來的頁面確認離線能開：`check_page.py "file:///<解壓路徑>/<name>/<role>/index.html"`（verify-page skill），console 不能有錯。
- 條目數對照舊包（landing page 每包約 115 個、nhri_ms 113 個），差很多就是清單漏了。
- `make_zip.ps1` 只能有 ASCII 字元：Windows PowerShell 5.1 會用系統字碼頁讀沒有 BOM 的腳本。
