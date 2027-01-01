#!/bin/bash
# tools/build_release.sh [FOLDER]   pack the last commit for users: FOLDER/vana-suite.zip and its checksum.
# Takes only committed files, so no local changes, add-on output or caches can get in.
set -euo pipefail
out=$(realpath -m "${1:-dist}")
cd "$(dirname "$(realpath "$0")")/.."
version=$(TZ=UTC git log -1 --date=format-local:%Y.%m.%d --format=%cd-%h --abbrev=7)
mkdir -p "$out"
git archive --format=zip --prefix=vana-suite/ --add-virtual-file="vana-suite/VERSION:$version" \
    -o "$out/vana-suite.zip" HEAD \
    addon vanasuite quests bg-wiki ui vana-suite README.md LICENSE
(cd "$out" && sha256sum vana-suite.zip > vana-suite.zip.sha256)
echo "$version"
