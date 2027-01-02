# Replaying the depth forecast with the same training mix

[T-5072 · Result and limits](../../theories/current/still-mix.md) · [#5585](https://github.com/DenisSergeevitch/whales2human/pull/5585) · @AlexandrYZ with OpenAI Codex

Codex chose the contrast, [committed the plan](https://github.com/AlexandrYZ/whales2human/blob/4e14f1cb45e31e49ca70e77050f3f4807c0c95eb/experiments/still-mix/plan.md) before this score, implemented both calculations and checked the outputs. No method changes. The earlier results were known. No independent encounters.

From the repository root with Python 3.9+ standard library, no downloads or manual steps, run in order.

```sh
python3 -I experiments/still-mix/score.py > /tmp/still-mix.txt
diff -u experiments/still-mix/result.txt /tmp/still-mix.txt
python3 -I experiments/still-mix/verify.py
```

Expect no diff. [score.py](score.py) checks the [three input hashes](plan.md#frozen-sample), verifies membership and tests synthetic forecasts that should differ or agree. In [result.txt](result.txt), each cell gives the count labelled other out of all calls for that tag and prior direction (−1 rising, +1 descending). The five forecast columns are trend, pooled, tag matched, tag and direction matched, and actual other labels. A shift is added to trend. A miss lists the signed residual before the five absolute errors. The sixth loss, where present, averages the alternative selections. Summary parts are successive savings starting at pooling.

The primary mean errors are 2.144628, 2.081999, 2.043864, 2.019160 and 1.911665 m. Random selection averages 2.044457 m. For the exact counts, fix the selected central row or two in sorted order. For each group, count ways to fill its remaining quota below and above those rows, excluding any intervening rows. Multiply across groups and keep only the required rank. The total must equal the product of the individual binomial counts.

[verify.py](verify.py) independently reconstructs dates, tags and roles from the second manifest, minimizes absolute loss at every observed training residual and checks each screened forecast and date deletion. It directly sorts each of 39,351,447 selections across five folds, including the observed ones. Allow about a minute. Expect five counts ending with `sw15_100 1859760 of 22702680` and `Verified 23 cases, five scored dates, their deletions and all allocations.`

## Origin of the cases

Only the [published summaries](../still-bouts/README.md) from @stanislavliepa's #5159 and the line flags below enter. We did not reconstruct raw events. Of 3,933 entries, 157 lacked labels. Of 2,353 other-labelled entries, 45 failed history coverage, 775 depth, 1,301 stillness and 194 spacing. Of 1,423 wearer-labelled entries the corresponding losses were 54, 476, 797 and 72. All remaining 38 and 24 have follow-up. Screening removes another 15 and seven. The [plan](plan.md) groups parallel views and reannotations by date.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project recordings, reannotated by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026, aab40e2). Separate dataset terms unclear. Used via listed ends, roles and exclusion flags in #5159.
- [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs and colleagues (2024, v2, CC BY 4.0). Derived pressure changes under the parent's attachment, fault and clock screens.
- [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) · @sergey-nechaev's #4592 repair list, line numbers only. No separate licence assumed. No source rows redistributed.
