#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 AUDIO_DIR NEW_OUTPUT_DIR" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -- "$2"
python3 "$here/study.py" "$1" "$2/grid.csv" > "$2/summary.txt"
for name in stress waveform transition; do
    python3 "$here/$name.py" "$1" "$2/$name.csv" > "$2/$name.txt"
done
for output in "$here"/results/*; do
    cmp "$output" "$2/${output##*/}"
done
python3 "$here/check.py" "$1"
