# geometry: measure block symbols and terminals from a PLECS print

One job: write `geometry.json` from two calibration sheets that PLECS printed. Do it again for each new PLECS version.

- The full sheet shows every block. One page holds all of them, so its print rounds positions to about 1.7 px.
- The detail sheet shows only the blocks with small or crowded port markers, about four times larger.

## Inputs

- Working (this run): the two printed PDFs and their indexes. Steps 1 and 2 make them in `maintainer/geometry/build/`, which a new clone does not have.
- Reference (every run): `make_calibration_sheet.py`, where the `TYPES` list names the blocks to measure and `DETAIL` names the blocks on the detail sheet
- Reference (every run): `extract_geometry.py`, where `DETAIL_ONLY` names the blocks that the full sheet cannot show

Do NOT load `geometry.json` or the files in `build/` into context. They are large, and the scripts read them.

## Process

Run the commands from the repository root. You need a local PLECS installation and PyMuPDF.

1. Run `python maintainer/geometry/make_calibration_sheet.py --plecs-dir "<PLECS folder>"`, and run it again with `--detail`. It writes the models and the indexes to `build/`.
2. Read the `skipped (no template)` list. The PLECS 4.9 demos do not contain `Switch2`, `SineGenerator` and `ToFile`. For a skipped block, save a model that contains it, and do step 1 again with `--extra-models <folder of that model>`.
3. A person opens each model in PLECS and prints it once with "Microsoft Print to PDF". The file names are `build/calibration.pdf` and `build/detail.pdf`.
4. Extract the full sheet to a draft: `python maintainer/geometry/extract_geometry.py maintainer/geometry/build/calibration.pdf maintainer/geometry/build/calibration_index.json --out maintainer/geometry/build/geometry_draft.json --plecs-version <X.Y>`.
5. Extract the detail sheet into the same draft: use `detail.pdf` and `detail_index.json` in the command of step 4, and add `--base maintainer/geometry/build/geometry_draft.json`.
6. Read each `problem:` line. The exit code is 1 if there is one. Correct the cause and do steps 4 and 5 again.
7. Compare the draft with `skills/plecs-layout/scripts/geometry.json`. For the same PLECS version, only the blocks that you intended to change can differ.
8. Copy the draft to `skills/plecs-layout/scripts/geometry.json`.

## Outputs

- `build/`: the models, the indexes, the PDFs and the draft. Git ignores this folder, because the sheet contains Plexim block templates.
- `skills/plecs-layout/scripts/geometry.json`: the measured table. Commit this file only.

## Check

`pytest -q tests/test_geometry.py tests/test_connectivity.py tests/test_lint.py` passes.
