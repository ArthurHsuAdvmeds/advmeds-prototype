# mphr-line-generator

mPHR LINE 連結產生器：給行銷同仁用，把在 mPHR 後台查到的參數填進去，產生 LINE LIFF 連結；右欄連結下方再把連結做成 QR Code（樣式、顏色、LOGO 可自訂，見「QR Code」一節）。單檔 `index.html`；外部套件只有 QR Code 用的兩個 CDN 函式庫。

## 連結規則

規則來自享健康平台（mPHR）的 LIFF 功能，平台改了這裡要跟著改。

畫面上的「LIFF 類型」下拉選單對應 `redirect` 的值。一律用通用入口的 LIFF（LINE Developers 裡 Endpoint 是 `…/liff-login?c=<機構代碼>`），授權子機構、入群也一樣：

`https://liff.line.me/<LIFF ID>?redirect=<LIFF 類型>&redirectProps=<JSON 的 URL 編碼>`

以前授權子機構另有授權專用的 LIFF（`/liff-quickauth`，參數直接接在連結後面），現在已經不用，統一用通用入口，這個工具也不產生那種連結。

- `redirect` 是前端的頁面名稱，不是網址路徑；大寫開頭，大小寫要完全一樣（`integratedHealthCheckUpCYI` 開不起來，要寫 `IntegratedHealthCheckUpCYI`）。
- 頁面參數一律寫進 `redirectProps`。直接接在連結後面不會傳到頁面：授權子機構實測過，加入 LINE 正常，但沒有授權。
- `redirectProps` 是 JSON 再用 `encodeURIComponent` 編碼。ID 類（`orgId`、`categoryId`、`patientGroupId`、`type`、`formCategory`）是數字，不加引號；`formGid` 是 GUID，要加引號；沒有參數就不帶 `redirectProps`。
- 授權子機構、入群（`LiffQuickauth`）：
  - `orgCode` 通常是子機構，也可以和 `channelOrgCode` 一樣。
  - 不帶 `patientGroupId` 就只授權、不入群。
  - 帶了的話，系統會先確認群組在 `orgCode` 那個機構底下，是才加群；所以群組在母機構底下時，`orgCode` 填母機構代碼。

## LIFF 類型清單（`PAGES`）

`index.html` 的 `PAGES` 是「LIFF 類型」下拉選單的選項：`id` 就是 `redirect` 的值（選單上顯示成「中文名稱（id）」），`fields` 是 `redirectProps` 的欄位，依序組成 JSON。新的 LIFF 類型加進 `PAGES` 即可；欄位型別有 `int`（數字）、`code`（英數代碼）、`guid`（GUID，字串，格式不對只警告）、`str`（文字，照原樣）、`choice`（從選項選一個數字）。欄位加 `req: true` 是必填：沒填就不產生連結。

授權子機構（一列一個連結）和「其他頁面」（自己填 `redirect` 和 JSON）是特例，欄位寫在 HTML 裡。

各頁面的欄位哪些必填，平台沒講明，一般頁面的欄位都當選填，留白就不帶。例外是填寫表單（`FormResponse`）：`formGid`、`formCategory` 都設成必填，因為沒有 `formGid` 就不知道開哪一份表單；兩個都必填是照使用者給的範例連結判斷的。頁面的中文名稱和說明是依 `redirect` 名稱判斷的，實際以前端為準。

## 實作注意

- JSON 自己照欄位順序組字串，不用 `JSON.stringify(物件)`，key 的順序和數字的寫法才固定。
- 「其他頁面」的 JSON 先用 `JSON.parse` 檢查，再用 `compactJson()` 只去掉字串外的空白。不要改成 parse → stringify：會把 `40.0` 變成 `40`、大整數失真。
- 代碼、數字、LIFF ID 欄位會做 NFKC（全形英數改半形，中文輸入法常打出全形）；關鍵字照原樣。
- 貼整段 LIFF 連結（`https://liff.line.me/…`、`line://app/…`）只取 ID，後面的參數忽略。
- 輸入的內容不存 localStorage、不上傳。範例資料都是虛構的：repo 公開，不要放真實的 LIFF ID、機構代碼、群組 ID。

## QR Code

