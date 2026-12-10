# mphr-line-generator

mPHR LINE 連結產生器：給行銷同仁用，把在 mPHR 後台查到的參數填進去，產生 LINE LIFF 連結（要做成 QR Code 的網址）。目前只產生網址，不產生 QR Code 圖。單檔 `index.html`，沒有外部套件。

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

## 驗證

改完用瀏覽器開，console 不能有錯誤，並用下面的輸入對照輸出（值都是虛構的）：

| 輸入 | `redirectProps` 應該是 |
| --- | --- |
| 授權子機構：`democloud`、`DEMO02`、群組 `12345` | `%7B%22channelOrgCode%22%3A%22democloud%22%2C%22orgCode%22%3A%22DEMO02%22%2C%22patientGroupId%22%3A12345%7D` |
| 授權子機構：`democloud`、`DEMO01`、不填群組 | `%7B%22channelOrgCode%22%3A%22democloud%22%2C%22orgCode%22%3A%22DEMO01%22%7D` |
| 課程頁：`orgId` 1001、`search` 運動、`categoryId` 20 | `%7B%22orgId%22%3A1001%2C%22search%22%3A%22%E9%81%8B%E5%8B%95%22%2C%22categoryId%22%3A20%7D` |
| 填寫表單：`formGid` 3f2a9c1e-5b7d-4e8a-9c6f-1a2b3c4d5e6f、`formCategory` 11 | `%7B%22formGid%22%3A%223f2a9c1e-5b7d-4e8a-9c6f-1a2b3c4d5e6f%22%2C%22formCategory%22%3A11%7D` |
