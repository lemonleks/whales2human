#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
url=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring
mkdir -p inputs
(
    cd inputs
    for pins in "$here/../sparring-raw.sha256" "$here/inputs.sha256"; do
        while read -r digest file; do
            if [[ ! -f "$file" ]]; then
                mkdir -p "$(dirname "$file")"
                curl --retry 3 -fsSL --max-time 600 "$url/$file" -o "$file.part"
                echo "$digest  $file.part" | sha256sum -c - >/dev/null
                mv "$file.part" "$file"
            fi
        done < "$pins"
        sha256sum -c "$pins"
    done
)
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 --with soundfile==0.13.1 python -IBW error "$here/audit.py" >audit.txt
cmp audit.txt "$here/audit.txt"
echo 'clocks and delays match the audit'
