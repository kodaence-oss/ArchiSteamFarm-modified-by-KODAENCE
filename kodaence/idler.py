#!/usr/bin/env python3
"""Kodaence random idler for ArchiSteamFarm (talks to a running ASF over its local IPC).

Usage:
  python idler.py --bot MyBot --games games.txt                       # 32 games, fixed 60s
  python idler.py --bot MyBot --games games.txt --min 1 --max 60      # random 1-60 min timers
  python idler.py --bot MyBot --games games.txt --group-min 5 --group-max 32

games.txt: one Steam app ID per line (or a JSON file: a list of ints, {"AppIds": [...]},
or {"games": [{"appId": ...}]}). Only games your account owns will register as played.
If you set an IPCPassword in ASF.json, pass --password or set ASF_IPC_PASSWORD.
Standard library only. Ctrl+C stops and tells ASF to stop playing.
"""
import argparse, json, os, random, sys, time, urllib.request
from pathlib import Path


def load_ids(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        d = json.loads(text)
    except ValueError:
        return [l.strip() for l in text.splitlines() if l.strip().isdigit()]
    if isinstance(d, dict):
        d = d.get("AppIds") or d.get("games") or []
    return [str(x["appId"] if isinstance(x, dict) else x) for x in d]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--bot", required=True, help="ASF bot name (the config/<name>.json file)")
    a.add_argument("--games", default="games.txt")
    a.add_argument("--min", type=float, default=1, help="min minutes per round")
    a.add_argument("--max", type=float, default=1, help="max minutes per round")
    a.add_argument("--group-min", type=int, default=32)
    a.add_argument("--group-max", type=int, default=32)
    a.add_argument("--url", default="http://localhost:1242/Api/Command")
    a.add_argument("--password", default=os.environ.get("ASF_IPC_PASSWORD"))
    o = a.parse_args()
    if not (1 <= o.group_min <= o.group_max <= 32) or o.min > o.max or o.min <= 0:
        sys.exit("Invalid ranges (groups must be 1-32, minutes > 0, min <= max).")
    ids = load_ids(o.games)
    if not ids:
        sys.exit(f"No app IDs found in {o.games}")

    def send(cmd):
        h = {"Content-Type": "application/json"}
        if o.password:
            h["Authentication"] = o.password
        req = urllib.request.Request(o.url, json.dumps({"Command": cmd}).encode(), h, "POST")
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode()).get("Result", "")

    print(f"{len(ids)} games loaded. Ctrl+C to stop.")
    try:
        while True:
            random.shuffle(ids)
            i = 0
            while i < len(ids):
                n = random.randint(o.group_min, o.group_max)
                grp, i = ids[i:i + n], i + n
                wait = random.uniform(o.min, o.max) * 60
                try:
                    print(time.strftime("%H:%M:%S"), f"{len(grp)} games, next change in {wait/60:.1f} min ->",
                          send(f"!play {o.bot} {','.join(grp)}"))
                except Exception as e:
                    print("ASF not reachable (is it running?):", e)
                time.sleep(wait)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            print("Stopping:", send(f"!reset {o.bot}"))
        except Exception:
            pass


if __name__ == "__main__":
    main()
