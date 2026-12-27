#!/bin/bash
# install.sh DRIVE_C   copy the add-on into Windower, remember the game folder, add an app menu entry.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
drive=${1:?usage: ./install.sh DRIVE_C}
[ -d "$drive/Windower4/addons" ] || { echo "No Windower4/addons in $drive" >&2; exit 1; }
target="$drive/Windower4/addons/questcompass"
mkdir -p "$target/data"
cp "$here/addon/questcompass/questcompass.lua" "$target/.questcompass.part"
mv "$target/.questcompass.part" "$target/questcompass.lua"
config=${XDG_CONFIG_HOME:-$HOME/.config}/quest-compass
data=${XDG_DATA_HOME:-$HOME/.local/share}
mkdir -p "$config" "$data/applications" "$data/icons/hicolor/scalable/apps"
python3 -c 'import json,os,sys; json.dump({"drive_c": os.path.realpath(sys.argv[1])}, open(sys.argv[2], "w"))' "$drive" "$config/config.json"
id=io.github.quest_compass.QuestCompass
cp "$here/ui/icon.svg" "$data/icons/hicolor/scalable/apps/$id.svg"
cat > "$data/applications/$id.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Quest Compass
Comment=Live quest guide for Final Fantasy XI
Exec="$here/quest-compass"
Icon=$id
Categories=Game;
StartupWMClass=$id
EOF
echo "Installed. In the game, type: //lua load questcompass"
