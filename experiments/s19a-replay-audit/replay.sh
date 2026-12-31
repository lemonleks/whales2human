#!/usr/bin/env bash
# Run in a new private temporary directory. No source data goes in git.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
raw=$(realpath "$1")
dia=$(realpath "$2")
repair=$(realpath "$3")
work=$(mktemp -d)
echo "Temporary outputs: $work"
cd "$work"
cp "$here"/*.py "$here/studies.txt" .
cp "$repair"/{mend.py,find.py,rows.csv} .
sha256sum -c "$here/repair.sha256"
mkdir src
git -C "$repo" archive 74327d6bd3a6cc567da8ae18781c51bf2224d4eb \
  'experiments/s19a-*' 'theories/*/s19a-*' tools/coda_pairs.py tools/coda-pairs.csv \
  'experiments/dual-view-timing/*.py' 'experiments/repeat-refusal/*.py' \
  'experiments/w01-entry/*.py' experiments/behaviour-labels/deployments.csv | tar x -C src
python3 -I run.py "$raw" "$dia" > run.log
test "$(grep -c NOT_SUPPORTED run.log)" = 95
python3 -I dates.py
python3 -I summary.py > differences.txt
test ! -s differences.txt
python3 -I timing.py
python3 -I overlap.py > overlap.txt
python3 -I linked.py > linked.txt
for table in scores.csv verdicts.csv events.csv overlap.txt linked.txt; do
  diff -u "$here/$table" "$table"
done
echo "All five tables match"
