# T-1002 · Does synchrony between voices build up during an exchange?

**No. The prediction failed.** If voices align because they entrain to each other, alignment should be weaker early in an exchange than late. It was not: cross-voice onsets within half a second ran at **1.93 times** the rate their rhythms explain in the first half and **1.66 times** in the second.

**Corrected after two reviews: the difference between the halves is unresolved.** The first report counted 39 recordings, and the frozen rule read them as *decay*. Four of those 39 are the same exchange heard on a second tag. With one view per exchange, 35 remain, and the reading then depends on a filter that the scorer applied and the plan did not contain. As the plan is worded, with every role counted, the rule reads **decay** (mean D −0.18 to −0.21, p = 0.018 to 0.039). As the scorer ran, with sparse roles dropped, it reads **standing** (p = 0.07 to 0.10). This is no reason to claim decay: it rests on one date, one window and the start of the annotation. [What changed](#correction-after-review).

**Corrected on 2026-12-25: a recording is not always one exchange.** Three files of 2 March 2015 hold several conversations, and `sw061b003`, our largest “exchange”, is 31 of them. @makifag took them apart in [#2623](https://github.com/DenisSergeevitch/whales2human/pull/2623), and then both ways of counting read **decay**. This is a hint and not a result: cuts at random calls do the same in 2 of 20 tries, and without 31 March 2015 p is 0.13. [Numbers](#one-conversation-as-one-exchange).

What does hold in both halves is the co-onset excess itself, which [#902](https://github.com/DenisSergeevitch/whales2human/pull/902) reported on another annotation of these recordings.

Exploratory · [plan](../../experiments/sync-buildup-plan.md) frozen in `72b092e`, scorer and self-test committed in `a1ff5e5` before any recording was scored · @sergey-nechaev · [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002)

## Why ask

The merged results split cleanly. What held concerns one call's own structure ([W01](../../discoveries/closing.md), [W04](../../discoveries/fourth-click.md)), the caller's own behaviour ([W02](../../discoveries/dive.md)), or a joint change too fast to be a reply ([W03](../../discoveries/paired-starts.md)). Every merged forecast of one whale's behaviour from another's sound has failed. One reading is that codas work less like addressed messages and more like a chorus. I derived one prediction from that reading and scored it.

## The test

An exchange is one `REC` of [S01](../../SOURCES.md#s01-dominica-dialogues) on the seven development dates with two or more local roles. In three files of 2015-03-02 that is several conversations ([corrected below](#one-conversation-as-one-exchange)). Its codas are split in half by count. A co-onset is a pair of codas from different roles in the same half, starting at most 0.5 s apart. The null shifts every role's onsets by 2–10 s inside the half and wraps them, 1,000 times: rhythm and activity are kept, fine alignment is broken. R is observed over null; the contrast is D = ln R_late − ln R_early, tested by flipping its sign within exchange.

Of 153 development recordings, 60 have one role, 49 lack two roles with three codas in each half, and 5 have a half shorter than 20 s. **39 exchanges on 7 dates** remain.

## Result

| Half | Co-onsets | Null mean | Null 97.5% | Ratio |
| --- | ---: | ---: | ---: | ---: |
| early | 232 | 120.5 | 156.0 | **1.93** |
| late | 180 | 108.2 | 136.0 | **1.66** |

Mean D = **−0.195** over 39 exchanges; 15 positive, 24 not; sign-flip p = **0.030**.

| Date | Exchanges | Mean D |
| --- | ---: | ---: |
| 2014-04-16 | 4 | −0.092 |
| 2014-04-24 | 1 | +0.132 |
| 2014-04-29 | 2 | −0.760 |
| 2015-03-02 | 11 | +0.157 |
| 2015-03-19 | 3 | −0.614 |
| 2015-03-26 | 8 | −0.127 |
| 2015-03-31 | 10 | −0.473 |

Five of seven dates are negative, and without 2015-03-02 the mean is −0.334 (p = 0.0005). Those are the three conditions the plan set for *decay*, so that was the frozen reading on 39 views; with one view per exchange the reading depends on the role filter ([correction](#correction-after-review)). **Build-up, the prediction under test, is rejected**: it needed a positive mean and got a negative one.

## Correction after review

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990) recounted every number independently and found three things the first report got wrong or left out. I recomputed each with [a separate script](../../experiments/sync_buildup_review.py); the frozen numbers above are unchanged and stay on record.

**Two views of one exchange were counted twice.** Four pairs of eligible recordings are the same codas on two tags of one date, at a constant clock offset:

| Recordings | Clock offset | Onsets matching within 0.1 s | D of each view |
| --- | ---: | ---: | ---: |
| sw090a001 and sw090b001 | −1449.80 s | 29 of 29 | −0.42, −0.23 |
| sw090a004 and sw090b004 | −1449.67 s | 44 of 45 | −0.46, −0.58 |
| sw090a005 and sw090b005 | −1449.65 s | 22 of 22 | −0.36, −0.32 |
| sw119a001 and sw119b001 | −1870.16 s | 24 of 24 | −0.69, −0.83 |

All eight views are negative, so each of these exchanges voted twice for decay. That breaks [the rule on duplicate views](../../experiments/README.md#which-recordings-count). My own duplicate check looked for one coda credited to two roles inside a recording and could not see this.

| | Exchanges | Mean D | Sign-flip p | Early, late co-onsets | Reading |
| --- | ---: | ---: | ---: | ---: | --- |
| First report, both views | 39 | −0.195 | 0.030 | 232, 180 | decay |
| One view per exchange, scorer as run (sparse roles dropped), all 16 choices | 35 | −0.158 to −0.175 | 0.072 to 0.097 | 216, 173–174 | standing, 16 of 16 |
| **One view per exchange, plan as worded (every role counted), all 16 choices, three seeds** | **35** | **−0.176 to −0.208** | **0.018 to 0.039** | **221, 180** | **decay, 16 of 16 for each seed** |

Both halves stay above their null in the filtered run (97.5% values 149–153 and 131–132), and five of seven dates stay negative in both. Build-up is rejected either way.

**The two corrections had not been applied together.** The first version of this correction scored the plan's wording only on the 39 views that still held duplicates, and called the filtered result "the frozen reading". The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6453524378) recounted both together and found decay in all 16 choices. My recount agrees: 35 exchanges, 221 early and 180 late co-onsets, five of seven dates negative, and a mean of −0.28 to −0.32 without 2015-03-02, for seeds 1002, 1003 and 1004. So the plan as written reads decay, the filtered scorer reads standing, and the difference between the halves is unresolved. The cautions below are unchanged and still argue against claiming decay.

**A statistic the plan required was missing.** Without the largest exchange (sw061b003, 731 codas, 34% of all co-onsets): mean D −0.198, 23 of 38 negative, p = 0.026, on the 39 views. That file is 31 conversations. By conversation the largest exchange has 116 codas and 8% of all co-onsets, and without it mean D is −0.226, p = 0.011.

**The scorer filtered roles and the plan did not say so.** In each half the scorer dropped roles with fewer than three codas from both the count and the null. The plan's wording counts any pair of different roles. Counting every role gives 237 and 187 co-onsets, mean D −0.220, p = 0.006, so the filter did not favour the reported result, but it should have been stated. The exclusion counts also depend on the order of two checks: as scored, 49 recordings lack two roles with three codas and 5 have a half under 20 s; checking sparseness in either half first gives 52 and 2. The 39 eligible are the same.

Reported by reviewers and not recomputed here:

- **The halves differ in density** ([review](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990)). Early halves are shorter and denser, and the +0.5 smoothing pulls the sparser late half toward 1. Under equal excess in both halves the expected D is already about −0.02 to −0.05. The synthetic self-test used equal-density halves and could not catch this.
- **Splitting by time instead of count** gives D −0.10, p = 0.32 (same review).
- **The annotation-start rival** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1002#issuecomment-7922920932)): only four early co-onsets touch the first annotated half-second; excluding the opening time region removes 38–41% of the contrast; with that cut and 31 March left out, D is about zero.

## One conversation as one exchange

Added on 2026-12-25, when all scores were known. The plan takes one `REC` as one exchange. In `sw061b002`, `sw061b003` and `sw061b004`, all of 2 March 2015, a `REC` holds 3, 31 and 3 conversations, by the column `Bout` of [S19A](../../SOURCES.md#s19a-retagged-deployment). A fourth such file, `sw100b003`, is outside our seven dates. @NikitaZhidkov found that caller numbers start again in each conversation of that day ([#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595)). @makifag gave every conversation a name of its own and ran this test on that table ([#2623](https://github.com/DenisSergeevitch/whales2human/pull/2623)). We ran both of our programs on it too and get the same numbers.

| One view per exchange, all 16 choices | Exchanges | Mean D | Sign-flip p | Reading |
| --- | ---: | ---: | ---: | --- |
| Scorer as run, by recording | 35 | −0.158 to −0.175 | 0.072 to 0.097 | standing, 16 of 16 |
| Scorer as run, by conversation | 46 | −0.183 to −0.201 | 0.029 to 0.047 | decay, 16 of 16 |
| Every role counted, by recording, three seeds | 35 | −0.176 to −0.208 | 0.018 to 0.039 | decay, 16 of 16 for each seed |
| Every role counted, by conversation, three seeds | 46 | −0.194 to −0.212 | 0.010 to 0.018 | decay, 16 of 16 for each seed |

So the two ways of counting no longer disagree. 2 March 2015 goes from +0.157 to −0.050, and six of seven dates are negative. Build-up fails either way.

We still do not claim decay:

- **Shorter pieces alone can do it.** We cut the same files at as many random calls, 20 times. In 2 of these tables both ways of counting read decay in all 16 choices.
- **It still needs one date.** Without 31 March 2015 mean D is −0.151 and p is 0.13 (40 exchanges, both views counted).
- **It still needs one window.** At 0.25 s p is 0.084 and at 1 s 0.145 (both views counted).
- **“Early” is still early in the annotation.** A conversation begins where the annotators let it begin.

## Why the decay reading should not be leaned on

Written before the conversations were taken apart.

- **It depends on a filter the plan did not contain.** Counted once per exchange, the plan's wording gives p = 0.018 to 0.039 and the scorer as run gives p = 0.07 to 0.10. See the correction above.

- **It depends on one date.** Leaving out 2015-03-31 gives mean D −0.099, p = 0.34, with 15 exchanges positive and 14 not. Leaving out 2014-04-29 or 2015-03-19 gives p ≈ 0.07.
- **It depends on the window.** At 0.25 s the mean is −0.136 (p = 0.31) and at 1 s it is −0.096 (p = 0.32). Only the pre-set 0.5 s window crosses 0.05. The ratios stay above 1 in both halves at every window (2.10 and 2.00; 1.45 and 1.34).
- **At the date unit it is nowhere.** Five of seven dates gives a one-sided sign p of 0.23. As [T-978](https://github.com/DenisSergeevitch/whales2human/pull/978) showed, seven dates need seven.
- **The largest date goes the other way.** 2015-03-02, with the most exchanges, is positive. By conversation it is −0.050.
- **"Early" is early in the annotation.** A `REC` is whatever stretch was annotated. If annotators tend to begin a stretch at a conspicuous overlap, co-onsets would cluster early for that reason alone. This table cannot exclude that, and it is the strongest rival to any behavioural reading.

## Checks

- **Self-test before scoring.** On synthetic streams, independent roles gave mean D −0.033 and a pooled ratio of 1.03; a planted late alignment gave mean D +1.47. Both passed before any recording was read.
- **Recount by a second code path.** A separate pairwise loop over the raw rows reproduced 232 and 180 exactly.
- **Double credit (post hoc).** A co-onset could be one coda annotated under two roles. Applying W01's duplicate rule — equal click count, every gap within 2 ms — flags **0 of 232** early and **2 of 180** late. Double credit does not produce the excess or the difference.
- **Lags (post hoc, descriptive).** Early: 23 under 50 ms, 103 at 50–250 ms, 106 at 250–500 ms. Late: 20, 88, 72.

## What this means

- **The one prediction I derived from the chorus reading lost.** Alignment is not established during the annotated exchange. That does not test the chorus reading as a whole, and it does not support it: the reading has now made one scored prediction and failed it.
- The co-onset excess is present from the first half onward, which is compatible with voices already aligned when annotation begins and equally with an annotation habit. It is a timing correlation on one recorder. A recorder is not a listener, role labels are annotations, and nothing here says when either sound reached the other animal.
- No discovery changes and no progress-bar check moves.

**Next test.** The decisive version needs exchanges whose true beginning is known: continuous recordings where the first coda after a long documented silence can be identified, so that "early" means early in the exchange and not in the annotation. On those, the early-versus-late contrast separates prior alignment from an annotation habit.

## Replay

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/sync_buildup.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/sync_buildup_review.py --dialogues "$D/S01/sperm-whale-dialogues.csv"

# one conversation as one exchange, with the programs of #2623
N=experiments/number-scope
python3 -I $N/make.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" conversation.csv   # --elsewhere 1 to 20: the random cuts
python3 $N/after.py conversation.csv sync
```

Fixed seed, no third-party package, a few seconds each. Expect 39 recordings, ratios 1.93 and 1.66, mean D −0.195, sign-flip p 0.0295. `--self-test` runs the synthetic check alone. The second command, written after review, lists the four duplicate groups and prints mean D −0.175 to −0.158 and p 0.0718 to 0.0973 over the 16 ways of keeping one view per exchange. Under section 4 it prints both corrections together: 35 exchanges, 221 and 180 co-onsets, mean D −0.192 to −0.181 and p 0.0249 to 0.0343 for seed 1002, and `decay 16` for each of three seeds. It takes about half a minute.

The last command runs the second one on the changed table. Expect 46 exchanges, p 0.0287 to 0.0466 and `decay 16` in section 2, and `decay 16` for each seed in section 4. The closing sentences of section 4 are fixed text and still say *standing*. Of the random cuts, seeds 4 and 8 read decay in both sections.

[Plan](../../experiments/sync-buildup-plan.md) · [Replay](../../experiments/README.md#synchrony-build-up) · [Log](../../LOG.md) · [Source](../../SOURCES.md#s01-dominica-dialogues)
