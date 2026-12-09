#!/bin/sh
# Stage an APPLaunch .deb from the source tree. The 1.0.0 package omitted
# the launcher's real target and exited before drawing anything.
set -eu
cd "$(dirname "$0")/.."
VER=1.0.1
STAGE=build/applauncher-packages/debian-pokebonk-zero
rm -rf "$STAGE"
mkdir -p \
    "$STAGE/DEBIAN" \
    "$STAGE/usr/share/APPLaunch/applications" \
    "$STAGE/usr/share/APPLaunch/bin" \
    "$STAGE/usr/share/APPLaunch/share/images" \
    "$STAGE/usr/share/APPLaunch/share/pokebonk-zero"
cp packaging/debian/control "$STAGE/DEBIAN/control"
cp packaging/debian/pokebonk-cz.desktop \
    "$STAGE/usr/share/APPLaunch/applications/pokebonk-zero.desktop"
install -m 755 src/runtime/cz-launcher.sh \
    "$STAGE/usr/share/APPLaunch/bin/pokebonk-zero"
install -m 755 src/runtime/fb_notice.py \
    "$STAGE/usr/share/APPLaunch/share/pokebonk-zero/fb_notice.py"
install -m 644 assets/icon.png \
    "$STAGE/usr/share/APPLaunch/share/images/pokebonk-zero.png"
OUT=build/applauncher-packages/pokebonk-zero_${VER}_arm64.deb
dpkg-deb --root-owner-group -b "$STAGE" "$OUT"
echo "$OUT"
