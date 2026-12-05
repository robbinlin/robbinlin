# 台灣公開資料來源細節（15 筆）

標記：✅ = 2026-11-28 實測回 200 且有資料；🔑 = 端點存在但需金鑰（實測 401／提示缺金鑰）；❓ = 未驗證，使用前先確認。

---

## 01～02 民間整理站（不是政府官方）

### 01 Taiwan Data API — SolobuildTW 🔑
- API：https://api.solobuildtw.com ✅（根路徑回 JSON，列出全部 72 個端點與是否需要金鑰）
- 方案／申請金鑰：https://solobuildtw.github.io/pricing/ ✅；文件：https://solobuildtw.github.io/api/ ✅
- 網站 https://solobuildtw.com 署名一人團隊
- 內容：政府公開資料包成同一套 API，精選 25 個、完整目錄 72 個：股票、天氣、空品、匯率、實價登錄、地震、公司、藥局。
- 金鑰：要；免費方案一天 20～50 次，看方案。環境變數 `SOLOBUILD_API_KEY`。
- 路徑格式 `/api/v1/<名稱>`，例：`/api/v1/stock`（上市股價）、`/api/v1/exchange`（台銀匯率）、`/api/v1/weather`、`/api/v1/aqi`、
  `/api/v1/institutional`（三大法人）、`/api/v1/usage?key=...`（用量查詢）；`/api/v1/health` 免金鑰。
  完整清單：`curl https://api.solobuildtw.com/`。金鑰傳法依文件（用量查詢用 `?key=`）。資料快取約 1 小時。
- 部分接口標「維護中」，上線前對照原始機關。

### 02 g0v 台灣公司資料 ✅ 免金鑰
- 作者 Ronny Wang；資料來自經濟部、財政部。
- `https://company.g0v.ronny.tw/api/show/{統編}` ✅ → `{"data":{"公司名稱":..,"資本總額(元)":..,"代表人姓名":..,...}}`
- `https://company.g0v.ronny.tw/api/search?q={名稱}` ✅ 用公司名稱／負責人搜尋

---

## 03～04 總入口

### 03 政府資料開放平臺（數位發展部）data.gov.tw
- 資料集 metadata：`GET https://data.gov.tw/api/v2/rest/dataset/{datasetId}` ✅
  → `result.title`、`result.distribution[].resourceDownloadUrl`、`resourceFormat`、`resourceField`（欄位）、`updateFrequency`、`publisher...`
- 關鍵字搜尋：`POST https://data.gov.tw/api/front/dataset/list` ✅（網站前端用的非正式 API，可能變動）
  body：`{"bool":[{"fulltext":{"value":"關鍵字"}}],"filter":[],"page_num":1,"page_limit":10,"tids":[],"sort":"_score_desc"}`
  → `payload.search_result[]`：`nid`（=datasetId）、`title`、`agency_name`、`all_file_format_name`、`all_url`、`updatefreq_desc`
- 全部資料集清單 CSV：`https://data.gov.tw/datasets/export/csv`（資料集 #6564）
- 例子：行政院人事行政總處〈中華民國政府行政機關辦公日曆表〉資料集 #14718 ✅，每年一個 CSV，欄位 `西元日期, 星期, 是否放假(0上班/2放假), 備註`。
- 文化部開放資料 11/16 起也改到這裡找。

### 04 六都資料平臺（下載檔，各自介面不同 ❓）
- 臺北市資料大平臺 data.taipei
- 新北市資料開放平臺 data.ntpc.gov.tw
- 桃園資料開放平台 opendata.tycg.gov.tw
- 臺中市政府資料開放平臺 opendata.taichung.gov.tw
- 臺南市政府資料開放平台 data.tainan.gov.tw
- 高雄市政府資料開放平台 data.kcg.gov.tw
- 建議：多數六都資料集也同步在 data.gov.tw，先用 03 搜尋取得 `resourceDownloadUrl`。

---

## 05～07 交通・天氣・環境（三個都要先註冊）

### 05 TDX 運輸資料流通服務（交通部）🔑
- 網站 https://tdx.transportdata.tw ；註冊 https://tdx.transportdata.tw/register ；金鑰在 會員中心 › 資料服務 › 資料存取金鑰 https://tdx.transportdata.tw/user/dataservice/key ；內容：公車到站、台鐵、高鐵、捷運、YouBike 等公共自行車即時資料。
- 金鑰：註冊會員拿 Client Id 和 Client Secret。環境變數 `TDX_CLIENT_ID`、`TDX_CLIENT_SECRET`。
- 取 Token（OIDC client_credentials）：`POST https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token`
  form：`grant_type=client_credentials&client_id=..&client_secret=..` → `access_token`（Token 存起來重複用）
