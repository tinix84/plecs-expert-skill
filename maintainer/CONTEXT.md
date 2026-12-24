# maintainer: jobs that refresh the skills from PLECS

Users of the skills do not need this folder. Each job reads PLECS or its documentation and writes into `skills/`.

| Job | Start when | Contract | Writes |
|---|---|---|---|
| Refresh the tables | PLECS has a new minor version, or a quarter has passed | [REFRESH.md](REFRESH.md) | `skills/*/references/`, `manifest.json` |
| Calibrate the geometry | a block is missing from `geometry.json`, or PLECS changed its symbols | [geometry/CONTEXT.md](geometry/CONTEXT.md) | `skills/plecs-layout/scripts/geometry.json` |

`shot_window.ps1` is a helper for the visual check. It saves one open window as a PNG file:

```powershell
pwsh maintainer/shot_window.ps1 -Title "<part of the window title>" -Png out.png
```

The scripts here can use packages outside the standard library (`httpx`, `beautifulsoup4`, `pymupdf`, `pyplecs`). The skills cannot.
