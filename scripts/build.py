"""Build data/*.csv from archive/ (written by scripts/fetch.py).
    python3 scripts/build.py        (standard library only)

by-state.csv, by-county.csv and by-decade-built.csv: bridges in good, fair and poor condition.
poor-bridges.csv: every bridge in poor condition. Stops if the grouped totals don't agree with each other
and with the list, if a code is unknown, or if the inventory shrinks a lot.
"""
import collections, csv, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATES = {s.split(":")[0]: s.split(":")[1] for s in """AL:Alabama AK:Alaska AZ:Arizona AR:Arkansas CA:California CO:Colorado
CT:Connecticut DE:Delaware DC:District_of_Columbia FL:Florida GA:Georgia HI:Hawaii ID:Idaho IL:Illinois IN:Indiana IA:Iowa KS:Kansas
KY:Kentucky LA:Louisiana ME:Maine MD:Maryland MA:Massachusetts MI:Michigan MN:Minnesota MS:Mississippi MO:Missouri MT:Montana
NE:Nebraska NV:Nevada NH:New_Hampshire NJ:New_Jersey NM:New_Mexico NY:New_York NC:North_Carolina ND:North_Dakota OH:Ohio OK:Oklahoma
OR:Oregon PA:Pennsylvania RI:Rhode_Island SC:South_Carolina SD:South_Dakota TN:Tennessee TX:Texas UT:Utah VT:Vermont VA:Virginia
WA:Washington WV:West_Virginia WI:Wisconsin WY:Wyoming PR:Puerto_Rico GU:Guam VI:US_Virgin_Islands""".split()}
TERRITORIES = ("PR", "GU", "VI")
OPEN = {"A": "open", "B": "open, weight limit recommended but not posted", "D": "open, temporary supports",
        "E": "temporary bridge open", "G": "new, not yet open", "K": "closed", "P": "open with a weight limit",
        "R": "open with another limit"}


def stop(message):
    raise SystemExit("build: " + message)


# The inventory's text fields hold some HTML codes (P&amp;L RAILWAY, 50&#39; W., RIO CA&#209;AS): turn them back into
# the characters they stand for. Only full codes are touched, so "US 11&15; STATE.RD" and "C&O CANAL" stay as they are.
ENTITY = re.compile(r"&(?:amp|quot|apos|lt|gt|#\d{2,4});")


def unescape(text):
    return ENTITY.sub(lambda m: html.unescape(m.group(0)), text)


def load(name):
    return list(csv.DictReader(open(ROOT / "archive" / name, encoding="utf-8")))


counties, abbr = {}, {}
for r in load("counties.csv"):
    counties[r["state_fips"] + r["county_fips"]] = r["county"]
    abbr[r["state_fips"]] = r["state"]
source = json.loads((ROOT / "archive" / "sources.json").read_text())


def grouped(name, key):
    """{group: [good, fair, poor, deck area, poor deck area]}"""
    out = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in load(name):
        c, k = r["BRIDGE_CONDITION"], key(r)
        if c not in ("G", "F", "P"):
            stop(f"{name}: unknown condition {c!r}")
        out[k]["GFP".index(c)] += int(r["bridges"])
        out[k][3] += int(r["deck_area"])
        out[k][4] += int(r["deck_area"]) if c == "P" else 0
    if sum(sum(v[:3]) for v in out.values()) != source["bridges"]:
        stop(f"{name}: groups don't add up to {source['bridges']}")
    return out


def counts(v):
    n = sum(v[:3])
    return [n, *v[:3], round(100 * v[2] / n, 1)]


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


COUNTS = ["bridges", "good", "fair", "poor", "poor_share"]
state = grouped("by-state.csv", lambda r: r["STATE_CODE_001"])
if set(state) - set(abbr) or len(state) < 52:
    stop(f"states: {sorted(state)}")
rows = [[STATES[abbr[k]].replace("_", " "), abbr[k], "territory" if abbr[k] in TERRITORIES else "state", *counts(v),
         round(v[3]), round(100 * v[4] / v[3], 1)] for k, v in state.items()]
write("by-state.csv", ["state", "state_code", "type", *COUNTS, "deck_area_m2", "poor_deck_share"], sorted(rows))
county = grouped("by-county.csv", lambda r: (r["STATE_CODE_001"], (r["COUNTY_CODE_003"] or "").zfill(3)))
unnamed = sorted(k for k in county if k[0] + k[1] not in counties)
if sum(sum(county[k][:3]) for k in unnamed) > 700:
    stop(f"counties without a name: {unnamed}")
write("by-county.csv", ["county_fips", "county", "state_code", *COUNTS],
      sorted([a + b if (a, b) not in unnamed else "", counties.get(a + b, ""), abbr[a], *counts(v)] for (a, b), v in county.items() if (a, b) not in unnamed))


def decade(r):
    y = int(r["YEAR_BUILT_027"] or 0)
    if not 1600 < y <= int(source["retrieved"][:4]):
        stop(f"year built {y}")
    return max(1890, y // 10 * 10)


write("by-decade-built.csv", ["decade", "built", *COUNTS],
      [[k, "before 1900" if k == 1890 else f"{k}s", *counts(v)] for k, v in sorted(grouped("by-year.csv", decade).items())])
poor, seen, bad = [], set(), collections.Counter()
for r in load("poor.csv"):
    code, st = r["OPEN_CLOSED_POSTED_041"].strip(), abbr[r["STATE_CODE_001"]]
    if code and code not in OPEN:
        stop(f"open/closed code {code!r}")
    key = (r["STATE_CODE_001"], r["STRUCTURE_NUMBER_008"].strip())
    if key in seen:
        stop(f"structure number repeats: {key}")
    seen.add(key)
    lat, lon = float(r["LATDD"] or 0), float(r["LONGDD"] or 0)
    where = [f"{lat:.5f}", f"{lon:.5f}"]
    if not (13 < lat < 72 and (lon < -64 or lon > 140)):
        where = ["", ""]
        bad["no usable position"] += 1
    clean = lambda c: " ".join(unescape(r[c]).replace("*", " ").strip(" '\"").split())
    rebuilt = r["YEAR_RECONSTRUCTED_106"] if int(r["YEAR_RECONSTRUCTED_106"] or 0) > 1600 else ""
    c = r["STATE_CODE_001"] + (r["COUNTY_CODE_003"] or "").zfill(3)
    poor.append([f"{st}-{key[1]}", st, counties.get(c, ""), c if c in counties else "", key[1], clean("FACILITY_CARRIED_007"), clean("FEATURES_DESC_006A"),
                 clean("LOCATION_009"), r["YEAR_BUILT_027"], rebuilt, r["ADT_029"], r["YEAR_ADT_030"], int(r["TRAFFIC_LANES_ON_028A"] or 0) or "",
                 r["STRUCTURE_LEN_MT_049"], r["LOWEST_RATING"], OPEN.get(code, ""), *where])
if len(poor) != sum(v[2] for v in state.values()):
    stop(f"{len(poor)} poor bridges listed, {sum(v[2] for v in state.values())} counted")
write("poor-bridges.csv", ["bridge_id", "state_code", "county", "county_fips", "structure_number", "carries", "crosses", "location", "year_built",
                           "year_rebuilt", "daily_traffic", "traffic_year", "lanes", "length_m", "lowest_rating", "open_status",
                           "latitude", "longitude"], sorted(poor, key=lambda p: (p[1], p[3], p[4])))
print("unnamed counties", unnamed, dict(bad))
