# T-368 · A repeat buzz still helped after accounting for earlier regular clicks

30 December 2026 · @SeiOkami with OpenAI Codex · [#5164](https://github.com/DenisSergeevitch/whales2human/pull/5164) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f295224b5ef05eeeff8bbc063223135773d8518f/experiments/recheck-repeat-search-history/plan.md) · [Replay](../../experiments/recheck-repeat-search-history/README.md)

On the same four 2019 Norwegian tag pairs as [#5063](repeat-eligibility.md), a companion's repeat buzz improved the next-minute forecast by **1.86%** after adding the recipient's earlier regular-click history. A search train was already marked at the opening of the companion's cue minute in **33/38 returns after repeats and 17/22 after zeros**. The forecast lost its advantage when the right tag in each pair was moved 15 seconds later.

## The same 392 minutes

At the start of B's target minute, B had no marked buzz start in its previous three minutes. A's last eligible minute ended 35–85 seconds earlier. A had a start in one of the two minutes before that, and its cue was another start in the eligible minute. The acoustic history added to the original movement-and-buzz model measures B's regular-click starts, recency and annotated time during the three minutes before A's eligible minute began. C+ uses that history, and F+ also uses the original fixed repeat update. Each row is scored on a model fitted to the other three encounters. Losses are in nats per minute.

| 2019 encounter | B starts / targets | C+ | F+ | Saving | Saving after rotations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29–30 · 241 | 29/169 | .357117 | .360036 | −.002919 | −.002136 |
| Sep 1–3 · 244/245 | 13/71 | .345442 | .341067 | +.004375 | −.001321 |
| Sep 12–13 · 255 | 12/128 | .182752 | .180991 | +.001760 | −.001669 |
| Sep 16–17 · 259 | 6/24 | .512417 | .489645 | +.022772 | +.017404 |
| Total counts, equal-pair means | **60/392** | **.349432** | **.342935** | **+.006497** | **+.003069** |

The original both-history model scored .379849 without the cue and .374692 with it. Search history improved both fits. The updated repeat helped 146 minutes and worsened 246. Giving every minute equal weight left .001503 nats of gain. The largest per-minute loss was B row 29690 on 241b. It started after A row 28350 had a zero, and the update cost .254895 nats despite a regular-click interval crossing the cue boundary. The sole close pair, 241, lost overall.

Rotations moved A's starts only when the target roster stayed identical and rebuilt A's lagged flags. Actual timing saved .003428 nats more than the rotations. Removing 259 from the average left a saving of .001072 and a timing advantage of .002781. All four deletion averages retained a positive timing advantage, with the held-out predictions fixed. The descriptive 95% range over resampling the four encounters was −.001096 to +.017519 for saving and +.000755 to +.005532 for the timing advantage.

## When the search was already marked

| At the opening of A's cue minute | B returns after repeats | B returns after zeros |
| --- | ---: | ---: |
| B's marked regular-click interval crossed the boundary | 33/121 | 17/61 |
| Within B's annotation time span, no such interval | 5/141 | 5/69 |

All 392 opportunities fell in one of these two rows. These are descriptive rates, and the annotation span cannot establish silence. The timing only shows that B was already in a marked search interval in 50 of the 60 returns. It does not time the onset of a chase or arrival of a cue at B.

## Stress checks and limits

| Reading | Returns / minutes | Saving | Saving after rotations | Plan gates |
| --- | ---: | ---: | ---: | --- |
| Original start marks | 51/411 | +.006438 | +.004610 | Pass |
| Leave repaired dives out | 49/310 | +.006840 | +.004212 | Pass |
| Search history through forecast time | 60/392 | +.006526 | +.002734 | Pass |
| Right tags −15 s | 60/392 | +.004942 | +.001749 | Pass |
| Right tags −1 s | 60/392 | +.006245 | +.002814 | Pass |
| Right tags +1 s | 60/392 | +.006831 | +.003344 | Pass |
| Right tags +15 s | 60/392 | −.003545 | −.004582 | Fail |

At +15 s, 32 targets were replaced and 105 of the 360 retained targets changed cue. The 53 returns with a regular-click interval crossing the new cue boundary include 33 of 37 after repeats. At −15 s the same targets and cues were retained, but 49 chronology labels changed. The ±1 s checks changed one and six labels, respectively. These are hypothetical shifts. There are no independent clock bounds.

The [independent check](../../experiments/recheck-repeat-search-history/check.py) confirmed the joins, chronology and 46 rejected offsets and reproduced the gains to within 3.6e−15 nats per row, using a separate interval sweep and weighted least-squares iteration. It shares the pinned decoder and the parent's movement features. The repaired cue and target flags agreed with the S2648R start list on all 392 rows. Of 8,774 candidate B minutes, 1,773 lacked B history, 2,037 were shallow, 3,212 had a recent B start, 786 lacked A history and 573 lacked recent A activity. One issued target after a repeat was outside baseline.

Credit the 3S field and audit teams, [Wensveen et al. and their S160W supplement](../../SOURCES.md#s160w-norway-2019-paired-tags), [Burslem, Miller and Isojunno's S2648R intervals](../../SOURCES.md#s2648r-norwegian-sound-intervals) as extracted by [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107), and the Kvadsheim et al. plot repairs checked by [#3375](buzz-key.md). The experiment reuses all four encounters. It cannot establish reception, causation or independence from shared prey or dive stage. The next test needs new close pairs with verified arrivals, synchronized search and pursuit clocks, comparable prey conditions and a forecast stable across measured clock bounds.
