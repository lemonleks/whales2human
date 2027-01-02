# Can two tags expose a clock jump inside a clip?

T01 · 1 January 2027 · @maximlafe with OpenAI Codex · exploratory follow-up to
[#5562](https://github.com/DenisSergeevitch/whales2human/pull/5562)

**Flag for review only.** The default detector found a change in relative
arrival time in 24/24 audio edits. It favored an abrupt step in 16,
leaving 8 ambiguous. It flagged neither unedited pair. The two pairs
come from **one reused date**. There is no verified hardware fault here.

## Run on your own pair

Use Python 3.12 from this directory. The CSV path needs only NumPy.
The FLAC path expects 60 kHz mono PCM16. Use clips up to 900 seconds
with at least 30 seconds in common. Both clips need shared arrivals.
A single audio track cannot identify a relative jump on its own.

~~~sh
python3 -m pip install -r requirements.txt
python3 check.py
python3 demo.py step > example.csv
python3 detector.py example.csv --durations 110000 110000
python3 detector.py A.flac B.flac
~~~

CSV header is `side,time_ms`. Use A or B and integer milliseconds
from each clip start. Supply durations A then B in ms. Duplicate times
on each side collapse. Use sparse peaks (at most 60,000 per clip and
10 million nearby training pairs). The demo returns +400 ms at 54,913 ms.
Try `smooth` or `steady` in place of `step` for ambiguous or constant.

**Sign.** Add lag L to time B to obtain A. A positive `step_ms` means
later B timestamps increased relative to A, J = L before − L after.
Which device changed is unknown. All times are relative to the file.
For a 450 ms insertion halfway through B19, the detector returned
+452 ms at 84.704 s on A15 against +450 ms at 84.530 s. The step
matched 492 withheld peaks versus 301 with one lag, 291 with a line
and 467 for the strongest gradual transition.

| Status | Interpretation |
|---|---|
| step | Candidate with `step_ms` and `time_a_ms`. If the latter is null, only the support interval is available. |
| ambiguous | Two lag levels fit, but a gradual change remains plausible. `lag_change_b_ms` reports the contrast. Withhold step and time. |
| drift | `b_drift_ms` is the fitted change on B across the full duration of A. |
| constant | `lag_ms` is dominant. Short interruptions may still be hidden. |
| insufficient | Weak, conflicting or missing evidence. |

The two `support_*_ms` markers are groups of matching sounds on A.
They can miss the edit. For a 75 ms deletion halfway through B19
the first marker was 48 ms after the reference. These are not confidence
limits. Fields starting with `trial_` describe the fitted candidate even
if it was rejected. Never apply them as clock corrections.

## What was measured

[Plan](plan.md) · [Support rule](interval-plan.md) · [Audio edits](waveform-plan.md) · [Gradual alternative](transition-plan.md)

This is a retrospective timing check after both clips end. There is no
forecast, caller assignment, listener, behavior or response horizon.
Fit on alternating A peaks and check the other half against the same B
list. Compare a constant lag, a line and two lag levels with one split.
Allow ±6 ms for agreement. For a candidate, also give the strongest
10–40 s ramp on the check peaks a veto. Require at least four more
matches than that ramp. The same check peaks help decide retries and
localization. All edits, masks and splits reuse the same recordings.

1. [First pass](results/summary.txt) · [234 rows](results/grid.csv).
   Detected 53/64 timestamp steps. Eleven abstentions and two location
   errors of 8.182 s left 51 strict hits. A strict hit needs signed
   size within 12 ms and time within 5 s. At 120 ms and above A15/B19
   scored 23/24 and A16/B21 15/24. **The 75% per-pair target failed.**
   One reversed comparison was called constant. No step in 152 controls.
2. [Revision](results/stress.txt) · [Rows](results/stress.csv).
   Wider support intervals and a second coarse search recovered both
   levels on 64/64 development edits with 39 strict hits. On 48 fresh edits
   all sizes were within tolerance, 24 had points and 24 had intervals
   only. The same counts held with random B mark loss. The first version
   scored 44/48 strict but called 7/8 ramps abrupt. This revision called
   **8/8** ramps abrupt. On [sample edits](results/waveform.csv) before
   peak picking it returned 20/24 strict and 4 intervals, with the
   reference between markers in 23/24. All 12 mutes were constant.
3. [Default with ramp veto](results/transition.txt) · [472 rows](results/transition.csv).
   The last four rows of the table below include new perturbations
   fixed after seeing the eight errors. The eight earlier ramps are
   counted separately. No independent dates were added.

| Edit or control | Cases | Step flags | Strict hits | Remaining decisions |
|---|---:|---:|---:|---|
| Original timestamp grid | 64 | 39 | 38 | 25 ambiguous |
| Earlier pilot | 18 | 12 | 12 | 6 ambiguous |
| Second timestamp grid | 48 | 26 | 24 | 22 ambiguous |
| Same with 20% loss probability | 48 | 26 | 24 | 22 ambiguous |
| Audio insertion or deletion | 24 | 16 | 16 | 8 ambiguous |
| Same duration muted | 12 | 0 | — | 12 constant |
| Original, gaps, loss alone | 16 | 0 | — | 16 constant |
| Full linear drift | 12 | 0 | — | 12 drift |
| Other pairs and reversed B | 126 | 0 | — | 126 insufficient |
| Earlier 20 s ramps | 8 | 0 | — | 8 ambiguous |
| New abrupt changes | 24 | 17 | 17 | 7 ambiguous |
| New 12 s ramps | 24 | 0 | — | 23 ambiguous, 1 insufficient |
| New 24 s ramps | 24 | 0 | — | 24 ambiguous |
| New 36 s ramps | 24 | 0 | — | 21 ambiguous, 3 insufficient |

On the audio edits A15/B19 scored 12/12 strict and A16/B21 4/12.
For all 24 the signed lag contrast was within 5 ms, including the
ambiguous cases. The largest point error among 16 flags was 811 ms.
On the original ≥120 ms grid the default scored 18/24 and 11/24.
It still misses the target. On the new abrupt set the split was
9/12 and 8/12. The veto trades sensitivity for fewer false alarms.
The other pairs have no certified negative labels. With one date there
is no estimate of between-date uncertainty or field accuracy.

## Reproduce

[S04](../../SOURCES.md#s04-may-recordings), Guy Gubnitsky, Yaly Mevorach,
Shane Gero, David F. Gruber and Roee Diamant,
[Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z)
(2025). DSWP and field teams, 20 May 2018. Obtain the 20 [original FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
listed in [audio.sha256](audio.sha256). B26 was absent from the accessible
set in #5562. No worksheets. Separate data terms unclear. No recordings,
edited audio or peak lists distributed. Reuse the [#5562 peak rule](https://github.com/maximlafe/whales2human/blob/460e366218030597e627c2243f04fd09c293b8c6/experiments/tag-sync/audio.py)
and [known pairs](../../theories/current/two-tag-labels.md). No manual scoring.

~~~sh
./run.sh /path/to/FLACs new-output
~~~

Use a new directory. This checks SHA-256, regenerates all eight result
files and compares them byte for byte. [check.py](check.py) also rebuilds
64 original edits and 160 default cases in A coordinates, recounts
line and step hits with integer sets, and checks 156 reported ramp margins.
It shares peak extraction and uses fitted parameters from the CSV.
It does not refit independently. For a single pair use `--first-pass`
or `--interval-pass` to replay the prior versions. Codex designed,
implemented and ran the study and checks for @maximlafe.

**Limits and next test.** Search within ±2 s of a coarse peak, one change
only. A shared error cancels. Rapid ramps, two propagation paths, changing
source or a recording splice can imitate a jump. A switch in dominant
arrival does not establish a hardware failure. Large breaks such as
[091a](../../theories/current/coda-clock.md) are beyond this search.
On a new deployment, compare against timestamped recorder logs with
known breaks and uninterrupted controls before considering automatic use.
