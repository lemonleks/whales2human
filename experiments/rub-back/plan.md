# Plan: when one dolphin rubs another, does the other rub back?

Written 25 December 2026, before any score. Owner @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code.

## Question

Dolphin A touches or rubs dolphin B. Is the next touch between these two given by B more often than the habits of the two foretell?

This is the project's question (does one animal's act tell what the other does next?) in another toothed whale. In the wild dolphin film used here the giver, the receiver and the next act are all named. I know of no open sperm whale table of touch that offers this.

## What is known

- [Sakai et al. 2006](https://doi.org/10.1111/j.1748-7692.2006.00082.x): bottlenose dolphins off Japan "often switched their roles" between rubs of one bout.
- [Paulos, Dudzinski and Kuczaj 2008](https://doi.org/10.1007/s10164-007-0047-y): seven cases of returned touch in spotted dolphins, 31.3% of the social interactions looked at.
- [Dudzinski and Ribic 2017](https://doi.org/10.12966/abc.03.02.2017): 195 of 1,391 fin contacts of captive bottlenose dolphins were returned at once.
- [Danaher-Garcia et al. 2022](https://doi.org/10.1098/rsos.211963), the paper behind this table: who touches whom by age, sex and home group. It does not ask about order.

I read the first two only as abstract or excerpts. None of the texts I could read sets the share of returned touches against chance. That comparison is new here. In this project nobody has used the table or asked about touch (LOG.md, SOURCES.md, theories, open PRs searched on 25 December).

## Data

Danaher-Garcia, Melillo-Sweeting and Dudzinski 2022, *Sighting data and tactile events logged from mixed-group underwater interactions*, [doi 10.5061/dryad.612jm644s](https://doi.org/10.5061/dryad.612jm644s), copy at [Zenodo 6003010](https://zenodo.org/records/6003010), CC0. File `DCP_intergroupTactileEvents_mixedSightings_2013-2018.xlsx`, SHA-256 `82d7f786bba316eb69ad0ff093715566305796ed2634abeef9a19ea9e59aa0da`.

A later deposit ([10.5061/dryad.xwdbrv1g4](https://doi.org/10.5061/dryad.xwdbrv1g4), July 2022) holds only 394 of the 1,035 touches, and never more than two of one pair in one clip. **It cannot answer this question.** When a clip holds only two touches of a pair, one each way, the next touch is the other's in either order.

| Counted before the score | |
| --- | ---: |
| Touches, clips, dates | 1,035, 99, 42 |
| Giver and receiver both known by name (2014 to 2016 only) | 321 on 27 dates |
| Same, 2017 and 2018: no giver was written down | 0 of 529 |
| Unbroken runs of one pair (two touches or more) | 58, 49 pairs, 17 dates |
| Steps from one touch to the next in these runs | 120 |
| of them up to 60 s (scored) | 97 |
| up to 10 s / 10 to 60 s | 50 / 47 |
| Runs with three or more touches | 24, 21 pairs, 14 dates |

**Already seen.** I did not compare a giver with the next one. But I know four things that touch the answer:

- the first five rows of the July file, in which one pair touched both ways;
- that 29 pairs in one clip have two touches in the July file. If that file keeps one row a direction, these pairs touched both ways;
- the paper's sentence that some males initiated more contacts than others;
- overall shares of friendly and unfriendly responses, from the scout who found the table.

None gives the order of touches inside a run, which is what the test uses.

## Rules

1. Names are trimmed and put in capitals. A dolphin is named if its label starts with SF or WSR.
2. A touch has a **known giver** if `INI ID` and `rec ID` are both named and differ. INI is the dolphin that "moves its body in a way as to cause contact".
3. Any other row whose two `Dolphin ID` columns are both named and differ is a touch of that pair with an **unknown giver**.
4. Time: to the end of 2016 the clock was typed as hours:minutes and means minutes:seconds, so seconds = value × 1,440, rounded. From 2017 the cells hold seconds.
5. A **run** is a row of touches with known giver by one pair in one clip on one date, in order of time. It ends at a touch of the same pair with unknown giver (at the same second or between), and where two touches have the same second. Runs of one touch are dropped. Touches with third dolphins do not end a run.
6. A **step** is a touch and the next one in its run. It is scored if they are at most 60 s apart. The first touch of a run is never scored, because filming may have begun because of it.
7. **Seen:** steps where the giver changes. **Expected:** the mean over all orders of the same givers inside the same run, times kept. This holds each dolphin's share in that run fixed, so "one is always the giver" cannot make an excess. The p value is exact.

A run in which only one dolphin gives, and a run of two touches, add nothing for or against.

## Explanations and what they predict

| Explanation | Changes of giver |
| --- | --- |
| The touched dolphin answers, or the two take turns | more than expected |
| Each has its own habit (rank, age, sex), no link | as expected |
| One goes on for a while, or the habit drifts | fewer than expected |
| Coder writes quick repeats by one dolphin as one touch, or enters one contact twice, once each way | more than expected, at short gaps only |

## Decision

- **Rubs back:** p (more) ≤ .025, and still ≤ .10 without the date that adds most, and p (more) ≤ .10 on the steps of 10 to 60 s alone. The last line is there for the coder.
- **Goes on:** p (fewer) ≤ .025, and still ≤ .10 without the date that adds most.
- **Undecided:** anything else. Then I state which strength of answering is excluded: one that would give an excess as low as ours in fewer than 5% of made-up worlds.

## Can the rule work? Made-up givers on the real times

1,000 worlds a row ([plan-output.txt](plan-output.txt)). "Rubs back 50%" means that in half of the steps up to 60 s the touched dolphin gives the next touch, and otherwise habit decides.

| World | Says "rubs back" | Says "goes on" |
| --- | ---: | ---: |
| No link, four kinds of habit | 0.3 to 0.9% | 0.9 to 3.4% |
| No link, quick repeats up to 5 s written once | 2.3% | 0 |
| No link, quick repeats up to 10 s written once | 0.6% | 0 |
| No link, every touch within 3 s is a double entry | 1.6% | 0 |
| Rubs back 30% | 35% | 0 |
| Rubs back 40% | 63% | 0 |
| **Rubs back 50%** | **83%** | 0 |
| Rubs back 70% | 99% | 0 |
| Rubs back 50%, but only within 10 s | 2% | 0 |
| Goes on 30% / 50% | 0 | 17 / 36% |

So a habit of answering every second time would usually be seen. A weak one would be missed, and an answer that always comes within 10 s would end as undecided, because logging could make the same. The scout's stop rule was fewer than 25 such groups; there are 26 pairs in a clip and 24 unbroken runs. I go on because the power was measured. An earlier guard (steps of 10 to 60 s merely above expectation) let the first planted logging fault through in 27% of worlds and was replaced before this plan.

## Also shown, without a vote

Steps by gap (up to 10 s, 10 to 60 s, longer), without the date, pair and clip that add most for and against, runs of friendly touches only, excess by date, share of runs that carry any information.

**The mirror in time cannot help here.** A row of givers read backwards has the same number of changes. So the test can show that touches alternate, not that one causes the next.

## What it cannot show

- Cause. Two bodies that circle side by side may touch by turns with no answer meant.
- Why the 484 touches with unknown giver have none.
- Other groups: only sightings with dolphins of both home groups were coded, and the camera follows the action.
- Anything about sperm whales.
