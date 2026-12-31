#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
core=$(realpath "$1")
dia=$(realpath "$2")
s04=$(realpath "$3")
s06=$(realpath "$4")
clicks=$(realpath "$5")
work=$(mktemp -d)
echo "Diagnostic outputs: $work"
cd "$work"
mkdir recent old
git -C "$repo" archive 74327d6bd3a6cc567da8ae18781c51bf2224d4eb \
  tools/{s06.py,coda-pairs.csv} experiments/{inputs.sha256,heard-call.sha256} \
  experiments/{first-turn-time,largest-hidden-effect,magnetic-twist,overlap-background,paired-cue-credit-pace,surface-to-search,partner-coda-first-click,third-listener-depth} \
  experiments/{behaviour-labels/deployments.csv,nose-axis/stays.csv,same-call/inputs.sha256,departure-own-history/audit.py} | tar x -C recent
git -C "$repo" archive c311eadb094dfd24f5380311e20659f3377be918 \
  experiments/{inputs.sha256,approach_independent.py,descent-coordination/inputs.py,descent-coordination/data.tsv} \
  'experiments/next_role*.py' | tar x -C old
python3 -I "$here/ledger.py" > ledger.txt
diff -u "$here/ledger.txt" ledger.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$here/diagnostics.py" "$core" "$dia" "$s04" "$s06" "$clicks" > diagnostics.txt
diff -u "$here/diagnostics.txt" diagnostics.txt
echo "Nine diagnostic comparisons match"
