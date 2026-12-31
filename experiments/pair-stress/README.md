# One newly matched pair changes which acoustic models can fit

T-5051 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5051) ·
30 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**One of nine additions requires at least 318.545 m between receivers
under a model allowing 20 m.** It pairs the first marks of two rows
by elapsed time even though that match fails the catalogue's own
timing gate. On both versions of the split, omitting only this pair
recovers the original primary numerical bounds and feasible examples
across nine tests. Omitting any one of the eight other additions
leaves the central contradictions. In two studies recovery requires
new trajectories, even after transporting old indices correctly.

[Recorded plan and prior knowledge](plan.md) ·
[Exact T-5049 selection](https://github.com/weals-theater/whales2human/blob/c2bb88230e6ac7fe41b9454369b4fe4257883492/experiments/click-transport/README.md) ·
[Open question](../../theories/current/pair-stress.md) ·
[Timing guide](../../theories/current/shared-rhythm.md)

## Follow-up on the disputed click

Which A mark fits the first B mark on 2452? **The second mark
on A line 2164 has stronger timing support than the first.**
The proposed alignment is exploratory. We did not find matched
audio to establish the actual assignment.

* [Remove the disputed rows from calibration](offset.md).
  Allow unknown offset and variable drift up to 50 ppm. In the
  20 m direct model the first-to-first match allows at most 37
  of 43 other B rows to share even one marked arrival with A.
  A constant offset admits all 43 and the 15 shifted matches.
  At 100 m the timing comparison no longer separates them.
* [Allow one clock change](jump.md). Requiring all 15 B marks to
  match in order with 15 of the 16 A marks leaves a rival at 20 m.
  It needs a change of about +194 ms between the first two B marks.
  The shifted match works without a change.
* [Predict from 83 earlier pairs](offset_early.md) in @ivanbaluta's
  [#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365).
  On the same date, over four hours later, the absolute timing
  errors for the first and second A marks are 222.212 and 0.258 ms.
  [Metadata audit](offset_check.md#can-the-metadata-identify-the-arrival).
* [Refit the 251-pair alternative](radius.md). A new checked
  example on both clocks closes the earlier 3.128591 m question.
  Its free source radius is at most 3.126608 m on every A credit.

## What changes with the choice of pairs?

One reused encounter on 31 March 2015. The first exchange has 156
retained pairs and serves as a selection or positive control where
applicable. The second has 226 pairs originally and 228 after click
repair. Rebuilding the row links after splitting the catalogue gives
237 with both accumulated and S01 starts. Match by both times
separately within 1 ms and verify parent lineage. The nine additions
relative to 228 have zero-based indices 13 through 21. Remove both
readings after selection without rematching or changing the pools.

**Index 13 was chosen after seeing the discrepancy.** The original
plan discloses the preliminary checks. These are deterministic
sensitivity comparisons, with no independent date, forecast,
estimated sampling uncertainty or recommended deletion. The table
uses the primary error budgets and reports the two clocks together
only where the displayed results agree. The 228 list preserves the
226 primary results in this table.

| Question | Original 226 | Full 237 | Omit 13 only | Omit any one of 14–21 |
| --- | --- | --- | --- | --- |
| [T-3489](cap.md) · Minimum source radius at 20 m | ≥3.0689 m, example ≤3.1286 m | Cap impossible | Same bounds | Cap impossible |
| [T-3495](cap.md) · Fixed displacement | Direct 5 m and echo 3 m feasible | Cap impossible | Both feasible | Cap impossible |
| [T-3808](cap.md) · Five-metre displacement with proxy error ≤0.50 m | Both vertical signs feasible | Fails before posture | Both feasible | Fails before posture |
| [T-3387](ray.md) · Missing tag arrivals at 5 m/s | Minimum 8 | Infeasible even if all missing | Minimum 8 | Infeasible |
| [T-3389](ray.md) · Fixed-ray deletions including curvature | 10 pairs or 4 series | 11 or 5 | 10 or 4 | 11 or 5 |
| [T-3437](ray.md) · Speed infimum after one free loss per list | 20.591 m/s | 24.913 | 20.591 | 24.481 if 14, otherwise 24.913 |
| [T-3461](world.md) · Single direct source conflicts at 0.5 ms | 10 | 94 | 10 | 93 |
| [T-3379](world.md) · Conflicts even allowing ray switches at 10 m/s | 0, fitted examples | 84 | 0, new examples | 83 |
| [T-3444](schedule.md) · Common schedule, greatest 0.001 ms grid floor | 14.615 ms | Infeasible at zero | 14.615 ms | Infeasible at zero |

## What can be concluded?

* **Check the cap first.** At the [inherited clock](../common-tag-clock/results.txt)
  the signed delay is 214.073765 ms. Even after the two mark allowances
  the implied minimum separation exceeds the cap by 298.545 m. With
  unrestricted late paths on B this particular obstruction disappears.
  With planar surface copies constrained by the T-3461 pressure caps,
  at least 315.45 m is still needed. None of these is a measurement
  of how far apart the animals actually were.
* **A changed bound can leave a decision intact.** Under T-3437, both
  20.591 and 24.913 exceed 10 m/s. With 1 ms error per reading and
  one free loss, both full lists allow 6.569 m/s. The binding issue
  for that conclusion includes timing precision.
* **A failed old fit leaves feasibility open.** In T-3379 and T-3461
  the old tracks cannot explain all eight other new pairs. After
  omitting 13, new rational constructions pass the original motion,
  pressure, path, timing and assignment checks, including the
  third-source test. See [the certificates](world_fit.txt).
* **The local alternative is also conditional.** Choosing the best
  5 ms catalogue window on 2164/2452 replaces one pair with 15,
  giving 251 pairs. Six of nine fixed examples in the proximity
  tests still pass. The old direct paths fail. [A new fit](radius.md)
  reaches the tighter bound. [Earlier failed transfer](cap.md#targeted-5-ms-alternative).

The observations cannot adjudicate between a wrong assignment,
a clock problem, other paths and physical model failure. No test
identifies a listener, emission, true distance or response.
The original studies used a different selection and retain their
original conditional conclusions.

## Replay

Use Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The input folder
D must be private and outside Git. It holds **s19a.csv**, **pairs.csv**,
**sw15_090aprh10.mat**, **sw15_090bprh10.mat** as in
[T-3387](../direct-coverage/README.md#inputs), plus **s01.csv**
from the [pinned Project CETI dialogues](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
Use these two specific revisions even if the parent branches move.

1. Save [T-5049 transport.py](https://github.com/weals-theater/whales2human/blob/c2bb88230e6ac7fe41b9454369b4fe4257883492/experiments/click-transport/transport.py) as **D/transport.py**.
2. Place **mend.py** and **rows.csv** from [T-4592 at 9e9b5eaf](https://github.com/sergey-nechaev/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows)
   under **D/experiments/s19a-rows**.
3. Inspect the parent code before use. From the repository root
   copy the remaining helper files below. If a version has changed,
   recover [the parent tree](https://github.com/DenisSergeevitch/whales2human/tree/653c659c94930e04f4e001ffb2e1bc286379304d).
   The [manifest](inputs.sha256) includes the catalogue, original
   readers, search programs, checks, controls and schedules.

```bash
set -euo pipefail
E=experiments/pair-stress
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
while read -r digest file; do
    case "$file" in
        transport.py|experiments/s19a-rows/*) continue ;;
    esac
    mkdir -p "$D/$(dirname "$file")"
    cp "$file" "$D/$file"
done < "$E/inputs.sha256"
(cd "$D" && sha256sum -c -) < "$E/inputs.sha256"
for test in cap cap_check ray_direct ray_curve ray_speed world world_fit schedule offset offset_check offset_rivals jump order jump_verify; do
    python3 -IB "$E/$test.py" "$D" | diff -u "$E/$test.txt" -
done
python3 -IB "$E/jump_verify.py" "$D" order | diff -u "$E/order_verify.txt" -
python3 -IB "$E/offset_early.py" "$D" "$D/experiments/coda-clock-transfer/run.py" | diff -u "$E/offset_early.txt" -
for test in radius radius_check; do
    python3 -IB "$E/$test.py" "$D" "$E" "$E/radius.json" | diff -u "$E/$test.txt" -
done
```

For the optional [metadata audit and its credits](offset_check.md#replay-and-credits)
use the extra four S58B and S82R files listed there.

Expect empty diffs with the reference software. A different linear
solver may find another trajectory. Feasibility depends on exact
verification of the proposed construction. The [shared selector](panels.py)
checks agreement of times with lineage. The four reports above give
the independent arithmetic, synthetic checks, limits and additional
settings. No field data are downloaded by the replay.

## Data and credits

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), DSWP retagged annotations. [S01](../../SOURCES.md#s01-dominica-dialogues),
  Sharma et al. (2024), Project CETI and DSWP, alternative starts on
  the same recordings. Separate table permissions unclear. Link only.
* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs and
  colleagues (2024), Mendeley Data v2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Derived pressure caps and orientation proxies on the two tags,
  using the original coverage limits. Posture may drift. A focal
  annotation need not identify an actual wearer.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques (2024), DSWP field and annotation teams,
  @lazarevtill [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429).
  Only the [published time map](../focal-radius/README.md#data-and-credit)
  of T-3435 is reused. No raw train file or new calibration.
* @lemonleks [T-3074](../../tools/coda-pairs.md) supplied the row
  catalogue and @sergey-nechaev [T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
  the repair. Thanks to the [draft review](https://github.com/DenisSergeevitch/whales2human/pull/5051)
  for independently checking the first separation bound. No source
  readings, raw movement samples or audio redistributed.
