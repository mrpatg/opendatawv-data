<!-- Written by scripts/build.py from dataset.yaml. Edit that file instead. -->
# County and town outlines

Simplified shapes of West Virginia’s counties and towns, for drawing a map on a screen.

**Note:** These are not legal boundaries or GIS coordinates. Each shape is scaled to a drawing 10,000 units wide. Some towns shown, such as Rhodell, may no longer be incorporated.

| File | Contents |
| --- | --- |
| [`outlines.json`](../../datasets/outlines/outlines.json) | A list of counties and a list of towns, with the drawing’s size |

| Field | Type | Meaning |
| --- | --- | --- |
| `name` | text | The county or town |
| `id` | text | Counties only: short name, the same as its folder in government/counties |
| `fips` | text | Counties only: five-digit county code |
| `counties` | list | Towns only: the counties it lies in |
| `at` | list | Where to put its label, as x and y |
| `box` | list | Counties only: left, top, right and bottom edges |
| `d` | text | The outline, as an SVG path |

- **Covers:** Statewide (55 counties, 231 towns)
- **Status:** ready, updated 2027-01-01
- **Sources:** [USGS National Boundary Dataset for West Virginia, published February 12, 2026, built from the Census Bureau’s 2025 TIGER/Line files](https://prd-tnm.s3.amazonaws.com/StagedProducts/GovtUnit/GPKG/GOVTUNIT_West_Virginia_State_GPKG.zip)
- **How it was collected:** A script downloads the USGS file, simplifies the shapes and scales them. Script: [`scripts/collect/outlines.py`](../../scripts/collect/outlines.py).
- **Why we can publish it:** Work of two federal agencies, the US Geological Survey and the Census Bureau. USGS lists no limits on use.
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). We don’t need credit. USGS asks for credit if you use the shapes.
