<!-- Written by scripts/build.py from dataset.yaml. Edit that file instead. -->
# Population

People counted in each West Virginia county in 2020, and in the state at every census since 1910.

| File | Contents |
| --- | --- |
| [`county-population-2020.csv`](../../datasets/population/county-population-2020.csv) | One row per county |
| [`county-population-2020.json`](../../datasets/population/county-population-2020.json) | The same rows as JSON |
| [`state-population-1910-2020.csv`](../../datasets/population/state-population-1910-2020.csv) | One row per census |
| [`state-population-1910-2020.json`](../../datasets/population/state-population-1910-2020.json) | The same rows as JSON |

| Field | Type | Meaning |
| --- | --- | --- |
| `fips` | text | Five-digit county code: 54 for West Virginia, then three digits. Read it as text. |
| `county` | text | County name, without the word County |
| `year` | integer | Census year, in the state file |
| `population` | integer | People counted on census day |

- **Covers:** All 55 counties (55 counties, 12 censuses)
- **Status:** ready, updated 2027-01-01
- **Sources:** [2020 Census redistricting file for West Virginia](https://www2.census.gov/programs-surveys/decennial/2020/data/01-Redistricting_File--PL_94-171/West_Virginia/); [Census apportionment tables, 1910 to 2020](https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment.csv)
- **How it was collected:** A script downloads both Census Bureau files and rewrites these tables. Script: [`scripts/collect/population.py`](../../scripts/collect/population.py).
- **Why we can publish it:** Work of the US Census Bureau, a federal agency. The Census Bureau does not endorse OpenDataWV.
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Use it for anything, with no credit needed.
