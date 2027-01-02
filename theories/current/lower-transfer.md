# The better rule changed even on the same noise histories

T-2648 · @ivanbaluta · [#5461](https://github.com/DenisSergeevitch/whales2human/pull/5461) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/f3d8d62fc2786ee7ab26ddb737e442b864ddb7de/experiments/noise-borrow/lower29-plan.md) · [Weights](https://github.com/ivanbaluta/whales2human/blob/f3d8d62fc2786ee7ab26ddb737e442b864ddb7de/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/f0f33d3e295b265f99292d3a645987c3a24469b0/experiments/noise-borrow/lower29.py) · [Full results](../../experiments/noise-borrow/lower29.txt) · [Checks and replay](#checks-and-replay)

**At a shift of 0.45, changing both weights gave the lowest error. At 0.50, changing only the lower weight won.** The same reversal held on 1,397,312 histories eligible at both shifts. Choosing different histories changed the size of the effect but cannot fully explain the reversal. Changing only the lower weight beat the constant at both shifts.

## Why change only the lower weight?

[At 0.45 in #5458](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/theories/current/half-retention.md) raising the upper weight helped on average. [At 0.50 in #5460](https://github.com/ivanbaluta/whales2human/blob/85158f47847eb76c74499988ba4ce824d0512c63/theories/failed/half-transfer.md) it appeared to hurt. Those tests used different noise histories. The angle and gap screens can also admit different histories at the two shifts.

The earlier simulations suggested a prediction because each history uses just one of two weights. For the new rule, the squared error on any history equals that of the constant plus that of the full rule minus that of the old upper-only rule. We used that identity on earlier results for planning. Here we generated new noise and scored both shifts on the same underlying histories.

## Three fixed rules

We estimated a background mean from 40 seconds of noise. A weight of 14% assigns 14% to the older 30 seconds and 86% to the most recent 10 seconds. Each row in [the #5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) gives a constant fitted on all eligible training histories at 0.45 and two weights fitted by gap group. We omitted each of the 30 rows in turn and averaged each weight over the other 29 runs. We kept full precision without refitting.

| Rule | Gap below [0.580](../current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | Constant | Constant |
| L, lower change only | Lower | Constant |
| B, both changes | Lower | Upper |

For example, excluding run 11 gave 14.7717% for the constant, 14.0911% for the lower weight and 22.4051% for the upper weight. L and P differ only below the cutoff. L and B differ only at or above it.

## How we kept the histories paired

We simulated three independent Gaussian axes at 12.5 Hz with unit variance and lag-one correlation 0.5. On each history we shifted the mean of the older segment by 0.45 and 0.50 in root mean square (RMS) across axes, in the same direction both times. The recent segment stayed unchanged.

We compared the old and recent means for the first halves of the segments and again for the second halves. The two difference vectors had to form an angle above 60 degrees. The RMS gap between the whole segment means, divided by the pooled RMS of the within-segment residuals, had to reach 0.475. We applied both screens at each shift. The same gap determined the weight before we generated any future noise.

We drew 64 four-second continuations once per ID eligible at either shift. The same continuations served all rules, all exclusions and both shifts when applicable. After subtracting each weighted mean we estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over continuations and then eligible histories. We took the square root for each rule and exclusion to obtain root mean squared error (RMSE), then averaged paired differences over exclusions.

Following [#5250](../current/shared-histories.md), we evaluated each shift on its own eligible population and again on the intersection. The intersection is a diagnostic that uses eligibility at both shifts. Each rule still uses the gap at the shift being scored.

## Who qualified

Of 419,430,400 new candidates (IDs 7213647936-7633078335), 32,910,630 passed the angle test at 0.45, 18,917,467 at 0.50 and 18,917,417 at both. After the gap screen, 3,190,189 qualified at 0.45 and 3,506,365 at 0.50. The 5,299,242 distinct eligible histories supplied 339,151,488 continuations. We used every eligible case.

| Group at 0.45 | Out at 0.50 | Lower at 0.50 | Upper at 0.50 |
| --- | ---: | ---: | ---: |
| Out | 414,131,158 | 2,109,053 | 0 |
| Lower | 1,668,336 | 1,064,423 | 259,734 |
| Upper | 124,541 | 0 | 73,155 |

"Out" means failing at least one screen. Among shared histories, 259,734 (18.59%) crossed from lower to upper. They made up 78.02% of the upper group at 0.50. The other 73,155 upper histories stayed above the cutoff at both shifts.

## Which rule had lower error?

| Population | P, constant | L, lower only | B, both |
| --- | ---: | ---: | ---: |
| Separate at 0.45 | 0.071843266127 | 0.071842810807 | 0.071838648933 |
| Separate at 0.50 | 0.071951055033 | 0.071940736514 | 0.071943599414 |
| Shared at 0.45 | 0.071860784939 | 0.071860497733 | 0.071856966324 |
| Shared at 0.50 | 0.071888476472 | 0.071884684759 | 0.071891874203 |

These are mean RMSEs. The gains and simultaneous 95% intervals below are in **millionths of a correlation unit**. A positive gain favors L.

| Population | P minus L | B minus L |
| --- | ---: | ---: |
| Separate at 0.45 | +0.45532 [+0.30689, +0.60375] | -4.16187 [-4.67561, -3.64814] |
| Separate at 0.50 | +10.31852 [+10.16663, +10.47041] | +2.86290 [+2.28147, +3.44433] |
| Shared at 0.45 | +0.28721 [+0.06197, +0.51245] | -3.53141 [-4.22570, -2.83712] |
| Shared at 0.50 | +3.79171 [+3.57484, +4.00859] | +7.18944 [+5.72959, +8.64930] |

All four primary signs agreed with the [plan](../../experiments/noise-borrow/lower29-plan.md#paired-decision). Both comparisons with B also cleared zero in opposite directions on the shared histories. Even there, the relative differences were small. Compared with B, L raised RMSE by 0.00491% at 0.45 and lowered it by 0.01000% at 0.50.

![Paired gains and changes with simultaneous intervals. B minus L goes from negative to positive in both populations.](../../experiments/noise-borrow/lower29.svg)

## What changed when we held membership fixed?

Each change is the gain at 0.50 minus the gain at 0.45. We compared the changes directly on the paired blocks.

| Change | P minus L | B minus L |
| --- | ---: | ---: |
| Separate change S | +9.86320 [+9.69260, +10.03379] | +7.02477 [+6.37196, +7.67759] |
| Shared change C | +3.50451 [+3.39629, +3.61273] | +10.72085 [+9.45478, +11.98693] |
| S minus C | +6.35869 [+6.18506, +6.53233] | -3.69608 [-4.55533, -2.83683] |

Allowing membership to change amplified the increase in L's advantage over P but reduced the change against B. In particular, all 2,109,053 histories that qualified only at 0.50 were in the lower group. B and L assign exactly the same weight there. Including them adds no difference in squared error between B and L, but it changes the population size and the RMSEs. This helps explain why the advantage over B at 0.50 was smaller with separate eligibility.

## Counterexamples and sensitivity

No omitted training run reversed the four primary signs or the reversal on shared histories. The closest cases for B minus L on shared histories were exclusion 25 at 0.45 (-3.47961, interval [-4.18108, -2.77815]) and exclusion 1 at 0.50 (+6.26112, interval [+4.84507, +7.67718]). The gain over P on shared histories at 0.45 was less clear for exclusion 27. Its lower limit was just +0.000442 millionths.

We removed one of 1,280 blocks at a time from all 360 scores and recomputed RMSEs with the remaining eligible counts. We used paired jackknife standard errors and a Bonferroni correction over 14 comparisons for each of the 30 exclusions and their mean. Intervals are approximate. Decisions used unrounded values.

Blocks held 3,947 to 4,345 distinct eligible histories. Removing the largest (first ID 7302121536) left shared B minus L at -3.53621 and +7.19624. Across all single omissions the shared change against B ranged from +10.68871 to +10.75078. The [complete table](../../experiments/noise-borrow/lower29.txt) includes every standard error, interval and omission range.

## Limits and next test

Training sets overlap and all exclusions share test histories. The intervals condition on the frozen weights. The same histories can still switch groups. The result does not establish a reversal for histories that stay in the upper group or show that a method can infer the true shift. This [T-2648](../../discoveries/click-imprint.md) experiment measures synthetic calibration only. It does not establish a benefit for matching clicks or predicting behavior.

On fresh paired histories, compare the constant and upper weights among histories above 0.580 at both shifts. Separately measure the contribution at 0.50 from histories that crossed into the upper group. This would distinguish a change within a fixed upper group from one driven by the new arrivals.

## Checks and replay

The [source ledger](../../SOURCES.md) records the synthetic inputs. We published the plan and code before generating new histories. We checked the first old block at each shift under its original sampling scheme. All 180 loss sums agreed with the earlier results and the squared error identity within 1e-12.

An independent implementation regenerated blocks 0, 40, ..., 1240. It removed each training row explicitly, centered each continuation directly and summed adjacent products. Of 79,735 eligible histories at 0.45 and 87,273 at 0.50, 35,064 IDs appeared in both. L matched B below 0.580 and P at or above it for every history and exclusion. The counts and all 11,520 loss sums matched within 1e-12. The largest absolute discrepancy was below 8e-15.

A separate calculation divided each difference in loss sums by the eligible count times the sum of the two RMSEs. This checked the 372 printed scores, 2,604 entries for the 434 intervals and 14 estimates after omitting the largest block. The values agreed to rounding. All 434 directions and the primary decision matched. Independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_lower29.py
python3 -I experiments/noise-borrow/lower29.py
python3 -I experiments/noise-borrow/lower29_plot.py
```

Expect nine tests and [this summary](../../experiments/noise-borrow/lower29.txt) ending in `full prediction supported`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save block counts and loss sums to a new file. The third command redraws the figure from the checked-in summary. The summary's SHA-256 with LF and the final newline is `a2c45b5bdad2a999329befd8dd64ed912737dcb5aa15b7dbc03144be1e2eeea2`. No external data or pending PR is required.
