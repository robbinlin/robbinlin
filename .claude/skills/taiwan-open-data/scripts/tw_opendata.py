#!/usr/bin/env python3
"""台灣開放資料下載工具（只用標準函式庫）。

用法：
  tw_opendata.py list
  tw_opendata.py search "關鍵字" [--limit N]
  tw_opendata.py dataset <datasetId>
  tw_opendata.py fetch <datasetId> [-o DIR] [--index N | --all]
  tw_opendata.py get <preset> [-o DIR] [--id 統編] [--lon X --lat Y] [--code 資料代碼] [--path API路徑] [--top N]
  tw_opendata.py download <URL> [-o DIR] [--name 檔名]

金鑰只從環境變數讀：TDX_CLIENT_ID / TDX_CLIENT_SECRET、CWA_API_KEY、MOENV_API_KEY。
"""
import argparse
import datetime as dt
import json
import os
import ssl
import sys
import time
import urllib.parse
import urllib.request

UA = "tw-opendata-skill/1.0"
CACHE_DIR = os.path.join(os.path.expanduser("~"), ".cache", "tw_opendata")


def _ctx():
    ctx = ssl.create_default_context()
    for ca in (os.environ.get("SSL_CERT_FILE"), os.environ.get("REQUESTS_CA_BUNDLE"), "/root/.ccr/ca-bundle.crt"):
        if ca and os.path.exists(ca):
            ctx.load_verify_locations(ca)
    return ctx


def http(url, data=None, headers=None, method=None, timeout=90, retries=3):
    url = urllib.parse.quote("".join(url.split()), safe=":/?&=%#;,+@$!~*()'[]")  # 中文、空白網址
    h = {"User-Agent": UA, "Accept": "*/*"}
    h.update(headers or {})
    if isinstance(data, (dict, list)):
        data = json.dumps(data).encode()
        h.setdefault("Content-Type", "application/json")
    elif isinstance(data, str):
        data = data.encode()
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            with urllib.request.urlopen(req, timeout=timeout, context=_ctx()) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            body = e.read()[:300].decode("utf-8", "replace")
            if e.code in (401, 403):
                sys.exit(f"HTTP {e.code}：需要金鑰或權限不足。{body}")
            last = f"HTTP {e.code}: {body}"
        except Exception as e:  # network
            last = repr(e)
        time.sleep(2 ** i)
    sys.exit(f"下載失敗：{url}\n{last}")


def save(content, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, name)
    with open(path, "wb") as f:
        f.write(content)
    print(f"已存檔 {path}（{len(content):,} bytes，擷取 {dt.date.today()}）")
    return path


def need_env(*names):
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        sys.exit("缺少環境變數 " + "、".join(missing) + "。請先註冊取得金鑰並設定（不要寫進程式碼）。詳見 references/sources.md")
    return [os.environ[n] for n in names]


# ---------------- data.gov.tw ----------------

def cmd_search(a):
    body = {"bool": [{"fulltext": {"value": a.query}}], "filter": [], "page_num": 1,
            "page_limit": a.limit, "tids": [], "sort": "_score_desc"}
    raw, _ = http("https://data.gov.tw/api/front/dataset/list", data=body, method="POST")
    p = json.loads(raw)["payload"]
    print(f"共 {p['search_count']} 筆，顯示前 {len(p['search_result'])} 筆")
    for r in p["search_result"]:
        fmt = ",".join(r.get("all_file_format_name") or [])
        print(f"#{r.get('nid')}\t{r['title']}\t{r['agency_name']}\t[{fmt}]\t{r.get('updatefreq_desc') or ''}")


def dataset_meta(ds_id):
    raw, _ = http(f"https://data.gov.tw/api/v2/rest/dataset/{ds_id}")
    return json.loads(raw)["result"]


