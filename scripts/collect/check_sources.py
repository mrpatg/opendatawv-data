"""Check every link we list: does its site allow automated tools, and does the page open?

python3 scripts/collect/check_sources.py              links in the source list
python3 scripts/collect/check_sources.py --bodies     source links behind the county data
python3 scripts/collect/check_sources.py dep.wv.gov   only links containing this text

Needs only Python. It changes nothing: it prints a table for a person to act on.
A page whose robots.txt says no is not opened. Links on one site are spaced out.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
AGENT = "open-data-collector"
WAIT = 5  # seconds between requests to one site, unless its robots.txt asks for more
LONGEST_WAIT = 60  # a site that asks for more than this is left for a person


def fetch(url, size):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=30) as r:
        return r.status, r.read(size)


def read_rules(site):
    """Returns the site's rules, or a sentence saying why there are none."""
    try:
        _, body = fetch(site + "/robots.txt", 500_000)
    except urllib.error.HTTPError as e:
        return "no robots.txt" if e.code in (404, 410) else f"robots.txt error {e.code}"
    except OSError as e:
        return f"site not reached: {getattr(e, 'reason', e)}"
    rules = urllib.robotparser.RobotFileParser()
    rules.parse(body.decode("utf-8", "replace").splitlines())
    return rules


def check(url, rules):
    if isinstance(rules, str):
        if rules != "no robots.txt":
            return rules, "not opened"
        allowed = rules
    elif not rules.can_fetch(AGENT, url):
        return "robots.txt says no", "not opened"
    else:
        allowed = "robots.txt allows it"
    try:
        status, _ = fetch(url, 1000)
        return allowed, f"opens ({status})"
    except urllib.error.HTTPError as e:
        return allowed, f"error {e.code}"
    except OSError as e:
        return allowed, f"not reached: {getattr(e, 'reason', e)}"


args = sys.argv[1:]
if "--bodies" in args:
    bodies = json.loads((ROOT / "government/government.json").read_text(encoding="utf-8"))["bodies"]
    urls = sorted({u for b in bodies for u in b["source_urls"]})
else:
    with (ROOT / "datasets/data-sources/data-sources.csv").open(encoding="utf-8") as f:
        urls = [r["url"] for r in csv.DictReader(f)]
words = [a for a in args if not a.startswith("--")]
if words:
    urls = [u for u in urls if any(w in u for w in words)]

sites, last = {}, {}
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["url", "automated_access", "page"])
for url in urls:
    parts = urlsplit(url)
    site = f"{parts.scheme}://{parts.netloc}"
    if site not in sites:
        sites[site] = read_rules(site)
        last[site] = time.monotonic()
    rules = sites[site]
    wait = WAIT if isinstance(rules, str) else max(WAIT, float(rules.crawl_delay(AGENT) or 0))
    if wait > LONGEST_WAIT:
        out.writerow([url, f"robots.txt asks for {wait:.0f} seconds between requests", "not opened"])
        continue
    time.sleep(max(0, last[site] + wait - time.monotonic()))
    out.writerow([url, *check(url, rules)])
    last[site] = time.monotonic()
    sys.stdout.flush()
