# Can calibration recover a prediction from the other call?

T-4240 · @AlexandrYZ with OpenAI Codex · 2 January 2027 · exploratory, before this score

Closest is [#5064](../../theories/failed/unfinished-count.md) on **the same seven Dominica dates and 991 returns below**, where estimating A’s ending gained .00941 bits against history but boosting five gained .02930 at 10% weight. If fixed weights hid useful information, a trained blend using A’s actual prefix should beat a separately trained blend with the same opportunity, B history and common counts on held-out dates, and beat displaced prefixes.

[Guide](../../theories/current/coda-choice-summary.md) · [#4240](../../theories/failed/copy-weight.md) varied copying weight on the visible count. [#5166](../recheck-count-before-wait/README.md) isolated wait at 10%. [#5570](https://github.com/DenisSergeevitch/whales2human/pull/5570) lets the selector choose any visible call. Here the call stays fixed. The rival is underweighting common counts. Give both sides freedom to correct that, then bound how much *any* constant blend of these additional predictions can buy, even with the answers. This resolves a forecast question on known labels, with no claim about biological absence, power or translation progress.

Prior outcomes above were public and inspected. Checked LOG, sources, known faults, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No reserved or new observations, outreach or independent replication. Reuse the following rules and input pins from [@ivan-magda’s plan](../unfinished-count/plan.md) and [reader](../unfinished-count/score.py) at ee30d7aa6f. S5064R marks exclusions only.

## Inputs, coverage and split

Check these SHA-256 values before scoring. Keep downloads outside Git in DATA. Header = line 1. Table-specific rights unclear, link only. All source versions describe the same Dominica Sperm Whale Project recordings.

| Input | Use | SHA-256 |
|---|---|---|
| [retag.csv](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) | [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, marks and roles | 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856 |
| [dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) | [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI, section names and two fault locators | 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2 |
| [rows.csv](https://raw.githubusercontent.com/sergey-nechaev/whales2human/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/rows.csv) | @sergey-nechaev [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592), S19A repair flags only | cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494 |
| [tools/coda-pairs.csv](../../tools/coda-pairs.csv) in Git | [S3092L](../../SOURCES.md#s3092l-cross-tag-links), @lemonleks, merged links | 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b |

Use all marked sections on the [development dates](../../tools/encounters.csv). Each row below is one omitted group in turn. Pool training rows on the other six. Keep S01, S19A, unused S06 views and any possible duplicates together. Use only these exact tag names prefixed by sw. No inference across animals (FORK recurs on the last three dates) or into gaps, no other dates. Last column follows [T-3092](../count-roles/plan.md) with 30 s already subtracted.

| Date | S19A tags | Single tag / stop second for sensitivity |
|---|---|---|
|2014-04-16|106a 106b|106a / 30625|
|2014-04-24|114a 114b|114b / 23360|
|2014-04-29|119a 119b|119a / 33440|
|2015-03-02|061b|061b / 26800|
|2015-03-19|078a 078b 078c|078a / 35570|
|2015-03-26|085a|085a / 34230|
|2015-03-31|090a 090b|090b / 32455|

## One forecast per recorded B return

Rebuild the [whole-gap rule](../count-at-entry/window-plan.md#returns-and-forecast) on released rows. B means Focal 1.0, A pools 0.0. These are retrospective labels on one recorder. Restore sw061b00 to the unique S01 sw061b REC at equal decimal TsTo. Within tag and REC order by TsTo then line. Stop on a tied B onset. First mark = TsTo seconds. Add successive positive decimal ICIs to nClicks minus one or 40 intervals, whichever smaller, stopping before a blank or nonpositive interval. Clip count classes to 3 through 8 (tails pooled).

At the first click t of each B row Q with an earlier B row P immediately preceding it among B rows, let L be P's last mark strictly before t. Require t−L ≤30 s. Forecast Q's final listed nClicks class. For B starts in [t−60,t), count each row's marks strictly before t and clip. Stop if empty. Baseline p puts half its mass on the last class and half on the add-one frequencies (denominator rows + 6). Take the last A click u with L < u < t, breaking ties by highest line. Without one retain p in all methods. Otherwise k counts **all** marks in that A row through u, even before L. Call it recent if t−u ≤ u−L. Require the parent 991 returns, 547 cues, 196 visible hits, 63/339 recent hits and −.017202 bits at 10% rounded to six decimals, or investigate before interpreting.

1. For each cued return, take every A row with all declared marks reconstructed on the training dates. The frequency distribution of their final clipped counts is the **ordinary** control. Give each row one vote.
2. For the **completion** forecast retain only those rows with at least k clicks and either exactly k or a gap between clicks k and k+1 **at least t−u**. At equality the next click would be hidden. Use their empirical final class frequencies without smoothing. With no match, fall back to the clipped visible k. This conditions on count and waiting time alone. It never uses the selected row's future.
3. For **count alone** follow [#5166](../recheck-count-before-wait/plan.md). Use the same donors reaching k, irrespective of wait, with the same fallback. Visible and five are point masses on clipped k and 5. Check parent 10% gains for count alone, completion and five round to .01348, .00941 and .02930 over all returns.

## Train the weights without the test date

Score all returns. Uncued rows always use p. On cued rows fit nonnegative weights summing to one on (p, five, ordinary) and separately on (p, five, ordinary, visible, count alone, completion). The first three already include local history, a cue gate and the other roles’ repertoire without the current content. Keep at least 1% on p to ensure finite loss for unforeseen classes. Maximize the mean log2 probability of the observed class, averaging over **all** returns within date then equally across dates with returns. Use SLSQP starting at p, tolerance 1e-12, maximum 2000 iterations. Require the gap to the best feasible vertex under the tangent plane ≤.00001 bits. If optimization or replay checks fail, investigate before interpreting.

For each outer test date, build forecasts for each remaining training date from donors excluding **both** dates. Fit weights on those training predictions only, then score the held date once with donors from all remaining dates and frozen weights. Rebuild after dropping each date in turn. Separately redo the full fit under the guards below including all eligible training donors even from dates with no surviving targets. Never interpret multiple views as separate encounters.

Break alignment at test time by rotating the three additional distributions together within cued tag × section × previous B class × recent flag in Q order, holding targets, p and weights fixed. Average log scores over all shifts including zero per group, keeping singletons. Report how many cued rows could receive different distributions. This controls local composition imperfectly. Neither shared activity nor annotation bias is removed.

Use #5064’s +.02 bits per return as the useful gain **over the fitted rival**. Require that gain and a strict win over rotation overall, after removing 2 March and under the guards. A primary miss retires the forecast, a primary pass missing a guard or with no movable inputs is inconclusive. Give daily gains and the range on deleting a date as sensitivity, no independent-click uncertainty. Show losses, wins, ties within 1e-9 bits and individual misses with --cases. Independently check the main calculation using pairwise weight transfers.

**Ceiling check, never a forecast.** Refit each blend directly on all scored answers using the outer test predictions as inputs. For concave log score S at the richer fit w, every mixture v scores at most S(w) + max_j gradient_j − w·gradient (all vertices, even without the 1% floor). Subtract the fitted simpler score, a feasible lower bound on its optimum. Below .02 even hindsight cannot add the target gain within this family on this table. Report for full, guarded and each omission. A distinctive six-click prefix with only five or six as possible choices can favor the richer rule when B gives six, while identical distributions give a tie. Check synthetic separation and equality before scoring.

## Retrospective sensitivity and assignment limits

- Primary counts recorder views exactly as in T-4240. For a **retrospective sensitivity** retain only opportunities where Q, every B history row including P and the selected A if any pass all guards. Never replace a cue or splice across a rejection. Filter donors by the same row guards and redo all estimates, shifts and date means. Report any unsupported dates, average supported dates only. No change to the primary scores.
- In order flag a row for wrong single tag, last reconstructed mark ≥ stop, either side of any S19A link including partial, line in the repair list, incomplete vector or any gap <.015 s, then acoustic ambiguity. For the last flag drop both rows of any same-tag cross-role pair with marks ≤.001 s apart anywhere on the tag, plus S19A lines 901–904 (zero-based 899–902 in [T-2524](../../theories/current/second-voice.md)) and sw061b rows at the TsTo of [S01 lines 52 and 129](../../theories/current/ending-sound.md). Count the first applicable reason across contributing rows.
- [Known faults](../../tools/known-faults.md) for S01 and S19A apply. Keep uncertain rows in the published-table replay only where the guard flags them. Use no wall clock, notebook, IPI, type or Whale number. Local labels can reflect loudness, pool voices or reset across bouts. Tag codes fix date spellings. No cross-tag offset or movement alignment. The guarded tag list omits 078c with its clock jump, 119b with a disputed gap and all out-of-scope deployments including 091a and 133a/b. No S01 intervals used. Partial annotations never establish silence. Tag attachment, direct paths, filtering, echoes, receiver precision, prior motion and travel times are unverified. We condition on a return already starting. Neither acoustic order at B nor two distinct animals are established.

Run from the root with Python 3.12, NumPy and SciPy, using `python3 -I experiments/count-blend/run.py DATA` and `python3 -I experiments/count-blend/check.py DATA`. Require genuinely new localized pairs with continuous coverage, independently timed marks and measured prior behavior for any listener test.

## After the main fit · 2 January 2027

[First output](result.txt) at 37b4b6cb97 gave −.004103 against the fitted rival but +.001259 against rotation. The latter comparison reversed without 19 March. To see whether the apparent pairing advantage is carried by a single exchange, keep those forecasts and cells fixed. Sum the individual log score differences against rotation within each tag and restored section, divide by the original daily denominator and seven, then remove each section's contribution in turn, without redistributing its weight. Print all nonzero contributions (absolute value above 1e−10 bits) and individual differences with --cases. This is attribution of a score already seen, with no refit or new forecast. On guarded 2 March the extra weights are numerically zero but small solver differences count as wins and losses under the frozen tolerance. Retain the counts and flag this.
