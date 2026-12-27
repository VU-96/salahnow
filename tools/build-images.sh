#!/bin/sh
# Builds img/*.webp and ar/img/*.webp from the RAW phone captures (never the
# composed store slides). A build tool; nothing here ships. Needs ImageMagick
# (magick) and cwebp.
#
#   RAW=<dir>        holds en/ and ar/, each with now.png privacy.png quran.png
#                    qibla.png lesson.png tracker.png (the store pass's E1/A1,
#                    E2/A2, E3/A3, E4/A4, E6/A6, E7/A7, in that order)
#   CROP_TOP=<px>    height of the system status bar, measured once on the real
#   CROP_BOTTOM=<px> captures; the same for every capture. Navigation bar.
#
# If a capture has no clean edge to cut at, stop and ask. Then check every
# output at full size against docs/architect/WEBSITE-2027-BLUEPRINT.md 6.1
# (Jeddah, no zakat calculator screen, no "Hanbali", no notification, no English label in the Arabic; Masjids, Zakat and Qada may now appear as they ship in 2.7.0).
set -eu
: "${RAW:?set RAW to the capture folder}" "${CROP_TOP:?set CROP_TOP}" "${CROP_BOTTOM:?set CROP_BOTTOM}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for lang in en ar; do
  out="$HERE/img"; [ "$lang" = ar ] && out="$HERE/ar/img"
  mkdir -p "$out"
  for name in now privacy quran qibla lesson tracker; do
    src="$RAW/$lang/$name.png"
    [ -f "$src" ] || { echo "missing $src" >&2; exit 1; }
    h=$(magick identify -format %h "$src"); w=$(magick identify -format %w "$src")
    ch=$((h - CROP_TOP - CROP_BOTTOM))
    for width in 480 720 960; do
      magick "$src" -crop "${w}x${ch}+0+${CROP_TOP}" +repage -resize "${width}x" -strip png:- \
        | cwebp -quiet -q 82 -o "$out/$name-$width.webp" -- -
    done
    printf '%s/%s-720.webp  %s\n' "${out#$HERE/}" "$name" "$(magick identify -format '%wx%h' "$out/$name-720.webp")"
  done
done
