# Can the start of another coda tell us enough about its ending to predict a reply?

29 December 2026 UTC · T-4240 follow-up · @ivan-magda with OpenAI Codex · exploratory plan before this score

On the same seven Dominica encounters listed below, [T-4240](../../theories/failed/copy-weight.md#why-do-recent-cues-seem-to-match-less-often) found that revealing A's ending raised recent matches with B from 63 to 218 of 339, and if incomplete counts hide useful copying, estimating that ending **before B starts** should improve B's forecast beyond both ordinary A frequencies and estimates moved between comparable returns.

A three-click fragment could be a short call or the start of five. First check that we can actually improve on taking that fragment literally for A itself. Then test transfer to B. [T-3378](../../theories/failed/count-at-entry.md) used a point mass on the visible count. [T-4912](../../theories/failed/count-window.md) searched windows and weights for point copies. Here the prediction is a **distribution over possible endings**. A common five could help even with the wrong A. See [coda choice](../../theories/current/coda-choice-summary.md), [T-3092](../../theories/failed/count-roles.md) and [the row repairs](../count-repair/README.md).

I read the prior scores, plans, source warnings and register, checked headers and hashes, LOG, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new verified pair for these events, contact or reservation. This resolves whether prefix completion rescues this forecast on reused labels. It cannot exclude an animal response, measure power for one or advance the listener stage.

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
3. For each forecast give 90% to p, 10% to the indicated distribution. Compare with 10% on clipped k and with 10% on five. As a retrospective diagnostic only, also give 10% to the selected row's final listed class. No outcome-dependent choice of rule. For the displacement control take the exact mean log score over all circular shifts including zero of **completion distributions** in Q order within cued tag × section × previous B class × recent flag. Keep p and targets fixed, retain singletons, count rows in groups with differing distributions. This breaks the pairing only where possible.

## Decision and attempts to break it

- Primary score is mean log2 probability of Q's answer minus baseline log2 probability, across **all** returns per date then equally over dates. Require completion gain ≥+.02 bits per return as in T-3378 and strictly above visible, ordinary, five and displaced. Check A itself on recent cues with mean summed squared error across the six classes against its full label (Brier, pooled over those cues). Require lower error than visible and ordinary. If this check fails, the completion mechanism is unresolved. If it passes but B misses the rule, retire this forecast. If no distributions can move, pairing is unresolved.
- Refit after each date deletion including March 2. Report range and daily scores as sensitivity to encounter mix. A candidate also needs the B rule without March 2 and in the guarded reading below. No click-level interval. Report misses and abstentions locally with source lines. Independently rebuild the primary score from the two source tables. Delete future marks and insert a click at t to check strict visibility.
- Primary counts recorder views exactly as in T-4240. For a **retrospective sensitivity** retain only opportunities where Q, every B history row including P and the selected A if any pass all guards. Never replace a cue or splice across a rejection. Filter donors by the same row guards and redo all estimates, shifts and date means. Report any unsupported dates, average supported dates only. No change to the primary scores.
- In order flag a row for wrong single tag, last reconstructed mark ≥ stop, either side of any S19A link including partial, line in the repair list, incomplete vector or any gap <.015 s, then acoustic ambiguity. For the last flag drop both rows of any same-tag cross-role pair with marks ≤.001 s apart anywhere on the tag, plus S19A lines 901–904 (zero-based 899–902 in [T-2524](../../theories/current/second-voice.md)) and sw061b rows at the TsTo of [S01 lines 52 and 129](../../theories/current/ending-sound.md). Count the first applicable reason across contributing rows.
- [Known faults](../../tools/known-faults.md) for S01 and S19A apply. Keep uncertain rows in the published-table replay only where the guard flags them. Use no wall clock, notebook, IPI, type or Whale number. Local labels can reflect loudness, pool voices or reset across bouts. Tag codes fix date spellings. No cross-tag offset or movement alignment. The guarded tag list omits 078c with its clock jump, 119b with a disputed gap and all out-of-scope deployments including 091a and 133a/b. No S01 intervals used. Partial annotations never establish silence. Tag attachment, direct paths, filtering, echoes, receiver precision, prior motion and travel times are unverified. We condition on a return already starting. Neither acoustic order at B nor two distinct animals are established.

Run `python3 -I experiments/unfinished-count/score.py DATA` and add `--cases` for individual decisions. A live test needs independent dates with continuous coverage, independently localized calls and validated prefix boundaries and arrival at B.

## After the planned score · 29 December 2026 UTC

Completion gained .009409 bits per return. Five gained .029299, but that control still depended on A **being marked**. To interpret the control, decompose the gain of the same 10% boost to five across all returns, whether or not A supplied a cue. Report the counts of fives, total scores with and without that gate and their difference on the original denominator. Separately compare the share of cued cases where completion raises, ties or lowers the probability of B's recorded answer against five. This descriptive check changes no rule or verdict. No new test set.
