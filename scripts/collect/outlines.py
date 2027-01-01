"""Download the USGS boundary file and redraw the county and town outlines.

pip install -r scripts/collect/requirements-outlines.txt
python3 scripts/collect/outlines.py                  download the file, then draw
python3 scripts/collect/outlines.py path/to/file.zip  draw from a copy you already have

USGS replaces this file in place, so a later run can give different shapes.
"""
import hashlib
import json
import re
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import geopandas as gpd

OUT = Path(__file__).resolve().parents[2] / "datasets" / "outlines" / "outlines.json"
URL = "https://prd-tnm.s3.amazonaws.com/StagedProducts/GovtUnit/GPKG/GOVTUNIT_West_Virginia_State_GPKG.zip"
# The copy behind the published outlines, and the date USGS published it.
KNOWN = {"c6611be6b9aa386cc91e05685212e1e9f86a6d715211a5970f912bf1d944afa2": "2026-02-12"}
METERS = 26917  # UTM zone 17N, so distances below are in meters
WIDTH = 10000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def slug(name):
    return re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")


with tempfile.TemporaryDirectory() as tmp:
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        source = Path(tmp) / "boundaries.zip"
        print("Downloading", URL)
        urllib.request.urlretrieve(URL, source)
    published = KNOWN.get(sha256(source))
    with zipfile.ZipFile(source) as z:
        member = next(n for n in z.namelist() if n.endswith(".gpkg"))
        gpkg = z.extract(member, tmp)
    counties = gpd.read_file(gpkg, layer="GU_CountyOrEquivalent").to_crs(METERS)
    towns = gpd.read_file(gpkg, layer="GU_IncorporatedPlace").to_crs(METERS)

counties = counties.sort_values("COUNTY_NAME").reset_index(drop=True)
towns = towns.sort_values("PLACE_NAME").reset_index(drop=True)
if len(counties) != 55:
    raise SystemExit(f"Expected 55 counties, found {len(counties)}; nothing was written.")

exact = counties.geometry.copy()
# Counties are simplified together so that shared borders still meet.
counties["geometry"] = counties.simplify_coverage(250)
towns["geometry"] = towns.simplify(30)
left, bottom, right, top = counties.total_bounds
scale = WIDTH / (right - left)


def xy(x, y):
    return round((x - left) * scale), round((top - y) * scale)


def path(shape):
    out = ""
    for part in getattr(shape, "geoms", [shape]):
        for ring in [part.exterior, *part.interiors]:
            points = []
            for c in ring.coords:
                p = xy(c[0], c[1])
                if not points or points[-1] != p:
                    points.append(p)
            if len(points) > 3:
                out += "M" + "L".join(f"{a} {b}" for a, b in points[:-1]) + "Z"
    return out


def box(shape):
    west, south, east, north = shape.bounds
    return [*xy(west, north), *xy(east, south)]


def label(shape):
    p = shape.representative_point()
    return list(xy(p.x, p.y))


county_rows = []
for r in counties.itertuples():
    inner = r.geometry.buffer(-4000)  # keeps labels away from the border
    county_rows.append({
        "id": slug(r.COUNTY_NAME), "name": r.COUNTY_NAME, "fips": r.STCO_FIPSCODE,
        "at": label(r.geometry if inner.is_empty else inner), "box": box(r.geometry), "d": path(r.geometry),
    })

town_rows = []
for r in towns.itertuples():
    shape = r.geometry.buffer(0)
    area = [c.intersection(shape).area for c in exact]
    order = sorted(range(55), key=lambda i: -area[i])
    # A sliver under 1% of the town is a drawing error, not a second county.
    town_rows.append({
        "name": r.PLACE_NAME,
        "counties": [county_rows[i]["id"] for i in order if area[i] > 0.01 * r.geometry.area],
        "at": label(r.geometry), "d": path(r.geometry),
    })

if published:
    credit = f"published {published}, built from US Census Bureau TIGER/Line Shapefiles, 2025"
else:
    credit = "publication date not recorded, built from US Census Bureau TIGER/Line Shapefiles"
    print("This is a different copy from the one behind the published outlines.")
    print("Look up its date, then add it to KNOWN in this script.")
result = {
    "source": f"USGS National Boundary Dataset for West Virginia, {credit}. Simplified for display. Not legal boundaries.",
    "source_url": URL,
    "size": [WIDTH, round((top - bottom) * scale)],
    "counties": county_rows,
    "towns": town_rows,
}
OUT.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"Wrote {OUT.name}: {len(county_rows)} counties, {len(town_rows)} towns")
