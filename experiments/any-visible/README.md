# Could the returning whale have copied a different coda?

**Choosing a different call cannot rescue this copying rule.** At the first click of a new coda, a short series of clicks, we tried to predict how many clicks the series would contain. In 547 returns another voice had at least one click marked since the returning voice's previous coda. Even knowing the answer, we could pick a matching count from the available calls only **261** times. Repeating the returning voice's previous count got **449** right. Guessing five got **454**.

T-4240 · [#5570](https://github.com/DenisSergeevitch/whales2human/pull/5570) · @AlexandrYZ with OpenAI Codex · 2027-01-01 UTC · [Frozen plan](plan.md) at aa8cbe5018 · [Coda choice guide](../../theories/current/coda-choice-summary.md)

## What could have been copied?

We recovered [#3378](../../theories/failed/count-at-entry.md)'s 991 recorded returns on seven already studied Dominica dates. B is the returning label. A pools the other labels on that recorder. For each A row with a click in the gap, count its clicks up to but strictly before B starts, including earlier clicks in that row. Group three or fewer and eight or more into two tail classes. [#4240](../../theories/failed/copy-weight.md) used the latest row. We allow a different choice on every return. Of 547 cued returns, 158 had multiple rows and just 105 offered different classes. Choosing perfectly recovered 65 of the latest rule's 351 misses.

Two examples survived every screen on 2 March 2015 (S19A lines, header 1).

* At B line 205 the latest A row 204 had reached four. Row 203 offered the correct five, also B's previous class. This is the example from #3378.
* At B line 38 all three candidates, lines 35–37, offered four. B reached the eight-or-more class. Even choosing with hindsight missed.

## Give the other calls every advantage

The baseline puts half its probability on B's last visible class and half on B's smoothed class frequencies in the preceding minute of this section. On cued returns move a common fraction w to a copy. On the remaining 444 keep history alone. Gains in bits measure the improvement in log probability of the actual answer, averaged within each date then equally over dates. A gain of zero ties history.

| Choice | Hits / 547 | Gain at 10% | Best w | Best gain per return |
|---|---:|---:|---:|---:|
| Latest visible count | 196 | −.017202 | 0 | 0 |
| Any visible row, given the answer | 261 | −.005871 | .013718 | +.000286 |
| Five whenever cued | 454 | +.029299 | .456536 | +.065477 |
| Even an earlier count within a row, given the answer | 290 | +.011426 | .112684 | +.011523 |

For a true class with baseline probability p, the best possible probability after copying is (1−w)p + wh. Here h is one if any offered class matches and zero otherwise. Even splitting the copy across rows cannot exceed h. The mean log gain is concave in w, so its derivative gives the maximum. These are in-sample ceilings. Even the best row choice falls short of +.02 and loses to simply boosting five at 10%. The five rule still uses the presence of a cue. It cannot isolate the effect of cue presence.

Moving whole sets of counts between cued returns in the same section with the same prior B class gave −.005645 bits at 10%, compared with −.005871 in recorded order. 442 returns could see a different set. This keeps local frequencies and gives the rearrangement the same hindsight advantage. It cannot control for every change in the encounter.

| Date | Returns | Cued | Different classes offered | Latest hits | Any hits | Five hits | Best any gain without date |
|---|---:|---:|---:|---:|---:|---:|---:|
|2014-04-16|73|34|7|5|6|14|.001685|
|2014-04-24|23|13|0|12|12|12|0|
|2014-04-29|98|10|3|5|7|9|.000030|
|2015-03-02|376|260|63|56|93|209|.001558|
|2015-03-19|88|50|11|19|26|42|.000011|
|2015-03-26|176|106|11|59|68|96|.000482|
|2015-03-31|157|74|10|40|49|72|.000184|

## What changes the conclusion?

[All scores and date omissions](result.txt). Of 2,992 annotated rows in 153 sections, 1,116 were B. We excluded 109 first starts and 16 gaps over 30 seconds. No ties or missing listed outcomes. The date omissions above are sensitivity checks. The same animals can recur. We have no independent test set or population interval.

We then applied [#5064's retrospective checks](../unfinished-count/plan.md) to B's history, target and **every** eligible A row. In order, 225 returns failed the single-tag requirement, 22 the attachment cutoff, 97 the cross-tag link screen, 97 the repair screen, one the interval screen and 240 the acoustic screen. That left 309 returns with 167 cued across five dates, none on 29 April or 31 March. The best row rule scored 87 hits and zero optimized gain versus 138 hits and +.041477 for five. Dropping any one remaining date left the row ceiling below .005.

**Allowing earlier counts within a row makes the result less stable.** On the full table the relaxed ceiling stayed below .02 even without 2 March (.019723). On guarded returns it reached .022665, still below five. Removing 2 March as well let it beat five (.044870 vs .026880). These are choices made with the answer. They leave open a selective rule based on intermediate clicks.

**After scoring**, we let the rule skip the most costly misses, keeping the baseline on those returns. Even this required **83 skips** to reach +.02 and **189** to beat optimized five, out of 547. On guarded returns the minima were 14 and 31 of 167. [Reason and decision before counting skips](skips.md) · [Boundary values](skips.txt). [#4912](../../theories/failed/count-window.md) instead allowed a common timing window to skip some returns and take an earlier mark.

## Scope and reproduction

These results concern recorded count classes given a start. Multiple views, loudness-based roles, tag release, echoes, merged rows and missing annotations can distort them. Even the guarded data lack independent localization and verified arrival times. There is no estimate of hearing, causation or how often a whale responds. Test selective copying on fresh dates with distinct localized callers, continuous coverage and varied counts. Freeze when to skip and what counts as a complete call using only the receiver's history before the return.

Dominica Sperm Whale Project fieldwork and annotations. [S19A](../../SOURCES.md#s19a-retagged-deployment) by [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665) supplies the calls. [S01](../../SOURCES.md#s01-dominica-dialogues) by [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8), Project CETI and DSWP, supplies section names and two fault locators. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev supply screens. We reuse @ivan-magda's pinned #5064 loader and trial construction. Separate table licences unclear. Keep the inputs outside Git.

From the repository root, Python 3.12 standard library. Set DATA to an existing directory outside the repository. No manual case decisions.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$DATA/retag.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$DATA/dialogues.csv"
cp experiments/s19a-rows/rows.csv "$DATA/rows.csv"
python3 -IB experiments/any-visible/score.py "$DATA"
python3 -IB experiments/any-visible/score.py "$DATA" --skips
python3 -IB experiments/any-visible/check.py "$DATA"
```

Expect the linked outputs. Add `--cases` to the first Python command for tag, previous and target lines, prior and target classes, baseline probability, first exclusion reason, candidate lines and classes in last-mark order, and hit bits for latest, any, five and relaxed. A dash means no cue. The first flow line in the summary uses only the latest A from #5064. The next line applies the full screen. [Independent check](check.txt) rebuilds the decisions from both tables with a chronological sweep and maximizes by direct search. It agrees on all 991 cases, both panels' maxima and all four skip boundaries.
