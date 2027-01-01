"""Reads every datasets/<id>/dataset.yaml, checks its files and builds the catalog.

Used by build.py. Adding a dataset never needs a change here: see ADDING-A-DATASET.md.
"""
import csv
import io
import json
import re

LIMIT = 50_000_000  # GitHub refuses files over 100 MB and warns from 50 MB


def dump(value):
    return json.dumps(value, indent=1, ensure_ascii=False) + "\n"


def convert(value, field):
    """Returns the value as its type, or raises ValueError."""
    kind = field["type"]
    if value == "":
        if field.get("may_be_blank"):
            return None
        raise ValueError("is blank, and the field isn't marked may_be_blank")
    if value != value.strip():
        raise ValueError("has a space at the start or end")
    if "values" in field and value not in field["values"]:
        raise ValueError(f"{value!r} isn't one of the listed values")
    if kind == "integer":
        if not re.fullmatch(r"-?(0|[1-9][0-9]*)", value):
            raise ValueError(f"{value!r} isn't a plain whole number")
        return int(value)
    if kind == "number":
        if not re.fullmatch(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?", value):
            raise ValueError(f"{value!r} isn't a plain number")
        return float(value) if "." in value else int(value)
    if kind == "date" and not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])", value):
        raise ValueError(f"{value!r} isn't a date like 2027-01-31")
    if kind == "url" and not re.fullmatch(r"https?://\S+", value):
        raise ValueError(f"{value!r} isn't a web address")
    return value


def read_csv(path, text, entry, fields, fail):
    """Returns the rows with typed values."""
    table = list(csv.reader(io.StringIO(text)))
    header = table[0] if table else []
    if len(set(header)) != len(header) or not header:
        fail(path, "the first row must name every column once")
        return [], header
    for name in header:
        if name not in fields:
            fail(path, f"column {name} isn't described under fields in dataset.yaml")
    rows, seen, problems = [], set(), 0
    for number, cells in enumerate(table[1:], start=2):
        if len(cells) != len(header):
            fail(path, f"row {number}: {len(cells)} cells, expected {len(header)}")
            problems += 1
        else:
            row = {}
            for name, cell in zip(header, cells):
                if name not in fields:
                    continue
                try:
                    row[name] = convert(cell, fields[name])
                except ValueError as e:
                    fail(path, f"row {number}: {name} {e}")
                    problems += 1
            rows.append(row)
            if entry.get("key"):
                key = tuple(row.get(k) for k in entry["key"])
                if key in seen:
                    fail(path, f"row {number}: {', '.join(entry['key'])} repeats an earlier row")
                    problems += 1
                seen.add(key)
        if problems >= 20:
            fail(path, "stopped after 20 problems")
            break
    return rows, header


def check_example(example, files, texts, root, problem):
    """Makes sure the preview names real files and real fields."""
    if not example:
        return
    for kind in ("csv", "json"):
        if kind not in example:
            continue
        path = next((root / f["path"] for f in files if f["name"] == example[kind]), None)
        if path is None or path.suffix != "." + kind:
            problem(f"{example[kind]} isn't a {kind.upper()} file in this dataset")
            continue
        text = texts.get(path) or path.read_text(encoding="utf-8")
        if kind == "csv":
            names = next(csv.reader(io.StringIO(text)), [])
        else:
            rows = json.loads(text)
            if isinstance(rows, dict):
                rows = rows.get(example.get("list"))
            if not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
                problem(f"no rows found in {example[kind]}; set list to the key that holds them")
                continue
            names = set().union(*rows)
        for name in example["fields"]:
            if name not in names:
                problem(f"{name} isn't a field in {example[kind]}")


def readme(d):
    cell = lambda s: s.replace("|", "\\|").replace("\n", " ")
    lines = [
        "<!-- Written by scripts/build.py from dataset.yaml. Edit that file instead. -->",
        f"# {d['title']}", "", d["summary"], "",
    ]
    if d.get("note"):
        lines += [f"**Note:** {d['note']}", ""]
    lines += ["| File | Contents |", "| --- | --- |"]
    lines += [f"| [`{f['name']}`](../../{f['path']}) | {cell(f['contents'])} |" for f in d["files"]]
    lines += ["", "| Field | Type | Meaning |", "| --- | --- | --- |"]
    lines += [f"| `{f['name']}` | {f['type']} | {cell(f['description'])} |" for f in d["fields"]]
    for f in d["fields"]:
        if "values" in f:
            lines += ["", f"| `{f['name']}` value | Meaning |", "| --- | --- |"]
            lines += [f"| `{k}` | {cell(v)} |" for k, v in f["values"].items()]
    sources = [f"[{s['name']}]({s['url']})" if "url" in s else s["name"] for s in d["sources"]]
    made = d["collected"]["summary"]
    if "script" in d["collected"]:
        made += f" Script: [`{d['collected']['script']}`](../../{d['collected']['script']})."
    allowed = d["permission"]["detail"]
    if "url" in d["permission"]:
        allowed += f" [Source]({d['permission']['url']})."
    rights = f"[{d['license']['name']}]({d['license']['url']})."
    if "note" in d["license"]:
        rights += " " + d["license"]["note"]
    lines += [
        "", f"- **Covers:** {d['coverage']} ({d['size']})", f"- **Status:** {d['status']}, updated {d['updated']}",
        f"- **Sources:** {'; '.join(sources)}", f"- **How it was collected:** {made}",
        f"- **Why we can publish it:** {allowed}", f"- **License:** {rights}",
    ]
    return "\n".join(lines) + "\n"


