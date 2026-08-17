#!/bin/sh
# Rebuild and preview the font whenever the raster master changes.

set -eu

viewer_command="${1:-make --no-print-directory view}"
source_file="${2:-src/glyphs.txt}"

trap 'exit 0' INT TERM

while :; do
	clear 2>/dev/null || :
	sh -c "$viewer_command"
	printf '\nWatching %s — press Ctrl-C to stop.\n' "$source_file"
	fswatch -1 "$source_file" >/dev/null
done
