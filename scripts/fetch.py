"""Download counts and the list of poor bridges from the US National Bridge Inventory into archive/.
    python3 scripts/fetch.py        (standard library only, about a minute)

The Bureau of Transportation Statistics serves the inventory (624,000 bridges) through an open query
service. This asks it for grouped totals by state, county and year built, and for every bridge in poor
condition, so the full 100-column table is not downloaded. Also reads county names from the Census Bureau.
"""
import csv, datetime, hashlib, io, json, pathlib, time, urllib.parse, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
LAYER = "https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0"
COUNTIES = "https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt"
POOR = ["STATE_CODE_001", "COUNTY_CODE_003", "STRUCTURE_NUMBER_008", "FACILITY_CARRIED_007", "FEATURES_DESC_006A",
        "LOCATION_009", "YEAR_BUILT_027", "YEAR_RECONSTRUCTED_106", "ADT_029", "YEAR_ADT_030", "TRAFFIC_LANES_ON_028A",
        "STRUCTURE_LEN_MT_049", "OPEN_CLOSED_POSTED_041", "LOWEST_RATING", "LATDD", "LONGDD"]
PAGE = 2000


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


def query(**params):
    params = {"where": "1=1", "f": "json", "returnGeometry": "false", **params}
    r = json.loads(get(LAYER + "/query?" + urllib.parse.urlencode(params)))
    if "error" in r:
        raise SystemExit(f"fetch: {r['error']}")
    return r


def pages(**params):
    rows = []
    while True:
        r = query(resultOffset=len(rows), resultRecordCount=PAGE, **params)
        rows += [f["attributes"] for f in r["features"]]
        if not r["features"] or not r.get("exceededTransferLimit"):
            return rows
        time.sleep(0.5)


def write(name, header, rows):
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    (ARCHIVE / name).write_text(text.getvalue(), encoding="utf-8")
    files.append({"name": name, "rows": len(rows), "sha256": hashlib.sha256(text.getvalue().encode()).hexdigest()})


ARCHIVE.mkdir(exist_ok=True)
files = []
layer = json.loads(get(LAYER + "?f=json"))
stats = [{"statisticType": "count", "onStatisticField": "OBJECTID", "outStatisticFieldName": "bridges"},
         {"statisticType": "sum", "onStatisticField": "DECK_AREA", "outStatisticFieldName": "deck_area"},
         {"statisticType": "sum", "onStatisticField": "ADT_029", "outStatisticFieldName": "traffic"}]
for name, by in (("state", ["STATE_CODE_001"]), ("county", ["STATE_CODE_001", "COUNTY_CODE_003"]), ("year", ["YEAR_BUILT_027"])):
    group = by + ["BRIDGE_CONDITION"]
    rows = pages(groupByFieldsForStatistics=",".join(group), orderByFields=",".join(group), outStatistics=json.dumps(stats))
    write(f"by-{name}.csv", group + ["bridges", "deck_area", "traffic"],
          [[r[g] for g in group] + [r["bridges"], round(r["deck_area"] or 0), r["traffic"] or 0] for r in rows])
rows = pages(where="BRIDGE_CONDITION='P'", outFields=",".join(POOR), orderByFields="STATE_CODE_001,COUNTY_CODE_003,STRUCTURE_NUMBER_008,OBJECTID")
write("poor.csv", POOR, [[r[c] for c in POOR] for r in rows])
total = query(returnCountOnly="true")["count"]
write("counties.csv", ["state", "state_fips", "county_fips", "county"],
      [r[:3] + [r[4]] for r in csv.reader(io.StringIO(get(COUNTIES).decode("utf-8")), delimiter="|")][1:])
(ARCHIVE / "sources.json").write_text(json.dumps({
    "retrieved": datetime.date.today().isoformat(), "layer": LAYER, "counties": COUNTIES, "bridges": total,
    "edited": datetime.datetime.fromtimestamp(layer["editingInfo"]["dataLastEditDate"] / 1000, datetime.timezone.utc).date().isoformat(),
    "description": layer["description"].split("The data describes")[0].strip(), "files": files}, indent=1) + "\n")
print(f"{total} bridges, {len(rows)} poor")
