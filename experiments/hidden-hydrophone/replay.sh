#!/bin/sh
# Run in a private directory outside the checkout. Optionally acquire the originals.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--get" ]; }; then
    echo "usage: sh replay.sh [--get]" >&2
    exit 2
fi
if [ ! -d input ] || [ ! -d panel ]; then
    if [ "$#" -eq 0 ]; then
        echo "Place seven originals under input/ and 63 under panel/ or use --get" >&2
        exit 2
    fi
    mkdir -p input panel
fi
run_analysis() {
    program=$1
    shift
    echo "Running $program" >&2
    uv run --no-project --python 3.12.13 --with numpy==2.2.6 --with scipy==1.15.3 \
       --with soundfile==0.13.1 python -IW error "$here/$program.py" "$@"
}
if [ "$#" -eq 1 ]; then
    run_analysis inputs input --get
    run_analysis panel panel
fi
run_analysis predict input pairs.csv >selection.txt
cmp "$here/selection.txt" selection.txt
run_analysis score input pairs.csv >vertical.txt
run_analysis verify input pairs.csv >verify.txt
run_analysis projection input pairs.csv >projection.txt
run_analysis freeze panel held.csv >panel-selection.txt
cmp "$here/panel-selection.txt" panel-selection.txt
run_analysis transfer panel held.csv results.csv >transfer.txt
run_analysis features panel features.csv >feature-run.txt
cmp "$here/feature-run.txt" feature-run.txt
run_analysis lag features.csv lag.csv >lag.txt
run_analysis alternative features.csv held.csv alternative.csv >alternative.txt
run_analysis identity >identity.txt
run_analysis extent . extent.csv >extent.txt
run_analysis shape panel held.csv features.csv shape.csv >shape.txt
for f in vertical.txt verify.txt projection.txt results.csv transfer.txt lag.csv lag.txt \
    identity.txt extent.csv extent.txt shape.csv shape.txt alternative.csv alternative.txt
do
    cmp "$here/$f" "$f"
done
echo "All 17 summaries match."
