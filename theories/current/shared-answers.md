# T-3092 follow-up · When an answer becomes the next prediction

@ivan-magda with OpenAI Codex · [#5236](https://github.com/DenisSergeevitch/whales2human/pull/5236) · 31 December 2026 · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/6ffe4c019ba8941aecb3eab105c562b86d03ecde/experiments/shared-answers/plan.md) · [Coda choice guide](coda-choice-summary.md)

**A returning voice repeated its previous click count class 38 times and matched the other voice nine times in 62 strict disagreements.** Fifteen returns did neither. Can the 29-hit lead tell us which voice mattered? In the comparison below, the answer depends on which earlier calls we keep fixed.

[T-3092](../failed/count-roles.md) asked what happens if the same two counts trade places between voices within a recording section. Keep the final answer and the number of times each voice offered each class. Allow all orderings, as in its widest check. Sometimes the answer to one trial is the previous call in the next. We required that call to keep the same class in both places.

| Trials | Answers held fixed | Previous calls fixed by reuse | Possible repeat minus copy hits | Trials in groups where the lead can change |
|---|---|---:|---:|---:|
| Strict 62 | No reuse constraint | 0 | 25–29 | 4 |
| Strict 62 | Same 62 | 24 | 25–29 | 4 |
| Strict 62 | Original 156 disagreements | 29 | 29 only | 0 |
| Strict 62 | All 991 eligible returns | 60 | 29 only | 0 |
| Original 156 | No reuse constraint | 0 | 64–82 | 18 |
| Original 156 | Same 156 | 70 | 72–82 | 8 |
| Original 156 | All 991 eligible returns | 148 | 80 only | 0 |

**The planned strict contrast survived.** The stronger check failed to leave any variation. Fixing more answers restricts what can change by construction. This limits the comparison itself. It gives no evidence against copying and leaves the original arithmetic intact.

## Which call makes the difference?

On 2 March 2015 the only variable strict group offered five versus at least eight. In [S19A](../../SOURCES.md#s19a-retagged-deployment) file lines (header 1), the previous calls for returns 340, 357, 401 and 404 were 338, 354, 398 and 401. Only 354 offered five for the returning voice. The first two answers were five and the last two at least eight.

Moving that single five from 354 to 398 turns two repeats into two copies, dropping the lead by four. Line 401 must keep its class because it was itself an answer. **Line 398 was also an answer**, to the comparison on lines 396, 397, 398. That trial failed the complete-interval screen. Restoring its answer as a constraint leaves the five free to move between 338 and 354, where both answers are five. That exchange changes no net hits. These line numbers let a reader check the decisive group independently of the program.

## How much rests on one day?

Ranges below preserve answers within each sample. These are exact feasibility bounds, without sampling or a claim of exchangeability.

| Date | Original trials | Range | Strict trials | Range |
|---|---:|---:|---:|---:|
| 2014-04-16 | 28 | 12–16 | 3 | 1 |
| 2014-04-24 | 1 | −1 | 0 | — |
| 2014-04-29 | 2 | 0 | 0 | — |
| 2015-03-02 | 94 | 51–55 | 54 | 22–26 |
| 2015-03-19 | 11 | 6 | 3 | 0 |
| 2015-03-26 | 14 | 2–4 | 1 | 1 |
| 2015-03-31 | 6 | 2 | 1 | 1 |

Without 2 March the strict lead is fixed at three on eight trials, while the original ranges from 21 to 27 on 62. The other six deletions each leave the strict range four hits wide.

## Does the intervening count beat a local alternative?

**Nine matches in 62 returns, exactly the average after moving only the other voice's counts.** The [follow-up plan](https://github.com/ivan-magda/whales2human/blob/dd8738052084e3bda28e0e1906cccba2ceda5b36/experiments/shared-answers/plan.md) kept every focal call fixed. Instead of exchanging roles, slide the intervening counts around a circle of returns from the same tag and section with the same previous focal class. Each substitute still disagrees with the previous call. This sacrifices the fixed pair of options to ask whether *which* alternative was offered matters.

| Disagreements | Where counts moved | Actual matches | Mean over shifts | Possible matches | Returns in groups with varying scores |
|---|---|---:|---:|---:|---:|
| Strict 62 | Same previous class | 9 | 9 | 8–10 | 10 |
| Strict 62 | Neighbor pairs within class | 9 | 9.5 | 9–10 | 2 |
| Original 156 | Same previous class | 21 | 20⅚ | 19–23 | 24 |
| Original 156 | Neighbor pairs within class | 21 | 22 | 21–23 | 4 |

The planned advantage failed. The tie hides two opposing results on 2 March. Check the [source](../../SOURCES.md#s19a-retagged-deployment) by return line using the program's final list.

* After eight or more clicks, returns 340, 401, 404, 406, 409 and 411 include one five and no four. Three intervening fives and three fours give half a match on average. The real order gets one.
* After six clicks, returns 384, 387, 394 and 415 include one five and no four or seven. Two intervening fives, a seven and a four again give half a match on average. The real order gets zero. In particular, trading the guesses on lines 393 and 413 gives return 415 the correct five while 394 still misses. This is the only neighboring pair that changes the strict score.

The remaining 52 strict rows contribute eight matches under every shift. Dropping any date leaves zero excess. Without 2 March just one match in eight remains, with no possible variation. In the wider set 19 March contributes +⅓ and 2 March −⅙, so omitting 19 March reverses the small advantage. The ranges describe possible shifts, not confidence intervals. Neighbor pairs are consecutive qualifying cases and may be far apart in time. Neither comparison controls all changes in activity. With only one informative strict date, the tie cannot exclude copying.

## Replay and limits

The [plan](../../experiments/shared-answers/plan.md) fixes the seven reused Dominica dates, labels, timing and exclusions. Of 1,116 focal annotations, 109 lacked a predecessor and 16 exceeded 30 seconds. Of 991 returns, 585 lacked a qualifying other call and 250 had agreeing guesses. The remaining 156 gave 101 repeats, 21 copies and 34 double misses. Strict screening removed 20 alternate views, nine near or after possible release, three incomplete, six linked across tags, zero further disputed and 56 overlapping or touching prior calls.

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations of Dominica Sperm Whale Project recordings, Sharma et al. and Project CETI's [S01](../../SOURCES.md#s01-dominica-dialogues) section names and @lemonleks' [S3092L](../../SOURCES.md#s3092l-cross-tag-links) links. Save the [three pinned files](../../experiments/count-roles/plan.md#inputs-and-split) outside the checkout as retag.csv, dialogues.csv and pairs.csv. Replace DATA with that directory. Python 3.12, standard library.

```sh
python3 -I experiments/shared-answers/check.py DATA --cases
```

[Code](../../experiments/shared-answers/check.py) checks hashes via the original reconstruction, compares sorted bounds with exhaustive assignment in every group and prints each date deletion. For the follow-up it also checks shift means by class frequencies and lists variable groups with scores from offset zero onward. The final list gives previous, other and return lines, +1 for repeat, −1 for copy or 0 for neither, then first exclusion or keep. No manual selection.

This audit changes class labels on paper. Real timing and eligibility could change with the clicks. The [completed other call](../failed/count-at-entry.md) can depend on future marks. Voices are focal and pooled nonfocal labels. Duplicate marks, echoes and uncertain attachment preclude identifying listeners or verifying sound arrival. No missing annotation implies silence. To test copying, collect independent exchanges with both assignments common in the same setting, separate histories, verified sources and arrival times. Freeze guesses using only audible prefixes and compare against the returning whale's own recent frequencies on new dates.
