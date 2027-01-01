<!-- Written by scripts/build.py from dataset.yaml. Edit that file instead. -->
# County government bodies

Public bodies that serve each county: what they do, what data they collect and where the public can see it.

**Note:** This is a draft. Raleigh is the only county researched so far, and many answers still say not_found_yet.

| File | Contents |
| --- | --- |
| [`public-bodies.csv`](../../government/public-bodies.csv) | One row per body, with lists joined by semicolons |
| [`government.json`](../../government/government.json) | The same bodies with full notes, plus the status of all 55 counties |

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | text | Short name that stays the same |
| `name` | text | Full name |
| `level` | text | Level of government |
| `category` | text | Type of body, such as schools, courts or county_offices |
| `counties` | list | Counties it serves, or all |
| `what_it_does` | text | What it does, in our own words, or not_found_yet |
| `data_collected` | text | What data it holds, or not_found_yet |
| `how_collected` | text | How it gets the data, or not_found_yet |
| `data_source` | text | Where the data comes from, or not_found_yet |
| `used_for` | text | Why it keeps the data, or not_found_yet |
| `where_public` | text | Where the public can see the data |
| `kept_secure` | text | Whether the data is kept secure |
| `shared_with_agencies` | text | Whether it’s shared with other agencies |
| `made_public` | text | Whether it’s made public |
| `sold` | text | Whether it’s sold |
| `official_website` | url | Its website |
| `source_urls` | list | The pages we read |
| `last_checked` | date | When we last read those pages |

| `level` value | Meaning |
| --- | --- |
| `state` | State |
| `regional` | Serves several counties |
| `county` | County |
| `municipal` | City or town |

| `where_public` value | Meaning |
| --- | --- |
| `online` | Online |
| `on_request` | By asking |
| `not_published_online` | It isn’t published online |
| `not_found_yet` | We have not found the answer yet |

| `kept_secure` value | Meaning |
| --- | --- |
| `yes` | Yes |
| `no` | No |
| `partial` | Some of it |
| `not_published_online` | The body keeps it but does not publish it online |
| `not_found_yet` | We have not found the answer yet |

| `shared_with_agencies` value | Meaning |
| --- | --- |
| `yes` | Yes |
| `no` | No |
| `partial` | Some of it |
| `not_published_online` | The body keeps it but does not publish it online |
| `not_found_yet` | We have not found the answer yet |

| `made_public` value | Meaning |
| --- | --- |
| `yes` | Yes |
| `no` | No |
| `partial` | Some of it |
| `not_published_online` | The body keeps it but does not publish it online |
| `not_found_yet` | We have not found the answer yet |

| `sold` value | Meaning |
| --- | --- |
| `yes` | Yes |
| `no` | No |
| `partial` | Some of it |
| `not_published_online` | The body keeps it but does not publish it online |
| `not_found_yet` | We have not found the answer yet |

- **Covers:** Raleigh County so far (44 bodies)
- **Status:** draft, updated 2027-01-01
- **Sources:** Each body’s own website, government directories and state law, linked in the source_urls field
- **How it was collected:** Researched and written with an AI assistant. COLLECTING.md has the details.
- **Why we can publish it:** Our own descriptions of public bodies. It holds none of their records, maps, logos or seals.
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Use it for anything, with no credit needed.
