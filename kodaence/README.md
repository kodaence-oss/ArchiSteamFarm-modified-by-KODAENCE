# Kodaence ASF extras

Tools that sit next to [ArchiSteamFarm](https://github.com/JustArchiNET/ArchiSteamFarm):
fast config templates, a Windows launcher, and a random game idler. **No credentials are included.**

## Setup
1. Install the [.NET SDK](https://dotnet.microsoft.com/download) (and Python 3 for the idler).
2. Copy `config/MyBot.json.example` to `config/MyBot.json`, set `SteamLogin` to **your** Steam login name.
   Copy `config/ASF.json.example` to `config/ASF.json`.
3. Run `start-asf.bat` (builds on first run). Enter your Steam password and Steam Guard code **in the ASF window** when asked.
   Never put your password in a file you commit.
4. Copy `games.example.txt` to `games.txt` and list your app IDs, then run `start-idler.bat` in a second window.

## Idler options
`python idler.py --bot MyBot --games games.txt --min 1 --max 60 --group-min 5 --group-max 32`
Games are shuffled and cycled in groups (Steam max 32 at once) with random timers. If you set `IPCPassword`, pass `--password`.

## Notes
- ASF farms cards and idles games; it does not unlock achievements.
- Your `config/*.json`, `games.txt` and any ASF `build/`, `logs/`, `*.db` files are git-ignored so they never get published.
- Use at your own risk; rapid status changes can be throttled by Steam. Not affiliated with Valve or JustArchiNET.
