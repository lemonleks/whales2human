# Can a different reader for each signal preserve both rhythm orders?

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods

**No for the frozen C25 policy.** Correct pairs increased in 29 of 36 cells, yet the minimum fell from 72 to 5 of 240. C25 almost eliminated one order when two sources had identical channel delays. Its low false-completion count cannot justify using it for an order comparison.

[Prospective plan](https://github.com/eugeneasib/whales2human/blob/ddcd5bce561eb0106e91486bbe8a24cf086e18f7/experiments/signal-choice/plan.md) · [Development choice](https://github.com/eugeneasib/whales2human/blob/5a3ec26d0b2e147c1c277e236cc74f3c4187700b/experiments/signal-choice/selection.txt) · [Reproduction](../../experiments/signal-choice/README.md) · [D2](../../experiments/signal-choice/control.txt) · [C25](../../experiments/signal-choice/evaluation.txt)

## Question and decision

We knew the single-omission results of [T-5118](https://github.com/DenisSergeevitch/whales2human/pull/5118), the shared timing-template limit of [T-5146](https://github.com/DenisSergeevitch/whales2human/pull/5146), and the channel-separation failures of [T-5154](https://github.com/DenisSergeevitch/whales2human/pull/5154). A policy that estimates two paths in each current signal might preserve both directions without claiming a missing click was present. A competing explanation was selective refusal. The full answer is due at the end of one four-channel window. The policy never gets the companion window, the earlier unedited signal or the true source.

The plan preceded simulation. The [development diagnostic](../../experiments/signal-choice/diagnostic.txt) found wide separation in 199/200 W2 and 200/200 P5 complete windows at a threshold of 0.35 samples per adjacent sensor, with no such calls in equal or near. This diagnostic did not select a threshold. Of the six prespecified policies, C25, C35 and C45 tied at zero positive excess above error ceilings, three correct pairs per 100 in their worst cell and 48 failed criteria each. Their respective totals of 2,640, 2,638 and 2,633 across dependent cells broke the tie. We froze C25 and all code before generating new test decisions. We recorded the matched D2 control before scoring C25.

C25 chooses spatial suppression S when the two estimated slopes differ by at least 0.25 samples per adjacent sensor. With no rival estimate it uses timing method B. Otherwise it keeps a full B only if repeat search R and S agree on the label. Four accepted stamps mark a partial series and count as a refusal. A full label is checked against the true form and all six pairwise signs of the four intervals. Each pair requires both the forward and reverse order to be correct.

## Test result

The minimum across cells changed by **−27.92 percentage points** (paired 95% limits −32.08 to −22.92). The target was at least +5 points with a positive lower limit and all cell gates passed. Both observed minima occurred in P5 equal16. The interval for that fixed cell alone was −32.92 to −22.92. The primary interval allows a different minimum in each of 10,000 shared resamples of whole backgrounds within level strata. The two quantities need not have identical limits.

| Equal delays, fourth rival click 16 samples early, P5 | D2 | C25 |
|---|---:|---:|
| Both directions correct / 240 | 72 | 5 |
| Forward only / reverse only / neither | 10 / 15 / 143 | 0 / 221 / 14 |
| Issued forward / reverse, each of 240 | 82 / 87 | 5 / 226 |
| Refused or partial / 480 | 311 | 249 |
| False full reports with click 4 missing / 480 | 89 | 3 |
| False full reports with click 5 missing / 480 | 59 | 0 |
| All single omissions / 2,400 | 151 | 3 |
| Accepted swaps / 480 | 1 | 0 |

C25 issued more individual reports in this cell while losing 69 previously correct pairs and gaining only two. Of 480 complete targets it selected B 309 times, S zero times and vetoed a full B 171 times. The loss is therefore possible even without choosing S directly. S also participates in the agreement test. With wide separation at the same displacement, C25 gained 105 pairs and lost three. Its 202/240 pairs still fell below the required 216. Under echo in P5, accepted swaps fell from 33 to one per 480.

C25 passed all engineering gates in 11 cells, D2 in none. The 25 C25 cells below 90% coverage include all of its failures. Twenty cells exceeded the unilateral limit and 12 exceeded the directional gap limit. C25 never issued a wrong full report on a complete target or accepted a background or edges-only control. Its maximum omission count per position was 9/480 and its maximum swap count was 1/480. The error rates do not validate the coverage.

## Can another choice among these readers pass?

We applied the planned diagnostic after rejection. For each target direction, form the set of B, R and S outputs that were correct using the answer key. A common choice exists when the two sets intersect. Separate choices are possible when both sets are nonempty. This oracle also gets to withhold every negative. It is an upper bound on this panel for policies selecting whole outputs of these three readers. It excludes D2, new peak extraction and any mixing of timestamps.

**Separate choices added zero pairs in every cell.** The two ceilings coincide even though a different reader could be chosen for each direction. Even with the answer key 18 of 36 cells could not reach 216 pairs. In P5 equal16, 222 pairs were available and only 5 were retained by C25. In P5 burst noise, only 136 were available, exactly the 136 that C25 retained. The former exposes a selection loss. The latter requires a better underlying reader to reach the target.

The table reports pairs per 240, C25 gains and losses versus D2, full C25 reports by direction per 240, and false full labels on fourth omissions per 480 for D2 and C25. The last columns give the shared and separate ceiling as one count, unreachable pairs, and the pointwise 95% interval for the ceiling percentage. Lag values are onset differences in ms. Suffix 16 in the last six regimes means a fourth rival click 16 samples early. Suffixes 0 and 64 denote zero and +64 samples. See the [regime definitions](../../experiments/signal-choice/plan.md).

| Mode | Family | D2 | C25 | Gained / lost | F / R | False 4, D2 / C25 | Ceiling | Unreachable | 95% (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| solo198 | W2 | 178 | 215 | 39 / 2 | 218 / 220 | 1 / 1 | 215 | 25 | 85.83–92.92 |
| solo198 | P5 | 166 | 219 | 55 / 2 | 224 / 221 | 0 / 0 | 219 | 21 | 87.92–94.58 |
| solo200 | W2 | 191 | 223 | 35 / 3 | 228 / 225 | 0 / 1 | 223 | 17 | 89.58–95.83 |
| solo200 | P5 | 171 | 216 | 49 / 4 | 220 / 222 | 1 / 0 | 216 | 24 | 86.25–93.33 |
| solo202 | W2 | 183 | 212 | 33 / 4 | 218 / 219 | 2 / 0 | 212 | 28 | 84.58–92.08 |
| solo202 | P5 | 164 | 213 | 50 / 1 | 220 / 219 | 3 / 0 | 213 | 27 | 85.00–92.50 |
| lag4-198 | W2 | 96 | 215 | 120 / 1 | 218 / 220 | 0 / 1 | 215 | 25 | 85.83–92.92 |
| lag4-198 | P5 | 94 | 55 | 28 / 67 | 56 / 221 | 0 / 0 | 219 | 21 | 87.92–94.58 |
| lag4-200 | W2 | 113 | 223 | 110 / 0 | 228 / 225 | 0 / 1 | 223 | 17 | 89.58–95.83 |
| lag4-200 | P5 | 110 | 55 | 20 / 75 | 55 / 222 | 2 / 0 | 201 | 39 | 79.17–87.92 |
| lag4-202 | W2 | 88 | 212 | 124 / 0 | 218 / 219 | 0 / 0 | 212 | 28 | 84.58–92.08 |
| lag4-202 | P5 | 82 | 50 | 24 / 56 | 52 / 219 | 93 / 1 | 211 | 29 | 83.75–91.67 |
| lag8-198 | W2 | 108 | 215 | 108 / 1 | 218 / 220 | 1 / 1 | 215 | 25 | 85.83–92.92 |
| lag8-198 | P5 | 107 | 219 | 112 / 0 | 224 / 221 | 0 / 0 | 219 | 21 | 87.92–94.58 |
| lag8-200 | W2 | 113 | 223 | 110 / 0 | 228 / 225 | 1 / 1 | 223 | 17 | 89.58–95.83 |
| lag8-200 | P5 | 113 | 131 | 60 / 42 | 133 / 222 | 0 / 0 | 216 | 24 | 86.25–93.33 |
| lag8-202 | W2 | 99 | 212 | 113 / 0 | 218 / 219 | 0 / 0 | 212 | 28 | 84.58–92.08 |
| lag8-202 | P5 | 99 | 54 | 20 / 65 | 55 / 219 | 1 / 0 | 213 | 27 | 85.00–92.50 |
| weak202 | W2 | 149 | 153 | 11 / 7 | 156 / 155 | 0 / 0 | 153 | 87 | 59.17–68.33 |
| weak202 | P5 | 144 | 153 | 17 / 8 | 156 / 154 | 3 / 0 | 153 | 87 | 59.17–68.33 |
| burst202 | W2 | 121 | 144 | 26 / 3 | 154 / 151 | 4 / 3 | 144 | 96 | 56.25–64.17 |
| burst202 | P5 | 101 | 136 | 41 / 6 | 151 / 143 | 3 / 4 | 136 | 104 | 53.75–60.00 |
| echo202 | W2 | 183 | 210 | 33 / 6 | 216 / 218 | 2 / 0 | 210 | 30 | 83.33–91.25 |
| echo202 | P5 | 163 | 206 | 51 / 8 | 214 / 215 | 3 / 0 | 206 | 34 | 81.25–90.00 |
| natural16 | W2 | 87 | 212 | 125 / 0 | 218 / 219 | 0 / 0 | 212 | 28 | 84.58–92.08 |
| natural16 | P5 | 73 | 54 | 27 / 46 | 56 / 219 | 90 / 5 | 212 | 28 | 84.17–92.08 |
| equal16 | W2 | 84 | 219 | 135 / 0 | 226 / 223 | 0 / 0 | 219 | 21 | 87.92–94.58 |
| equal16 | P5 | 72 | 5 | 2 / 69 | 5 / 226 | 89 / 3 | 222 | 18 | 89.17–95.42 |
| near16 | W2 | 85 | 219 | 134 / 0 | 226 / 223 | 0 / 0 | 219 | 21 | 87.92–94.58 |
| near16 | P5 | 74 | 7 | 3 / 70 | 7 / 226 | 91 / 3 | 222 | 18 | 89.17–95.42 |
| wide16 | W2 | 103 | 219 | 117 / 1 | 226 / 223 | 2 / 0 | 219 | 21 | 87.92–94.58 |
| wide16 | P5 | 100 | 202 | 105 / 3 | 204 / 226 | 95 / 2 | 222 | 18 | 89.17–95.42 |
| wide0 | W2 | 102 | 219 | 117 / 0 | 226 / 223 | 2 / 0 | 219 | 21 | 87.92–94.58 |
| wide0 | P5 | 96 | 205 | 113 / 4 | 207 / 226 | 87 / 2 | 222 | 18 | 89.17–95.42 |
| wide64 | W2 | 106 | 219 | 115 / 2 | 226 / 223 | 2 / 0 | 219 | 21 | 87.92–94.58 |
| wide64 | P5 | 104 | 204 | 103 / 3 | 205 / 226 | 4 / 0 | 222 | 18 | 89.17–95.42 |

## Scope

The only inputs were synthetic windows. The 100 development and 240 evaluation backgrounds used different keys. Neither the 4 implementation groups nor prior T-5146 or T-5154 results contribute windows to the new evaluation. Within a group the same noise, channels, target and rival parameters can recur across modes. In each mode W2 and P5 are each presented in forward and reverse order. Background and edge controls are shared. There is no independent field calibration of delay, true source attribution, echo or jitter. A recurrent signal shape or clock artifact could make the rule behave differently outside this generator. No biological interpretation is proposed.

A separate implementation checked signal decisions on all implementation windows and 960 test windows. A scalar recount matched both 36-cell test tables, the assignment choices, intervals, losses and gains. An independent set-intersection calculation agreed with enumeration of all nine pairs of readers. These checks use the same synthetic signals. An external replication is still needed.

A useful next experiment would target unresolved peaks under bursts and weak endpoints on new development groups, holding a separate test aside. The equal-delay case also needs a check on the agreement rule's directional cost. We made no changes to C25 after seeing the test.
