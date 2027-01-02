# T-3216 · Can we observe the pair returning in order after a third role enters?

**The annotations supply zero clean disagreements.** On the two strict pair returns, both rules predicted A→B and both were right. The test required at least ten disagreements on three dates. Both returns came from 2 March. The ordering question stays open.

26 December 2026 · @SeiOkami with OpenAI Codex · [#3216](https://github.com/DenisSergeevitch/whales2human/pull/3216) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/c324d0a7a6d08da08deefa6874b3bbc2d8829560/experiments/recheck-s01-pair-order-restoration/plan.md)

The scorer reconstructed the 188 original T-51 cases for predicting the next role, including the 77 where a third role C entered after A and B. It then compared two forecasts issued at C's last marked click. One repeats A→B. The other orders A and B by their expected next starts using each role's own recent pace. The strict outcome is the order of the immediate next two starts within eight seconds when both are cleanly marked and belong to A and B. [T02](shared-rhythm.md#when-both-voices-return) · [T-51](../failed/thirdvoice.md) · [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047) · [#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)

| Date | Outside entries | Forecasts issued | Strict two-mark outcomes | Strict A→B or B→A | Resolved clock disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-24 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 67 | 27 | 8 | 2 | 0 |
| 2015-03-19 | 8 | 2 | 0 | 0 | 0 |
| 2015-03-26 | 1 | 1 | 0 | 0 | 0 |
| 2015-03-31 | 1 | 0 | 0 | 0 | 0 |
| **Total** | **77** | **30** | **8** | **2** | **0** |

One anchor failed the conversation scope and 46 failed the competing start or shared-click screen. No further anchor failed the prefix-copy screen. Of the 30 issued forecasts, 16 lacked a nonoverlapping follow-up, four had ties or competing clicks, one reached a boundary and one had too few marks within eight seconds. Of eight strict outcomes, two had both previous roles, four had one and two had neither. The personal clock favored A→B 24 times and B→A three times, with insufficient history on three issues. In the three forecast disagreements, two follow-ups failed the overlap screen and the third contained two outside marks. Neither the equal-date gain nor any leave-one-date-out gain is defined. The two unscorable disagreements allow a paired gain from −100 to +100 percentage points under unrestricted assignment to the two orders.

The preplanned looser screen, which allows overlapping calls and checks contested marks at onsets only, yielded 12 pair orders on 2 March (eight A→B and four B→A). Where both rules gave an order it scored seven of 11 for order restoration and eight of 11 for the personal clock. The one disagreement was B→A with overlap. The bracketed conversation crosswalk added one forecast and no strict pair returns. Nonoverlapping forecast windows left 22 issues, one strict pair return and zero resolved clock disagreements. These checks identify barriers in the annotations on this sample. Continuous recording with separately identified callers is needed to score a new comparison.

## Replay

Use the two files pinned in the plan. Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and DSWP supplied the timing and local labels. Assayag, Gero, Paradise and Diamant with DSWP supplied the overlapping annotations used only to align conversation boundaries. The same seven dates were used in T-51. The CSVs contain retrospective local labels, and an empty window or an unobservable pairing cannot establish silence. Direct paths, reception and the identities of the apparent sources remain unverified. [S01](../../SOURCES.md#s01-dominica-dialogues) · [S19A](../../SOURCES.md#s19a-retagged-deployment)

Run from the repository root with Python 3.11+ and the supplied CSVs outside the worktree. Use a private destination for the optional detailed file. It contains all parent anchors, decisions, exclusions and misses by source line, plus the date and REC summaries.

```sh
python -I -B experiments/recheck-s01-pair-order-restoration/score.py DIALOGUES.csv RETAG.csv --details PRIVATE/details.json
python -I -B experiments/recheck-s01-pair-order-restoration/check.py DIALOGUES.csv RETAG.csv --score-details PRIVATE/details.json
```

The scorer uses integer nanoseconds and indexed click ranges. The checker independently reconstructs the same anchors and outcomes with decimal seconds and direct scans, then reconciles every locator, prediction, refusal, outcome and summary across the strict, bracketed and disjoint analyses. It also recomputes decisions after removing all clicks later than the decision time. Expect `PASS: 188 parent scores, 77 outside entries, 0 primary disagreements`.

## Does the third role immediately repeat?

[Follow-up #4694](https://github.com/DenisSergeevitch/whales2human/pull/4694) compares the first clean follow-up after ABC and ABA. Its Brier loss rose from 0.146173 to 0.146331 when the model learned that the anchor was a third role. Two eligible date folds and nine resolved entries fell below the frozen support rule. The comparison remains unresolved. [Report and replay](../../experiments/s01-third-entrant-repeat/README.md)
