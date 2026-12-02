#!/bin/sh
# Fetches the CDFJ driver into build/. The driver (copyright Chris Walton,
# Fred Quimby and Darrell Spice Jr) is the ARM code every CDFJ cartridge
# starts with. It has no licence we can cite, so it stays out of this
# repository (decisions #100, #101): this takes the copy Andrew Davie's
# Cubix carries on GitHub, at a fixed commit, and checks it byte for byte.
set -e
cd "$(dirname "$0")/.."
OUT=build/cdfdriver20190317.bin
SUM=d525305fc4a28ddd36c5530cca7a98bfa06a29dc02261a5449e656372cb795ad
URL=https://raw.githubusercontent.com/andrew-davie/Cubix/6294b5dbdcfcaedf9cf0397461e7ad31284d298d/cdfdriver20190317.bin
mkdir -p build
if [ -f "$OUT" ] && [ "$(shasum -a 256 "$OUT" | cut -d' ' -f1)" = "$SUM" ]; then
  exit 0
fi
curl -fsSL "$URL" -o "$OUT.part"
if [ "$(shasum -a 256 "$OUT.part" | cut -d' ' -f1)" != "$SUM" ]; then
  rm -f "$OUT.part"
  echo "the downloaded driver is not the expected one" >&2
  exit 1
fi
mv "$OUT.part" "$OUT"
echo "fetched $OUT"
