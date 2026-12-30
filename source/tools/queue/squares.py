"""Map number and square of the spots added since HEAD, from the game's own map table."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
from questcompass import gamemaps
drive = Path(json.loads((Path.home()/".config/quest-compass/config.json").read_text())["drive_c"])
maps = gamemaps.GameMaps(drive/gamemaps.GAME, drive/gamemaps.WINDOWER, tempfile.mkdtemp()).zones
old = json.loads(subprocess.check_output(["git", "show", "HEAD:./quests/places.json"]))["zones"]
f = Path("quests/places.json"); text = f.read_text(); new = json.loads(text)["zones"]
travel = json.loads(Path("quests/travel.json").read_text())
reach = {str(v) for v in re.findall(r'"zone": (\d+)', json.dumps(travel))} | {str(z) for z in travel.get("lines", {})}
for z, data in new.items():
    for n, s in data["spots"].items():
        if n in old.get(z, {}).get("spots", {}): continue
        x, north, h = s["world"]; ms = maps.get(int(z), []); who, _, sq = s["label"].partition(", ")
        cell = lambda i: gamemaps.cell_name(*gamemaps.to_map(ms[i], x, north))
        num = 0 if len(ms) == 1 else gamemaps.GameMaps and None
        if len(ms) > 1:
            g = gamemaps.GameMaps(drive/gamemaps.GAME, drive/gamemaps.WINDOWER, tempfile.mkdtemp())
            num = g.floor(int(z), x, north, h)
            if num is None: num = g.floor(int(z), x, north, h - 3)
        how = "floor"
        if num is None and ms:
            match = [i for i in range(len(ms)) if cell(i) == sq]
            num, how = (match[0], "label") if len(match) == 1 else (None, match)
        if z not in reach and not z in ("",): print("UNREACHED", z, n)
        if num is None:
            print("NO-MAP", z, n, s["label"], "maps", len(ms), [cell(i) for i in range(len(ms))]); continue
        got = cell(num)
        line = json.dumps(n) + ": " + json.dumps(s, ensure_ascii=False)
        assert line in text, line
        fixed = dict(s, label=f"{who}, {got}" if got else who)
        if num: fixed["map"] = num
        if fixed != s:
            print("FIX", z, n, s["label"], "->", fixed["label"], "map", num, how)
            text = text.replace(line, json.dumps(n) + ": " + json.dumps(fixed, ensure_ascii=False), 1)
json.loads(text); f.write_text(text)
