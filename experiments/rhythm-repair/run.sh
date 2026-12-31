#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
data=$(realpath "$1")
fix=$(realpath "$2")
work=$(mktemp -d)
echo "Replay directory $work"
cd "$work"
rev=c073a84b1df2af6686ad40571e44bc009bb6cf76
for f in run.py followup.py cat.json faults.json fetch.py; do
    git -C "$repo" show "$rev:experiments/ordered-rhythm/$f" > "$f"
done
git -C "$repo" show "$rev:tools/coda_pairs.py" > coda_pairs.py
cp "$fix"/{find.py,rows.csv,mend.py} .
sha256sum -c "$here/checksums.txt"
cp "$here"/*.py .
python3 -I coverage.py "$data" > coverage.csv
bash "$here/replay.sh" "$data"
python3 -I -c 'import runpy,sys;sys.path.insert(0,".");runpy.run_path("duplicates.py")' > duplicates.txt
bash "$here/extra.sh"
python3 -I common.py > common.txt
python3 -I breakdown.py > breakdown.txt
python3 -I summarize.py
python3 -I episode.py > episode.txt
bash "$here/more.sh" "$data"
python3 -I verify.py "$here/expected"
