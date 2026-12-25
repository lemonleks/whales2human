#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
base=https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon
audio=SHRU_2018_0707_065929.flac
if [[ ! -f "$audio" ]]; then
    curl --fail --location --show-error --silent --retry 3 --max-time 900 "$base/audio/$audio" -o "$audio.part"
    mv "$audio.part" "$audio"
fi
echo "fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac  $audio" | sha256sum -c -
py=(uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 --with soundfile==0.13.1 python -IW error)
"${py[@]}" "$here/witness.py" "$audio" >witness.txt
"${py[@]}" "$here/curvature.py" >curvature.txt
"${py[@]}" "$here/echoes.py" "$audio" >echoes.txt
"${py[@]}" "$here/panel.py" "$audio" >panel.txt
cp "$here/solutions.csv" .
"${py[@]}" "$here/verify.py" >geometry.txt
for entry in witness curvature echoes panel geometry; do
    cmp "$here/$entry.txt" "$entry.txt"
    echo "$entry matches"
done
