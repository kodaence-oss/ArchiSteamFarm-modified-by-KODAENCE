# KODAENCE tools for ArchiSteamFarm

Original ArchiSteamFarm by [JustArchiNET](https://github.com/JustArchiNET/ArchiSteamFarm) (Apache 2.0) — all credit to the original author. These tools are modifications by KODAENCE.

## Easy mode (recommended)
1. Install **Python 3** from https://www.python.org/downloads/ (tick *Add python.exe to PATH*) and the **.NET SDK** from https://dotnet.microsoft.com/download (needed once, to build ASF).
2. Double-click **`KODAENCE.bat`** in the main folder.
3. Type your Steam login name and click **Start ASF**. The first start builds ASF (a few minutes). ASF then opens its own window — type your **password and Steam Guard code there**. They are never typed into or saved by the control panel.
4. Optional: use **Random idler** to cycle random groups of games (up to 32 at once) with random timers. Put your app IDs in a list (one per line) with *Edit list*.

Your login name and settings are saved in `kodaence/gui-settings.json` (git-ignored; contains no password).

## Notes
- ASF farms cards and idles games; it does not unlock achievements.
- The web interface (ASF-ui) is not part of the source download, so `localhost:1242` shows nothing in a browser. The control panel doesn't need it.
- Rapid status changes can be throttled by Steam. Use at your own risk.

## Advanced / command line
`start-asf.bat`, `start-idler.bat`, `idler.py` and the `config/*.example` files are the manual way (see comments inside). Copy `config/MyBot.json.example` to `config/MyBot.json` and put **your** login in it — never commit it (it is git-ignored).