- 呼叫：`GET https://tdx.transportdata.tw/api/basic/v2/...`，header `Authorization: Bearer <token>`
  例：`/api/basic/v2/Bike/Availability/City/Taipei?$format=JSON`（無 Token 實測 401 🔑）
- 限制：不登入一個 IP 一天 20 次；帶 Token 一個 IP 每分鐘最多 20 次。其他路徑以 TDX Swagger 為準。

### 06 氣象資料開放平臺（中央氣象署）🔑
- 網站 https://opendata.cwa.gov.tw ；登入後取授權碼 https://opendata.cwa.gov.tw/user/authkey ；內容：鄉鎮天氣預報、36 小時預報、紫外線、地震、颱風、日出日沒、潮汐。
- 金鑰：加入會員拿授權碼，沒帶會被擋。環境變數 `CWA_API_KEY`。
- 呼叫：`GET https://opendata.cwa.gov.tw/api/v1/rest/datastore/{資料代碼}?Authorization=<KEY>&format=JSON`
  例：`F-C0032-001`（一般天氣預報－今明 36 小時，無金鑰實測 401 🔑）。其他資料代碼查網站「資料清單」。

### 07 環境資料開放平臺（環境部）🔑
- 網站 https://data.moenv.gov.tw ；會員登入／註冊 https://data.moenv.gov.tw/login ；內容：空氣品質與預報、PM2.5、水質、資源回收量。
- 金鑰：註冊會員拿 API 金鑰。環境變數 `MOENV_API_KEY`。
- 呼叫：`GET https://data.moenv.gov.tw/api/v2/{資料代碼}?api_key=<KEY>&format=json&limit=1000&offset=0`
  例：`aqx_p_432`（空氣品質指標 AQI；無金鑰實測回「api_key 不存在。」🔑）。

---

## 08～11 生活・地點・醫療・觀光

### 08 實價登錄開放資料（內政部）下載檔
- 網站 https://plvr.land.moi.gov.tw/DownloadOpenData ✅
- 內容：買賣、租賃、預售屋成交；每月 1、11、21 日公布當期；同意使用規範後免費下載。
- 本期全國 CSV zip：`https://plvr.land.moi.gov.tw/Download?type=zip&fileName=lvr_landcsv.zip` ✅（~1.7MB，210 檔）
  - 檔名 `{縣市代碼}_lvr_land_{a|b|c}[ _build|_land|_park].csv`；a=買賣、b=預售屋、c=租賃。
  - 縣市代碼：a 臺北市、b 臺中市、c 基隆市、d 臺南市、e 高雄市、f 新北市、g 宜蘭縣、h 桃園市、i 嘉義市、j 新竹縣、k 苗栗縣、m 南投縣、n 彰化縣、o 新竹市、p 雲林縣、q 嘉義縣、t 屏東縣、u 花蓮縣、v 臺東縣、w 金門縣、x 澎湖縣、z 連江縣。
  - CSV 第 1 列中文欄名、第 2 列英文欄名（pandas `skiprows=[1]`）。
- 歷史季別：`DownloadSeason?season=115S2&type=zip&fileName=lvr_landcsv.zip` ❓（實測逾時，使用前確認或改從網站下載）

### 09 坐標查行政區（內政部國土測繪中心）✅ 免金鑰
- `GET https://api.nlsc.gov.tw/other/TownVillagePointQuery/{經度}/{緯度}` ✅ 回 XML
  → `ctyName`（縣市）、`townName`（鄉鎮市區）、`villageName`（村里）、各代碼、地段。
- 大量點位請加延遲；可只對唯一座標查詢後快取。

### 10 健保資料開放平台（中央健康保險署）下載檔，每天更新
- 網站 https://info.nhi.gov.tw
- 下載網址（由 data.gov.tw 查得，✅）：
  - 藥局 #39284、診所 #39283、地區醫院 #39282、區域醫院 #39281、醫學中心 #39280
  - 實際 URL 形如 `https://info.nhi.gov.tw/api/iode0000s01/Dataset?rId=...`；**請用 `tw_opendata.py dataset <id>` 取最新 rId**，不要硬寫。
- 欄位：醫事機構代碼、名稱、種類、電話、地址、分區業務組、特約類別、服務項目、診療科別、終止合約或歇業日期、固定看診時段、備註、縣市別代碼、合約起日。CSV 有 BOM。

