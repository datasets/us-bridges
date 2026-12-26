About 42,000 road bridges in the United States are in poor condition, one in every 15. Iowa has the most, about 4,400, which is nearly one in five of its bridges. This dataset counts bridges in good, fair and poor condition by state, county and age, and lists every one rated poor.

The figures are from June 2025, the newest the Bureau of Transportation Statistics has released. The Federal Highway Administration has since put out 2026 figures, which [ARTBA, a road builders' group, reports](https://artbabridgereport.org/) as slightly lower: about 41,000 poor bridges, and 18% in Iowa. Updated annually by the Bureau; we look for a new release every three months (see Upkeep).

## What stands out

- **It depends hugely on the state.** Nearly one in five bridges is poor in Iowa and more than one in six in West Virginia, against about one in 80 in Texas, which has more bridges than any other state, about 57,000.
- **Most poor bridges are quiet ones.** Half of them carry fewer than about 230 vehicles a day. In Iowa half carry fewer than 40. By deck area, only 10% of Iowa's bridges are poor.
- **Some are not.** Nearly 200 poor bridges have more than 100,000 vehicles a day. All together, poor bridges are crossed about 160 million times a day.
- **Old bridges are worse.** Three in ten bridges built in the 1900s and 1910s are poor. Of those built since 2000, fewer than one in 100 are.
- **Not all poor bridges are open to everything.** More than four in ten have a weight limit, and about 2,800 are closed.

## Data

- `data/by-state.csv`: one row for each state, the District of Columbia, Puerto Rico and the US Virgin Islands, with the number of bridges, how many are `good`, `fair` and `poor`, and `poor_share`. `poor_deck_share` does the same by deck area, so a long bridge counts for more.
- `data/by-county.csv`: the same counts for about 3,200 counties.
- `data/by-decade-built.csv`: the same counts by the decade the bridge was built.
- `data/poor-bridges.csv`: every bridge in poor condition, with the road it carries, what it crosses, year built, daily traffic, position and whether it is open.

## Caveats

- **Poor does not mean unsafe.** Inspectors rate the deck, the beams or arches, the supports or the culvert from 0 to 9, and [the worst rating decides](https://www.law.cornell.edu/cfr/text/23/490.409): 7 or more is good, 5 or 6 fair, 4 or less poor. A poor bridge needs repair and closer watching. [Federal rules](https://www.law.cornell.edu/cfr/text/23/650.313) require a bridge that can't carry legal loads to be posted with a weight limit or closed. About 200 poor bridges are listed as needing a limit that had not yet been put up.
- **Only bridges on public roads and longer than 20 feet (6 metres) are counted,** so most footbridges and railway bridges are left out, as are small culverts.
- **Traffic figures are rough.** They come from different years, closed bridges keep the traffic they had before, and a few figures are plainly wrong. One small two-lane bridge in West Virginia is listed with 600,500 vehicles a day.
- **Names are as each state typed them,** often shortened. Structure numbers are the state's own. In 10 Puerto Rico names the inventory has ¥ where the name has Ñ (CA¥O for CAÑO); these are kept as published.
- **Two bridges have no county** and are left out of the county file. Eight counties have no bridges listed, so they have no row.

## Source and licence

Source: US Federal Highway Administration, National Bridge Inventory, as published by the [Bureau of Transportation Statistics](https://geodata.bts.gov/datasets/national-bridge-inventory) in its National Transportation Atlas Database, retrieved 23 December 2026. County names are from the [Census Bureau](https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt). The counts and the list as downloaded are in [`archive/`](https://github.com/datasets/us-bridges/tree/main/archive); the full table has about 100 columns for each of the 624,000 bridges.

Licence: US public domain. The [dataset's licence note](https://www.arcgis.com/home/item.html?id=bd1b6ee967134ea68fac351cef461b5e) says "This work is available for unrestricted public use." DataHub worked out the shares and tidied the names.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-bridges/blob/main/.github/workflows/update.yml) looks for new figures on the 13th of February, May, August and November. The build stops if the totals don't agree with each other or a code is unknown. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
