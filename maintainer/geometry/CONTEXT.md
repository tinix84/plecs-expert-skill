# geometry: measure block symbols and terminals from a PLECS print

One job: write `geometry.json` from a calibration sheet that PLECS printed.

## Inputs

- Working (this run): the printed PDF and its index. Steps 1 and 2 make them in `maintainer/geometry/build/`, which a new clone does not have.
- Reference (every run): `make_calibration_sheet.py`, where the `TYPES` list names the blocks to measure
- Reference (every run): `extract_geometry.py`, where `UNMEASURED` names the blocks that the print cannot show

Do NOT load `geometry.json` or the files in `build/` into context. They are large, and the scripts read them.

## Process

Run the commands from the repository root. You need a local PLECS installation and PyMuPDF.

1. Run `python maintainer/geometry/make_calibration_sheet.py --plecs-dir "<PLECS folder>"`. It writes the model and the index to `build/`.
2. A person opens `build/plecs_geometry_calibration.plecs` in PLECS and prints it once to a vector PDF. The file name is `build/calibration.pdf`.
3. Extract to a draft: `python maintainer/geometry/extract_geometry.py maintainer/geometry/build/calibration.pdf maintainer/geometry/build/calibration_index.json --out maintainer/geometry/build/geometry_draft.json --plecs-version <X.Y>`.
4. Read each `problem:` line. The exit code is 1 if there is one. Correct the cause and do step 3 again.
5. Compare the draft with `skills/plecs-layout/scripts/geometry.json`. Only the blocks that you intended to change can differ.
6. Run step 3 again with `--out skills/plecs-layout/scripts/geometry.json`.

## Outputs

- `build/`: the model, the index, the PDF and the draft. Git ignores this folder, because the sheet contains Plexim block templates.
- `skills/plecs-layout/scripts/geometry.json`: the measured table. Commit this file only.

## Check

`pytest -q tests/test_geometry.py tests/test_connectivity.py tests/test_lint.py` passes.
