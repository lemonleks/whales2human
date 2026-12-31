# Waveform timing in a four-second gap

[T-4683 result](../../theories/current/gap-sound.md) · [#4683](https://github.com/DenisSergeevitch/whales2human/pull/4683) · [Timing plan](plan.md) · [Later direction check](direction-plan.md) · @raphaelorlev with OpenAI Codex

## From the tables here

Run these at the repository root. The first command requires NumPy. The second uses the standard library. See [the timing readout](results.txt) and [the directional readout](bearings.txt).

```sh
E=experiments/gap-sound
python3 -I "$E/score.py"
python3 -I "$E/count_directions.py"
```

Expect 56 hits in 65 predictions, an advantage of 53.82 percentage points giving each supported gap one vote, and two conditional insertions under the original strict rule. [Neither direction passes at the next sample](adjacent.txt). [figure.py](figure.py) redraws [pulse.png](pulse.png) with Matplotlib 3.11.2.

* [cases.csv](cases.csv) identifies all 40 windows in [T-4679](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/README.md), including 18 with no time to test. `index` is the input line for calls and zero-based minute for other windows. `slot` follows the local order of 705 directions. `s`, `period` and `lag` are seconds. The angles are in local degrees.
* [probes.csv](probes.csv) gives the transfer and local-pace centres at 16 kHz, sample zero at the start of the 705 recording. `listed` asks about any original detection within 15 ms of the prediction. `prediction` in the next two files is the one-based data row, excluding the header.
* [scores.csv](scores.csv) gives the chosen peak at every search. Stage 0 failed the energy check, 1 failed the first three channels, 2 failed the fourth and 3 failed clipping. Stage 4 passed. `early` and `late` shift the search by −120 and +120 ms respectively. `visible` is the separate positive check. Its earlier timing is outside the fit, with a known mark already required.
* [angles.csv](angles.csv) gives the unsteered fit at the transfer peak, including misses. `near_` columns describe the nearest listed entry within 1 ms of that peak. Here stage counts successive passes in residual, correlation, length, frequency and angle, up to 5. [insert.csv](insert.csv) gives the number of hypothetical additions under each rule. `gap_broad` and `gap_strict` are one where the break would remain.

## Recheck the original waveforms

The 35 [objects](objects.csv) are the AMAR705 files from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by the University of New Hampshire and JASCO Applied Sciences (2020), ADEON team, [NOAA NCEI archive](https://doi.org/10.25921/0ysj-0c90). Reuse is subject to the archive terms. We verified the object sizes and MD5 fields and pinned [whole-file SHA-256](audio.sha256). 23 digests also matched [T-3063](../two-track-minutes/audit/noaa.sha256). [T-4624's waveform slices](https://github.com/Serouce/whales2human/blob/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap/pcm.sha256) include 31 of our files. These dates were already used. No new acoustic data are distributed here.

Tested with Python 3.13.15, NumPy 2.3.5, SciPy 1.18.1, SoundFile 0.14.0 with libsndfile 1.2.2 and DuckDB 2.0.1. Set `AUDIO` and `OUT` to fresh directories outside the checkout. The FLACs take 914,433,452 bytes. Existing verified files can be reused.

```sh
set -eu
E=experiments/gap-sound
mkdir -p "$AUDIO" "$OUT"
tail -n +2 "$E/objects.csv" | while IFS=, read -r name bytes md5 generation
do
  file="$AUDIO/${name##*/}"
  test -f "$file" || curl -fLsS "https://storage.googleapis.com/noaa-passive-bioacoustic/$name?generation=$generation" -o "$file"
done
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/measure.py" "$AUDIO" "$OUT/scores.csv"
cmp "$OUT/scores.csv" "$E/scores.csv"
python3 -I "$E/test_pulse.py"
```

Expect identical decisions and peaks and eight passing tests. The waveform scorer never imports the earlier study. It uses 705 geometry and the delay convention of [T-2986](../../tools/whale-minutes.md) and [lander.py](../adeon/lander.py). It filters from sample zero with state across blocks. Only time and angle predictions are read from the derived tables.

## Rebuild the times and refit the bearings

The following additional step needs the [two click tables and two coda files](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/README.md#rebuild-from-published-detections) in `TABLES` and `STUDY` as described there. Use a separate, new `READER` folder. Review the [T-4679 reader](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/replay.py) and [timing rules](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/link.py) before running. The programs verify [their versions](project-files.lock) and use them locally. The coda inventory of @sergey-nechaev and @lemonleks stays pinned at ecd59266d2.

These SHA-256 values identify files from earlier project revisions. The lock keeps the original checksums and is checked before importing the readers. Separate input manifests cover the source data.

```sh
mkdir -p "$READER"
src=https://raw.githubusercontent.com/raphaelorlev/whales2human/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders
for f in inputs.sha256 link.py replay.py links.csv
do
  curl -fLsS "$src/$f" -o "$READER/$f"
done
python3 -I "$E/prepare.py" "$READER" "$TABLES" "$STUDY" "$OUT"
python3 -I "$E/direction.py" "$READER" "$TABLES" "$STUDY" "$AUDIO" "$OUT"
for f in cases.csv probes.csv angles.csv insert.csv
do
  cmp "$OUT/$f" "$E/$f"
done
python3 -I "$E/score.py" "$OUT"
python3 -I "$E/count_directions.py" "$OUT"
```

A separate implementation started with its own reconstruction of T-4679 and filtered the 35 files independently. All 2,297 search centres, peak samples and stage decisions matched. The extra fit matched for all 372 transfer predictions and both gap decisions in all 40 cases. This checks the calculation on the same physical recordings. No independent source labels are available.

## Check the window sensitivity reported by @abarsegov

Use the same four directories as above. After verifying the input readers run `python3 -I experiments/gap-sound/adjacent.py "$AUDIO" "$TABLES" "$READER" "$STUDY"`. Expect [adjacent.txt](adjacent.txt). This [supplement](window-plan.md) rechecks every hit at the two adjacent placements, including gains. A separate implementation recovered the same retention and gain counts and the three classifications of each original candidate. [External analysis and plans](https://github.com/abarsegov/whales2human/blob/0250631309998c846cc1ede6219dfb1ce5349b22/experiments/gap-sector/README.md).
