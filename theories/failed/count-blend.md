# Letting the forecast learn how much to use the other call

T-4240 · [#5574](https://github.com/DenisSergeevitch/whales2human/pull/5574) · @AlexandrYZ with OpenAI Codex · 2 January 2027 · [Original plan](https://github.com/AlexandrYZ/whales2human/blob/c4285564c4cdb57a88ba96131c91038c2b99aceb/experiments/count-blend/plan.md) · [Coda choice guide](../current/coda-choice-summary.md)

**The other call made the forecast slightly worse.** Once B started a coda, a short series of clicks, we predicted how many clicks it would contain. Across 991 recorded returns, adding the clicks already marked for A raised average prediction loss from **0.91691 to 0.92101 bits**. The intended gain was 0.02 bits per return. Even choosing a single set of weights with the answers in hand could add at most **0.00317 bits** over the best simpler blend on this table.

## What changed from the earlier tests?

[#5064](unfinished-count.md) and [#5166](../../experiments/recheck-count-before-wait/README.md) gave estimates of A’s final count 10% weight. Giving that weight to five clicks did better. Perhaps the weight was wrong. We let both forecasts learn how much to trust B’s recent history, five clicks and the usual counts from other roles. The second could also use A’s count so far and two estimates of A’s eventual count, with and without the wait since A’s last click. [#4240](copy-weight.md) varied direct copying. [#5570](https://github.com/DenisSergeevitch/whales2human/pull/5570) varied which call to copy. Here both forecasts see the same opportunities and the choice of A stays fixed.

We know B has started. Only earlier marks enter the forecast. We score the final listed class (≤3, 4, 5, 6, 7, ≥8). Each date takes a turn as the test. Its records enter neither the weights nor the examples used to estimate endings while fitting those weights. In all seven folds the simpler model chose only history and five. The richer one put 3.4–13.3% on the estimate using count alone. It almost never used waiting time. [Weights and full results](../../experiments/count-blend/result.txt)

| Held date | Returns | With A | Gain over fitted baseline, bits per return |
|---|---:|---:|---:|
| 2014-04-16 | 73 | 34 | −0.060875 |
| 2014-04-24 | 23 | 13 | +0.005512 |
| 2014-04-29 | 98 | 10 | −0.000237 |
| 2015-03-02 | 376 | 260 | +0.006773 |
| 2015-03-19 | 88 | 50 | +0.015621 |
| 2015-03-26 | 176 | 106 | +0.006304 |
| 2015-03-31 | 157 | 74 | −0.001816 |
| **Equal date weight** | **991** | **547** | **−0.004103** |

The richer forecast gave the recorded answer higher probability 231 times and lower probability 316 times. Both used history alone on the other 444. On [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 3237 → 3240 → 3241 (header is line 1), B went from seven clicks to four after A gave five. The extra prediction cost 0.435 bits. On lines 211 → 213 → 214, B went from six to eight after seven from A. It gained 1.036 bits. Both examples pass the screens below.

- **Date sensitivity.** Removing a date and refitting everything gave −0.00946 to +0.00772. Removing the largest date, 2 March, gave +0.00565. The sign is fragile. Every omission missed the target. These ranges describe these dates only.
- **Hindsight check.** Hold the predictions derived from other dates fixed and optimize one blend across the seven answer sheets. The simpler and richer losses reached 0.898565 and 0.895397. Log score is concave, so its tangent at the richer fit bounds the score of every constant mixture from above. Even the best vertex of that plane adds less than 0.000001 bits to the richer fit. The largest upper bound on improvement after any date deletion was 0.00943. This compares two hindsight optima. It leaves open different predictors and weights that change with circumstances.
- **Stricter screen.** On 311 returns with 169 cues over five dates, loss rose from 0.92092 to 0.93029. The hindsight gain was below 0.00011. Neither 29 April nor 31 March retained a return. On 2 March the added weights fell to zero to eight decimals. The reported 84 wins and 21 losses there reflect numerical differences in the shared weights, with a gain of just 0.00000002.

## A small lead over shuffled calls came from one section

Moving the three extra predictions together among comparable returns gave loss 0.92227. Actual placement beat that by 0.001259 bits. Only 367 of 547 cues could change under these rotations within recorder, section, previous B class and timing group. On the stricter sample actual placement lost by 0.000286.

**Post hoc** we [kept the fitted predictions and rotations fixed](../../experiments/count-blend/plan.md#after-the-main-fit--2-january-2027). The 19 March section `sw078a001_3209` contributed +0.001610 to the full lead. All remaining sections together contributed −0.000351 on the original denominator. This subtraction does not retrain the model.

On line 1392, B gave eight after 13 marks for A on line 1391. That single return gained 0.93444 bits against the three possible placements, or 0.001517 after division by 88 returns and seven dates. A [repair flag](../../experiments/s19a-rows/README.md) marks one doubled click on 1391. B’s earlier history also includes line 1369, [linked](../../tools/coda-pairs.md) to 1484 on another tag. The stricter screen excludes this example. Removing a doubled click would leave A in the same broad count class. The flag alone cannot explain the gain.

## Coverage and interpretation

All 13 tag views on seven development dates were already studied. Across 153 sections, 1,116 B starts lost 109 first starts and 16 gaps over 30 seconds. The stricter reading excluded 225 returns for using a different tag, 22 for recording cutoffs, 97 for cross-tag links, 93 for repair flags, one for intervals and 242 for potential acoustic confusion, in that order. It also restricted 1,865 complete A examples to 1,138. See the [exact rules and dates](../../experiments/count-blend/plan.md).

A and B are annotation roles. A may pool several animals. Labels can track loudness and tag attachment is uncertain. These data do not establish separate sources, direct arrivals, hearing or who moved first. Other tags and reannotations overlap, some individuals recur and missing annotations cannot establish silence. Movement and shared state remain unresolved. This failed forecast does not rule out communication. The next test needs new encounters with independently localized callers, timed arrivals, continuous coverage and a recipient’s earlier behavior recorded.

## Replay

Dominica Sperm Whale Project fieldwork, Assayag, Gero, Paradise and Diamant’s [S19A](../../SOURCES.md#s19a-retagged-deployment) marks and labels, Sharma et al. with Project CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues) sections and fault locations, [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) repair flags and merged [S3092L](../../SOURCES.md#s3092l-cross-tag-links) duplicate links. See the [pinned downloads](../../experiments/count-blend/plan.md#inputs-coverage-and-split) and source terms. Separate table permissions are unclear. No raw rows distributed.

Download the first three files as `retag.csv`, `dialogues.csv` and `rows.csv` in an external directory DATA. The fourth is in the repository. From the root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 run

```sh
python3 -I experiments/count-blend/run.py DATA
python3 -I experiments/count-blend/run.py DATA --cases
python3 -I experiments/count-blend/check.py DATA
```

[Main script](../../experiments/count-blend/run.py) checks hashes through the parent reader, synthetic contrasts, cutoff edits and earlier gains. Case columns give tag, prior B, A (0 if absent), returning B, visible count, outcome class, first guard, two log scores and gains against baseline and rotation. [Independent check](../../experiments/count-blend/check.py) uses #5064’s second reader, integer ticks, pairwise weight transfers and explicit shifts on the leading section. It [recovered](../../experiments/count-blend/check.txt) −0.00410261 versus −0.00410257, the same hindsight gain of 0.00316759 and the section contribution. Differences below 0.000001 bits in the primary mean reflect optimization precision. No manual scoring.
