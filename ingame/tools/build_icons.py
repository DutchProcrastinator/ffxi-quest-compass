"""Makes questcompanion/icons/ from quest-compass's sidebar drawings, with ImageMagick: python3 tools/build_icons.py"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT.parent / "ui" / "index.html"
OUT = ROOT / "questcompanion" / "icons"
SIZE = 24


def png(path, body, size=SIZE):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size * 4}" height="{size * 4}" viewBox="{body[0]}">{body[1]}</svg>'
    subprocess.run(["magick", "-background", "none", "svg:-", "-resize", f"{size}x{size}", "-strip",
                    "-define", "png:exclude-chunks=date,time", f"PNG32:{path}"], input=svg.encode(), check=True)


SKIN = OUT / "skin"
SKIN.mkdir(parents=True, exist_ok=True)
CORNERS = {"tl": (0, 0), "tr": (1, 0), "bl": (0, 1), "br": (1, 1)}


def corners(name, radius, fill, border=None, width=1, fill_below=None):
    """The four rounded corners of a box; with fill_below the lower two have their own colour."""
    for corner, (right, bottom) in CORNERS.items():
        inset = width / 2 if border else 0
        line = f' stroke="{border}" stroke-width="{width}"' if border else ""
        rect = (f'<rect x="{inset - right * radius}" y="{inset - bottom * radius}" width="{2 * radius - 2 * inset}" '
                f'height="{2 * radius - 2 * inset}" rx="{radius - inset}" fill="{fill_below if bottom and fill_below else fill}"{line}/>')
        png(SKIN / f"{name}-{corner}.png", (f"0 0 {radius} {radius}", rect), radius)


def masks(name, radius, color):
    """What lies outside a rounded corner, to round off a picture."""
    for corner, (right, bottom) in CORNERS.items():
        path = (f'<path d="M0 0H{radius}A{radius} {radius} 0 0 0 0 {radius}Z" fill="{color}" '
                f'transform="translate({right * radius} {bottom * radius}) scale({-1 if right else 1} {-1 if bottom else 1})"/>')
        png(SKIN / f"{name}-{corner}.png", (f"0 0 {radius} {radius}", path), radius)


def fade(name, top, bottom):
    subprocess.run(["magick", "-size", "4x64", f"gradient:{top}-{bottom}", "-strip",
                    "-define", "png:exclude-chunks=date,time", f"PNG32:{SKIN / name}.png"], check=True)


OUT.mkdir(exist_ok=True)
# The sidebar's drawings, idle and chosen, in each style that shows icons.
TINTS = {"mythril": ("#737f8d", "#ff7a5c"), "cartographer": ("#8b939c", "#ffc24d")}
# The log has no button in quest-compass: its drawing is the add-on's own, a list.
LOG = '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>'
drawings = re.findall(r'<button id="go(\w+)"[^>]*><svg viewBox="0 0 24 24"[^>]*>(.*?)</svg>', PAGE.read_text(encoding="utf8"))
for name, drawing in drawings + [("log", LOG)]:
    if name in ("profile", "guides"):   # the game shows your character itself; a page of links adds nothing
        continue
    for style, tints in TINTS.items():
        for tint, ending in zip(tints, ("", "-on")):
            lines = f'<g fill="none" stroke="{tint}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{drawing}</g>'
            png(OUT / f"{name}-{style}{ending}.png", ("0 0 24 24", lines))

corners("mythril-window", 10, "#12161c", "#2a323d")
corners("mythril-button", 6, "#262f3b")
corners("mythril-primary", 6, "#ff7a5c")
corners("mythril-nav", 8, "#3a272a")
masks("mythril-mask", 8, "#12161c")
dot = '<circle cx="9" cy="9" r="8" fill="{}" stroke="{}" stroke-width="1.2"/>'
png(SKIN / "mythril-done.png", ("0 0 18 18", dot.format("#1d2f28", "#1d2f28") +
    '<path d="M5.5 9.5 8 12l4.5-5.5" fill="none" stroke="#8ccf9b" stroke-width="1.8"/>'), 18)
png(SKIN / "mythril-now.png", ("0 0 18 18", dot.format("#ff7a5c", "#ff7a5c")), 18)
png(SKIN / "mythril-todo.png", ("0 0 18 18", dot.format("none", "#3b4552")), 18)

corners("crystal-box", 6, "#202a5c", "#aeb4c8", 2, "#0d1233")
fade("crystal-fill", "#202a5c", "#0d1233")
corners("crystal-on", 4, "#5566b8", "#8f9ce0", 1, "#333f86")
fade("crystal-on-fill", "#5566b8", "#333f86")
fade("crystal-now", "#4a5798", "#3b4680")
png(SKIN / "crystal-done.png", ("0 0 12 12", '<path d="M2 6.5 4.8 9.3 10 3" fill="none" stroke="#7fd18e" stroke-width="2"/>'), 12)
png(SKIN / "crystal-arrow.png", ("0 0 12 12", '<path d="M3 2 10 6 3 10Z" fill="#ffe9a8" stroke="#000" stroke-width=".8"/>'), 12)

corners("cartographer-window", 12, "#0b0d10")
corners("cartographer-button", 6, "#262a30")
corners("cartographer-primary", 6, "#ffc24d")
corners("cartographer-chip", 12, "#0b0d10")
fade("cartographer-shade", "#0b0d10f0", "#0b0d1000")

grip = '<path d="M13 4 4 13M13 9 9 13" stroke="#aeb4c8" stroke-width="1.5" stroke-linecap="round"/>'
png(OUT / "grip.png", ("0 0 14 14", grip), 14)
# A step's empty checkbox.
box = '<rect x="-6" y="-6" width="12" height="12" rx="2.5" fill="#0b0d10" stroke="#aeb4c8" stroke-width="1.4"/>'
png(OUT / "check.png", ("-7 -7 14 14", box), 14)
# A filter's checkbox when it is on.
ticked = box + '<path d="M-3.5 0 -1 2.5 3.5-3" fill="none" stroke="#8ccf9b" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
png(OUT / "checked.png", ("-7 -7 14 14", ticked), 14)
# Your arrow in 16 directions, clockwise from north: a game image can't be turned.
for step in range(16):
    arrow = f'<path d="M0-9 6 7 0 3.3-6 7Z" transform="rotate({step * 22.5})" fill="#1668c7" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>'
    png(OUT / f"me{step}.png", ("-11 -11 22 22", arrow), 20)
pin = '<path d="M0-6 6 0 0 6-6 0Z" fill="#ffc24d" stroke="#2b1c00" stroke-width="1.4" stroke-linejoin="round"/>'
png(OUT / "goal.png", ("-7 -7 14 14", pin), 14)
# Your own marker on a map: its point is at the bottom.
marker = ('<path d="M0 0C-2-5-7-8-7-13a7 7 0 0 1 14 0C7-8 2-5 0 0Z" fill="#e0218a" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>'
          '<circle cy="-13" r="2.5" fill="#fff"/>')
png(OUT / "marker.png", ("-11 -21 22 22", marker), 22)
# The extra step icons: a clock, and two arrows chasing each other.
clock = ('<circle cx="0" cy="0" r="6" fill="none" stroke="#a9b0b3" stroke-width="1.6"/>'
         '<path d="M0-3.5V0L2.5 1.8" fill="none" stroke="#eee9dc" stroke-width="1.6" stroke-linecap="round"/>')
png(OUT / "clock.png", ("-7 -7 14 14", clock), 14)
half = ('<path d="M-5 0A5 5 0 0 1 3.5-3.5" fill="none" stroke="#6db6ff" stroke-width="1.8"/>'
        '<path d="M5.8-1.2 1.4-2 5-5.8Z" fill="#6db6ff"/>')
png(OUT / "travel.png", ("-7 -7 14 14", f'{half}<g transform="rotate(180)">{half}</g>'), 14)
hourglass = ('<path d="M-4.5-6H4.5M-4.5 6H4.5" stroke="#eee9dc" stroke-width="1.6" stroke-linecap="round"/>'
             '<path d="M-3.5-5.5C-3.5-2-1-1.5-.5 0-1 1.5-3.5 2-3.5 5.5H3.5C3.5 2 1 1.5 .5 0 1-1.5 3.5-2 3.5-5.5Z" fill="none" '
             'stroke="#ffc24d" stroke-width="1.3" stroke-linejoin="round"/><path d="M-2.5 5.2 0 2.5 2.5 5.2Z" fill="#ffc24d"/>')
png(OUT / "hourglass.png", ("-7 -7 14 14", hourglass), 14)
sword = ('<path d="M-5.5-5.5 3 3" stroke="#eee9dc" stroke-width="1.8" stroke-linecap="round"/>'
         '<path d="M1 5 5 1M3.5 3.5 5.8 5.8" stroke="#ff7a5c" stroke-width="1.6" stroke-linecap="round"/>')
png(OUT / "swords.png", ("-7 -7 14 14", f'{sword}<g transform="scale(-1 1)">{sword}</g>'), 14)
# Something to bring: grey until it is in your inventory, then green.
for name, tint in (("bag", "#a9b0b3"), ("bag-ready", "#8ccf9b")):
    bag = (f'<path d="M-2.5-2.5V-4A2.5 2.5 0 0 1 2.5-4V-2.5" fill="none" stroke="{tint}" stroke-width="1.5"/>'
           f'<path d="M-5.5-2.5H5.5L4.5 6H-4.5Z" fill="{tint}" stroke="{tint}" stroke-width="1" stroke-linejoin="round"/>')
    png(OUT / f"{name}.png", ("-7 -7 14 14", bag), 14)