def cmd_dataset(a):
    d = dataset_meta(a.id)
    print(f"#{d['datasetId']} {d['title']}")
    print(f"提供機關：{d.get('publisherOID')} / 授權：{d.get('license')} / 更新：{d.get('updateFrequency')} / 修改：{d.get('modifiedDate')}")
    print(f"說明：{d.get('description')}")
    if d.get("notes"):
        print(f"備註：{d['notes']}")
    for r in d.get("distribution", []):
        fields = ", ".join(f["name"] for f in r.get("resourceField", []))
        print(f"- [{r.get('resourceFormat')}] {r.get('resourceDescription')}\n  {r.get('resourceDownloadUrl')}\n  欄位：{fields}")


def download_dataset(ds_id, outdir, index=0, fmt=None):
    d = dataset_meta(ds_id)
    dist = d["distribution"]
    if fmt:
        dist = [r for r in dist if fmt.lower() in (r.get("resourceFormat") or "").lower()
                or fmt.lower() in r["resourceDownloadUrl"].lower()] or dist
    r = dist[index]
    url = r["resourceDownloadUrl"]
    ext = (r.get("resourceFormat") or "dat").lower()
    ext = {"壓縮檔": "zip"}.get(ext, ext)
    base = url.split("?")[0].rstrip("/").split("/")[-1]
    known = (".csv", ".json", ".xml", ".zip", ".xlsx", ".xls", ".ods", ".kml", ".pdf", ".txt", ".geojson")
    name = base if (base.lower().endswith(known) and "&" not in base and len(base) < 80) else f"ds{ds_id}_{index}.{ext}"
    print(f"來源：{d['title']}（data.gov.tw #{ds_id}）")
    raw, _ = http(url)
    return save(raw, outdir, name)


# ---------------- TDX ----------------

