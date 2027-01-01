"""Start a dataset from one or more CSV files.

python3 scripts/new_dataset.py <id> <file.csv> [more.csv ...]

Copies the files into datasets/<id>/, tidies the column names, guesses each column's type
and writes a dataset.yaml with TODO wherever a person has to fill something in.
It doesn't change any value in the data.
"""
import csv
import re
import sys
from datetime import date
from itertools import combinations
from pathlib import Path

import yaml

from datasets import convert

ROOT = Path(__file__).resolve().parents[1]
TYPES = ("integer", "number", "date", "url")


def snake(name):
    name = re.sub(r"[^a-z0-9]+", "_", re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name.strip()).lower()).strip("_")
    return name if re.match("[a-z]", name) else "column_" + name


def guess(values):
    filled = [v for v in values if v]
    for kind in TYPES:
        try:
            for v in filled:
                convert(v, {"type": kind})
        except ValueError:
            continue
        if filled:
            return kind
    return "text"


def find_key(header, rows):
    for size in (1, 2):
        for columns in combinations(range(len(header)), size):
            values = [tuple(r[i] for i in columns) for r in rows]
            if rows and len(set(values)) == len(rows) and all(all(v) for v in values):
                return [header[i] for i in columns]
    return None


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    name, sources = sys.argv[1], [Path(a) for a in sys.argv[2:]]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise SystemExit("The id uses lowercase letters, numbers and hyphens, such as road-bridges.")
    folder = ROOT / "datasets" / name
    if folder.exists():
        raise SystemExit(f"datasets/{name} already exists.")

    files, fields, output = [], {}, {}
    for source in sources:
        with source.open(encoding="utf-8-sig", newline="") as f:
            table = list(csv.reader(f))
        if len(table) < 2:
            raise SystemExit(f"{source}: needs a row of column names and at least one row of data.")
        header, rows = [snake(c) for c in table[0]], [r for r in table[1:] if r]
        if len(set(header)) != len(header):
            raise SystemExit(f"{source}: two columns have the same name.")
        for number, r in enumerate(rows, start=2):
            if len(r) != len(header):
                raise SystemExit(f"{source}: row {number} has {len(r)} cells, expected {len(header)}.")
        for i, column in enumerate(header):
            values = [r[i] for r in rows]
            kind = guess(values)
            known = fields.setdefault(column, {"name": column, "type": kind, "description": "TODO"})
            if known["type"] != kind:
                known["type"] = "number" if {known["type"], kind} == {"integer", "number"} else "text"
            if "" in values:
                known["may_be_blank"] = True
        target = "-".join(re.findall("[a-z0-9]+", source.stem.lower())) + ".csv"
        if target in output:
            raise SystemExit(f"Two files would both be called {target}.")
        output[target] = [header, *rows]
        entry = {"path": f"datasets/{name}/{target}", "contents": "TODO One row per ...", "row_name": "TODO plural, such as bridges"}
        key = find_key(header, rows)
        if key:
            entry["key"] = key
        files.append(entry)
        for old, new in zip(table[0], header):
            if old != new:
                print(f"{source.name}: column {old!r} is now {new}")

    about = {
        "title": "TODO", "short": "TODO a few words", "summary": "TODO one sentence saying what it holds.",
        "coverage": "TODO such as Statewide", "status": "draft", "updated": date.today().isoformat(),
        "note": "TODO a limit or known problem, or delete this line",
        "sources": [{"name": "TODO the agency and file", "url": "https://TODO"}],
        "collected": {"method": "script", "summary": "TODO how the data was collected and cleaned.",
                      "script": "scripts/collect/TODO.py"},
        "permission": {"basis": "TODO own_work, public_domain, open_license or written_permission",
                       "detail": "TODO what allows us to publish this, with the date", "url": "https://TODO"},
        "license": {"name": "CC0 1.0", "url": "https://creativecommons.org/publicdomain/zero/1.0/",
                    "note": "Use it for anything, with no credit needed."},
        "files": files, "fields": list(fields.values()),
    }
    folder.mkdir()
    for target, table in output.items():
        with (folder / target).open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(table)
    with (folder / "dataset.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(about, f, sort_keys=False, allow_unicode=True, width=100)
    print(f"Started datasets/{name}. Fill in every TODO in its dataset.yaml, then run python3 scripts/build.py")


main()
