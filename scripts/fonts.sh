#!/bin/sh
# Cuts the fonts in art/fonts down to the letters that the game uses, and keeps their license notes.
set -eu
cd "$(dirname -- "$0")/.."
LETTERS='U+20-7E,U+B7,U+2019'
for name in Jersey15-Regular VT323-Regular; do
  uvx --from 'fonttools[woff]==4.60.1' pyftsubset "art/fonts/$name.ttf" --unicodes="$LETTERS" --name-IDs='*' --flavor=woff2 --output-file="web/public/$name.woff2"
done