### 11 觀光資訊資料庫（交通部觀光署）下載檔
- 網站 https://media.taiwan.net.tw
- JSON zip（✅ 景點已實測 ~3MB）：
  - 景點 #7777：`https://media.taiwan.net.tw/XMLReleaseAll_public/v2.0/Zh_tw/Attraction-json.zip`
  - 活動 #7778：`.../Zh_tw/Event-json.zip`
  - 餐飲 #7779：`.../Zh_tw/Restaurant-json.zip`
  - 旅宿：❓ 用 `search "旅館 觀光資訊資料庫"` 查 datasetId
- 附經緯度，可上地圖；也有 XML 版。

---

## 12～15 商業・財經・農產（皆免金鑰）

### 12 商工行政資料開放平臺（經濟部商業發展署）✅
- 網站 https://data.gcis.nat.gov.tw（首頁寫 510 個資料集、60 支 API）
- 公司登記基本資料（依統編）：
  `GET https://data.gcis.nat.gov.tw/od/data/api/5F64D864-61CB-4D0D-8AD9-492047CC1EA6?$format=json&$filter=Business_Accounting_NO eq {統編}&$skip=0&$top=50` ✅
  → `Company_Name, Company_Status_Desc, Capital_Stock_Amount, Paid_In_Capital_Amount, Responsible_Name, Company_Location, Register_Organization_Desc, ...`
- 其他 API（商業登記、依名稱查詢等）的 GUID 請到網站 API 清單確認，❓ 不要猜。

### 13 臺灣證券交易所 OpenAPI ✅
- Base：`https://openapi.twse.com.tw/v1`；Swagger：`https://openapi.twse.com.tw/v1/swagger.json` ✅（約 143 支，可列出所有路徑）
- 例：`/exchangeReport/STOCK_DAY_ALL` ✅ 上市個股日成交（Date 民國年 `1151127`、Code、Name、TradeVolume、TradeValue、OpeningPrice、HighestPrice、LowestPrice、ClosingPrice、Change、Transaction）
- 其他：上市公司基本資料、財務報表、公司治理 → 從 swagger.json 找路徑。另有使用規範，上線前看一次。

### 14 證券櫃檯買賣中心 OpenAPI ✅
- Base：`https://www.tpex.org.tw/openapi/v1`；Swagger：`https://www.tpex.org.tw/openapi/swagger.json` ✅（約 225 支）
- 例：`/tpex_mainboard_daily_close_quotes` ✅ 上櫃日收盤（Date、SecuritiesCompanyCode、CompanyName、Close、Change、Open、High、Low、Average、TradingShares、TransactionAmount…）
- 涵蓋上櫃、興櫃、創櫃公司與債券資料。

### 15 農業資料開放平臺（農業部）✅
- 網站 https://data.moa.gov.tw
- 農產品交易行情：`GET https://data.moa.gov.tw/Service/OpenData/FromM/FarmTransData.aspx` ✅
  → 交易日期（民國 `115.11.28`）、種類代碼、作物代號、作物名稱、市場代號、市場名稱、上價、中價、下價、平均價、交易量。
  可加 `$top`、`$skip`；其他篩選參數（日期區間、作物名稱）❓ 依平台文件確認。
- 另有產銷履歷、農業氣象 → 用網站或 data.gov.tw 搜尋。

---

## 用之前 4 件事
1. **授權**：《政府資料開放授權條款》不限目的、免授權金，要標示原資料提供機關，不含專利和商標。證交所、實價登錄另有規範。
2. **金鑰不要寫進網頁**：放後端環境變數，不要傳上程式碼庫。
3. **看清楚次數限制**：TDX 不登入一 IP 一天 20 次；換 Token 每分鐘 20 次、Token 重複用。SolobuildTW 免費一天 20～50 次。
4. **網址會搬家**：做好的工具每個月檢查一次資料還有沒有在更新。

---

## 延伸主題（2026-11-30 搜尋實測）

### 人口
- 戶政司〈村里戶數、單一年齡人口〉#77132：`https://www.ris.gov.tw/rs-opendata/api/v1/datastore/ODRP014/{民國年月}?page={1..}` ✅
  欄位 `district_code`（前 5 碼=縣市代碼）、`site_id`（縣市+鄉鎮區）、`village`、`household_no`、`people_total`、`people_age_000_m`…
  11510 共 7,781 里、總人口 2,320 萬。

