# Refresh Procedure

Run on every PLECS minor-version bump or quarterly, whichever is sooner.

## 1. Detect drift

```bash
python maintainer/check_drift.py
```

Output is a Markdown report. Two sections:

- **Docs drift** — tables changed upstream. Step 2 tells how to update them.
- **PyPLECS drift** — wrappers or RPC methods added/removed since last snapshot. Update `references/` wrapped-vs-not-wrapped notes accordingly.

If both sections say "no drift", you're done.

## 2. Update the changed tables

```bash
python maintainer/sync_tables.py
```

The script writes nothing. It lists each changed table with its source page, and the rows that are new or gone. For each table:

1. Open the source page and compare it with the `<!-- BEGIN TABLE: ... -->` block in the reference file.
2. Update names, defaults, units and signatures. Write each description in your own words. Do not copy or lightly edit a sentence from Plexim ([LICENSE-NOTES.md](../LICENSE-NOTES.md)).
3. Store the new hash: `python maintainer/sync_tables.py --accept <slug>`.

If a new table does not help a user of the skills, leave it out and store its hash. Then the script reports it again only when it changes. Left out so far: `codegeneration-real-time-simulations` (explanation of offline simulation, no settings).

Slugs such as `scripting-table-1` count the tables on the page. If Plexim adds a table, later slugs move by one. Then compare the row names before you edit.

## 3. Re-author flagged prose

For each docs line (`CHANGED`, `NEW`, `GONE`) in the step 1 report, open the listed file and re-author the surrounding caveman-style prose. Apply `skills/plecs-expert/style/caveman.md`.

For each `ADDED`/`REMOVED` line, update the relevant `skills/plecs-components/references/*.md` to flip its "wrapped via `pyplecs.<class>`" / "not wrapped, see SPICE map" notes.

## 4. Update pyplecs snapshot

```bash
python -c "
import json, sys
sys.path.insert(0, 'maintainer')
from check_drift import pyplecs_snapshot
m = json.load(open('maintainer/manifest.json'))
m['pyplecs_snapshot'] = pyplecs_snapshot()
json.dump(m, open('maintainer/manifest.json','w'), indent=2)
"
```

## 5. Bump version pin

Edit `maintainer/manifest.json`'s `plecs_version_pinned` if PLECS minor changed. Then calibrate the block geometry for that version: [geometry/CONTEXT.md](geometry/CONTEXT.md).

## 6. Verify + commit

```bash
ruff check .
pytest -q
for d in skills/*/; do agentskills validate "$d"; done
git add maintainer skills
git commit -m "chore(skill): refresh plecs-expert against PLECS X.Y"
```
