<!-- Written by scripts/build.py from dataset.yaml. Edit that file instead. -->
# Public data sources

Places where public agencies publish data about West Virginia, with a link and our status for each.

**Note:** This is a list of links. It doesn’t include the agencies’ records, and no status means that an agency has given permission to republish them.

| File | Contents |
| --- | --- |
| [`data-sources.csv`](../../datasets/data-sources/data-sources.csv) | One row per source |
| [`data-sources.json`](../../datasets/data-sources/data-sources.json) | The same rows as JSON |

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | text | Short name that stays the same |
| `name` | text | What the source is |
| `agency` | text | Who runs it |
| `coverage` | text | Where it covers |
| `contents` | text | What it holds |
| `status` | text | Where we are with it |
| `url` | url | The agency’s page |

| `status` value | Meaning |
| --- | --- |
| `collecting` | We have started collecting it |
| `next` | Planned next |
| `under_review` | We’re still checking how it works and its terms |
| `need_to_ask` | We need the agency’s permission, a request or a fee first |

- **Covers:** Mostly statewide (32 sources)
- **Status:** ready, updated 2026-12-31
- **Sources:** Each agency’s own website, linked in the url field
- **How it was collected:** Drafted and checked with AI assistants. COLLECTING.md has the details.
- **Why we can publish it:** Our own list, written in our own words.
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Use it for anything, with no credit needed.
