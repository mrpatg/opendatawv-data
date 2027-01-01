# For coding agents

- To add or change a dataset, follow [ADDING-A-DATASET.md](ADDING-A-DATASET.md). To add a public body for a county, follow the last section of [COLLECTING.md](COLLECTING.md).
- Check your work with `python3 scripts/build.py`. It must say OK before you commit.
- Never edit a file the build writes: `datasets/index.json`, the JSON copy beside a CSV, dataset READMEs, `government/government.json`, `government/public-bodies.csv` and the dataset table in `README.md`.
- Never publish an agency's records without an open license, a public domain notice or written permission. If you can't point to one, ask.
- Never fill a gap with a guess. Write `not_found_yet` or leave the cell blank, and cite only pages you read.
- Adding a dataset shouldn't need a change to `build.py` or `datasets.py`. If it seems to, say why before you change them.
