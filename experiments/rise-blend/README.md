# T-5480 · Can a smaller correction work?

[Result](../../theories/failed/rise-blend.md) · [Frozen plan](https://github.com/mbposlezavtra/whales2human/blob/271d8ca5fcd6733d394e87e88c758f10e9c7e9b2/experiments/rise-blend/plan.md) · [#5606](https://github.com/DenisSergeevitch/whales2human/pull/5606) · @mbposlezavtra

Run from the repository root with Python 3.10+ standard library. Expect empty diffs. No downloads or manual decisions. OpenAI Codex wrote the analysis and a separate Codex agent independently enumerated the schedules. No scoring rules changed.

```sh
python3 -IB experiments/rise-blend/score.py | diff -u experiments/rise-blend/results.txt -
python3 -IB experiments/rise-blend/check.py | diff -u experiments/rise-blend/check.txt -
```

Both read only [@khakhulin's derived forecasts](../rise-clock/results.txt), pinned in the [plan](plan.md). [Upstream counts, screens and versions](../rise-clock/README.md) include zero lost follow-ups. Nine tags contributed. No raw replay. Credits are the Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment), link only), Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0) and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) exclusions.

## Reading the output

For a change d from history probability B and observed rise y, the excess squared error at weight w is

    w × 2(B−y)d + w² × d².

Average both coefficients with the [planned weights](plan.md). The second is nonnegative. A positive first coefficient rules out every positive weight. Even the smallest first coefficients for the two separate classes are positive (+0.000354 marked, +0.002450 unmarked). Their minima may come from different schedules. Each bounds its own contribution on every schedule, and the classes never overlap.

[score.py](score.py) compares taking or skipping each tick from the end, maximizing count then minimizing slope then choosing earlier ticks. Because each tag has a fixed maximum size, choices separate by tag. [check.py](check.py) packs from the right to bound each position, enumerates every maximum list within each tag and multiplies counts across tags. [Exact fractions](check.txt) agree with all four pooled disjoint slopes.

[Results](results.txt) give each minimizing schedule, counts and errors at probability ≥0.5 for B and the full step. For all ticks use every case key in the input. C means recent, L older, marked and unmarked apply C only there. Marks always count recent entries. Minus signs before dates mean omissions. The optimal weight and loss change refer only to the displayed schedule. The search minimizes the slope at zero, with no claim to minimize error at other weights. No refitting, new dates or correction for repeated training histories.
