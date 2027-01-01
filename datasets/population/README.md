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

Source: [Census QuickFacts, West Virginia](https://www.census.gov/quickfacts/fact/table/WV/POP010220) for 2020. The build checks that the 55 counties add up to the 2020 state total.
