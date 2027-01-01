# Adding a dataset

You need a CSV file, and a reason we're allowed to publish it. There's no code to change in either repo. A person or a coding agent can follow the same steps.

## Before you start: are we allowed to publish it?

Being able to open a page or download a file isn't permission. One of these has to be true:

| `permission.basis` | What it means |
| --- | --- |
| `own_work` | We wrote it ourselves |
| `public_domain` | It's in the public domain, such as work by a US federal agency |
| `open_license` | Its license allows anyone to republish it |
| `written_permission` | The agency told us in writing that we can |

If none is true, stop. Add the agency to [`datasets/data-sources/data-sources.csv`](datasets/data-sources/data-sources.csv) instead, which only links to it. Leave out anything that puts a private person at risk, such as a home address.

**For coding agents:** never guess the basis. If you can't point to the notice, license or message, ask the person you're working for.

## In this repo

1. Install the two packages, once: `pip install -r requirements.txt`
2. Start the dataset from your CSV: `python3 scripts/new_dataset.py road-bridges bridges.csv`. This makes `datasets/road-bridges/`, with the data and a `dataset.yaml`.
3. Open that `dataset.yaml` and replace every `TODO`. Check the guessed types too: codes such as FIPS should be `text`.
4. If a script collected the data, put it in `scripts/collect/` and name it under `collected`. If it was done by hand, set `method: hand`, delete the `script` line and explain it in [COLLECTING.md](COLLECTING.md).
5. Run `python3 scripts/build.py`. It names anything that's wrong or missing. Fix it and run it again until it says OK.
6. Commit everything, including the files the build wrote, and open a pull request.

The build writes the JSON copies, the dataset's README, the table in the main README and the catalog, `datasets/index.json`. Don't edit those by hand.

## On the website

Once that's merged, go to the site repo, `mrpatg/opendatawv`, with this repo beside it:

7. Run `python3 build/get_data.py ../opendatawv-data`, then open a pull request with what changed. The dataset gets its own page and its place in the list.

## Changing a dataset

Edit its CSV, change `updated` in its `dataset.yaml`, then do steps 5 to 7. If a script made the data, run the script instead of editing the CSV.

## What goes in `dataset.yaml`

Copy the style of [`datasets/population/dataset.yaml`](datasets/population/dataset.yaml). [`schema/dataset.schema.json`](schema/dataset.schema.json) defines every setting. These are optional:

- **`note`**: a limit or known problem that users should see first.
- **`order`**: its place in lists, lowest first. Without it, the dataset comes after the ordered ones.
- **`example`**: which fields the site previews. Without it, the site shows every column of the first CSV.
- **`values`**, on a field: every allowed value with its meaning. The build then rejects any other.
- **`may_be_blank: true`**, on a field: allows empty cells, which become `null` in the JSON.
- **`key`**, on a file: the columns that are different on every row. The build then rejects repeats.

## Data that isn't a CSV

Put the file in the dataset's folder and list it under `files` with its `path` and `contents`. Add `size`, such as `55 counties`, because the build only counts CSV rows. See [`datasets/outlines/dataset.yaml`](datasets/outlines/dataset.yaml).

## Reading the catalog from a program

`datasets/index.json` lists every dataset, with its files, fields, source, license and status. File paths start from the top of this repo. If you build something on this data, read that file and new datasets will show up without a code change.