def build(root, load, validator, built, fail):
    """Returns {path: text} for every file to write, and {path: rows} for each CSV.

    built holds the text of files that build.py has already made, such as the county bodies.
    """
    texts, tables, catalog, listed = {}, {}, [], set()
    folders = sorted(p for p in (root / "datasets").iterdir() if p.is_dir())
    for folder in folders:
        about = folder / "dataset.yaml"
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
            fail(folder, "folder names use lowercase letters, numbers and hyphens")
        if not about.exists():
            fail(about, "missing; scripts/new_dataset.py can start one")
            continue
        if "TODO" in about.read_text(encoding="utf-8"):
            fail(about, "still has TODO in it")
            continue
        d = load(about, validator)
        if not d:
            continue
        script = d["collected"].get("script")
        if script and not (root / script).is_file():
            fail(about, f"collected.script: {script} doesn't exist")
        fields = {f["name"]: f for f in d["fields"]}
        if len(fields) != len(d["fields"]):
            fail(about, "a field is described twice")
        files, used, sizes, only_csv = [], set(), [], True
        expected = {about, folder / "README.md"}

        def add(path, text, contents, rows=None):
            listed.add(path)
            size = len(text.encode("utf-8"))
            if size > LIMIT:
                fail(path, "over 50 MB, too big for this repo; split it or ask where to host it")
            files.append({"path": path.relative_to(root).as_posix(), "name": path.name,
                          "format": path.suffix[1:], "rows": rows, "bytes": size, "contents": contents})

        for entry in d["files"]:
            path = root / entry["path"]
            expected.add(path)
            if path not in built and not path.is_file():
                fail(about, f"{entry['path']} doesn't exist")
                continue
            text = built.get(path)
            if text is None:
                try:
                    with path.open(encoding="utf-8", newline="") as f:
                        text = f.read()
                except UnicodeDecodeError:
                    fail(path, "isn't saved as UTF-8 text")
                    continue
            if path.suffix == ".csv":
                if "row_name" not in entry:
                    fail(about, f"{entry['path']} needs a row_name, such as counties")
                    continue
                rows, header = read_csv(path, text, entry, fields, fail)
                missing = [k for k in entry.get("key", []) if k not in header]
                if missing:
                    fail(about, f"key {', '.join(missing)} isn't a column of {path.name}")
                tables[path] = rows
                used |= set(header)
                sizes.append(f"{len(rows):,} {entry['row_name']}")
                add(path, text, entry["contents"], len(rows))
                if path not in built:
                    copy = path.with_suffix(".json")
                    texts[copy] = dump(rows)
                    expected.add(copy)
                    add(copy, texts[copy], "The same rows as JSON", len(rows))
            else:
                only_csv = False
                if path.suffix == ".json":
                    try:
                        json.loads(text)
                    except ValueError as e:
                        fail(path, f"not valid JSON: {e}")
                add(path, text, entry["contents"])
        if only_csv:
            for name in fields:
                if name not in used:
                    fail(about, f"field {name} isn't a column in any CSV")
        for path in folder.rglob("*"):
            if path.is_file() and path not in expected:
                fail(path, "isn't listed under files in dataset.yaml")
        if sizes and "size" in d:
            fail(about, "leave out size; the build counts the rows")
        if not sizes and "size" not in d:
            fail(about, "size is needed when there is no CSV")
        names = [f["name"] for f in files]
        if len(set(names)) != len(names):
            fail(about, "two files have the same name")
        check_example(d.get("example"), files, {**built, **texts}, root, lambda m: fail(about, f"example: {m}"))
        item = {"id": folder.name, **d, "size": d.get("size") or ", ".join(sizes), "files": files}
        catalog.append(item)
        texts[folder / "README.md"] = readme(item)
    catalog.sort(key=lambda d: (d.pop("order", float("inf")), d["title"].lower()))
    texts[root / "datasets/index.json"] = dump({"datasets": catalog})

    page = root / "README.md"
    start, end = "<!-- datasets:start -->", "<!-- datasets:end -->"
    text = page.read_text(encoding="utf-8")
    if text.count(start) != 1 or text.count(end) != 1:
        fail(page, "the datasets:start and datasets:end markers are missing")
    else:
        rows = [f"| [{d['title']}](datasets/{d['id']}) | {d['short']} | {d['coverage']} | {d['size']} | {d['status']} |"
                for d in catalog]
        block = "\n".join([start, "| Dataset | What it is | Covers | Size | Status |", "| --- | --- | --- | --- | --- |", *rows, end])
        texts[page] = text[: text.index(start)] + block + text[text.index(end) + len(end):]
    return texts, tables
