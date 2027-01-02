# T-4567 · Does a whale's pulse interval stay the same whatever it calls?

**Verdict after a correction: `MIXED_OR_OVERLAP_ARTIFACT`, open.** We had published `INVARIANT_WITHIN_WHALE`. With the known faults of the table repaired, one of the three planned tests, the one on click count, turns borderline. By [the plan](../../experiments/ipi-anatomical-invariance/plan.md) a borderline test is enough for this verdict and for a place among the open theories. No test reaches the plan's bar for a detected effect.

@lebedevilya · 1 January 2027 · correction to [#4567](https://github.com/DenisSergeevitch/whales2human/pull/4567), after [a rerun by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4567#issuecomment-8252827093) that found the change. Post hoc: the outcomes had been seen. [The first result](../failed/ipi-anatomical-invariance.md) stays as it was published.

## The question

The gap between the pulses inside one click (IPI) follows the length of the whale's head. Within one named whale on one day, does the mean IPI of a coda shift with the number of clicks, with the tempo or with the type of the coda? The data are 2014–2016 codas credited to the tag wearer in [S19A](../../SOURCES.md#s19a-retagged-deployment).

## What the repairs change

Click-count test, 13 dates each time. Tests, seeds and limits are those of the plan. A test is borderline if p < .05 and the interval excludes zero, and detected only from p < .01 together with a slope of at least 0.005 ms per click.

| Table | Codas | Slope, ms per click | 95% interval over dates | p | p, 50,000 draws | p without overlapping codas | Verdict |
| --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Published, as planned | 1,246 | +0.0032 | −0.0013 to +0.0172 | .112 | .104 | .274 | invariant |
| Without 25 codas after the tag of `sw106a` came off | 1,221 | +0.0032 | −0.0012 to +0.0178 | .056 | .051 | .084 | invariant |
| The same, without the 51 codas that two tags both credit to their wearer | 1,170 | +0.0035 | +0.0007 to +0.0189 | .038 | .036 | .053 | borderline |
| All nine repairs that [try_faults.py](../../tools/try-faults.md) can make | 1,181 | +0.0046 | +0.0009 to +0.0213 | .048 | .03846 | .058 | borderline |

The tempo and coda-type tests are neither detected nor borderline in any row. The [faults](../../tools/known-faults.md) were found by the people named in that list.

## What this does and does not show

- **No effect is shown.** The slope is under 0.005 ms per click, and without overlapping codas p stays above .05 in every row.
- **"Invariant" said more than the table supports.** The verdict depends on 51 codas whose caller is disputed.
- The wearer label is not a verified caller, and the IPI values come from an automatic measurement. A bias of that measurement in calls with more clicks would look the same.
- These are the same codas as before, so the change is a correction and no new evidence about whales.

## The one test that could end it

Fix the click-count test as it stands, with a positive slope expected, and run it once on pulse intervals measured from sound for named whales on dates outside S19A. If p is .05 or more, or the interval over dates includes zero, this page goes back to the failed theories.

## Repeat it

[Program](../../experiments/ipi-anatomical-invariance/repaired.py) · [numbers](../../experiments/ipi-anatomical-invariance/repaired.json) · [commands](../../experiments/README.md#t-4567--within-name-date-anatomical-invariance-of-coda-mean-ipi-in-s19a)
