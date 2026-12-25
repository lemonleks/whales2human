#!/bin/sh
set -eu
: "${1:?Supply the directory holding the 11 original FLACs}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
base=$(dirname "$0")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

verify() {
    target=$1
    script=$2
    shift 2
    uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
        --with soundfile==0.13.1 --with xlrd==2.0.2 \
        python -IW error "$base/$script.py" "$@" > "$work/$target.txt"
    cmp "$work/$target.txt" "$base/$target.txt"
    printf '%s verified\n' "$target"
}

verify score predict "$1" "$work/calls.csv"
verify check check "$1" "$work/calls.csv"
verify solo solo "$1"
verify wearer wearer "$1"
verify audit audit "$1"
verify middle middle "$1"
verify speed middle "$1" --speed
verify body wearer "$1" --body
verify extent audit "$1" --body
verify proximity proximity "$1"
