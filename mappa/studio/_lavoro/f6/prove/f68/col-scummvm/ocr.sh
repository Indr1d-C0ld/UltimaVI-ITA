#!/bin/bash
# ocr.sh FILE.png [parola]: il testo di una schermata (tesseract); con una parola, le sue coordinate (centro) sullo schermo
f=$1; w=$2
if [ -z "$w" ]; then tesseract "$f" - 2>/dev/null | grep -v '^\s*$'; exit 0; fi
tesseract "$f" - tsv 2>/dev/null | awk -F'\t' -v w="$w" 'NR>1 && index($12, w) { printf "%s %d,%d\n", $12, $7+$9/2, $8+$10/2 }'
