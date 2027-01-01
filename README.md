# OpenDataWV data

Open data about West Virginia, from [opendatawv.com](https://opendatawv.com). Every file here is plain text that you can read, copy and reuse.

OpenDataWV is an independent project. It is not affiliated with the State of West Virginia or any agency listed here.

## What's here

<!-- datasets:start -->
| Dataset | What it is | Covers | Size | Status |
| --- | --- | --- | --- | --- |
| [County government bodies](datasets/county-government) | Public bodies, what each does and what data it collects | Raleigh County so far | 44 bodies | draft |
| [Population](datasets/population) | Each county in 2020, and the state since 1910 | All 55 counties | 55 counties, 12 censuses | ready |
| [County and town outlines](datasets/outlines) | Simplified shapes for drawing a map | Statewide | 55 counties, 231 towns | ready |
| [Public data sources](datasets/data-sources) | Agency websites that publish West Virginia data | Mostly statewide | 32 sources | ready |
<!-- datasets:end -->

Each folder's README explains its fields, source and license. Tables come as CSV and JSON. The county data is written as YAML, with a CSV of the bodies and one combined JSON file. [`datasets/index.json`](datasets/index.json) lists every dataset and file for programs to read.

## What isn't here

We don't republish an agency's records, maps, logos or seals without an open license, a public domain notice or written permission. Being able to read a page isn't the same as having permission to copy it. Until we have that, we describe the source in our own words and link to it.

## County government data

```
government/
  state.yaml
  counties/raleigh/county.yaml      one per county, with its status
  counties/raleigh/bodies/*.yaml    bodies that serve only this county
  regional/*.yaml                   bodies that serve several counties
  statewide/*.yaml                  bodies that serve all 55
  government.json                   all of the above in one file
  public-bodies.csv                 the bodies as a table, one row each
```

Each body says what it does, what data it collects, how, from where, what it's used for and where the public can see it. It also says whether the data is kept secure, shared, made public or sold. Every field is defined in [`schema/body.schema.json`](schema/body.schema.json).

- Every body has at least one source link and the date it was last checked.
- An answer we haven't found is written as `not_found_yet`. We don't guess.
- `review_note` says what still needs checking in an entry.
- The CSV gives only the status for where data is public and how it's handled. The JSON has the full notes.
- Officeholder and staff names are left out.

## How it's collected

[COLLECTING.md](COLLECTING.md) says where each dataset came from and how to repeat it. Population and the outlines are rebuilt by scripts in [`scripts/collect/`](scripts/collect). The source list and county data were researched by hand.

## Adding a dataset

Follow [ADDING-A-DATASET.md](ADDING-A-DATASET.md). It takes a CSV and a description, with no code to change.

## Fixing something

Open an issue, or email [contact@opendatawv.com](mailto:contact@opendatawv.com). To send a change yourself:

1. Edit the YAML or CSV file. Don't edit the JSON files or `public-bodies.csv`, because the build writes them.
2. Put `"yes"`, `"no"` and dates such as `"2027-01-01"` in quotes. Many YAML readers turn a bare `yes` into `true`.
3. Run `pip install -r requirements.txt`, then `python3 scripts/build.py`.
4. Open a pull request. The same check runs there.

## License

Our own work here is released under [CC0 1.0](LICENSE), so you can use it for anything without asking or giving credit. We claim no rights over facts or figures that come from a public agency. Check the agency's own record before you rely on a copy.