照 [qr.ioi.tw](https://qr.ioi.tw/zh/) 的客製功能做，只做「網址」一種內容：QR Code 的內容就是產生出來的連結。多個連結（授權子機構）時上方有選單切換，另有「全部下載」（檔名用每列的名稱或機構代碼）。

- **函式庫**（jsDelivr，固定版本並加 SRI）：`qrcode-generator@2.0.4` 只用來算黑白格（`isDark`），點、角落、LOGO 都是自己畫成 SVG；`jsqr@1.4.0` 用來試掃，第一次用到才載入。換版本要重算 `integrity`（jsDelivr 的 `…/flat` API 有每個檔的 sha256；`.min.js` 是 jsDelivr 自動產生的，不要對它加 SRI）。CDN 載入失敗時連結照常產生，QR 區塊只顯示提示。
- **可調的項目**：快速樣式、點（方形／圓角／圓點）、角落外框（跟點一樣／方形／圓角／圓環）、角落內框（跟點一樣／方形／圓角／圓點）、四種顏色、透明背景、LOGO（圖片或文字；大小、周圍留白）、圖片寬高、四周留白、容錯率、密度（版本）；下載 PNG／JPG／WEBP／SVG，或複製圖片（PNG）。參考站的「LOGO 水平／垂直位置」沒做：LOGO 偏離中心容易蓋到角落定位方塊。
- **PNG／JPG／WEBP**：把 SVG 畫進 canvas 再輸出；圖片 LOGO 在 canvas 上另外畫，不靠 SVG 裡的 `<image>`（有些瀏覽器會漏畫或把 canvas 鎖住）。SVG 下載檔裡的 LOGO 是內嵌的 data URL；上傳的點陣圖超過 1024px 先縮小。
- **LOGO 清點**：LOGO 一律放正中間，被 LOGO（含周圍留白）碰到的格子整格清掉；「字外框」不清點。LOGO 不能蓋到角落的 9×9 範圍，格數太少時自動縮小。文字 LOGO 的寬度是「大小」的 1.5 倍（扁長條面積小，不放寬字會太小）。從「不放」改成有 LOGO 時，容錯率 L／M 會自動改成 H。
- **圓點樣式的對齊圖形**（第 2 版以上的 5×5 小方塊）畫成實心圓環＋中心點，不拆成散點：拆開時 jsQR 在一格 7px 以上幾乎都讀不出來（手機的解碼器同樣靠它校正）。位置用 `alignCenters()` 依規格公式算。
- **會讀不出來的設計**（實測，第 9 版）：角落用圓點拼成（圓點＋跟點一樣）；外框、內框形狀差太多（方形外框配圓點內框、圓環外框配方形內框）。解碼器（jsQR、ZXing）會斜著量定位方塊的比例，形狀不搭時斜向比例就不對。快速樣式都避開了這些組合。
- **試掃**：每次樣式改變（防抖 300ms）把圖以一格 5、8、12px 各畫一次（鋪白底，等於印在白紙上）給 jsQR 讀：三次都讀到且內容等於連結才顯示「讀得出來」，只讀到一部分顯示「不太穩定」，都讀不到顯示「讀不出來」，並由 `qrHints()` 依設定給建議。jsQR 比手機嚴格，試掃通過仍建議印之前用手機掃一次。
- 另有顏色對比檢查（QR 碼要比背景深、WCAG 對比 3 以上），和透明背景、留白少於 2 格的提醒。
- 樣式設定和 LOGO 只放記憶體，不存 localStorage；「清除」只清參數，不動 QR 樣式，「重設樣式」才回到預設（經典黑白、容錯 M、1024px、留白 2 格）。

## 驗證

改完用瀏覽器開，console 不能有錯誤，並用下面的輸入對照輸出（值都是虛構的）：

| 輸入 | `redirectProps` 應該是 |
| --- | --- |
| 授權子機構：`democloud`、`DEMO02`、群組 `12345` | `%7B%22channelOrgCode%22%3A%22democloud%22%2C%22orgCode%22%3A%22DEMO02%22%2C%22patientGroupId%22%3A12345%7D` |
| 授權子機構：`democloud`、`DEMO01`、不填群組 | `%7B%22channelOrgCode%22%3A%22democloud%22%2C%22orgCode%22%3A%22DEMO01%22%7D` |
| 課程頁：`orgId` 1001、`search` 運動、`categoryId` 20 | `%7B%22orgId%22%3A1001%2C%22search%22%3A%22%E9%81%8B%E5%8B%95%22%2C%22categoryId%22%3A20%7D` |
| 填寫表單：`formGid` 3f2a9c1e-5b7d-4e8a-9c6f-1a2b3c4d5e6f、`formCategory` 11 | `%7B%22formGid%22%3A%223f2a9c1e-5b7d-4e8a-9c6f-1a2b3c4d5e6f%22%2C%22formCategory%22%3A11%7D` |

QR Code 改了畫法要再確認：每個快速樣式和預設 LOGO（大小 22%、留白 1 格）的試掃都要顯示「讀得出來」；四種格式各下載一次，用 jsQR 解回來要等於連結；`file://` 直接開檔也要能試掃；擋掉 `cdn.jsdelivr.net` 時連結照常產生。
