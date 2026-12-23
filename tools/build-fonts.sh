#!/bin/sh
# Builds fonts/*.woff2 from the app's own font files (OFL), subset to the
# ranges the site uses. A build tool: nothing here ships.
#
#   FONTS=<dir with Amiri-Regular.ttf, Inter-Variable.ttf, NotoNaskhArabic-Regular.ttf>
#   PYTHON=<python with fontTools and brotli>   (WOFF2 needs the brotli module)
#
# All layout features are kept (--layout-features='*'): Arabic shaping needs them.
# If a file is over its budget, report it; do not drop ranges to fit.
set -eu
FONTS="${FONTS:-../salahnow/.claude/worktrees/integ-1/assets/fonts}"
PYTHON="${PYTHON:-python3}"
OUT="$(cd "$(dirname "$0")/.." && pwd)/fonts"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"

LATIN="U+0020-007E,U+00A0-00FF,U+0100-017F,U+02BB-02BF,U+1E00-1EFF,U+2010-2027,U+2032-2033"
ARABIC="U+0600-06FF,U+0750-077F,U+200C-200F,U+FB50-FDFF,U+FE70-FEFF"
INTER="U+0020-007E,U+00A0-00FF,U+2010-2027"

sub() { # src out unicodes
  "$PYTHON" -I -m fontTools.subset "$1" --unicodes="$3" --layout-features='*' \
    --flavor=woff2 --output-file="$OUT/$2" --no-hinting --desubroutinize
}

sub "$FONTS/Amiri-Regular.ttf" amiri-latin.woff2 "$LATIN"
sub "$FONTS/Amiri-Regular.ttf" amiri-arabic.woff2 "$ARABIC"
# Inter: pin optical size at 14, keep weights 400 to 600.
"$PYTHON" -I -m fontTools.varLib.instancer "$FONTS/Inter-Variable.ttf" \
  opsz=14 wght=400:600 -o "$TMP/inter-inst.ttf" >/dev/null
sub "$TMP/inter-inst.ttf" inter-latin.woff2 "$INTER"
sub "$FONTS/NotoNaskhArabic-Regular.ttf" naskh-arabic.woff2 "$ARABIC"

cp "$FONTS/Amiri-OFL.txt" "$FONTS/Inter-OFL.txt" "$FONTS/NotoNaskhArabic-OFL.txt" "$OUT/"
for f in "$OUT"/*.woff2; do printf '%8d bytes  %s\n' "$(wc -c < "$f")" "$(basename "$f")"; done
