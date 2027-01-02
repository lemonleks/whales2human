#!/usr/bin/env bash
# Run in a checkout with the documented NumPy version. No downloads or local data.
set -euo pipefail
cd "$(dirname "$0")"
for check in peaks detector groups tests
do
    python -IB "$check.py"
done
for split in dev check
do
    python -IB study.py "$split" | diff -u "$split.txt" -
    python -IB spread.py "$split" | diff -u "spread-$split.txt" -
done
python -IB verify.py | diff -u verify.txt -
python -IB verify_spread.py | diff -u verify-spread.txt -
python -IB trace.py | diff -u trace.txt -
python -IB anchor.py | diff -u anchor.txt -
printf '%s\n' 'All eight output comparisons agree.'
