"""Makes questcompanion/db/mounts.lua, the zones where a mount can be called, from a LandSandBoat checkout (GPL-3.0):

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data/zones data/enums
  python3 -I tools/build_mounts.py FOLDER

Needs PyYAML."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def read(path):
    return yaml.load(path.read_text(encoding="utf8"), LOADER) or {}


def main(folder):
    numbers = read(Path(folder, "data/enums/zone.yaml"))["values"]
    zones = sorted(numbers[path.parent.name] for path in Path(folder, "data/zones").glob("*/zone.yaml")
                   if "mount" in (read(path).get("misc") or []))
    lines = (",".join(f"[{zone}]=true" for zone in zones[start:start + 10]) + "," for start in range(0, len(zones), 10))
    (ROOT / "questcompanion" / "db" / "mounts.lua").write_text(
        "-- Made by tools/build_mounts.py from LandSandBoat (GPL-3.0), a server emulator. Do not edit.\n"
        "-- The zones where a mount can be called.\n"
        "return {\n" + "\n".join(lines) + "\n}\n", encoding="utf8")
    print(f"mounts can be called in {len(zones)} zones")


if __name__ == "__main__":
    main(sys.argv[1])
