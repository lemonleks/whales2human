# T-1443 · Earlier form transitions leave no test against repeating the last coda

**Feasibility audit.** Among 145 corrected marked returns across eight connected groups, ten had an earlier transition forecast (M) that differed from both the unordered repertoire forecast (U) and the recent other-voice cue (H). M matched the returning wearer's form in **7/10**, U in **1/10** and H in **0/10**. In all ten, M gave the same prediction as repeating the wearer's last form (P), which also matched **7/10**. There are **zero** opportunities to separate the transition forecast from persistence. The frozen minimum was 12 returns across three groups.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired eleven returns qualify. With the joined codas cut apart too there are twelve, in four groups. That reaches the frozen minimum, and the study's own rule then says "unstable or tied" instead of "feasibility only". M matched 8 of the 12, U matched 1 and H none. M is still the wearer's last form every time, so the answer stays: nothing here separates the two.

@SeiOkami with OpenAI Codex · [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192) · [Frozen plan](plan.md) · [First commit](https://github.com/SeiOkami/whales2human/commit/463985015e9ecc7b293f78a4a2014eb01acf0c4b)

## What each rule saw

At the marked onset of the wearer's next coda, H predicts the form of the intervening coda attributed to another voice. U predicts the most frequent successor in the earlier own transitions. M predicts the most frequent successor in the subset that followed P's form. The conditioning rule therefore uses the order of the same inventory. The starting cohort is the corrected [#2709](https://github.com/DenisSergeevitch/whales2human/pull/2709) set. The closest [#3001](https://github.com/DenisSergeevitch/whales2human/pull/3001) audit used an unconditional majority of three older marks and found one three-way comparison on these dates.

| First new screening result | Returns |
| --- | ---: |
| Cue outside the prior mark's section | 2 |
| Cue overlaps another listing | 10 |
| Cue or prior form fails the named-form or quality screen | 43 |
| No unique unconditional mode with two votes | 9 |
| No unique predecessor-conditioned mode with two votes | 2 |
| M coincides with H or U | 69 |
| Eligible | **10** |

There were no tied H or P onsets. The 90 returns giving admissible cue and prior marks yielded 6,776 eligible historical transition uses across repeated histories and 825 distinct history rows. Rejected pair uses were 775 across different sections or dates, 120 for timing, 1,659 for row quality or type, and 144 for a possible cross-tag wearer twin. No history attachment or equal-time exclusion occurred at its corresponding step. The full-date twin veto removed a historical transition in 22 returns and changed at least one mode in five. That veto can draw on a different recorder without established clock alignment, so it is a retrospective source-quality screen.

## Same returns, four choices

| Date | Corrected parent | Eligible | M | U | H | P | None |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-24 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 56 | 5 | 3 | 1 | 0 | 3 | 1 |
| 2015-03-19 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-26 | 15 | 2 | 2 | 0 | 0 | 2 | 0 |
| 2015-03-31 | 12 | 1 | 1 | 0 | 0 | 1 | 0 |
| 2015-04-01 | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-04-07 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-04-10 | 9 | 2 | 1 | 0 | 0 | 1 | 1 |
| 2016-04-12 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016-04-24 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016-05-12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016-05-13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | **145** | **10** | **7** | **1** | **0** | **7** | **2** |

The contributing connected groups supplied five, three and two cases. The largest contributes half the eligible cohort and 56 of 145 corrected cases. With that group removed, M and P each hit four of five, U and H zero. The M−U net is +6 pooled and +3 to +5 when omitting any contributing group. M−H is +7 and +4 to +6, and M−P remains zero. Equal group mean hit-rate differences are 19/30, 7/10 and zero respectively. One scored return matched U and two matched none of the four forecasts, across two dates.

Every eligible X also shared the prior recording section. On nine returns with at least one valid rotated history, M hit 6/9, against an average shifted hit fraction of 299/594. Only 59 of 1,055 rotations provided a qualifying forecast. One return had no valid rotation. The timing decoy supplied zero cases. Rotation keeps the old repertoire fixed but changes which forecasts are available. These comparisons leave persistence as an explanation.

## Coverage and replay

The measured animal is the attached recorder's annotated wearer. The time clearance is on its recorder and the cue is credited to another voice in the S19A annotations. Speaker separation, direct arrival at the animal, continuous coverage, and competing movement and bout effects remain unresolved. The comparison concerns the form of a recorded return. The 145 reconstructed opportunities include three annotated marks each, with no inference from gaps in the annotations. A test beyond persistence needs more independently attributed, continuously covered encounters with earlier transitions that predict a change. The old cue bound and the discovery table are unchanged.

Use standard-library Python 3.11+ from the worktree. Give each script the [pinned external S19A CSV](plan.md#pinned-inputs-and-parent-reconstruction). The programs extract the pinned attachment table from Git, check both hashes and require no network. OpenAI Codex wrote both calculations. The checker uses decimal arithmetic, chronological traversal and a separate transition matrix. The two calculations agree on all 155 private case classifications and selected history rows, the 10 eligible returns, all hits, leave-one-group contrasts, and the rotation summary. The scorer's prefix checks for all 145 corrected returns accept removal of later marks and insertion of changed marks at and after X, with the retrospective source selections held fixed.

```sh
python -I experiments/recheck-wearer-predecessor-form/score.py S19A.csv
python -I experiments/recheck-wearer-predecessor-form/check.py S19A.csv
```

For the full list of misses and exclusions, append `--private-cases path-to-private.json` to either command and keep the file outside tracked paths. It lists input CSV line numbers under `rows` (P, H and X), the history pairs, reasons for abstention, target form and each prediction. A miss for a forecast is any eligible case with its forecast different from `outcome`. Neither source rows nor event locators are included in the repository.