def tdx_token():
    cid, secret = need_env("TDX_CLIENT_ID", "TDX_CLIENT_SECRET")
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache = os.path.join(CACHE_DIR, "tdx_token.json")
    try:
        with open(cache) as f:
            c = json.load(f)
        if c.get("client_id") == cid and c["expires_at"] > time.time() + 60:
            return c["access_token"]
    except Exception:
        pass
    form = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid, "client_secret": secret})
    raw, _ = http("https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token",
                  data=form, headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    t = json.loads(raw)
    with open(cache, "w") as f:
        json.dump({"client_id": cid, "access_token": t["access_token"],
                   "expires_at": time.time() + int(t.get("expires_in", 3600))}, f)
    os.chmod(cache, 0o600)
    return t["access_token"]


# ---------------- presets ----------------

def q(s):
    return urllib.parse.quote(s, safe="/$=&?,:")


PRESETS = {
    "twse-daily": ("13 證交所 上市個股日成交", "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL", "twse_stock_day_all.json"),
    "twse-swagger": ("13 證交所 所有 API 清單", "https://openapi.twse.com.tw/v1/swagger.json", "twse_swagger.json"),
    "twse": ("13 證交所 任一路徑（--path /exchangeReport/...）", None, None),
    "tpex-daily": ("14 櫃買 上櫃日收盤", "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes", "tpex_daily_close.json"),
    "tpex-swagger": ("14 櫃買 所有 API 清單", "https://www.tpex.org.tw/openapi/swagger.json", "tpex_swagger.json"),
    "tpex": ("14 櫃買 任一路徑（--path /tpex_...）", None, None),
    "company": ("12 商工 GCIS + 02 g0v 以統編查公司（--id）", None, None),
    "farm-prices": ("15 農業部 農產品交易行情（--top 可選）", None, None),
    "town": ("09 國土測繪中心 經緯度→縣市鄉鎮村里（--lon --lat）", None, None),
    "realprice": ("08 實價登錄 本期全國 CSV zip", "https://plvr.land.moi.gov.tw/Download?type=zip&fileName=lvr_landcsv.zip", "lvr_landcsv.zip"),
    "nhi-pharmacy": ("10 健保 特約藥局（data.gov.tw #39284）", 39284, None),
    "nhi-clinic": ("10 健保 特約診所（#39283）", 39283, None),
    "nhi-hospital": ("10 健保 地區醫院（#39282）", 39282, None),
    "tourism-attraction": ("11 觀光署 景點 JSON zip（#7777）", 7777, "json"),
    "tourism-event": ("11 觀光署 活動 JSON zip（#7778）", 7778, "json"),
    "tourism-restaurant": ("11 觀光署 餐飲 JSON zip（#7779）", 7779, "json"),
    "calendar": ("03 辦公日曆表（#14718，--code 115 選民國年，預設全部年度）", 14718, None),
    "cwa": ("06 氣象署（--code F-C0032-001 等；需 CWA_API_KEY）", None, None),
    "moenv": ("07 環境部（--code aqx_p_432 等；需 MOENV_API_KEY）", None, None),
    "tdx": ("05 TDX（--path /api/basic/v2/...；需 TDX_CLIENT_ID/SECRET）", None, None),
}


def cmd_list(_):
    for k, v in PRESETS.items():
        print(f"{k:20s} {v[0]}")


def cmd_get(a):
    p = a.preset
    if p not in PRESETS:
        sys.exit(f"未知 preset：{p}，用 list 看清單")
    desc, url, name = PRESETS[p]
    out = a.out
    today = dt.date.today().strftime("%Y%m%d")

    if isinstance(url, int):
        if p == "calendar":
            d = dataset_meta(url)
            latest = {}  # 民國年 -> 最新一版（非 Google 行事曆格式）
            for i, r in enumerate(d["distribution"]):
                desc = r.get("resourceDescription", "")
                if "Google" not in desc and desc[:3].isdigit():
                    latest[desc[:3]] = (i, r["resourceDownloadUrl"])
            years = [a.code] if a.code else sorted(latest)
            print(f"來源：{d['title']}（data.gov.tw #14718）")
            for y in years:
                if y not in latest:
                    sys.exit(f"沒有民國 {y} 年；可用：{','.join(sorted(latest))}")
                raw, _ = http(latest[y][1])
                save(raw, out, f"calendar_{y}.csv")
            return
        return download_dataset(url, out, fmt=name)
    if url:
        raw, _ = http(url, timeout=180)
        return save(raw, out, name.replace(".", f"_{today}.", 1))

    if p in ("twse", "tpex"):
        if not a.path:
            sys.exit("請給 --path（先 get twse-swagger / tpex-swagger 看路徑）")
        base = "https://openapi.twse.com.tw/v1" if p == "twse" else "https://www.tpex.org.tw/openapi/v1"
        raw, _ = http(base + a.path)
        return save(raw, out, f"{p}_{a.path.strip('/').replace('/', '_')}_{today}.json")

    if p == "company":
        if not a.id:
            sys.exit("請給 --id 統編")
        ban = a.id.zfill(8)
        f = urllib.parse.quote(f"Business_Accounting_NO eq {ban}")
        gcis, _ = http(f"https://data.gcis.nat.gov.tw/od/data/api/5F64D864-61CB-4D0D-8AD9-492047CC1EA6?$format=json&$filter={f}&$skip=0&$top=50")
        g0v, _ = http(f"https://company.g0v.ronny.tw/api/show/{ban}")
        res = {"統編": ban,
               "gcis": json.loads(gcis or b"[]"),
               "g0v": json.loads(g0v).get("data"),
               "出處": ["經濟部商業發展署 商工行政資料開放平臺 data.gcis.nat.gov.tw",
                        "g0v 台灣公司資料 company.g0v.ronny.tw（資料來自經濟部、財政部）"],
               "擷取日期": str(dt.date.today())}
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if out:
            return save(txt.encode(), out, f"company_{ban}.json")
        print(txt)
        return

    if p == "farm-prices":
        u = "https://data.moa.gov.tw/Service/OpenData/FromM/FarmTransData.aspx"
        if a.top:
            u += f"?$top={a.top}"
        raw, _ = http(u, timeout=180)
        return save(raw, out, f"moa_farm_trans_{today}.json")

    if p == "town":
        if a.lon is None or a.lat is None:
            sys.exit("請給 --lon 經度 --lat 緯度")
        raw, _ = http(f"https://api.nlsc.gov.tw/other/TownVillagePointQuery/{a.lon}/{a.lat}")
        import xml.etree.ElementTree as ET
        root = ET.fromstring(raw)
        print(json.dumps({c.tag: c.text for c in root}, ensure_ascii=False, indent=2))
        return

    if p == "cwa":
        (key,) = need_env("CWA_API_KEY")
        code = a.code or "F-C0032-001"
        raw, _ = http(f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/{code}?Authorization={key}&format=JSON")
        return save(raw, out, f"cwa_{code}_{today}.json")

    if p == "moenv":
        (key,) = need_env("MOENV_API_KEY")
        code = a.code or "aqx_p_432"
        rows, off, lim = [], 0, 1000
        while True:
            raw, _ = http(f"https://data.moenv.gov.tw/api/v2/{code}?api_key={key}&format=json&limit={lim}&offset={off}")
            j = json.loads(raw)
            batch = j if isinstance(j, list) else j.get("records", [])
            rows += batch
            if len(batch) < lim or (a.top and len(rows) >= a.top):
                break
            off += lim
            time.sleep(1)
        return save(json.dumps(rows, ensure_ascii=False).encode(), out, f"moenv_{code}_{today}.json")

    if p == "tdx":
        if not a.path:
            sys.exit("請給 --path，例如 /api/basic/v2/Bike/Availability/City/Taipei")
        tok = tdx_token()
        sep = "&" if "?" in a.path else "?"
        raw, _ = http("https://tdx.transportdata.tw" + q(a.path) + f"{sep}$format=JSON",
                      headers={"Authorization": f"Bearer {tok}", "Accept-Encoding": "identity"})
        return save(raw, out, f"tdx_{a.path.strip('/').replace('/', '_')}_{today}.json")


def cmd_fetch(a):
    d = dataset_meta(a.id)
    n = len(d["distribution"])
    idxs = range(n) if a.all else [a.index if a.index is not None else n - 1]
    for i in idxs:
        download_dataset(a.id, a.out, index=i)


def cmd_download(a):
    raw, _ = http(a.url, timeout=300)
    name = a.name or a.url.rstrip("/").split("/")[-1].split("?")[0] or "download.dat"
    save(raw, a.out, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list").set_defaults(fn=cmd_list)
    s = sp.add_parser("search"); s.add_argument("query"); s.add_argument("--limit", type=int, default=10); s.set_defaults(fn=cmd_search)
    s = sp.add_parser("dataset"); s.add_argument("id"); s.set_defaults(fn=cmd_dataset)
    s = sp.add_parser("get"); s.add_argument("preset")
    s.add_argument("-o", "--out", default="data/raw")
    s.add_argument("--id"); s.add_argument("--lon", type=float); s.add_argument("--lat", type=float)
    s.add_argument("--code"); s.add_argument("--path"); s.add_argument("--top", type=int)
    s.set_defaults(fn=cmd_get)
    s = sp.add_parser("fetch", help="下載 data.gov.tw 資料集（預設最後一個檔案）")
    s.add_argument("id"); s.add_argument("-o", "--out", default="data/raw")
    s.add_argument("--index", type=int, help="第幾個檔案（0 起算，見 dataset 指令）"); s.add_argument("--all", action="store_true")
    s.set_defaults(fn=cmd_fetch)
    s = sp.add_parser("download"); s.add_argument("url"); s.add_argument("-o", "--out", default="data/raw"); s.add_argument("--name")
    s.set_defaults(fn=cmd_download)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
