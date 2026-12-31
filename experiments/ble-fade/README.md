# Replay the end of a labelled track

[T-3725 result](../../theories/current/ble-track-end.md) · [#3763](https://github.com/DenisSergeevitch/whales2human/pull/3763)
· [First plan](plan.md) at f841ea4ec4 · [Channel and edge checks](guard.md)
at 166a4179b5 and bcf48b8e0a. No change to the original score.

## Inputs

University of New Hampshire and JASCO Applied Sciences, ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90)
(2020), NOAA NCEI. [SADEON terms and prior uses](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
NCEI access and citation terms apply. We reused the day flags from
[T-2986](../../tools/whale-minutes.md) by @lemonleks, including the
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
summary columns, without reading the original worksheets. All twelve
device-days of waveform work carry the sperm flag. We used the
click and track tables from that release based on @abarsegov's work,
the delay estimator and case locators by @wargoblin and collaborators
[T-3326](../ble-missing-middle/README.md), and @ormeilu's
[#3725 panel](https://github.com/ormeilu/whales2human/blob/92512826d73da598f841de3ca3872228f86d3138/experiments/ble-angle-loss/README.md).
The [locators](panel.txt) fix the selection without rerunning that PR.
The four IDs come from pairs.csv by joining the public discordant rows
on UTC and the two 384 IDs. No manual pulse decisions.

Use [the parent pins](../ble-missing-middle/plan.md#sha-256) except
for days.csv, which uses the [updated digest](run.py) on this branch.
The [20 decoded intervals](pcm.txt) are keyed by file and half-open sample
numbers. We read ranges around these intervals using FLAC seek points,
except the October 31 pair checked against [whole files](../ble-missing-middle/audio.sha256).
The replay below uses the original individual FLAC files directly.
No audio or Parquet data included.

## Commands

From the repository root, POSIX shell and uv. To reuse local files set d
to their directory and skip the corresponding downloads.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-fade
uv venv --python 3.12 "$d/env"
py="$d/env/bin/python"
uv pip install --python "$py" numpy==2.3.5 pyarrow==25.0.1 soundfile==0.14.0
root=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for name in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 3 "$root/$name.parquet" -o "$d/$name.parquet"
done
curl -fsSL --retry 3 https://raw.githubusercontent.com/ormeilu/whales2human/92512826d73da598f841de3ca3872228f86d3138/experiments/ble-angle-loss/discordant.csv -o "$d/discordant.csv"
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r hash file lo hi
do
    n=$(printf '%s' "$file" | cut -c5-7)
    curl -fsSL --retry 3 "$root/adeon_ble_amar$n.1-2-3-4.16/audio/$file" -o "$d/$file"
done < "$p/pcm.txt"
"$py" -IB "$p/run.py" "$d" > "$d/first.txt"
"$py" -IB "$p/check.py" "$d" > "$d/guard.txt"
"$py" -IB "$p/edges.py" "$d" > "$d/edges.txt"
for output in first guard edges
do
    diff -u "$p/$output.txt" "$d/$output.txt"
done
```

Expect empty diffs. [First](first.txt) names rows by one-based panel
line after the header and B column (x or y). Lag and residuals are samples.
Each beat gives row, file samples on 384 and 705, residual, 705 catalogue
class, passing channel counts, relative levels, 705 similarity to B and A.
Each summary gives the number of clusters of at least three, by control.

[Check](check.py) uses the same input parser and track filters. It refits
the lag by bisection, calculates similarity by separate time-domain
correlations, sorts by residual and reproduces all 21 lags, cluster sizes
and both reported level summaries where defined. Codex wrote both programs.
The first check run stopped on a local name collision before reporting
any track. Renaming the helper fixed it. [Guard output](guard.txt) lists
labels as own, other assigned, unassigned, echo and missing. Clear means both
waveform tests passed and no rival got a series. [Edge output](edges.txt)
covers the 24 published active rows including the uncertain November 11
control. It also checks channel continuity on the ten file pairs.
