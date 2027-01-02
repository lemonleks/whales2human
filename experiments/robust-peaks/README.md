# Reproduce the peak extraction comparison

[Results and interpretation](../../theories/current/robust-peaks.md) ·
[Original plan](https://github.com/eugeneasib/whales2human/blob/233ea2c563fd6bbb10f09d4ea8a9fda0c971d195/experiments/robust-peaks/plan.md) ·
[Frozen selection](https://github.com/eugeneasib/whales2human/blob/953709f36dccdff6827bdd5a8067c1a6a20e0c4b/experiments/robust-peaks/selection.txt)

@eugeneasib with OpenAI Codex. Synthetic S4955M by @eugeneasib (2026),
repository MIT terms. The model and reference readers come from
[T-5172 at 25db07c](https://github.com/eugeneasib/whales2human/tree/25db07cbb8ec34af22ce25b141a72da41cf96865/experiments/signal-choice).
All inputs are generated locally. No recordings or downloads are needed.

## Run

In a clean writable directory, copy only plan.md and the 14 Python files
from this folder. Preserve UTF-8 and LF for the hash check. Use CPython
3.12.7 with NumPy 2.3.5 and SciPy 1.16.3, assertions enabled. The scripts
use up to six workers and refuse to overwrite reports or archives.

```sh
python run.py check
python run.py dev
python score.py diagnose
python score.py select
python run.py test
python score.py control
python score.py test
python score.py ablate
python score.py levels
```

Keep the three npz archives local. Compare the new text reports with the
ones here. Expect H400 to win selection. In test, expect 299 and 296 pairs
for weak, 267 and 269 for burst, W2 then P5. The primary contrast passes
and the engineering test fails. In levels.txt, expect 12 and 7 pairs for
the lower target level under both perturbations. The research note gives
the full level breakdown.

## Reading the outputs

* [selection.txt](selection.txt) records the source hashes, development
  tables and ranking. The diagnosis field repeats diagnostic.txt.
  Minimize excess in points, the negative worst gain in counts, failed
  criteria, then the negative floor in hundredths.
* [control.txt](control.txt) records D2 and B, R, S. The common ceiling
  requires the same method for both directions. The separate ceiling
  allows the choice to change with direction. Only the ceilings use the
  answers. Both measure feasibility on complete pairs.
* [evaluation.txt](evaluation.txt) compares H400 with the separate ceiling,
  B and D2. [ablation.txt](ablation.txt) compares H400 with F (new peaks
  at 4.25), T (old peaks at 4.00) and M (no spike mask at 4.00). In
  against, pp gives the difference and two paired limits. minimum_pp
  takes the minimum of four differences within each draw. In rates
  the three values refer to marginal percentages.
* Each mode and family has 400 groups. The two letters in CC through WW
  denote the forward and reverse outcomes. C requires a full correct
  label and six correct signs, W a wrong full report, R no full report.
  Any W counts towards wrong. s12 through s34 count incorrect signs.
  Count span_ok and right among issued_f + issued_r. abstain counts
  refusals out of 800, including partial reports. Each omission position
  and the two swaps together have denominator 800. The pooled false rate
  has 4,000 omissions. Noise and endpoint-only controls each have 400
  windows per mode, shared across families.
* [conditions.py](conditions.py) verifies injection and deletion.
  [run.py](run.py) computes each decision before using reference times
  to summarize peak support. It cross-checks [cross_reader.py](cross_reader.py),
  [spatial_audit.py](spatial_audit.py) and [peak_audit.py](peak_audit.py).
  [score.py](score.py) checks counts, sets and paired contrasts against
  [verify.py](verify.py). The inherited standalone reader commands refer
  to previous studies. Use the sequence above for this comparison.
* For the additional paired omission check in the note, take the number
  of complete labels in the ten deletion windows per group for each
  method. Subtract B's count from H400's, sum across groups and divide
  by 40 for percentage points. Apply the same operation to the group
  draws made by verify.samples(400) and use linear 2.5% and 97.5% quantiles.
