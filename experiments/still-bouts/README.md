# Replaying the 30 s forecast

[T-5072](../../theories/current/still-listener-coda.md) follow-up by @stanislavliepa with OpenAI Codex.
[Prediction and limits](../../theories/failed/still-bouts.md) · [Local pre-score plan](plan.md) · [Post-score challenge](challenge.md).

## Inputs

Use the [23 filenames and hashes](../still-listener-coda/plan.md#who-qualifies) recorded by @a-sido.
Obtain the original [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
in `$DATA/S19A/` under its published filename. Place the 22 named pressure
files in `$DATA/S06/`. Both programs verify all 23 before scoring.
Use the repo root, with the original metadata and readers at the revision
containing this analysis. No private inputs, external notebooks or manual labels are needed.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project field recordings, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics, 2026](https://doi.org/10.1080/09524622.2026.2684665). Separate data licence unclear. Link only.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, *The active space of sperm whale codas*, [Mendeley Data v2, 2024](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. We computed changes in pressure depth. The original measurements are not included.
- [Pressure repairs and ends](../../tools/s06.md) via @Danikanik and contributors, [deployment limits](../behaviour-labels/deployments.csv) from T-1632 by @sergey-nechaev, [duplicate views](../../tools/coda-pairs.md) and [shared marks](../../tools/shared-clicks.csv). The [plan](plan.md) details timing and overlap. The 22 tag rows of [result.txt](result.txt) give the deployment split, all reused. A row is a listed coda on a tag, not necessarily a distinct call.

## Repeat from the repository root

Tested on Python 3.12.14 with NumPy 2.3.5 and SciPy 1.16.3.
Set DATA to the directory described above and use an empty temporary directory.

```sh
set -eu
s=experiments/still-bouts
t=$(mktemp -d)
python3 -IB -W error "$s/test_rules.py"
python3 -IB -W error "$s/score.py" "$DATA" > "$t/result.txt"
python3 -IB -W error "$s/verify.py" "$DATA" > "$t/verify.txt"
python3 -IB -W error "$s/challenge.py" "$DATA" > "$t/challenge.txt"
for name in result verify challenge
do
  cmp "$s/$name.txt" "$t/$name.txt"
done
```

[score.py](score.py) reports exclusions by role. A missing counter means zero.
The case columns give original CSV line (header 1), role, two sensitivity
flags, prior and next change, then losses in metres. The paired output
lists nonwearer/wearer lines. Omission rows reweight the remaining dates.
Expect 38 and 24 forecasts, 15 pairs and trend gains −1.573265971 and
−1.896341070 m. [verify.py](verify.py) separately reads raw MAT pressure
with SciPy, applies its own repair mask using the same END and FAULTS
metadata and counts backwards for the ceiling. It does not import the
primary scorer. Compare [its line lists and estimates](verify.txt).
Two implementations by Codex on the same recordings check arithmetic only.

[challenge.py](challenge.py) takes the original tag counts from the saved
result. It checks two schedule recursions against one another and prints
[optimizing lines and the exact pair maximum](challenge.txt).
The first schedule table takes the best of skipping a row or keeping
it with the best compatible prefix one case shorter. A second recursion
starts at the other end. For the pairing test there are 81 possible
edges on 061b. Checking every group of three is sufficient because all
other tags already attain their separate upper bounds.

## Additional sensitivity after the scores

[PR #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
by @sergey-nechaev flags repeated clicks and joined calls. Only one
selected line, 1695, was on the 76-line list. Exclude **all 76** before
selection and pair again. This tests deletion, not the proposed splits.
Use the linked public list as an external input. No code from that PR is run.

```sh
curl -fsSL 'https://raw.githubusercontent.com/sergey-nechaev/whales2human/8636bd0c68c50eb90b19b68f1ffc36803c7179c5/experiments/s19a-rows/rows.csv' -o "$t/rows.csv"
python3 -IB -W error "$s/omit.py" "$DATA" "$t/rows.csv" > "$t/full.txt"
grep -E '^(upper_bound|all-0-trend|all-0 MAE|all-1-trend|all pairs|all-contrast|all-residual-diff)' "$t/full.txt" > "$t/omit.txt"
cmp "$s/omit.txt" "$t/omit.txt"
```

[omit.py](omit.py) verifies the list digest. The [reselection](omit.txt)
keeps the same 38 primary forecasts. The active gain difference changes
from +0.494405 to +0.482854 m in 15 pairs. Only the original input has the
exhaustive check of the upper bound.

## Chronology

All work here used the same spent dates. The local plan commit
258e003e8d preceded the score. Local 8018113582 recorded the primary
result and subsequent challenge plan before the schedule search.
The suspect-row deletion was added after the main and schedule scores.
The public commits were created after the calculations on 30 December
2026 from the same trees, on base 16890d98cf5ac69da2347406f086d4053f0fa721.
See the [plan revision](https://github.com/stanislavliepa/whales2human/commit/ba3cfc2c94d265afe14de53253b4d7d9f9e6b870),
[score and challenge plan](https://github.com/stanislavliepa/whales2human/commit/84e524b03a1102a2804152e3914301e168ca2a7b)
and [challenge result](https://github.com/stanislavliepa/whales2human/commit/2f606d7950a5ffac0f0ca28db34ec80013c06ffe).
