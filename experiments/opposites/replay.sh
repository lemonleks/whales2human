#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
root="$(cd "$(dirname "$0")/../.." && pwd)"
input="$(cd "${1:?Supply the directory containing S19A, S06, S06-23 and S429C}" && pwd)"
cd "$root"
d="$root/experiments/opposites"
(
    cd "$input"
    sha256sum -c --quiet "$d/inputs.sha256"
    cat S06/sw*prh*.mat S06-23/sw*prh*.mat | sha256sum | grep -q "^$(awk 'NR==5 {print $1}' "$d/results.txt") "
)
sha256sum -c --quiet "$d/pace.sha256"
echo "All input checksums match"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
tag=("$input/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$input/S06" "$input/S06-23")
clicks="$input/S429C/clall.txt"
pace="$root/experiments/gulf-pace"
run() {
    uv run --no-project --python 3.13 --with numpy==2.5.5 --with scipy==1.18.1 python -IB "$@"
}
run "$d/score.py" test
run "$d/score.py" score "${tag[@]}" "$clicks" "$pace" > "$tmp/score"
tail -n +8 "$d/results.txt" | cmp - "$tmp/score"
run "$d/score.py" after "${tag[@]}" "$clicks" "$pace" > "$tmp/after"
cmp "$d/after.txt" "$tmp/after"
echo "Frozen scores and descriptive checks match"
run "$d/support.py" "${tag[@]}" "$pace" > "$tmp/support"
run "$d/pressure.py" "${tag[@]}" > "$tmp/pressure"
run "$d/runs.py" "$clicks" > "$tmp/runs"
for check in support pressure runs; do
    cmp "$d/$check.txt" "$tmp/$check"
    echo "$check matches"
done
