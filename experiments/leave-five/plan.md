# Does a mismatch predict abandoning five?

31 December 2026 · @ivan-magda with OpenAI Codex · exploratory

Closest is [T-3883](../../theories/failed/visible-five.md) on exactly the same seven Dominica encounters below (eight tied comparisons for switches **to** five), but if disagreement predicts disruption beyond local repertoire, B should leave five more often after an unlike A than a five in the same section, even when A has already passed five.

[Guide](../../theories/current/coda-choice-summary.md). [T-1801](../../theories/current/keep-five.md) holds A at five and tests ending shape. [T-3148](../../theories/current/sixth-after-six.md) waits for B's fifth click. Here B can also shorten. [#5236](https://github.com/DenisSergeevitch/whales2human/pull/5236) and [#5237](https://github.com/DenisSergeevitch/whales2human/pull/5237) constrain swaps on disagreements. Here we need agreements as controls. Seen published summaries, parent code and hashes, no own scores. No training, reservation or absence claim. This audit can tell whether a pooled difference persists locally and depends on potentially unfinished prefixes. No progress check or power claim. Checked #1062 and open work.

## Reconstruct

Use only the first two [pinned files and hashes](../count-roles/plan.md#inputs-and-split), S19A retag.csv and S01 dialogues.csv for section repair only. Verify both. All marked sections on these tags, dates by tag even with partial fields. Exclude other views and treat all annotations, S06 and concurrent tags in that table as spent together. Repeated whales possible.

|Date|Tag|Suspected release seconds|
|---|---|---|
|2014-04-16|sw106a|30655|
|2014-04-24|sw114b|23390|
|2014-04-29|sw119a|33470|
|2015-03-02|sw061b|26830|
|2015-03-19|sw078a|35600|
|2015-03-26|sw085a|34260|
|2015-03-31|sw090b|32485|

Follow [T-3883 including restoration](../visible-five/plan.md), reversing its prior-count screen. Replace sw061b00 by the unique S01 REC beginning sw061b with identical decimal TsTo, fail on ambiguity. Within tag and REC sort Focal 1.0 (B) and 0.0 (pooled A) by TsTo then CSV line (header 1). Build marks from TsTo by successive Python float addition of positive ICIs through nClicks or 40 intervals, stopping at missing or nonpositive. At each listed B onset Q before release flag minus 30 seconds use only earlier marks, strictly. Require immediately preceding B row P with exactly five visible clicks, last within 30 s inclusive. Choose A with latest visible click strictly after that last P click, higher line on ties. Abstain if none or fewer than three visible on chosen A. Predict Q's final recorded nClicks differs from five, conditional on this return. Same recorder, zero offset, no travel correction. No claim of online segmentation, secure attachment, direct arrivals, hearing, independent sources or behavior before entry.

## Decision

Compare switch fractions after A other versus five. Within each section cross every other with every five, score +1 if only other switches, −1 if only five switches, zero otherwise. Average over pairs. Uniform circular rotations of the binary cue in Q order within section including identity give zero mean by symmetry of marginal totals. Report date counts and leave-one-date-out range, no independent pair inference. Separately repeat matching (1) restricting other to six or more (a shorter prefix could still reach five), (2) requiring Q onsets within 60 s per T-3883, (3) requiring the B row immediately before P also have exactly five marks visible strictly before P in the same section, no gap limit. Require positive primary, all primary date deletions and each challenge pooled. Any nonpositive fails, otherwise missing contrasts inconclusive. No biological threshold. Two otherwise eligible returns after six and five ending at four and five give +1, both ending at five tie. Check with independent prefix search and cross products. Next need localized callers and matched prior runs on fresh dates.

Run python3 -I experiments/leave-five/score.py DATA [--cases] with both files in DATA. Cases list P,A,Q lines and outcomes including misses.

## 31 December, after primary scoring

All three challenges reversed. Since [T-4592](../s19a-rows/README.md) reports doubled clicks and joined rows, also remove any scored return whose selected P, A or Q line occurs in its 76-row list, without replacing calls or changing histories. Recompute contrasts as a post hoc sensitivity only. This uses outcome-side information and cannot change the planned decision.
