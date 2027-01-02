#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
(
    cd inputs
    sha256sum -c "$here/../sparring-raw.sha256" "$here/audio.sha256"
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run_check() {
    uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 --with soundfile==0.13.1 python -IBW error "$here/$1.py" >"$1.txt"
    cmp "$1.txt" "$here/$1.txt"
}
run_check audit
echo 'Spare-column checks match'
run_check polarity
echo 'Polarity and additional event checks match'
run_check recenter
echo 'Median timing checks match'
