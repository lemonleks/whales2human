# Does order still help if the baseline knows when the reader answered?

[T-5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) · 30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods audit

When almost every reverse train but few forward trains are read, the fact that the reader produced a label carries information. On a synthetic panel with equal path delays, the Brier gain on the complete synthetic reference from order fell from 0.005318 to 0.000340 after matching that information. In this study “equal” and “wide” name the source masks. The same scores arose with a hidden common cause and zero response to rhythm.

## Provenance and timing

Codex wrote a local plan before generating new movements. This text was prepared after the calculation. There is no public preregistration. The prior [unread-order examples](https://github.com/eugeneasib/whales2human/blob/7cf29e495bba1f0762a765c5c9f804e74dcdcae8/theories/current/unread-orders.md), [weighted follow-up](https://github.com/DenisSergeevitch/whales2human/pull/5115) and [channel results](https://github.com/DenisSergeevitch/whales2human/pull/5154) had been seen. Code and synthetic inputs by @eugeneasib with Codex, 2026, repository MIT terms. [S4955M](https://github.com/DenisSergeevitch/whales2human/blob/26537f3b42a6ae776be4d55dd05fb5488e3223e5/SOURCES.md#s4955m) supplied the earlier reader design. The included text table retains the header and three complete S/P5 aggregate rows from [counts.txt at 51cc701995](https://github.com/eugeneasib/whales2human/blob/51cc701995b1f03607095131420794248d16e6d3/experiments/channel-delay/counts.txt), original SHA256 16036d977760b26945bbdcf144cc7185cc17709092979cd1c43ab412b45de87d. Only the four joint reading counts drive the simulation. The short acoustic experiment does not calibrate one-second sequences. No individual records or animal outcomes enter this calculation.

## Reproduction

Run in this directory with standard Python 3.12.7 and assertions enabled, preserving LF line endings in the aggregate input.

```
python -I -B availability_w.py
python -I -B recount_w.py
python -I -B check_w.py
```

The two implementations train independently and compare interval endpoints using group extrema versus enumeration of attainable sums and a two-state update. The input path and input checksum in this portable copy refer to the three-row subset. Keep generated JSON out of the public tree.

## Specification

One known A and one distinct B, with B at 4–5 m during the previous 2 s, no dive in progress and the same prior conditions in each comparison. A start crosses 5 m downward and stays deeper for at least 2 s. The primary family uses the 100,200,300,400 ms intervals or their reverse, with fixed source and duration, relative to first arrival at B. The other family uses 150,200,300,350 ms or their reverse for prediction only. No selection after arrival. There are 2,048 training groups and 8,192 new test groups. Group weights and within-group weights are equal.

For training and testing reset Python Random to 9160351 and 9160352 respectively. In each group draw G = 2 randrange(2) − 1, a = randrange(32), b = randrange(400). For each lexicographic combination of context E, prior movement M, family S and order O in {−1,+1}, draw u = randrange(100) and t = 11 + randrange(100). Positive order means ascending. Generate one start at 0.8 s if u < 6 + 2o, else at t/10 s if u < 42 + 6M + 7E + 4G + 7s + 12o, else none. Hold for 2.5 s. For response R use s=S,o=O. For common cause C set (s,o) = (K,H), where the latent pair (K,H) determines (S,O) during passive observation and stays fixed under reassignment. In the clean null N use s=o=0. Reuse the same draws across modes and mechanisms.

In the primary family, assigning ascending instead of descending intervals in R changes the probability of a start in (0,10] s by 0.04 + 0.90 × 0.20 = 0.22. The first term is the difference in early starts. Of the 100 later times, 90 fall by 10 s. The corresponding change in (1,11] s is 0.20. Both changes are zero in C and N. These are analytical features of the generator. Since 0.8 s precedes the final click, the first contrast concerns assignment at onset. It cannot measure recognition of a completed train.

Index b chooses both, forward only, reverse only or neither in contiguous blocks of sizes 336/4/40/20 (wide16, primary), 17/0/359/24 (near16) or 8/0/368/24 (equal16). All 16 encounters within a group share this mask. Within each family and prior stratum the first entry refers to ascending intervals. The mask is a synthetic stress condition shared across the two families. It does not provide joint waveform-level decisions across modes. Flag a=0 hides the interval set and subsequent movement, a=2 hides subsequent movement only, a=1 permits one common ±50 ms correction after 1 s. In this grid only starts exactly at 10 and 11 s can change classification. Other flags leave movement measured exactly. These are imposed stress conditions.

Forecast at 1 s, with zero processing delay, for a new crossing in (1,11] s with observation through 13 s. Prior depth is encoded by M. M0 uses E,M and the crossing indicator by 1 s, M1 adds the sorted family and M2 adds observed order. Train (events+1)/(opportunities+2) on eligible cells with full training outcomes. Revert to M1 if order is unavailable and to M0 if the family is missing. M1a and M2a both know whether order was readable whenever the family was visible. When it was unreadable M2a falls back to M1a. With no set all five return M0. On successful reads M2 and M2a give identical forecasts. No model sees the other member of the pair or the latent state. Only one order refusal type and latency are used. Compare paired squared losses on all 131,072 test opportunities. If later movement is lost, allow either outcome even for a visible early crossing. Use the same binary value for both forecasts on that opportunity. Optimize the clock once per group. Average within groups, then across groups. Use separate approximate 95% limits as means ±1.96 sample standard errors across groups at fixed training, taking the outer endpoints for uncertain outcomes. Require a strictly positive lower endpoint for a gain. A positive lower limit in N, disagreement between R and C, excluded full values, changing denominators or a numerical discrepancy above 1e−10 fails the check. Integer counts must agree exactly.

Compare starts in (0,10] s with observation through 12 s on the primary family only. Within each E,M pair an independent design constraint guarantees one assignment of each order. Only the movement analysis uses this constraint. One label resolves the other, two refusals allow either orientation. Consider both values for each unknown outcome, the same clock within each group, and at most one reversal of all labels in one group. For an observed difference in [l,u], consistency, no interference between encounters and unrestricted missing potential outcomes allow [(l−1)/2,(u+1)/2] in this balanced sample. Without a defensible assignment mechanism withhold any causal or equivalence claim even if the observed difference clears the proposed 0.05 margin.

## Results and limits

| Mode | Order read / 131072 | M1 − M2 | M1a − M2a | Outer 95% limits for M1a − M2a |
|---|---:|---:|---:|---|
| wide16 | 113592 | 0.010346 | 0.010345 | [0.005886, 0.013346] |
| near16 | 62408 | 0.005517 | 0.000895 | [0.000312, 0.001408] |
| equal16 | 61024 | 0.005318 | 0.000340 | [0.000040, 0.000604] |

R and C coincide by construction in passive data. The generator's intervention contrast is not a field estimate. The proposed five-point margin has no biological validation. The limits below apply to these simulations only.

| Mode | No set | Set alone | Readable | M0 | M1 | M2 | M1a | M2a |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wide16 | 3808 | 13672 | 113592 | 0.214080 | 0.209180 | 0.198834 | 0.208969 | 0.198624 |
| near16 | 3808 | 64856 | 62408 | 0.214080 | 0.209180 | 0.203663 | 0.199837 | 0.198942 |
| equal16 | 3808 | 66240 | 61024 | 0.214080 | 0.209180 | 0.203863 | 0.199331 | 0.198991 |

These are full-reference mean Brier losses in R and C. Among readable trains alone, adjusted gains were 0.011937, 0.001881 and 0.000730. All other opportunities contributed zero to that gain. In the equal16 input 368 of 400 masks allowed only the reverse train and just 8 allowed both. The baseline can therefore learn much about order from availability alone. Omitting any single group changed the estimated order gain by less than 0.000019 in R and C. There were 238 groups with neither movement nor family visible for scoring, 262 more without movement and 269 with an uncertain clock. All were retained.

No order gain cleared the positive threshold in N. Its adjusted gains were −0.000083, −0.000082 and −0.000064. In equal16 even its upper outer limit was slightly negative (−0.000002).

On the full reference R and C have 14126 versus 7122 starts per 32768 opportunities per order. In wide16, observed limits of [3548,8949]/32768 coexist with a causal range of −44.59 to +63.66 percentage points. Near and equal allow [3296,9033]/32768 and −44.97 to +63.78 points. These are finite-sample identification bounds. Independent calculations agreed on 72 integers and 234 floating-point values within tolerance. This independent computation checks the arithmetic on identical synthetic groups. The synthetic timing and recognition assumptions require independent evidence before any field use. No claim about a real listener follows.