### 運動・健康
| # | 資料集 | 機關 | 粒度 | 年份 | 備註 |
|---|---|---|---|---|---|
| 24375 | 運動城市調查各縣市規律運動現況 | 運動部 | 縣市／性別／年齡／BMI | 民國 102–112 | 長表，`分析標的` 13 類；規律運動用 `分析內容=7333規律運動`。102 年縣市值與整體不一致 |
| 22849 | 全國運動場館資訊 | 運動部 | 場館（經緯度） | 每年 | 1.5 萬筆，縣市為 5 碼代碼，含面積、設施類別 |
| 31169 | 社區健走步道 | 國健署 | 步道 | 每年 | 公里數、消耗熱量 |
| 41653 / 71520 | 步道（觀光署）／林業保育署自然步道 | 觀光署／農業部 | 步道 | | |
| 41652 / 90135 | 自行車道 | 觀光署／國土管理署 | | | |
| 121203 / 134784 | 臺北市各區運動中心／場地使用情形 | 臺北市體育局 | | | |
| 168068 | 桃園市游泳池及國民運動中心來館人次 | 桃園市體育局 | | | |
| 14418 | 歷年 18 歲以上過重及肥胖率 | 國健署 | 全國 | 2008–2013 | Big5 |
| 14421 | 102 年過重及肥胖率－依縣市 | 國健署 | 縣市 | 2013 | Big5 |
| 173404 | 國人體位過重及肥胖盛行率 | 國健署 | | | 內容是各調查連結 |
| 152383 | 30–70 歲四大非傳染病死亡機率 | 國健署 | 全國×性別 | 民國 101–113 | Big5 |
| 14461 / 14463 | 18 歲以上每日／目前吸菸率 | 國健署 | 全國 | 每 2 年 | |
| 14425 | 歷年惡性腫瘤發生率 | 國健署 | | | |
| 5965 / 46077 | 死因統計 | 衛福部統計處 | | 每年 | ZIP |
| 40593–40596 | 勞工健康體能常模 | 勞動部勞研所 | | | |

---

## 大型寬表資料集（2026-12-05 實測）

方法：從 data.gov.tw 全部 52,839 個資料集清單（`https://data.gov.tw/datasets/export/csv`）篩出欄位 ≥15、
CSV/JSON、非預算書的候選，再實際下載數列數與欄位數。**清單上的「資料量」欄不可靠**
（運動場館寫 0、實際 15,001 筆），只能當線索；「主要欄位說明」可用來數欄位。

| # | 資料集 | 機關 | 欄 | 實測筆數 | 備註 |
|---|---|---|---|---|---|
| 36845 | 電子發票載具客源地區統計 | 財政部財政資訊中心 | 15 | 108 萬 | 113 MB |
| 32944 | 15 歲以上現住人口按性別、年齡、婚姻狀況及教育程度分 | 內政部戶政司 | 61 | 14.1 萬 | |
| 6289 | 大專校院境外學生人數統計 | 教育部統計處 | 20 | 18.1 萬 | |
| 145512 | 台閩縣市鄉鎮市區原住民族人口－按性別族別 | 原民會 | 23 | 15 萬 | |
| 54293 等 | ○○市公司登記資料－各行業 | 經濟部商業發展署 | 16 | 台北市零售批發 11.5 萬 | 依縣市×行業切檔 |
| 137372 / 139700 / 139728 / 173898 | 新北市實價登錄 買賣／預售／租賃 | 新北市地政局 | 28–35 | 4.5–7 萬 | |
| 138834 / 103038 / 119913 | 臺中市實價登錄 | 臺中市地政局 | 32 | 1.6–5.7 萬 | |
| 9617 / 9622 / 9618 | 高中科別、大專科系學生數、陸生數 | 教育部統計處 | 25–29 | 2.9–4.6 萬 | |
| 73252 | 國家公園生物多樣性－物種調查點 | 國家公園署 | 24 | 3.6 萬 | |
| 136896 | 臺北市各里人口數按年齡分 | 臺北市民政局 | 107 | 1.7 萬 | 寬表 |
| 177113 | 臺中市警察局 114 年 12 月交通事故 | 臺中市警察局 | 53 | 1.4 萬 | 每月一檔 |
| 152910 | 台灣自來水公司水質歷史資料 | 台水 | 52 | 1.3 萬 | |
| 41903 | 漁筏基本資料 | 農業部 | 132 | ≥1 萬 | 農業部 API 單次上限 1 萬筆，需分頁 |
| 7296 / 40388 / 70680 | 毛豬交易、種豬拍賣、木材市價 | 農業部 | 36–45 | ≥1 萬 | 同上 |
| 139722 / 139723 | 新北市新聞稿／活動訊息 | 新北市研考會 | 21 / 41 | 行數 51 萬／32 萬 | 內文含換行，實際筆數較少；適合文字分析 |

雲端量不到：環境部（要 api_key，例：PM2.5 化學成分 59 欄、點源網格排放量 62 欄）、
新竹縣市／臺東／高雄部分主機（拒絕雲端連線），可在本機用 `fetch` 下載。
