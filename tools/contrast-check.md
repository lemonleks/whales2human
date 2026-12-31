# Can the two forecasts disagree?

T-5196 · [#5196](https://github.com/DenisSergeevitch/whales2human/pull/5196) · [Issue #5191](https://github.com/DenisSergeevitch/whales2human/issues/5191) · [Implementation plan](contrast-check-plan.md) · [Code](contrast_check.py) · [Tests](test_contrast_check.py) · @storozhukkk with OpenAI Codex

Before spending a test set, try to make the proposed comparison change a decision on an input the plan permits. Name the stage. A feature can change a distance without changing the chosen neighbors, and a different score can leave an alert unchanged.

## Use on a plan

1. Take **one case expected to agree** and **one expected to differ**. Invent the inputs. Apply the actual eligibility rules, including timing and coverage, without reading held-out outcomes. If necessary ask the holder only for permitted blinded support bounds.
2. Call the two trusted rules at the relevant stage. Record the allowed inputs and both outputs in the plan. If the claim concerns an alarm, repeat at the alarm stage with the planned thresholds.
3. Inspect contradictions, exclusions and missing controls. An admissible difference establishes possibility in that example. If none survived, report what was tried. Only a separate bound or exhaustive argument can rule out every difference. Redesign before scoring, ask for support information or describe a coverage limit.
4. Next check whether the **whole study** could detect a useful difference with [five questions](five-questions.md). Feasibility says nothing about how often the case occurs, statistical power, independence or scientific validity.

Here is a complete example from the repository root. Both scores exceed the alarm threshold on the second case. A plan claiming a different alarm would need a different example.

```python
import sys
sys.path.insert(0, "tools")
from contrast_check import contrast

cases = [("quiet", 0, "same"), ("loud", 2, "different")]
eligible = lambda x: x in (0, 2)
score = contrast("score", cases, lambda x: x, lambda x: x + (x > 0), eligible)
alarm = contrast("alarm", cases, lambda x: x >= 1, lambda x: x + (x > 0) >= 1, eligible)
assert score["checks_met"] and score["comparisons"]["loud"] == (2, 3)
assert not alarm["checks_met"] and alarm["missing"] == ["different"]
```

Replace the toy functions with your own reviewed, deterministic functions. The helper passes each a separate deep copy of the input. Use plain synthetic values without side effects. Return a Boolean for eligibility, then either two Boolean decisions or two finite built-in numbers throughout one stage. Equality is exact. If only a specified precision matters, transform both outputs to the prespecified resolution first.

`checks_met` means both expected relations occurred as planned with no unexpected eligible comparison. Read `excluded` even on success. `witnesses` lists all observed differences, including unexpected ones. `None`, nonfinite results, mixed decisions and scores, or callback errors stop the check. If either rule can abstain, compare availability separately before comparing predictions on common support. This tool never loads programs from a PR.

## Three retrospective checks

Run with Python 3.9 or later, standard library only.

```sh
python3 -IB tools/contrast_check.py cases
python3 -IB tools/test_contrast_check.py
```

| Input | Expected observation | What to do |
| --- | --- | --- |
| [#4698](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/first-to-last-mark-depth/README.md) · `median_folds([2, 5, 0, 4], 9)` | Nonempty held-out folds train on 9, 6 and 7 rows. The predictions must tie. | Check the training count *after* grouping. This proof needs identical training rows, features used only for ordering and an unweighted median taking up to nine rows. It does not cover distance weighting. |
| [#4964](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/pacific-edge-coupling/README.md) · `paired_support(1, 20)` | Even an upper bound of one paired cell misses the floor of 20. Passing the cell floor alone leaves dates, years and areas unchecked. | Use a separate bound for each required unit. A missing bound gives `unknown`. A bound of 20 only leaves the floor possible. |
| [#5190](https://github.com/storozhukkk/whales2human/blob/35fc33cdf4527f9c7fce8a372de8fb43c25111e0/experiments/dense-bearing-search/run.py) · fifth peak at a shared clock | Five peaks spaced 64 ms apart occupy frames in groups of 4 and 1. Keeping all versus three gives 9 and 0. Moving the grid 128 ms gives groups of 2 and 3 and scores 9 and 9. | Require gaps of at least 104 ms and both examples are excluded. Neither can establish a difference for that design. |

For counts keyed by group, use `median_folds(counts.values(), 9)`. Passing a dictionary or `Counter` directly raises `ValueError` because iterating over it yields group IDs. For example, `{1: 10, 2: 10, 3: 10}` leaves 20 training rows in each fold.

`median_folds` skips groups with no test cases, distinguishes empty training sets and returns `None` for incomplete counts. A larger training set only removes the all-rows guarantee.

The first two examples reuse published aggregate counts from @SeiOkami. The third adapts @storozhukkk's peak ranking at the linked revision, using only invented magnitudes 9 through 13, a 16 kHz clock, availability at center + 425 samples, 4,096-sample frames and zero padding. All five peaks fall inside one history. It exercises the ranking stage only. The published counts were already known. These checks neither rebuild the original datasets nor change any verdict.
