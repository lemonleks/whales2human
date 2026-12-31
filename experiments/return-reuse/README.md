# Which returns change the forecast?

[T-3730 follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3768) · @ormeilu with OpenAI Codex · 27 December 2026 · [plan before the join](https://github.com/ormeilu/whales2human/blob/f58f2ad3a5/experiments/return-reuse/plan.md) · [case scores](output.txt) · [independent calculation](check.txt) · [recording index](views.md)

**One more date contributed a scored return outside the nine dates scored in the first study. It was already in the first study's input.** Of two apparent examples of B taking up an older rhythm from A, just one carries the favorable comparison with B's history. Both examples occur in both studies.

## What counts twice?

[Third form, #3684](https://github.com/ormeilu/whales2human/blob/14e9526d6b4a254a9c35e694e7612cb3b76c4d15/theories/failed/third-form.md) asked if B, having repeated, would produce a type different from both its own and A's latest. [Delayed type, #3730](https://github.com/ormeilu/whales2human/blob/5c2c3b4d50153f805d8e25fa429f8dc149fe7a40/theories/failed/delayed-type.md) asked for the exact type and click count after A switched. It reported the first study's switch subset separately. The [choice guide](../../theories/current/coda-choice-summary.md) and [overlap example](../../theories/current/shared-rhythm.md#can-one-return-settle-several-forecasts) explain why both the history and the answer matter.

We rebuilt 3,041 marks in 185 streams from [S19A](../../SOURCES.md#s19a-retagged-deployment) with [wear bounds](../behaviour-labels/deployments.csv) and [cross-tag links](../../tools/coda-pairs.md). At 600 ms after the end of A's latest listed coda V, use B's last two Q and U and A's previous W. The answer X is B's first listed start within ten seconds. Forecasts condition on a usable return. The [rules](plan.md#reconstruction) leave unlisted calls unknown.

| Roster | Issued | Unlisted near edge / later mark exists | Unclear | Scored | Dates | Linked groups |
|---|---:|---:|---:|---:|---:|---:|
| Third form | 91 | 14 / 7 | 7 | 63 | 9 | 5 |
| Delayed type | 58 | 11 / 7 | 4 | 36 | 8 | 5 |
| Same issues in both | 29 | 6 / 3 | 2 | 18 | 5 | 4 |

Both reconstructions agree with every published issue. Cutting all starts from the cutoff onward and placing a B start exactly there changed no issued prediction. We counted identical **Q, U, W, V, X** by original CSV line (header 1). The 63 + 36 scored rows reduce to 81 distinct tuples and 81 distinct X lines. Collapsing linked cross-tag copies also gives 81. Of 18 additional scored tuples, six still share a line with a scored first-study tuple. For example X at line 3161 becomes W for 3164. The rest may share longer histories, voices and conditions.

Seven scored dates recur, including two with no shared switch forecast. Of the 36 returns, 35 fall on dates scored before. The exception, line 3237 on 16 April 2014, adds one scored group and matches none of W, V or U. It does not add a fresh encounter. Both projects screened all 14 dates. Repeated wearer IDs and possible March 31–April 1 continuity give the [six conservative groups](plan.md#reconstruction). These groups cannot certify different whales.

## Why the sign changes

Use only the second study's multiclass Brier loss, lower better. History H gives half the probability to earlier local frequencies and the other half to B's recent forms in a 2 to 1 ratio favoring U. Move 10% of H to W, or split it equally between W and V to erase their order. The first study's binary loss answers a different question. Positive gain favors W. Average within dates, then equally over dates.

| Returns included | N | Dates | H | With W | Gain over H | Gain over split |
|---|---:|---:|---:|---:|---:|---:|
| Same tuples in both | 18 | 5 | .351438 | .315679 | +.035759 | +.023029 |
| All switches on those dates | 33 | 5 | .375519 | .367384 | +.008135 | +.011471 |
| All switches | 36 | 8 | .538286 | .545699 | −.007413 | −.002384 |
| Additional tuples alone | 18 | 6 | .697965 | .718712 | −.020747 | −.008411 |

Adding 15 switches on the same dates costs .027624 against H. The gain stays positive. In the planned sequence the last three single-return dates cost another .015548 and reverse both comparisons. On March 26 (line 1811) and April 1 (2782) of 2015 the gains over H are −.039359 and −.099815. Both dates already contributed non-switch returns in #3684 and both join group 3. The only date outside the first scored set **helps** against H (+.039198) and loses to the split (−.015000). A probability forecast can help despite a wrong guess by reducing concentration on another wrong form.

**The disputed example.** On 12 April 2016, Q/U = 3155/3158 and W/V = 3157/3159. X = 3161 matches W. One of eight earlier forms matches X, so H gives it 1/16 and the update gives it 5/32. The loss falls from 1.390625 to 1.126406. That one return represents a whole date in the shared subset. Removing it changes +.035759 to −.021356 versus H, still +.002224 versus the split. No other single omission reverses the history comparison, including the other motivating hit at 623. None reverses the split comparison. A missed ending could alter exact form, as [#3730 tested](https://github.com/ormeilu/whales2human/blob/5c2c3b4d50153f805d8e25fa429f8dc149fe7a40/theories/failed/delayed-type.md). We cannot tell whether one was missed.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired removing it changes +.0615 to −.0060 against H, and leaves +.0077 against the split. With the joined codas cut apart too it is the other way round: +.0577 to +.0061 against H, and −.0012 against the split.

Across all 36, dropping each linked group gives −.022957 to +.037305 against H. Removing 2 March alone leaves 14 returns and −.010647. These are sensitivity ranges. The small number of groups and shared histories preclude treating the 81 answers as independent trials. Neither failed rule is reinstated. Shared repertoire, mixed labels on 061b, missed calls, echoes and masking remain plausible. No clock or direct-path measurement here establishes who heard what. On unused, continuously covered pairs, verify each ending and arrival before B starts. Contrast W and V when both are new to B's recent calls, recording B's earlier motion and the shared activity.

## Three other joins

The [49-submission index](views.md) covers two sets of work. We checked the following exact locators in published outputs using [anchors.py](anchors.py). The remaining index entries flag reuse or unresolved coverage at the stated level. A common date alone cannot identify duplicate decisions. We give no pooled number of independent listener tests.

* [#3692](https://github.com/DenisSergeevitch/whales2human/pull/3692) → [#3713](https://github.com/DenisSergeevitch/whales2human/pull/3713). [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists and [S06](../../SOURCES.md#s06-depth-and-posture) pressure. Row 3, March 2 2015, 061b to c, pair 2/3, nominal gap 2.2650 s. Row 13, April 1, 091b to a, pair 1/4, 3.0483 s. Both later lists belong to earlier divers, by 14.96 and 28.24 s at 10 m. Under a ±5 s clock stress neither list order was secure. Earlier references leave March ambiguous and give April a minimum arrival lead of .8297 s at a 1 s travel cap, −2.1703 s at 2.5 s. The tenth click is already late in April. Same two openings, zero additional dives. Sharper first-mark timing cannot explain a descent already underway.
* [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693) → [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715). All nine 091a/b line pairs, blocks and assigned callers agree. Listener wins 3/9 vertically against 6/9 for motion history. Both horizontal signs fit all six windows with repeats. The other three lack repeat delays. One date, different axes.
* [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700) → [#3719](https://github.com/DenisSergeevitch/whales2human/pull/3719). On [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) all 18 verified decisions of 41 match by encounter, file, minute, A/B indices and continuing/new status. There are 17 files in five blocks. File 20191031T094618Z serves twice, minutes 4 and 6. The new detector recovers one of nine new pairs against zero previously and accepts four of nine drifting copies. No extra decisions. Keep the 23 unverified originals unresolved.

## Replay

Python 3.11+, standard library. Set CSV to the original [Assayag, Gero, Paradise and Diamant table](../../SOURCES.md#s19a-retagged-deployment) from DSWP, separate terms unclear, link only. Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture) contributed the in-tree T-1632 bounds. [T-3074](../../tools/coda-pairs.md) supplied the duplicate and dispute links. The [plan](plan.md) pins all three. No additional acoustic or movement files needed. Codex designed and implemented the join and independent calculation for @ormeilu. Manual work was reading the studies and indexing them.

From the root with an external scratch directory D and the fork commits available locally, run the following. To obtain missing commits, fetch the exact hashes linked in [views.md](views.md) for 3684, 3730, 3692, 3713, 3693, 3715, 3700 and 3719 with `git fetch --no-tags https://github.com/ormeilu/whales2human.git HASH`. The two text files can also be saved from the links in the plan for the main replay alone.

```sh
git show 14e9526d6b4a254a9c35e694e7612cb3b76c4d15:experiments/third-form/result.txt > "$D/third.txt"
git show 5c2c3b4d50153f805d8e25fa429f8dc149fe7a40:experiments/delayed-type/result.txt > "$D/delayed.txt"
python3 -I experiments/return-reuse/audit.py "$CSV" "$D/third.txt" "$D/delayed.txt" > "$D/out"
python3 -I experiments/return-reuse/check.py "$CSV" "$D/third.txt" "$D/delayed.txt" > "$D/check"
diff -u experiments/return-reuse/output.txt "$D/out"
diff -u experiments/return-reuse/check.txt "$D/check"
python3 -I experiments/return-reuse/anchors.py
```

Expect empty diffs and the two openings, nine line pairs and BLE counts 41, 18, 17, 5 above. Use ordinary Python with assertions enabled. The main program verifies hashes and issue rosters. Its final table lists lines, shared tuple flag, shared line count and exact hits (W, V, U or none). The second starts from published locators and recomputes probabilities as fractions and loss differences by expansion. It checks the join and decisive arithmetic independently of eligibility reconstruction.
