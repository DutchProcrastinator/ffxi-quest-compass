"""Makes questcompanion/icons/ from quest-compass's sidebar drawings, with ImageMagick: python3 tools/build_icons.py"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT.parent / "quest-compass" / "ui" / "index.html"
OUT = ROOT / "questcompanion" / "icons"
SIZE = 24


def png(path, body, size=SIZE):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size * 4}" height="{size * 4}" viewBox="{body[0]}">{body[1]}</svg>'
    subprocess.run(["magick", "-background", "none", "svg:-", "-resize", f"{size}x{size}", "-strip",
                    "-define", "png:exclude-chunks=date,time", f"PNG32:{path}"], input=svg.encode(), check=True)


OUT.mkdir(exist_ok=True)
for name, drawing in re.findall(r'<button id="go(\w+)"[^>]*><svg viewBox="0 0 24 24"[^>]*>(.*?)</svg>', PAGE.read_text(encoding="utf8")):
    if name == "profile":       # the game shows your character itself
        continue
    lines = f'<g fill="none" stroke="#eee9dc" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{drawing}</g>'
    png(OUT / f"{name}.png", ("0 0 24 24", lines))
# Your arrow in 16 directions, clockwise from north: a game image can't be turned.
for step in range(16):
    arrow = f'<path d="M0-9 6 7 0 3.3-6 7Z" transform="rotate({step * 22.5})" fill="#1668c7" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>'
    png(OUT / f"me{step}.png", ("-11 -11 22 22", arrow), 20)
pin = '<circle r="5" fill="#ff7a5c" stroke="#fff" stroke-width="2"/>'
png(OUT / "goal.png", ("-7 -7 14 14", pin), 14)
