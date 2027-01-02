# T-5531 replay

[Result and limits](../../theories/failed/final-brightness.md) · [May plan](PLAN.md) · [March extension](MARCH.md)

Use Python 3.11 with numpy 2.4.6, scipy 1.17.1, soundfile 0.14.0,
scikit-learn 1.9.1 and xlrd 2.0.2. From the repository root set D to a
private directory containing the following originals under their source IDs.

* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
  Gruber and Diamant (2025), DSWP, R/V Balaena crews and CETI. See
  [credits, terms and provider folders](../may-rhythm/sources.md).
  Use all 27 S04 names in [inputs](../inputs.sha256) plus their
  [mono recordings](../may-audio.sha256). Three overlapping views omitted
  by the inventory stay out. No permission to redistribute presumed.
* For March only, use [these pins](../stereo-caller-label.sha256).
  [S07](../../SOURCES.md#s07-wham-clips) DSWP clips released by Paradise
  et al. (WhAM, 2025, CC BY 4.0, a2e5d6d) and the
  [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV of
  Assayag, Gero, Paradise and Diamant (2026, aab40e2, separate terms unclear).
  Links and complete researcher credits in those ledgers. No media or
  annotation tables included.

```sh
X=experiments/final-brightness
python "$X/forecast.py" "$D"
python "$X/check.py" "$D"
python "$X/diagnostics.py" "$D"
python "$X/march.py" "$D"
```

Programs verify the relevant original hashes first. Compare
[scores](scores.txt), [diagnostics](diagnostics.txt) and [March](march.txt)
allowing for solver rounding. Check prints OK. No hand selection.
May had 758 rows and 731 within-file adjacencies. In order, 235 pairs
lacked explicit roles, six cues were too short, 77 starts too late,
111 too early and 11 failed audio selection. 291 remained in 19 files.
243 rows lack role labels. The 20 May tags stay together. March had 217
adjacencies, lost 35 to assignment or bout checks, 79 to timing or count
and three to audio. Clip 1390 has no row. No bridging.

May columns give sample (clean excludes near-rail), target, day of year,
cue role (1 wearer, 0 pooled others, all combined), model, count,
loss, correct and switches. March gives channel, target, model, count,
loss and correct. Delay uses mean absolute seconds, other losses use
natural logs. No role-specific refit. Diagnostics show file and matched
group counts, switch fraction differences, then C and losses in order
controls, four, five. Full sample precedes clean. Last lines remove
the largest file on each date.

## Implementation and checks

Training-only means and population SD, unpenalized intercept,
one-hot bins, absent previous class all zero, time since most recent
end. Prior frequencies use eligible training cues for that target.
Constant uses unsmoothed frequencies. Floor then normalize. Pulse
windows include the left sample and exclude the right. Use the median
of earlier pulse powers before converting to dB. The shift wraps the
last eligible cue to the first within file and role. These coding details
clarify [the plan](PLAN.md). No threshold tuned. An initial integer mask
omitted May 23 from delay and rhythm output. Boolean indexing restored
all 45 switches there and eight after filtering. Switch scores unchanged.

Codex implemented the forecasts and a second May calculation using
xlrd, direct Fourier sums, direct-form filtering and a separate BFGS
logistic fit on the same design. It agreed on all 291 selected pairs,
relative levels and brightness within 1e-6 and mean switch losses within
0.0001 for controls, four and five including refits without near-rail cues.
The check also requires both dates for every target. Synthetic equal
and raised spectral centres and silence check the measurement path.
These checks share the data and agent. They do not supply independent
field evidence. The prior private comparison motivated the test and is
not required for reproduction.

## March rhythm control added after scoring

Run `python "$X/history.py" "$D"` with the same files. Compare
[output](history.txt). After channel and subset, columns give switches,
missing target history, and correct guesses for the May mode, four, five
and most recent completed target-role rhythm. Use the May mode if missing.
Restrict history to valid marks in that bout completed by cue onset.
The two sensitivity rows require both roles' histories or drop the bout
with the most eligible switches from scoring. Break a size tie by first
appearance. The check reconstructs March adjacency, clipping file order
(skipping 1390), gap bins and preceding marks directly from the CSV
using listed durations. It shares the original pulse gate and verifies
both history bins and the outcome against the feature vectors.
