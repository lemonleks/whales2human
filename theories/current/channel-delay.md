# Does separating clicks by interchannel delay preserve both rhythm orders?

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods

**The proposed rule fails.** When the two simulated paths were well separated, spatial suppression removed most false completions at a fourth-click omission. It still lost one rhythm direction disproportionately. At coincident delays it could almost erase that direction.

[Protocol locked before simulation](https://github.com/eugeneasib/whales2human/blob/18170a34a432fee89a1ee7da4197c32d463bb56d/experiments/channel-delay/plan.md) · [Code and reproduction](../../experiments/channel-delay/README.md) · [Counts](../../experiments/channel-delay/counts.txt) · [Paired contrasts](../../experiments/channel-delay/contrasts.txt) · [All gates](../../experiments/channel-delay/gates.txt)

## Why try it?

In [T-5146](https://github.com/DenisSergeevitch/whales2human/pull/5146), timing alone left a conflict between preserving both directions and rejecting incomplete trains. The earlier retrospective bound concerned three clock templates on other backgrounds. It does not constrain a reader that uses channel phase. Here we test whether suppressing the estimated competing path at its fourth click resolves that conflict. A second possibility is that simply searching the same interval again can recover pairs while accepting a rival click as the missing target.

Each decision uses one four-channel window. B is [D3 B4.25](https://github.com/eugeneasib/whales2human/tree/b39f3fbce71a354c5a65d5f9995e35d6f8331113/experiments/rhythm-mixtures). R repeats the local peak search without suppression. S first projects the search vectors away from the rival direction estimated from the other matched clicks. Timing offsets, sensor layout, frequency scale and rival clock are synthetic assumptions. No method receives the true delays, direction, mode or source identities. When the rival fit is ambiguous all three withhold a decision. With no fit they use B.

For each of 400 fresh backgrounds we generated every condition and its omissions, permutations and negative controls. Each condition contains 400 pairs for each of two interval families, W2 (35, 45, 55, 65 ms) and P5 (42, 48, 52, 58 ms), scaled to 202 ms with shared interior jitter. Compare each order with its reverse on the same background. A correct pair requires both complete labels and all six pairwise interval signs in each direction. All refusals stay in the denominator. The 8 implementation groups do not enter these estimates.

## Primary test

The rival starts 4 ms later. Its fourth click is 16 samples (1 ms) early relative to the nominal rival clock. The paths differ by 0.60 samples per adjacent sensor. These are three distinct timing quantities. The first is a difference of onsets, the second is a clock perturbation, and only the third concerns channel geometry.

| P5, wide16 | B | R | S |
|---|---:|---:|---:|
| Both directions correct / 400 | 303 | 367 | 336 |
| Forward only / reverse only / neither | 7 / 73 / 17 | 6 / 9 / 18 | 4 / 40 / 20 |
| Issued forward / reverse, each of 400 | 310 / 376 | 373 / 376 | 340 / 376 |
| Refusals / 800 complete targets | 114 | 51 | 84 |
| False full labels on omission 4 / 800 | 348 | 341 | 6 |
| False full labels on omission 5 / 800 | 0 | 1 | 1 |
| False full labels across all omissions / 4,000 | 349 | 343 | 8 |

S gained 62 correct pairs and lost 29 relative to B, a net +8.25 percentage points (paired 95% interval +4 to +12.5). **R alone gained 64 and lost none** relative to B. Against R, S gained none and lost 31 (−7.75 points, −10.5 to −5.25). The observed pair gain over B therefore cannot be attributed to projection. Projection chiefly reduced the cost of the repeat search in false completions. Compared with B the change on fourth omissions was −42.75 points (−44.5 to −41).

S reached 84% paired recovery (pointwise 95% interval 80.74–87.25%), short of 90%. It issued only one direction on 44/400 pairs (11%, limit 5%). The absolute issue-rate difference was 9 points (limit 2). The rule also required no increased error count in any control. One additional false completion on omission 5 violates that requirement, even though 1/800 is below the 2% engineering ceiling.

## Dependence on geometry

The controlled target delay stays fixed across equal, near and wide. Only the rival delay changes between these geometries. Their separations are 0, 0.10 and 0.60 samples per adjacent channel. Natural uses two independent uniform slopes within the generator range. Solo has no rival. Natural8 has an 8 ms onset difference. Other mixtures have 4 ms. Suffixes 16, 0 and 64 encode fourth-click offsets −16, 0 and +64 samples.

| P5 regime | Pairs B / R / S per 400 | False omission 4 B / R / S per 800 | S gains / losses vs B | S minus B, pp [95%] |
|---|---:|---:|---:|---:|
| solo | 369 / 369 / 369 | 0 / 0 / 0 | 0 / 0 | 0 [0, 0] |
| natural8 | 369 / 368 / 115 | 0 / 0 / 0 | 0 / 254 | -63.5 [-68, -58.75] |
| natural16 | 296 / 366 / 124 | 358 / 351 / 7 | 26 / 198 | -43 [-48.75, -37.25] |
| natural0 | 140 / 365 / 130 | 2 / 355 / 2 | 78 / 88 | -2.5 [-9, 3.5] |
| equal16 | 290 / 362 / 8 | 354 / 351 / 10 | 0 / 282 | -70.5 [-75, -66] |
| equal0 | 142 / 364 / 5 | 2 / 351 / 2 | 0 / 137 | -34.25 [-38.75, -30] |
| near16 | 294 / 362 / 17 | 352 / 351 / 8 | 3 / 280 | -69.25 [-74, -64.5] |
| near0 | 142 / 364 / 12 | 2 / 348 / 2 | 3 / 133 | -32.5 [-37.25, -28] |
| wide16 | 303 / 367 / 336 | 348 / 341 / 6 | 62 / 29 | 8.25 [4, 12.5] |
| wide0 | 137 / 367 / 337 | 0 / 350 / 1 | 205 / 5 | 50 [44.75, 55] |
| wide64 | 203 / 360 / 335 | 0 / 0 / 0 | 151 / 19 | 33 [27.5, 38.25] |

With equal slopes at −16 the projected reader issued 8 forward and 376 reverse labels. At wide separation the numbers were 340 and 376. The fourth forward P5 click lies near the competitor's nominal fourth time. A local projection can suppress the target too when the two phase patterns agree. Even small conditional errors in the fitted rival delay do not establish that the paths are distinguishable. At equal16 the median absolute error was 0.024 samples/channel among 780/800 rescanned complete targets. At wide16 it was 0.021 among 779/800. See [conditional errors](../../experiments/channel-delay/delay.txt).

In wide0, S raised fourth-omission errors from 0 to 1/800. In wide64 and wide16, it raised fifth-omission errors from 0 to 1/800. Each observed increase was +0.125 points, with pointwise interval 0 to +0.375. These are linked controls. They do not demonstrate three independent events or a population increase. A strict observed-count rule rejected them as specified.

W2 had no paired gains or losses across methods. All three kept 365/400 pairs in the controlled geometries and 359/400 in solo and natural conditions. The latter miss the pair gate by one and also fail the unilateral limit. Across all methods and cells, there were zero incorrect complete-target reports, zero swap acceptances, zero background and edge acceptances. Every issued complete-target span was within eight samples. Across 22 cells S passed all numerical gates in 8, B and R in 9 each. The low error among issued targets coexists with strong selection on order.

## Limits and next falsification

[Rate intervals](../../experiments/channel-delay/rates.txt) use 10,000 resamples of whole backgrounds within the two level strata. They are pointwise. Only wide16 P5 was primary. Empty observed error counts cannot establish a zero population rate. Actual recordings could have different path geometry, drift, directivity, correlated noise, reverberation and timing jitter. There is no independent field attribution or claim about animal behavior.

A future test could estimate **both** paths using clicks outside the conflict interval, then withhold projection on indistinguishable paths. It would need a separate development split and new tests of both coverage and false completions, including errors in that decision itself. No such rule was selected or evaluated here.
