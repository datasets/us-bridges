"""Print the exact values behind the README, charts and promotion claims.    python3 scripts/facts.py"""
import csv, pathlib, statistics as st
D = pathlib.Path(__file__).resolve().parent.parent / "data"
load = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8")))
s, p, dec = load("by-state.csv"), load("poor-bridges.csv"), load("by-decade-built.csv")
n, bad = sum(int(r["bridges"]) for r in s), sum(int(r["poor"]) for r in s)
print(f"bridges {n:,}, poor {bad:,} = {100 * bad / n:.2f}%, 1 in {n / bad:.1f}")
rank = sorted((r for r in s if r["type"] == "state"), key=lambda r: -int(r["poor"]) / int(r["bridges"]))
for r in rank[:15] + [r for r in rank if r["state"] == "Texas"]:
    print(r["state"], r["bridges"], r["poor"], r["poor_share"], "deck area", r["poor_deck_share"])
print("most bridges", max((int(r["bridges"]), r["state"]) for r in s), "most poor", max((int(r["poor"]), r["state"]) for r in s))
t = [int(r["daily_traffic"] or 0) for r in p]
print("daily traffic on poor bridges: total", f"{sum(t):,}", "median", st.median(t), "over 100,000:", sum(x > 100000 for x in t), "largest", max(t))
print("Iowa median traffic", st.median(int(r["daily_traffic"] or 0) for r in p if r["state_code"] == "IA"), "| median year built, all poor", st.median(int(r["year_built"]) for r in p))
print("weight limit", sum(r["open_status"] == "open with a weight limit" for r in p) / len(p), "closed", sum(r["open_status"] == "closed" for r in p))
print("by decade", {r["built"]: float(r["poor_share"]) for r in dec})
late = [r for r in dec if int(r["decade"]) >= 2000]
print("built since 2000", 100 * sum(int(r["poor"]) for r in late) / sum(int(r["bridges"]) for r in late))
print("counties", len(load("by-county.csv")))
