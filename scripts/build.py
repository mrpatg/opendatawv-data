"""Check every file and write the combined JSON and CSV files.

python3 scripts/build.py          check, then write
python3 scripts/build.py --check  check only, and fail if a written file is out of date
"""
import csv
import io
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
GOV = ROOT / "government"
errors = []


def fail(path, message):
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def load(path, validator):
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        fail(path, f"not valid YAML: {e}")
        return None
    found = list(validator.iter_errors(data))
    for e in found:
        where = ".".join(map(str, e.absolute_path)) or "file"
        hint = ' (put yes, no and dates in quotes)' if type(e.instance).__name__ in ("bool", "date") else ""
        fail(path, f"{where}: {e.message}{hint}")
    return None if found else data


def validator(name):
    schema = json.loads((ROOT / "schema" / name).read_text())
    return Draft202012Validator(schema, format_checker=FormatChecker())


def government():
    county_v, body_v = validator("county.schema.json"), validator("body.schema.json")
    counties, bodies, seen = [], [], {}
    for folder in sorted(p for p in (GOV / "counties").iterdir() if p.is_dir()):
        path = folder / "county.yaml"
        if not path.exists():
            fail(path, "missing")
            continue
        c = load(path, county_v)
        if c:
            if c["id"] != folder.name:
                fail(path, f"id must match its folder, {folder.name}")
            counties.append(c)
    slugs = {p.name for p in (GOV / "counties").iterdir() if p.is_dir()}
    if len(slugs) != 55 or len({c["fips"] for c in counties}) != len(counties):
        fail(GOV / "counties", "expected 55 counties with different FIPS codes")

    for path in sorted(GOV.rglob("*.yaml")):
        kind = path.relative_to(GOV).parts
        if kind in (("state.yaml",),) or kind[-1] == "county.yaml":
            continue
        local = len(kind) == 4 and kind[0] == "counties" and kind[2] == "bodies"
        shared = len(kind) == 2 and kind[0] in ("regional", "statewide")
        if not (local or shared):
            fail(path, "not in a folder the build reads")
            continue
        b = load(path, body_v)
        if not b:
            continue
        if b["id"] != path.stem:
            fail(path, f"id must match the file name, {path.stem}")
        if b["id"] in seen:
            fail(path, f"id is already used by {seen[b['id']]}")
        seen[b["id"]] = path.relative_to(ROOT)
        tie = "local" if local else kind[0]
        if b["tie"] != tie:
            fail(path, f"tie must be {tie} in this folder")
        if local and b["counties"] != [kind[1]]:
            fail(path, f"counties must be [{kind[1]}] in this folder")
        if tie == "statewide" and b["counties"] != ["all"]:
            fail(path, "counties must be [all] for a statewide body")
        if tie == "regional":
            for c in b["counties"]:
                if c not in slugs:
                    fail(path, f"{c} is not a county")
        bodies.append(b)
    has_bodies = {c for b in bodies if b["tie"] == "local" for c in b["counties"]}
    for c in counties:
        if c["status"] == "not_started" and c["id"] in has_bodies:
            fail(GOV / "counties" / c["id"] / "county.yaml", "status is not_started but bodies are listed")
    order = {"local": 0, "regional": 1, "statewide": 2}
    bodies.sort(key=lambda b: (order[b["tie"]], b["name"]))
    state = yaml.safe_load((GOV / "state.yaml").read_text())
    return {"state": state, "counties": counties, "bodies": bodies}


def table(path, key, numbers=()):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len({r[key] for r in rows}) != len(rows):
        fail(path, f"{key} repeats")
    for r in rows:
        for k, v in r.items():
            if k is None or v is None:
                fail(path, f"{r[key]}: wrong number of columns")
            elif not v.strip():
                fail(path, f"{r[key]}: {k} is blank")
        for k in numbers:
            try:
                r[k] = int(r[k])
            except (TypeError, ValueError):
                fail(path, f"{r[key]}: {k} is not a whole number")
    return rows


def bodies_csv(bodies):
    """One row per body. Lists are joined with semicolons, and nested answers give their status."""
    answers = ["what_it_does", "data_collected", "how_collected", "data_source", "used_for"]
    governance = ["kept_secure", "shared_with_agencies", "made_public", "sold"]
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "name", "level", "category", "counties", *answers, "where_public", *governance,
                "official_website", "source_urls", "last_checked"])
    for b in bodies:
        w.writerow([
            b["id"], b["name"], b["level"], b["category"], ";".join(b["counties"]),
            *(b[k] for k in answers), b["where_public"]["status"],
            *(b["data_governance"][k]["status"] for k in governance),
            b.get("official_website", ""), ";".join(b["source_urls"]), b["last_checked"],
        ])
    return f.getvalue()


def main():
    check = "--check" in sys.argv[1:]
    data = ROOT / "datasets"
    out = {GOV / "government.json": government()}
    for csv_path, key, numbers in (
        (data / "data-sources/data-sources.csv", "id", ()),
        (data / "population/county-population-2020.csv", "fips", ("population",)),
        (data / "population/state-population-1910-2020.csv", "year", ("year", "population")),
    ):
        out[csv_path.with_suffix(".json")] = table(csv_path, key, numbers)

    pop = out[data / "population/county-population-2020.json"]
    state = out[data / "population/state-population-1910-2020.json"]
    gov = out[GOV / "government.json"]
    if not errors:
        if sum(r["population"] for r in pop) != state[-1]["population"]:
            fail(data / "population", "county populations do not add up to the 2020 state total")
        if {(r["fips"], r["county"] + " County") for r in pop} != {(c["fips"], c["name"]) for c in gov["counties"]}:
            fail(data / "population", "counties do not match government/counties")

    path = data / "outlines/outlines.json"
    shapes = json.loads(path.read_text(encoding="utf-8"))["counties"]
    if {(s["id"], s["fips"]) for s in shapes} != {(c["id"], c["fips"]) for c in gov["counties"]}:
        fail(path, "counties do not match government/counties")

    if not errors:
        texts = {p: json.dumps(v, indent=1, ensure_ascii=False) + "\n" for p, v in out.items()}
        texts[GOV / "public-bodies.csv"] = bodies_csv(gov["bodies"])
        for path, text in texts.items():
            if check:
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    fail(path, "out of date; run python3 scripts/build.py")
            else:
                path.write_text(text, encoding="utf-8")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"OK: {len(gov['counties'])} counties, {len(gov['bodies'])} bodies, {len(texts)} files written by the build")


main()
