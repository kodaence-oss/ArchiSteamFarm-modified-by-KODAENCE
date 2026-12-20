"""KODAENCE core logic (no GUI code, so it can be tested without a display).

Based on ArchiSteamFarm by JustArchiNET (Apache 2.0), modified by KODAENCE.
Nothing here stores or transmits a Steam password: ASF asks for it in its own console window.
"""
import json, os, random, shutil, socket, subprocess, sys, threading, time, urllib.request
from pathlib import Path

if getattr(sys, "frozen", False):        # running as KODAENCE.exe placed in the repo root
    ROOT = Path(sys.executable).resolve().parent
    HERE = ROOT / "kodaence"
else:
    HERE = Path(__file__).resolve().parent
    ROOT = HERE.parent                   # repository root
BUILD = ROOT / "build"                   # where ASF gets built (git-ignored)
CSPROJ = ROOT / "ArchiSteamFarm" / "ArchiSteamFarm.csproj"
SETTINGS_FILE = HERE / "gui-settings.json"   # git-ignored; holds the username only, never a password
DEFAULT_GAMES = HERE / "games.txt"           # git-ignored personal list
BOT = "MyBot"
IPC_PORT = 1242
DOTNET_URL = "https://dotnet.microsoft.com/download"
WIN = os.name == "nt"

DEFAULTS = {"login": "", "hours_until_card_drops": 3, "auto_open_boosters": True,
            "games_file": str(DEFAULT_GAMES), "group_min": 32, "group_max": 32,
            "minutes_min": 1.0, "minutes_max": 60.0, "random_timers": True}


def load_settings():
    s = dict(DEFAULTS)
    try:
        s.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception:
        pass
    return s


def save_settings(s):
    data = {k: s.get(k, v) for k, v in DEFAULTS.items()}   # only known keys -> nothing sensitive can slip in
    SETTINGS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def have_dotnet():
    return shutil.which("dotnet") is not None


def built():
    return (BUILD / "ArchiSteamFarm.dll").exists()


def build_asf(log):
    """dotnet publish into build/. Streams output lines to log(). Returns True on success."""
    if not have_dotnet():
        log(f"The .NET SDK is not installed. Get it from {DOTNET_URL} and try again.")
        return False
    log("Building ASF from source (first run only, a few minutes)...")
    p = subprocess.Popen(["dotnet", "publish", str(CSPROJ), "-c", "Release", "-o", str(BUILD), "--nologo", "-v", "q"],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    for line in p.stdout:
        line = line.rstrip()
        if line:
            log(line)
    ok = p.wait() == 0 and built()
    log("Build finished." if ok else "Build FAILED - see the messages above.")
    return ok


def write_configs(s):
    """Write ASF config into build/config. No password is ever written."""
    cfg = BUILD / "config"
    cfg.mkdir(parents=True, exist_ok=True)
    login = (s.get("login") or "").strip()
    if not login:
        raise ValueError("Enter your Steam login name first.")
    prefs = 256 if s.get("auto_open_boosters") else 0           # 256 = AutoUnpackBoosterPacks
    bot = {"Enabled": True, "SteamLogin": login,
           "HoursUntilCardDrops": int(s.get("hours_until_card_drops", 3)), "FarmingPreferences": prefs}
    (cfg / f"{BOT}.json").write_text(json.dumps(bot, indent=2), encoding="utf-8")
    asf = cfg / "ASF.json"
    if not asf.exists():
        asf.write_text(json.dumps({"FarmingDelay": 1, "OptimizationMode": 0}, indent=2), encoding="utf-8")
    return cfg


def asf_running():
    with socket.socket() as sk:
        sk.settimeout(0.5)
        return sk.connect_ex(("127.0.0.1", IPC_PORT)) == 0


def start_asf():
    """Open ASF in its own console window so the user can type the password / Steam Guard code there."""
    if not built():
        raise RuntimeError("ASF is not built yet.")
    flags = subprocess.CREATE_NEW_CONSOLE if WIN else 0
    return subprocess.Popen(["dotnet", "ArchiSteamFarm.dll"], cwd=BUILD, creationflags=flags)


def ipc(cmd, port=None, timeout=15):
    port = port or IPC_PORT
    req = urllib.request.Request(f"http://localhost:{port}/Api/Command", json.dumps({"Command": cmd}).encode(),
                                 {"Content-Type": "application/json"}, "POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode()).get("Result", "")


def stop_asf():
    return ipc("!exit")


def load_ids(path):
    """App IDs from a text file (one per line) or a JSON list / {"AppIds": [...]} / {"games": [{"appId": ...}]}."""
    text = Path(path).read_text(encoding="utf-8")
    try:
        d = json.loads(text)
    except ValueError:
        return [l.strip() for l in text.splitlines() if l.strip().isdigit()]
    if isinstance(d, dict):
        d = d.get("AppIds") or d.get("games") or []
    return [str(x["appId"] if isinstance(x, dict) else x) for x in d]


class Idler(threading.Thread):
    """Plays random groups of games through ASF, switching after a random (or fixed) time."""

    def __init__(self, ids, group_min, group_max, min_minutes, max_minutes, log, port=None, bot=BOT):
        super().__init__(daemon=True)
        if not ids:
            raise ValueError("The game list is empty.")
        if not (1 <= group_min <= group_max <= 32):
            raise ValueError("Games at once must be between 1 and 32 (min <= max).")
        if not (0 < min_minutes <= max_minutes):
            raise ValueError("Minutes must be above 0 and min <= max.")
        self.ids, self.gmin, self.gmax = list(ids), group_min, group_max
        self.tmin, self.tmax, self.log, self.port, self.bot = min_minutes, max_minutes, log, port or IPC_PORT, bot
        self._halt = threading.Event()

    def stop(self):
        self._halt.set()

    def run(self):
        self.log(f"Idler started: {len(self.ids)} games.")
        try:
            while not self._halt.is_set():
                random.shuffle(self.ids)
                i = 0
                while i < len(self.ids) and not self._halt.is_set():
                    n = random.randint(self.gmin, self.gmax)
                    group, i = self.ids[i:i + n], i + n
                    wait = random.uniform(self.tmin, self.tmax) * 60
                    try:
                        res = ipc(f"!play {self.bot} {','.join(group)}", self.port)
                        self.log(f"{time.strftime('%H:%M:%S')}  {len(group)} games, next change in {wait/60:.1f} min  ->  {res}")
                    except Exception as e:
                        self.log(f"ASF not reachable (is it running?): {e}")
                    self._halt.wait(wait)
        finally:
            try:
                self.log("Stopped. " + ipc(f"!reset {self.bot}", self.port))
            except Exception:
                self.log("Stopped.")
