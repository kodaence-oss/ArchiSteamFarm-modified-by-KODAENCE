# Modifications by KODAENCE

This repository is a modified copy of **ArchiSteamFarm**, copyright JustArchiNET and contributors, licensed under the
Apache License 2.0 (see `LICENSE.txt`). Upstream: https://github.com/JustArchiNET/ArchiSteamFarm

Changes made by KODAENCE (everything else is the original, unmodified ASF source):

- Added `KODAENCE.bat` (one-click launcher) and the `kodaence/` directory: `gui.py` (control panel), `core.py`
  (config writing, ASF start/stop, random idler), `idler.py` (command-line idler), config templates and helper scripts.
- Removed the upstream GitHub Actions workflows (they do not apply to this fork).
- Extended `.gitignore` so personal files (configs, game lists, settings, builds, logs) are never committed.
- Added this notice and a header to the README.

No credentials are included. Use at your own risk; this is not affiliated with Valve or JustArchiNET.
