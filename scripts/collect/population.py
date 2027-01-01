"""Download Census Bureau files and rewrite the two population tables.

python3 scripts/collect/population.py

Needs only Python. Run scripts/build.py afterwards to update the JSON copies.
"""
import csv
import io
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "datasets" / "population"
BASE = "https://www2.census.gov/programs-surveys/decennial/2020/data/"
COUNTY_URL = BASE + "01-Redistricting_File--PL_94-171/West_Virginia/wv2020.pl.zip"
STATE_URL = BASE + "apportionment/apportionment.csv"


def get(url):
    print("Downloading", url)
    request = urllib.request.Request(url, headers={"User-Agent": "open-data-collector"})
    with urllib.request.urlopen(request, timeout=120) as r:
        return r.read()


def write(name, header, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"Wrote {name}: {len(rows)} rows")


# The geographic header file has one line per place. Summary level 050 is a county.
# Columns, counted from 0: 2 summary level, 9 county code, 86 name, 90 population.
archive = zipfile.ZipFile(io.BytesIO(get(COUNTY_URL)))
name = next(n for n in archive.namelist() if n.startswith("wvgeo"))
lines = archive.read(name).decode("latin-1").splitlines()
fields = [line.split("|") for line in lines]
counties = sorted((f[9], f[86], int(f[90])) for f in fields if f[2] == "050")
state_2020 = next(int(f[90]) for f in fields if f[2] == "040")
if len(counties) != 55 or sum(c[2] for c in counties) != state_2020:
    raise SystemExit("The county file is not what we expected; nothing was written.")

table = csv.DictReader(io.StringIO(get(STATE_URL).decode("utf-8-sig")))
state = sorted(
    (int(r["Year"]), int(r["Resident Population"].replace(",", "")))
    for r in table
    if r["Name"] == "West Virginia"
)
if [y for y, _ in state] != list(range(1910, 2021, 10)) or state[-1][1] != state_2020:
    raise SystemExit("The state file is not what we expected; nothing was written.")

write("county-population-2020.csv", ["fips", "county", "population"], counties)
write("state-population-1910-2020.csv", ["year", "population"], state)
