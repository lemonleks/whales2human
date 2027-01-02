# Could a better choice of partner call rescue copying?

2027-01-01 UTC · T-4240 follow-up · @AlexandrYZ with OpenAI Codex · exploratory bound

Closest is [#3378](../../theories/failed/count-at-entry.md) on the same 991 recorded returns across the seven Dominica dates below, where copying the latest visible count at 10% cost .017202 bits per return. **If choosing the wrong outside call explains the miss, selecting the right row separately at every return, even with the answers, must be able to reach +.02 bits and beat favouring five.**

[#4240](../../theories/failed/copy-weight.md) varied the weight on the latest row. [#4912](../../theories/failed/count-window.md) varied a common time window and could skip returns or use an earlier mark in a row. Here row selection is unrestricted but use the whole visible prefix and copy whenever possible. [#5064](../../theories/failed/unfinished-count.md) estimated future endings. We copy only visible classes. See the [choice guide](../../theories/current/coda-choice-summary.md). Published results and examples were known. Checked LOG, SOURCES, 278 open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) including requests. No new reservation or outreach.

## Data and clock

Use [#5064 inputs and rules](../unfinished-count/plan.md) at 25d66829f3. Verify SHA-256 before scoring. Dominica Sperm Whale Project fieldwork, original annotations and Project CETI curation. Table permissions unclear, link only.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag, Gero, Paradise and Diamant, aab40e2, retag.csv 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
* [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al., 7228c8e, dialogues.csv 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
* [S3092L](../../SOURCES.md#s3092l-cross-tag-links) @lemonleks, tools/coda-pairs.csv 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
* [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) @sergey-nechaev, experiments/s19a-rows/rows.csv cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494.

All marked sections of each sw tag. Group by tag date, including all S01, S06 and reannotated views. No partial dates, training, holdout or unused encounters. Repeated individuals possible. Last column gives the guarded view and stop in tag seconds copied from #5064.

| Development date | Tags | Guard |
|---|---|---|
|2014-04-16|106a 106b|106a 30625|
|2014-04-24|114a 114b|114b 23360|
|2014-04-29|119a 119b|119a 33440|
|2015-03-02|061b|061b 26800|
|2015-03-19|078a 078b 078c|078a 35570|
|2015-03-26|085a|085a 34230|
|2015-03-31|090a 090b|090b 32455|

B is the Focal 1.0 label, A pools 0.0 on the same recorder. Labels and row boundaries are retrospective. No independent identities, verified attachment, direct paths, propagation, sample precision, filtering delay, masking or drift bounds. No inference about hearing, order at B, movement or silence. No alignment, wall time, Whale number, IPI or notebook. Use tag seconds even on 078c with a known skip (excluded by guard). The main calculation preserves disputed views solely to bound the published annotation task.

## Fixed rules

1. Header line 1. Replace sw061b00 REC with the unique sw061b REC in S01 at identical decimal TsTo. Sort each tag and section by TsTo then line. Reconstruct marks from decimal TsTo by adding consecutive positive ICIs up to min(nClicks−1,40), stopping at a blank or nonpositive value. Clip all counts to 3 through 8. Stop on tied B starts.
2. At B's first click t of row Q predict its final listed class, conditional on this recorded start. Require a previous B row P and at most 30 s since its last mark L strictly before t. For each B row starting in [t−60,t) count marks strictly before t. Require nonempty history. Baseline p puts half on the last such class and half on add-one class frequencies (denominator history size + 6).
3. Take **every** A row with a mark strictly between L and t. Each offers one class from all its marks strictly before t, even before L. Latest uses the greatest last visible time then greatest line. Check against deletion of future marks with insertions at t. Require 991 returns, 547 cued, 196 latest hits and −.017202 bits at 10% (six places) or investigate. Report counts of multiple rows, differing classes, hits for latest, any, repeat B and five among cued, and individual misses locally.
4. Keep p without a cue. Else blend 1−w of p with w on the chosen class. For the observed class y, gain is log2(1+w(h/p(y)−1)), h=1 on a hit and 0 otherwise. Average over all returns within date then equally over dates. The upper bound uses h=1 whenever y is offered, even if no real rule knows which row to choose. This also bounds any mixture over offered classes. Compare latest, any, and always five on identical opportunities at w=.1 and each at its own best common w in [0,1]. Maximize the concave mean by derivative bisection (60 steps, zero for nonpositive initial derivative, one if all cued hit). Hindsight only. Independently rebuild sets from source and maximize by direct function search. Test a synthetic rescue, agreement and unavoidable miss.
5. Rotate whole sets over cued returns in time order within tag, section and previous B class. Average gain at .1 over all circular shifts including zero within each cell, keeping targets and history fixed. Count returns with distinct sets available. This allows shared context and the same hindsight advantage. Also relax the bound by allowing **any** intermediate count at any A mark in (L,t), including a count superseded before t. Still require a copy on every cued return.
6. Reoptimize after omitting each date. Separately repeat on guarded returns following [#5064](../unfinished-count/score.py), extending checks to **all** offering A rows, Q, P and all B history rows. Reject the return at the first applicable reason across rows, without replacement. Wrong guard tag, last reconstructed mark ≥ stop, either side of any S19A link including partial, repair list, count incomplete or gap <.015 s, then acoustic ambiguity. The last includes either side of any cross-role mark within .001 s inclusive on the same tag, S19A lines 901–904 and sw061b onsets of S01 lines 52 and 129. Report unsupported dates and average represented dates only.

## What could this study detect?

A ceiling below .02 bits ([parent threshold](../count-at-entry/plan.md)) or no higher than optimized five rules out rescue by row selection alone on these tables. Otherwise it remains possible, never demonstrated. Treat gaps within .000001 bits of a boundary as unresolved. Require the same decision under omissions and guard to call it stable. Report the relaxed result separately. This finite audit can settle impossibility without estimating population power. It cannot exclude a listener effect or earn a progress check. A biological test needs continuous new encounters, localized arrivals and verified prefix assignments with different candidate counts.

From the root with Python 3.12 and the two external files in DATA, copy experiments/s19a-rows/rows.csv into DATA and run

```sh
python3 -IB experiments/any-visible/score.py DATA
python3 -IB experiments/any-visible/check.py DATA
```

Add --cases to the first command for line decisions and misses.
