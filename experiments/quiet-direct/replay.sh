#!/usr/bin/env bash
set -euo pipefail
set -o noclobber
here=$(cd "$(dirname "$0")" && pwd)
base=https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon
audio=SHRU_2018_0707_065929.flac
if [[ ! -f "$audio" ]]; then
    curl --fail --location --silent --show-error --retry 3 --max-time 900 "$base/audio/$audio" >"$audio.part"
    mv "$audio.part" "$audio"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
py=(uv run --no-project --python 3.12 --with numpy==2.2.6 --with soundfile==0.13.1 python -IBW error)
"${py[@]}" "$here/pressure.py" "$audio" >pressure.txt
cmp "$here/pressure.txt" pressure.txt
echo "pressure matches"
"${py[@]}" "$here/plant.py" >plant.txt
cmp "$here/plant.txt" plant.txt
echo "plant matches"
