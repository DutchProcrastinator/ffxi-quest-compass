#!/bin/bash
# tools/build_release.sh [FOLDER]   pack the last commit for users: FOLDER/quest-compass.tar.gz and its checksum.
# Takes only committed files, so no local changes, add-on output or caches can get in.
set -euo pipefail
out=$(realpath -m "${1:-dist}")
cd "$(dirname "$(realpath "$0")")/.."
version=$(TZ=UTC git log -1 --date=format-local:%Y.%m.%d --format=%cd-%h --abbrev=7)
mkdir -p "$out"
git archive --format=tar.gz --prefix=quest-compass/ --add-virtual-file="quest-compass/VERSION:$version" \
    -o "$out/quest-compass.tar.gz" HEAD \
    addon questcompass quests bg-wiki ui install.sh quest-compass README.md LICENSE
(cd "$out" && sha256sum quest-compass.tar.gz > quest-compass.tar.gz.sha256)
echo "$version"
