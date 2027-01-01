# Outlines

Simplified shapes of the 55 counties and 231 towns, for drawing a map on a screen. They are not legal boundaries or GIS coordinates: each shape is scaled to a drawing 10,000 units wide, given in `size`.

| Field | Meaning |
| --- | --- |
| `name` | The county or town |
| `id`, `fips` | Counties only: its folder name in `government/counties` and its county code |
| `counties` | Towns only: the counties it lies in |
| `at` | Where to put its label, as x and y |
| `box` | Counties only: left, top, right and bottom edges |
| `d` | The outline, as an SVG path |

Source: USGS National Boundary Dataset for West Virginia, published February 12, 2026, built from the US Census Bureau's 2025 TIGER/Line files. Please credit both. Some towns shown by the Census Bureau, such as Rhodell, may no longer be incorporated.
