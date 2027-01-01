# Population

Figures are from the US Census Bureau's decennial census. OpenDataWV isn't endorsed by the Census Bureau.

**`county-population-2020`**: one row per county, 55 rows.

| Field | Meaning |
| --- | --- |
| `fips` | Five-digit county code: 54 for West Virginia, then three digits. Read it as text. |
| `county` | County name, without the word "County" |
| `population` | People counted on April 1, 2020 |

**`state-population-1910-2020`**: one row per census, 12 rows.

| Field | Meaning |
| --- | --- |
| `year` | Census year |
| `population` | People counted in West Virginia |

Sources, both checked row by row on January 1, 2027:

- Counties: [2020 Census redistricting file for West Virginia](https://www2.census.gov/programs-surveys/decennial/2020/data/01-Redistricting_File--PL_94-171/West_Virginia/)
- State: [Census apportionment tables, 1910 to 2020](https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment.csv)
