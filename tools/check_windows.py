#!/usr/bin/env python3
"""tools/check_windows.py PACKAGE.zip FOLDER   try the Windows package on a Windows without the game, as a player gets it.

Unpacks it, marks it as downloaded, and runs it against a made-up game (tools/fake_game.py): the first start, a later
start with the add-on's files, and the demo. What each run showed goes to FOLDER/*.json, with a picture of the screen.
Changes this user's Quest Compass settings and Start menu: for the build's machine."""
import json
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import fake_game                                            # noqa: E402
from questcompass import notify, windows                     # noqa: E402

COUNT = """
[void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
@([Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($env:QC_APP).GetScheduledToastNotifications()).Count
"""


def start(exe, out, name, *options):
    report = out / f"{name}.json"
    done = subprocess.run([str(exe), *options, "--check", str(report)], timeout=180, capture_output=True, text=True, errors="replace")
    log = windows.dirs().cache / "log.txt"
    said = done.stdout + done.stderr + (log.read_text(encoding="utf8", errors="replace") if log.exists() else "")
    print(f"--- {name}: exit {done.returncode}\n{said}")
    found = json.loads(report.read_text(encoding="utf8"))
    print(json.dumps(found, indent=1))
    assert done.returncode == 0 and found["ok"], name
    assert "Traceback" not in said, said
    return found


def scheduled():
    done = subprocess.run(notify.POWERSHELL, env=os.environ | {"QC_SCRIPT": COUNT, "QC_APP": notify.APP_ID},
                          capture_output=True, text=True, check=True)
    return int(done.stdout.strip())


def main(package, out):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(package) as packed:
        packed.extractall(out / "unpacked")
    app = out / "unpacked/quest-compass"
    for file in app.rglob("*"):
        if file.is_file():
            Path(f"{file}:Zone.Identifier").write_text("[ZoneTransfer]\nZoneId=3\n")
    exe = app / "quest-compass.exe"
    game, windower = fake_game.make(out / "made-up")
    where = "--game", str(game), "--windower", str(windower)
    dirs = windows.dirs()

    demo = start(exe, out, "demo", "--demo", *where)
    assert demo["screen"] == "guide" and "Demo" in demo["page"]["text"] and demo["map"][0] == "image/png", demo

    first = start(exe, out, "first-start", *where)
    assert first["screen"] == "loading" and "lua load questcompass" in first["page"]["text"], first
    data = windower / "addons/questcompass/data"
    assert (data.parent / "questcompass.lua").is_file()

    (data / "position.json").write_text(json.dumps({"logged_in": True, "zone": 87, "x": 0, "y": 0, "z": 0, "facing": 0}))
    (data / "progress.json").write_text(json.dumps({"character": 1}))
    later = start(exe, out, "later-start", *where)
    assert later["screen"] == "guide" and later["map"][0] == "image/webp", later
    state = json.loads(dirs.state.read_text(encoding="utf8"))
    print("window kept:", state.get("width"), state.get("height"), "shown:", later["window"])
    assert abs(state["width"] - 520) < 40 and abs(state["height"] - 640) < 40, state
    again = start(exe, out, "kept-size", *where)
    assert all(abs(a - b) < 40 for a, b in zip(again["window"], (520, 640))), again

    notifier = notify.WindowsNotifier()
    assert notifier.schedule(time.time() + 3600, "A new day has dawned", "A check of the build.")
    assert scheduled() == 1
    assert notifier.toast()
    assert scheduled() == 0
    print("All checks passed.")


if __name__ == "__main__":
    main(*sys.argv[1:])
