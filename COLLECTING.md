# How this data is collected

Population and the outlines come from scripts you can run yourself. The source list and county data were researched and written by hand, with an AI assistant doing the reading.

| Data | How it's made | Repeat it with |
| --- | --- | --- |
| Population | Script, from Census Bureau files | `python3 scripts/collect/population.py` |
| Outlines | Script, from one USGS file | `python3 scripts/collect/outlines.py` |
| Data sources | By hand | `python3 scripts/collect/check_sources.py` checks the links, not the descriptions |
| County government | By hand | The steps below; `check_sources.py --bodies` checks the links |

After any change, run `python3 scripts/build.py`. It checks every file and rewrites the JSON copies.

## Population

The script downloads the 2020 redistricting file for West Virginia and the 1910 to 2020 apportionment table. It stops without writing anything if there aren't 55 counties or if they don't add up to the state total. On January 1, 2027 it reproduced the published tables exactly.

## Outlines

The script needs the packages in `scripts/collect/requirements-outlines.txt`. It simplifies the shapes and scales them to a drawing. On January 1, 2027 it reproduced the published file exactly. USGS replaces its file in place, so a later run can differ. The script tells you if it gets a different copy.

## Data sources

The list began as a draft from Google's Gemini. Claude, another AI assistant, then checked each entry on December 30, 2026: whether the link worked, what its robots.txt said, and what format and terms it could find. Some entries were split, corrected or dropped. Four were listed without being tested, and three of those are still here: crime statistics, utility rate cases and workplace records.

No record of each page was saved. `check_sources.py` repeats the link and robots.txt checks, and it doesn't open a page that robots.txt puts off limits. Whether a source belongs on the list, and what its terms allow, still takes a person.

## County government

The Raleigh County draft was researched by Claude on December 31, 2026 and January 1, 2027. It searched the web, asked questions of the pages it found and wrote each answer in its own words. It saw the answers to its questions, not always the full page, and some pages were stored copies.

The bodies were chosen by judgment, mostly from the county's website, the state court system's Raleigh County page and the Region One council's directory. The 14 state agencies came from the data source list, and most of their descriptions come from the state's agency directory. Expect gaps, and check an entry yourself before relying on it.

To add or fix one:

1. Start from [`government/body-template.txt`](government/body-template.txt).
2. Find the body on its own website, a government directory or state law.
3. Answer each question in your own words, using only what a page you list says. Leave the rest as `not_found_yet`.
4. Set `last_checked` to the day you read the oldest of those pages.
5. Run `python3 scripts/build.py` and open a pull request.
