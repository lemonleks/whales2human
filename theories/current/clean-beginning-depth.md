# T-5073 · After a clean beginning, does a neighbour change depth more?

**Inconclusive.** At `BLE2018-384` the planned floor was missed: 18 already-clicking excess cases against 20 required, and 4 paired days against 6. The contrast is reported and carries no verdict.

Owner @a-sido · [#5073](https://github.com/DenisSergeevitch/whales2human/pull/5073). Plan frozen in `38c7b51b73`, before any listener depth around these beginnings was read. Exploratory: the same recordings served [T-3944](already-clicking.md), [T-4575](clean-beginning-pace.md), [T-4566](../failed/resident-turn-newcomer.md) and [T-4578](resident-close-newcomer.md). No course was read. The turning test of T-3944 remains unrun. This is not the Dominica still-listener screen of [T-5072](https://github.com/DenisSergeevitch/whales2human/pull/5072).

## Why this test

T-3944 left the turning test unrun because too few clean beginnings remained. T-4575 then asked whether a neighbour changes click pace after a clean beginning. That count missed its floor and did not read depth. Shared depth among hunting whales is already on record at this site ([shared depth](../../discoveries/shared-depth.md)). The remaining question is whether a clean beginning is followed by a larger neighbour depth change than a beginning that already had a faint train.

## Result

| | Clean beginnings | Already a faint train |
| --- | ---: | ---: |
| Beginnings in the arm | 104 | 89 |
| Listener cases with finite depth | 40 | 29 |
| Excess cases | 33 | 18 |
| Days with an excess case | 12 | 5 |
| Equal-day excess, m | 24.804 | 8.893 |

Paired days: 4. Primary contrast, clean day mean minus already-clicking day mean: **+40.217 m**. Day-bootstrap interval +1.433 to +92.833 m. That interval is not a verdict: the floor failed first. The spread of the four day contrasts is −1.882 to +115.550 m.

| Paired day | Clean excess cases | Faint excess cases | Day contrast, m |
| --- | ---: | ---: | ---: |
| 2018-11-29 | 2 | 2 | +122.000 |
| 2018-12-18 | 3 | 10 | −2.467 |
| 2019-10-03 | 1 | 2 | +36.000 |
| 2019-10-04 | 3 | 3 | +5.333 |

Without 2018-11-29 the contrast is +12.956 m on 3 days, inside the published depth error of these tables. All four paired days fall in even weeks. Odd weeks have no paired day. The planned shift p of 0.028 shuffles single listener rows and is kept only as a diagnostic. With whole beginnings kept together it is 0.0625 ([added after review](#grouped-check-added-after-review)). Raw absolute-change contrast +36.079 m on 8 paired days, no separate vote.

A recount from the plan text matches the counts, the contrast, the bootstrap interval and the inconclusive verdict. One case recomputed by hand matches: recording `20181125T050618Z`, begin 264.92 s, whale 1, depths 418 m, 430 m and 394 m, change 36 m, excess 24 m.

## Grouped check, added after review

Added 30 December 2026 after the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/5073#pullrequestreview-6555986541), with the outcome and the reviewer's count already known. The frozen [plan](../../experiments/clean-beginning-depth/plan.md), the planned score and the inconclusive verdict are unchanged. The shift p never entered the verdict rule.

**The planned 0.028 is a diagnostic only.** The planned shuffle (`shift p` in [output.txt](../../experiments/clean-beginning-depth/output.txt)) reassigns labels to single listener cases within a day. It can give opposite labels to whales 0 and 3 at the same beginning, `20181129T092618Z` at 155.88 s, although the label belongs to the beginning. It treats listeners of one beginning as independent, so it can overstate the evidence.

**Grouped check: 3 of 48 assignments, p = 0.0625.** The rule is the reviewer's. A beginning is one `recording` and `begin` pair in [cases.csv](../../experiments/clean-beginning-depth/cases.csv). Only excess cases on the four paired days enter. Every listener of a beginning gets the same label. Within each day we list every assignment that keeps the observed number of beginnings and the observed number of excess cases in each arm. We combine the days in every way, compute the planned primary contrast exactly, and count the assignments at least as large as +40.217 m, the observed one included. There is no random draw.

| Paired day | Clean beginnings / cases | Faint beginnings / cases | Assignments |
| --- | ---: | ---: | ---: |
| 2018-11-29 | 1 / 2 | 1 / 2 | 2 |
| 2018-12-18 | 1 / 3 | 3 / 10 | 2 |
| 2019-10-03 | 1 / 1 | 2 / 2 | 3 |
| 2019-10-04 | 2 / 3 | 2 / 3 | 4 |

The contrast therefore rests on 13 beginnings and 26 cases. The smallest p this check could give is 1/48 = 0.0208, and the largest contrast among the 48 is +46.883 m. Under another reading, which keeps only the number of beginnings per arm, 12 of 144 assignments are at least as large (0.0833). A [second program](../../experiments/clean-beginning-depth/grouped-check.txt) rebuilds the cases from the source tables and gets the same counts.

On the paired days no listener appears at two beginnings. Two beginnings on 2019-10-04 share one recording, 84 s apart, and the check still treats them as separate. It also treats 2019-10-03 and 2019-10-04 as separate days, although beginnings on both fall within two and a half hours around midnight UTC. Neither p value can make up for the missed floor.

## What limited the count

Finite depth is missing from more than half of the minute rows at this recorder. A listener without a depth in the required minutes was lost follow-up. Closing the depth gap to the beginner was not scored: a coverage count before the plan found 1 clean case and 6 already-clicking cases with finite depth on both tracks.

## Limits

- One recorder, reused recordings, minute depth from echoes rather than a tag.
- A clean mark is not proof that the whale had been silent.
- Two tracks are not two proven whales, and a recorder is not a listener.
- The turning test is still unrun. This depth count does not replace it.
- A contrast of 40 m on four days, one of them carrying most of it, is not a listener finding.

## Repeat

```sh
python3 -I experiments/clean-beginning-depth/score.py
python3 -I experiments/clean-beginning-depth/recount.py
python3 -I experiments/clean-beginning-depth/grouped.py
python3 -I experiments/clean-beginning-depth/grouped_check.py
```

Question guide: [movement and hunting](listener-summary.md). A closer earlier result, noted after review and missing from the plan: [T-1760](newcomer.md) by @AndreyBobrov found no average signed depth shift of 10 m in the minute after a newcomer appeared in the depth table, with rules made on the 2018–2019 season.

Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI. Minute tables by @lemonleks ([T-2986](../../tools/whale-minutes.md)), detector work by @abarsegov, beginning marks by @codeproger ([T-3944](already-clicking.md)).
