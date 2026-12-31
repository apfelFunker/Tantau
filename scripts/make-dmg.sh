#!/bin/bash
#
# Packs the fonts for a release:
#
#   ./scripts/make-dmg.sh 1.0.0
#
# dist/Tantau-x.y.z.dmg  the variable fonts next to a link to the Fonts folder
# dist/Tantau-x.y.z.zip  everything: variable, static and web fonts
#
# Font files carry no signature of their own. The image is signed when a
# Developer ID certificate is in the keychain, otherwise it stays unsigned.

set -euo pipefail

VERSION="${1:-}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Usage: $0 x.y.z" >&2; exit 1; }

ROOT=$(cd "$(dirname "$0")/.." && pwd)
DIST="$ROOT/dist"
DMG="$DIST/Tantau-$VERSION.dmg"
ZIP="$DIST/Tantau-$VERSION.zip"
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$DIST" "$STAGE/dmg" "$STAGE/Tantau-$VERSION"
chmod 755 "$STAGE/dmg"

VARIABLE="$ROOT/fonts/variable"
cp "$VARIABLE/Tantau[opsz,wdth,wght].ttf" "$STAGE/dmg/Tantau.ttf"
cp "$VARIABLE/Tantau-Italic[opsz,wdth,wght].ttf" "$STAGE/dmg/Tantau Italic.ttf"
cp "$VARIABLE/Tantau-Display[opsz,wdth,wght].ttf" "$STAGE/dmg/Tantau Display.ttf"
cp "$VARIABLE/Tantau-Display-Italic[opsz,wdth,wght].ttf" "$STAGE/dmg/Tantau Display Italic.ttf"
cp "$VARIABLE/Tantau-Rounded[wdth,wght].ttf" "$STAGE/dmg/Tantau Rounded.ttf"
cp "$VARIABLE/Tantau-Mono[wght].ttf" "$STAGE/dmg/Tantau Mono.ttf"
cp "$ROOT/LICENSE" "$STAGE/dmg/OFL.txt"
ln -s /Library/Fonts "$STAGE/dmg/Fonts"

hdiutil create -quiet -ov -volname "Tantau" -srcfolder "$STAGE/dmg" -fs HFS+ -format UDZO "$DMG"

IDENTITIES=$(security find-identity -v -p codesigning)
IDENTITY=$(echo "$IDENTITIES" | awk '/Developer ID Application/ && !found { print $2; found = 1 }')
if [ -n "$IDENTITY" ]; then
	codesign --sign "$IDENTITY" --timestamp "$DMG"
else
	echo "No Developer ID certificate in the keychain: the image stays unsigned."
fi
hdiutil verify -quiet "$DMG"

cp -R "$ROOT/fonts/variable" "$ROOT/fonts/static" "$ROOT/fonts/webfonts" "$ROOT/LICENSE" "$STAGE/Tantau-$VERSION/"
find "$STAGE/Tantau-$VERSION" -name .DS_Store -delete
rm -f "$ZIP"
ditto -c -k --norsrc --keepParent "$STAGE/Tantau-$VERSION" "$ZIP"

echo "$DMG"
echo "$ZIP"
