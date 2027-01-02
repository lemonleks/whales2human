# T-5541 · Replaying the overlap test

1 January 2027 · @eugeneasib with OpenAI Codex · [#5541](https://github.com/DenisSergeevitch/whales2human/pull/5541)

[Question and verdict](../../theories/failed/interleaved-tracks.md) ·
[Frozen plan](https://github.com/eugeneasib/whales2human/blob/62e0d5bdbf544a5a7c19834ebf8f49430d9e1ea3/experiments/interleaved-tracks/plan.md) ·
[Counts](results.txt) · [Post hoc detector check](diagnostics.txt)

## Originals

Keep the data outside the repository. Use the exact files below.
The code checks every used file by SHA-256 before reading its samples or rows.

* [Pinned links, sizes and digests](../coda-in-progress/inputs.tsv).
  Copy each selected file to DATA_ROOT under the path column, case sensitive.
  Select all 218 S07/ rows (1204–1422 except 1390), the S19A/ CSV,
  all 18 S04/sw143a_ files and all 66 Remote/ files. No 20 May 2018 files.
  [WhAM, Paradise et al.](../../SOURCES.md#s07-wham-clips), DSWP recordings,
  version a2e5d6d, CC BY 4.0. [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment),
  retagged table at aab40e2. [Gubnitsky, Mevorach, Gero, Gruber and Diamant](../../SOURCES.md#s04-may-recordings),
  with DSWP and Project CETI, and the [Remote collection](../../SOURCES.md#s62r-remote-codas)
  with the University of Haifa annotation team. The article and repository
  licenses alone do not establish reuse rights for separate recordings
  and annotations.
* [Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring),
  Mauritius field and annotation teams, including Longitude 181, Un Océan
  De Vie and Label Bleu Productions. From the [CIAN archive](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/)
  put two raw_audio WAV files and their two ground_truth_acoustic validated
  CSVs directly under DATA_ROOT/S130/ using their original basenames.
  Select 20230504_081356 and 20230504_085452 in the [WAV list](../optical-times/inputs.sha256)
  and [CSV list](../sparring-raw.sha256). No separate media terms verified.
  No optical table, detector labels or source code from that archive is needed.

## Reproduce

From this directory with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
SoundFile 0.13.1 and xlrd 2.0.2. Set DATA_ROOT to the prepared input
directory. The temporary file contains case identifiers and counts only.

```sh
work=$(mktemp -d)
python -I run.py "$DATA_ROOT" --audit "$work/cases.csv" > "$work/results.txt"
python -I check.py "$work/cases.csv"
python -I diagnose.py "$DATA_ROOT" > "$work/diagnostics.txt"
diff -u results.txt "$work/results.txt"
diff -u diagnostics.txt "$work/diagnostics.txt"
```

Expect 978 audit rows (471 natural windows twice, 36 mixtures once) and
empty diffs. The two stereo tables come from 108 natural windows.
[Windows](windows.py) handles coverage, source checks and joins.
[Splitter](split.py) sees waveforms and times only. [Scoring](run.py)
does the final label swap and constructs mixtures. A row marked
**exact** reports successes among two-track targets. A row marked
**split** reports errors relative to a single listed track. Counts in
each row follow the letters printed beside them. L is level, S spectrum,
M both, D delay, F all three, P the same with the delay vector rolled
by −1, G the gap rule. Skip counts remain in the denominator.
The assigned line grants at most two returned labels credit, with the
best one-to-one mapping. Surplus fragments earn no credit.

## Implementation and cross-checks

No outcome-based changes to eligibility, score or thresholds. The two
independent stereo reimplementations worked from the [plan](plan.md)
and originals. One used exact PCM comparisons and decimal sample
placement on the tag. The other reconstructed array bins from the manual
tracks. Case checks agreed on timing, clip flags, split decisions on
single rows, exact successes and assigned-click counts on supplied pairs
across 136 tag and 80 array window/mode combinations.

A numerical tie mattered in a secondary comparison. Ordinary floating
sums on two Python stacks gave D alone 25 or 26 of 44 marked pairs
and 5 or 6 splits of 24 detector controls. On 1304+1329 two median
choices straddled the distance cutoff. To implement the planned first
tie consistently, recheck near-minimal one-dimensional costs as exact
binary rationals (screen within 1e−11 times max(1, minimum cost)).
Both stacks gave 26 and 6. The primary verdict was unchanged. In the
listed environment plain floating sums also gave the same decisions.
Band fractions divide by total power in the six bands. The lag scale
for the artificial 60 kHz stereo uses the tag setting. A full-scale
flag in mixtures reflects normalization, with no saturation step.

[Checks](check.py) exercise delay sign, chronological splits, a constant
cue, label permutation, minimum sizes, the distance boundary, abstention
and exhaustive comparison of 3,249 small time-matching problems.
The audit recount ties the assignment and split counts to the report.
[Diagnostics](diagnose.py) were added after seeing excess detections.
They match in order within 2 ms and repeat after keeping the strongest
N detections for the true total N (earlier first on ties). This last
count uses privileged information and never feeds the primary analysis.
