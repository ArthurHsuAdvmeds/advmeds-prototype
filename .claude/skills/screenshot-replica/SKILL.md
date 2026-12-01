---
name: screenshot-replica
description: 照使用者附的正式系統截圖或設計稿，在 advmeds-prototype 仿製成單檔 HTML 原型，再依要求加欄位、分頁、對話框或拿掉元件（三總北投 spec 系列的做法：換算縮放、量尺寸、取色、虛構資料、只放外觀的元件、自排手機版、sessionStorage、通報前臺／後臺切換瀏覽頁、規格文件分「使用者定的／原型自己定的／待確認」）。使用者說「依照附圖」「照截圖仿製」「根據 ref 裡的圖片做原型」「這是點開來的畫面」「在這頁新增一個 Tab／欄位」「拿掉…」時使用，也用在修改既有的 spec/tsghb_* 原型。
---

# 照截圖仿製＋改規格

範例：`spec/tsghb_commend/`（前後臺＋對話框）、`spec/flow_que/`（表格欄位）、`spec/tsghb_doctor_sub/`（設計稿＋共用 form.js）。
先讀其中最像的那份 CLAUDE.md，後臺 Header、對話框、表格的實際尺寸都記在裡面，可以直接沿用。

## 0. 截圖與個資

- 正式系統截圖有個案姓名、身分證字號、電話：**不進 repo**。使用者放在 `<資料夾>/ref/` 的，馬上在根目錄 `.gitignore` 加 `<資料夾>/ref/`（附註解）；貼在對話裡的不另存。
- 畫面資料全部換成虛構的：沿用既有人物（個案王小美、登入者陳怡君、其他人林志豪、醫師王大明），身分證用 `A123456789`（遮罩 `A12345****`）。
- `design/` 裡的設計稿會被部署，放之前確認沒有真實帳號或個資。

## 1. 量

工具：`.tool/.venv/Scripts/python.exe -I .claude/skills/screenshot-replica/scripts/img_tool.py`

```bash
img_tool.py info ref/original.png --zoom 1.25                  # 截圖大小與換算後的 CSS 大小
img_tool.py scan ref/original.png --col 600 --to 200 --zoom 1.25   # 直向同色區段 → Header 高、間距
img_tool.py scan ref/original.png --row 120 --zoom 1.25        # 橫向 → 寬度、左右內距
img_tool.py pick ref/original.png 30,20 700,140                # 取色
img_tool.py crop ref/original.png 0 0 400 120 --scale 3        # 放大細節，再用 Read 看
```

- 先確定縮放：截圖寬 ÷ 瀏覽器寬。例：2420 寬＝1936 寬開 125%（`--zoom 1.25`），換算後字級會剛好是 14／16／18／20／24；設計稿多半是 2 倍圖（`--zoom 2`）。
- 頁面捲軸約 7px：1536 寬的視窗內容只有 1528。比對時用內容寬度。
- 顏色先找設計 token（[new-prototype 樣板](../new-prototype/templates/page.html) 的 `:root`），沒有的才用截圖取色，寫在 `:root` 並註明「截圖取色」。
- 後臺圖示是 Font Awesome 6（jsDelivr `@fortawesome/fontawesome-free@6.5.2`），逐一比對選對圖示；FA 沒有的（雙色頭像）用 SVG 畫。
- 量到的規格寫進 CLAUDE.md「版面」表，之後改版面對照用。

## 2. 做

- 單檔 `index.html`（HTML＋CSS＋JS），從 [new-prototype 的 page.html](../new-prototype/templates/page.html) 開始；院徽從既有 spec 資料夾複製 `assets/img/logo-tsghb.png`。
- **既有部分只放外觀**（選單、通知、篩選、列上按鈕…可以按但沒有動作），清單寫進 CLAUDE.md「只放外觀」。
- 使用者要求的部分做成真的能操作：新增／檢視／編輯／移除、驗證訊息（紅框＋紅字）、`Esc`／點外面關對話框、焦點回到觸發的按鈕、完成提示（「已新增…」）。
  使用者輸入一律用 `textContent` 放進畫面。對話框照正式系統同類對話框的樣子（尺寸見 `spec/tsghb_commend/CLAUDE.md` §2）。
- 使用者說「拿掉」的，畫面和資料一起拿掉（不再存那個欄位）。
- 示範資料要留著 → `sessionStorage`，鍵名 `<資料夾>:<資料>-vN`，**欄位改了就換 N**；預設資料放 `DEFAULT_*` 常數。
- 手機版：截圖通常只有電腦版，≤760px 自己排（表格改一筆一張卡片、篩選一個一行、Header 只留通知＋漢堡），375、320 寬整頁不可左右捲；文件註明「原型自己排的」。

## 3. 通報前臺＋後臺

- `front/index.html`、`back/index.html` 各自是單檔；資料夾根的 `index.html` 是切換瀏覽頁，從 [templates/switcher.html](templates/switcher.html) 複製（`#front`、`#back/mobile` 可分享）。
- 兩頁共用同一份資料：同一個 sessionStorage 鍵與預設資料，每次打開都重讀。程式兩邊各一份 → 文件寫明「改規則兩邊一起改」。
- front／back 有改就換切換頁的 `?v=`：`push-live/scripts/bump_version.py <資料夾>`。

## 4. 比對與交付

- `verify-page` 用截圖的 CSS 寬度截圖，`img_tool.py diff 參考圖 截圖` 看疊圖，目標是區塊位置差 0–2px；再看手機寬度與 console。
- CLAUDE.md 照 [new-prototype 的 doc-template.md](../new-prototype/templates/doc-template.md)，**一定要分**：
  - **使用者定的**（粗體，原話的意思）；
  - **原型自己定的**（為了能操作補的規則、手機版排法）；
  - **待確認（給了正式規則就改掉）**。
- 使用者一輪一輪改（「1. 移除… 2. 拿掉…」）：每輪把規則同步進 CLAUDE.md，再照 push-live 上線；新原型記得補總覽頁卡片（new-prototype）。
