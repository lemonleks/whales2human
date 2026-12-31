# T-3479 · Two codas at once, checked against a second tag of the same day

T-3479 · [#3479](https://github.com/DenisSergeevitch/whales2human/pull/3479) · @aklto with Claude Code (Claude Opus 5.5; corrections with Claude Opus 5.6) · 26 December 2026 · exploratory, reused recordings · Stage 1 Hear, check settled: **not passed** · [corrected after a second review](#corrected-26-december-2026)

[Plan](../../experiments/hear-overlap-crossview/plan.md) (first commit of the branch) · [Program](../../experiments/hear-overlap-crossview/run.py) · [Independent recount](../../experiments/hear-overlap-crossview/check.py) · [Output](../../experiments/hear-overlap-crossview/out/results.txt) · [Rows judged again](../../experiments/hear-overlap-crossview/out/rejudge.txt) · [Replay](../../experiments/README.md#two-codas-at-once-on-two-tags)

**Part of this was asked before.** [T-658](../failed/row-splice.md)
(@weals-theater) used the same S19A table, the same 3,919 complete rows and,
among its ten same-day tag pairs, the six used here. It asked whether one coda
becomes two rows on another tag. It placed 849 rows of four clicks or more
(799 on the five dates used here, 50 in May 2018). Of these, 668 have one
whole counterpart, none is two complete rows, and 25 need parts of two rows.
In 19 of those 25 one of the two rows gives a single click.
[T-1512](covered-calls.md) (@boris-timofeenko) asked whether overlapping calls
are dropped on the other tag. All 15 overlaps it could test were listed, each
seen from both tags (30 of 30 views), on three of these dates. It limits this to
exchanges of close whales that were annotated on both tags.
So the first question below is a re-check. New here are the comparison of
overlapping with isolated codas, the rows T-658 could not place, and the score
of a tracker against a gap threshold.

**The planned test is uninformative.** Too few overlaps were confirmed by both
tags on the held dates: 13 clusters on 2 dates, where the plan needed 20 on 3.
The 13 are tag views of 7 distinct moments (post hoc). **The plan's fail
condition is met too:** the 95% range of the tracker's gain, −0.0560 to 0.1877,
includes 0. The plan did not say which of the two comes first. The program
puts the size gate first, and it was committed together with its output.

**On these few cases the rhythm tracker barely separated overlapping codas.**
It got 2 of the 13 held and 4 of 56 dev overlapping clusters exactly right.
The plan needed at least half. The gap threshold, which cannot split
interleaved clicks at all, is therefore not ruled out as the rival. The
splitting half of Hear is not settled.

## Overlapping and isolated codas on the other tag

Overlapping codas are more often *not the same* on the other tag than isolated
ones. How much more depends on how a split that rests on **one click** is read.
In a one-click split one row of the other view holds most of the coda's clicks
and no second row holds more than one. The planned reading counts it as a
split. Judged against the main row alone (post hoc), the coda is still not the
same in 12 of 17 held and 19 of 41 dev cases. In 28 of these 31 the main row
lacks a click.

| Not the same, of rows present on both tags | Overlapping | Isolated | Difference, 95% block range (post hoc) |
| --- | ---: | ---: | --- |
| Held, as planned | 33 of 81 (0.407) | 31 of 248 (0.125) | 0.282 [0.178, 0.373] |
| Held, double-listed clicks credited once (post hoc) | 29 of 81 (0.358) | 30 of 248 (0.121) | 0.237 [0.136, 0.328] |
| **Held, one-click splits judged again (post hoc)** | **28 of 81 (0.346)** | **31 of 248 (0.125)** | **0.221 [0.121, 0.309]** |
| Held, one-click splits left out (post hoc, too low) | 16 of 64 (0.250) | 31 of 248 (0.125) | 0.125 [−0.019, 0.237] |
| Dev, as planned | 83 of 241 (0.344) | 25 of 241 (0.104) | 0.241 [0.150, 0.347] |
| Dev, double-listed clicks credited once (post hoc) | 57 of 241 (0.237) | 25 of 241 (0.104) | 0.133 [0.056, 0.212] |
| **Dev, one-click splits judged again (post hoc)** | **61 of 241 (0.253)** | **25 of 241 (0.104)** | **0.149 [0.062, 0.226]** |
| Dev, one-click splits left out (post hoc, too low) | 42 of 200 (0.210) | 25 of 241 (0.104) | 0.106 [0.019, 0.197] |

The ranges draw ten-minute blocks on one clock per date. The held rows give 10
blocks, and only 5 of them contain overlapping rows, so the ranges are rough.
Leaving the one-click splits out removes real disagreements from the count. On
the held dates that range includes 0. It is shown as a lower variant only.

**One held date shows no clear difference.**

| Date | Overlapping, planned | Overlapping, judged again | Overlapping, left out | Isolated |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 (held) | 8 of 24 (0.333) | 8 of 24 (0.333) | 3 of 19 (0.158) | 16 of 148 (0.108) |
| 2015-03-19 (held) | 10 of 21 (0.476) | 9 of 21 (0.429) | 5 of 16 (0.312) | 11 of 28 (0.393) |
| 2015-04-01 (held) | 15 of 36 (0.417) | 11 of 36 (0.306) | 8 of 29 (0.276) | 2 of 52 (0.038) |
| 2016-05-12 (held) | none present | none present | none present | 2 of 20 (0.100) |
| 2015-03-31 (dev) | 83 of 241 (0.344) | 61 of 241 (0.253) | 42 of 200 (0.210) | 25 of 241 (0.104) |

Leaving out any one held date, the held difference in the judged-again reading
is 0.201 to 0.230. The overlapping rows are not longer (5.20 against 5.25
clicks held, 5.54 against 5.69 dev), and the difference is there for codas of
3 to 5 clicks and of 6 or more.

- **Merged:** none seen. None of the 241 dev and 81 held overlapping rows
  present on the other tag lies whole in a row that also holds two or more
  clicks of another coda.
- **Split:** two rows of the other view each hold at least two of the coda's
  clicks in 15 dev and 3 held overlapping rows, against 0 and 2 isolated. In 6
  or 7 of the 15 (one row has a 2 to 2 tie) and 1 of the 2, the foreign clicks
  are only clicks that the other view lists twice.
- **Missing a click** (planned reading, one-click splits not included): 22 dev
  and 11 held overlapping rows, against 21 and 26 isolated. The table cannot
  tell a click too faint at one tag from an annotation error.
- **Dropped:** cannot be answered from absences here. On held dates 255 of 336
  overlapping rows have no match on the other tag, against 249 of 497
  isolated; on dev 45 of 286 against 59 of 300. Around 221 of the 255 the
  other tag lists nothing within 30 s. That can be a stretch nobody annotated,
  a bout the tag missed, or one out of its hearing, and
  [T-1487](deaf-surface.md) warns that such a check is partly circular. Where
  the other tag does list something within 30 s, 3 of 244 overlapping rows are
  absent on dev, and 0 of 24 and 0 of 36 on 2014-04-29 and 2015-04-01. All 34
  others are on 2015-03-19, where 21 of 49 isolated rows are absent as well.
  T-1512 answers this only inside exchanges annotated on both tags.

## What was done

Data: the [S19A](../../SOURCES.md#s19a-retagged-deployment) table (Assayag,
Gero, Paradise and Diamant 2026; recordings by the Dominica Sperm Whale
Project). Six tag pairs logged on the same day. The dev pair is 090a/b
(2015-03-31). The held pairs are 119a/b (2014-04-29), 078a/c and 078b/c
(2015-03-19), 091a/b (2015-04-01) and 133a/b (2016-05-12). The clock offset
of each pair is the median of strict copies (same click count, every gap
within 2 ms) near their mode. Each coda is then matched to the other tag's
clicks at the best lag within ±0.3 s, ±3 ms per click. It is classed as
same, missing clicks, extended, merged, split or absent. All rules are in the
[plan](../../experiments/hear-overlap-crossview/plan.md).

For the split test, the clicks of each tag were pooled and cut at gaps over
1 s. A cluster counts as confirmed when every row in it appears unchanged on
another tag. On 090a/b the best gap threshold was 0.71 s (218 of 284; the
values 0.51 to 0.92 s tie). The tracker's best setting was τ 1.1, gmax 0.6 s,
c1 0.9 (224 of 284). Both rules were then frozen.

**One matching rule was not written in the plan:** if several clicks of the
other tag lie within 3 ms, the program takes the nearest. If any click of a
second row within 3 ms makes a split, the planned counts are 42 of 81 held and
112 of 241 dev instead of 33 and 83 (isolated 32 of 248 and 25 of 241). Moving
the clock offsets by 0.5 ms or rounding them to 1 ms gives 34 to 36 of 81. The
confirmed held overlapping clusters stay 13 or 14 on 2 dates, so the verdict
does not change ([J8](../../experiments/hear-overlap-crossview/out/rejudge.txt)).

| Held, confirmed clusters | n | Tracker exact | Gap exact |
| --- | ---: | ---: | ---: |
| All | 260 | 232 | 217 |
| Single coda | 217 | 209 | 215 |
| Codas in sequence (gap ≤ 1 s) | 30 | 21 | 2 |
| Overlapping | 13 | 2 | 0 |

The tracker's net gain (D/N 0.0577, 95% block range −0.0560 to 0.1877, 10
blocks) comes from close sequential codas, not from overlaps, and from one
date. On single codas the tracker falsely splits 6 more of 217 than the gap
rule (−2.8 points). That exceeds 2 points, but the plan's limit pools single
and sequential clusters, where the tracker gains 5.3 points.

| Held date | Single, tracker / gap | Sequential, tracker / gap | Overlapping, tracker / gap |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 126 / 132 of 132 | 0 / 0 of 4 | 2 / 0 of 6 |
| 2015-03-19 | 15 / 15 of 17 | none | none |
| 2015-04-01 | 50 / 50 of 50 | **21 / 2 of 26** | 0 / 0 of 7 |
| 2016-05-12 | 18 / 18 of 18 | none | none |

Without 2015-04-01 the tracker has 161 and the gap rule 165 of 177. No tracker
setting in the grid gets more than 4 of the 56 dev overlapping clusters, or
more than 6 of the 13 held ones if it is chosen on those 13 (post hoc).
Including unconfirmed clusters, the frozen tracker got 5 of the 150 held
overlapping clusters exactly right. Those have no second-view reference.

## Checks on the data (items marked post hoc came after the planned score)

- **Rows two tags both list.** This is the reference itself. Strict copies
  per pair: 179, 77, 9, 4, 88, 9. The 091a/b offset rests on the 60 of 88
  copies near the mode. The pairs 078a/b, 100a/b, 106a/b and 114a/b have no
  consistent copies and were excluded in the plan.
- **Enough outcome on the held dates?** No. 150 held overlapping clusters
  exist, but only 13 are confirmed. 2016-05-12 and 2015-03-19 have none.
  Every overlapping row of 133a and 133b is absent on the other tag (26 and
  64), and so are 80 of 92 on 078a.
- **Double-listed clicks.** 25 of the 41 dev overlapping splits that rest on
  one click, and 7 of 17 held, came from a click the reference view lists in
  two rows. The matcher took the other copy. That fault in the table is
  already documented ([T-2524](second-voice.md)). With the post hoc fix the
  confirmed held overlapping clusters rise to 15 (tracker 3). The verdict is
  unchanged. *(Corrected 26 December: this said 29 and 8. `shared.py` had
  tested any click of the other row, not the matched one.)*
- **Recount** (after the score). `check.py` is separate code (csv, bisect,
  lists). It rebuilds offsets, outcomes, M1 totals, clusters, both dev
  choices, the held totals and the gate, and agrees with `results.txt` on all
  of them. It does not recount the bootstrap or the by-date scores of the
  tracker. The verdict rests on the gate counts, which are recounted.
  `recheck.py` (post hoc) recounts the tables of the section above, their
  ranges, the absences and the click-count split without `run.py` and agrees
  with `rejudge.txt`. `posthoc.py`, `shared.py`, `reviewfix.py` and
  `rejudge.py` reuse `run.py` functions.

## Review fixes (post hoc, after the first review)

A reviewer agent that did not see the reasoning checked the branch. These
checks answer its points. They do not change the verdict. Output:
[reviewfix.txt](../../experiments/hear-overlap-crossview/out/reviewfix.txt).

- **Chance and one-click splits.** At the local click density some rows pick
  up a click of another coda within 3 ms by chance: 17.2 dev and 8.5 held
  overlapping rows are expected, if such a click counts only where the coda's
  own click is absent or farther away. With shifts up to ±60 ms it is 19.7 and
  8.3, so about 17 to 20 and 8 to 9. (Without that condition, as first written
  here, 22.1 and 12.2.) There are 16 and 10 one-click splits whose click is not
  double-listed. So chance can supply about as many foreign clicks as
  are seen. It does not make the disagreement: in 14 of the 16 and 9 of the 10
  the row that holds the rest of the coda lacks a click.
- **Both directions count one coda twice.** Using each pair once (first tag
  as view), the not-same shares are dev 0.361 overlapping vs 0.100
  isolated, held 0.405 vs 0.115, close to the planned shares.
- **Offsets.** Every present row has a best lag within 0.1 s of zero, except
  1 of 42 on 078a/c and 6 of 20 on 133a/b. 28 of the 88 strict copies on
  091a/b lie more than 1 s from the mode (−9320 to +20356 s). With
  one clock offset they cannot be the same call, and the mode rule ignores
  them.
- **Moments, not views.** The 13 confirmed held overlapping clusters are 7
  moments: 4 on 2015-04-01 and 3 on 2014-04-29.

## Corrected 26 December 2026

A second review, before publication, led to these changes.

- **Withdrawn: "After review it is about two to one" and "One-click splits are
  chance-level".** The two-to-one figure (0.250 against 0.125 held) left the
  one-click splits out. Judged again, 12 of those 17 held rows and 19 of the
  41 dev rows still disagree, and the held range of the reduced contrast
  includes 0 (−0.019 to 0.237). No range had been
  computed when the figure was made the headline. The table above replaces it.
- **A documented trade had been thrown out as chance.** T-658 shows S19A lines
  2213 and 2214 against 2500 and 2501, where two clicks change rows between
  the tags. All four rows are one-click splits (4 clicks in one row, 1 in the
  other). Judged again they stay *not the same*.
- **Range of the planned difference.** 0.1709 to 0.3753 over 11 blocks cut one
  date on two clocks. On one clock per date it is 0.178 to 0.373 over 10.
- **Added:** T-658, T-1512 and the other merged studies below, the fail
  condition, the breakdown by date, the unwritten matching rule, and the
  answers on merged and dropped codas.

## What this cannot show

The two tags were annotated by one team with one convention. Agreement
between views shows consistency across two recordings with different arrival
order, not truth. Confirmed clusters are the ones both views agree on, which
leaves out the hardest overlaps. The test uses annotated clicks only. Real
audio adds echoes and unmarked clicks. The dates have been used by many
earlier studies. The held dates were not used to choose the rules, but they
are not fully separate from the dev date. The held date 2015-04-01, which
carries the tracker's gain, is the day after dev 2015-03-31, and two merged
pages count the two days as one encounter ([T-2304](receiver-listing.md),
[T-2307](../failed/interior-click-order.md)). By the table's own wearer column
one whale wore both 090b (dev) and 078a (held), and one wore both 091a and
119b. Without 2015-04-01, 6 confirmed held overlapping clusters on one date
remain. All judged-again numbers were chosen after the score was known.

The plan was committed at 12:32:02 and the program with its output at
12:33:37. Git shows the order, not that the program was still unwritten when
the plan was committed. Before the first push the commits after the plan were
rebuilt to take out the per-cluster table that `run.py` writes, because it
repeats S19A start times. Dates, programs and all other files stayed the same.

## Related work

Merged, same tag pairs:

- [T-658](../failed/row-splice.md): one coda as two rows on another tag. It
  asked the split question first (top of this page). It did not compare
  overlapping with isolated codas. New here: that comparison, rows of three
  clicks and rows without two matched neighbours, and the splitting rules.
- [T-1512](covered-calls.md): are calls under the wearer's own calls missing?
  None of 15 overlaps was, in four short runs, each overlap seen from both tags
  (30 of 30 views). The tag pairs entered because they already share five calls
  or more, so this holds for jointly annotated exchanges of close whales. Its
  later follow-ups leave the size of the listing difference open. It counts a
  call as listed, not how its clicks are cut.
- [T-1940](cross-view-callers.md) (same owner): the same 2 ms copies, clock
  offsets and copy counts, used for who called, not for cuts.
- [T-1487](deaf-surface.md) and the [T-2304 follow-up](receiver-listing.md):
  calls listed on one tag and not on the other, mostly in whole stretches
  while the other tag is shallow. They bear on the absences here.
- [T-2307](../failed/interior-click-order.md) and
  [#383](../failed/click-order.md): the order of clicks inside close or
  overlapping codas on two tags. No resolved reversal. They compare arrival
  order, not rows.
- [T-2524](second-voice.md): one click in both rows in about one overlapping
  pair in five, same table.

Merged, other data: [T-2163](id-blindpartition.md) and
[T-2162](id-interleaveaudit.md) (spectral partitions on remote recordings,
always given two tracks), [T-1382](../failed/coda-1382.md) (retired recovery
after artificial interleaving).

Open: #3276 (same lane, S62R rows as their own reference): the tracker did not
beat a gap threshold there either, while click level or spectrum separated 164
of 178 interleaved pairs. #3292 follows it with one spectral split inside
groups cut at 0.55 s, scored by exact rows. Its text of 26 December, not
recounted here, reports for 925 rows gap 444, spectrum 614 and level 691 **when
the annotated click marks are given**, and 2, 5 and 51 on peaks found by a
detector. #3306 repeats the detector case with a stricter setting: 35, 90 and
132. So sound beats a gap threshold there, but most rows are recovered only
when the marks are given. #3319 scores where the
clicks of 441 overlapping pairs fall, not how rows are cut. #3275 (same
owner: two tag views of one call, on where a call ends), #3278 and #3272 (same
owner, S19A tag pairs, on search-click credits and missing calls), #3074 (list
of S19A rows another tag repeats), #1960 (S01 vs S19A segmentation, one
recording, two annotations), #2192 (spectral splits), #3133 (Hawaiian overlap
delay paths).

## Next test

Hear settled for splitting needs a reference that is not the same team's
marks on the same days. Examples are raw audio of two tags with clicks
re-marked blind to the rows, or a tag pair whose overlaps are annotated on
both tags at the same times. On these dates that would be 091a/b and 119a/b.
The rule to beat there should use level or spectrum as well as timing (#3276,
#3292). The dev setting τ 1.1 accepts any next gap from one third to three
times the last one, and no setting in the grid did better on overlaps.

### When a shared mark lies at the overlap boundary

[T-5019 follow-up](../../experiments/recheck-cross-tag-endpoint-overlap/README.md)
found 0 of 94 shared-mark pairs within 25 ms of the boundary between
overlap and gap on five reused paired-tag dates. The closest margin was
59.203 ms. Whether a shared endpoint can reverse that classification
across tags remains open. Select events near the overlap boundary in
synchronized recordings. Localize both click sources independently and
check the direct arrivals and surrounding coverage on both tags.
Estimate each coda's relative arrival shift from its interior clicks.
Compare the overlap classification on the first tag with the second tag
before and after applying those shifts. @SeiOkami ·
[#5169](https://github.com/DenisSergeevitch/whales2human/pull/5169).

## If the number of overlapping rows is given

A [separate partition test](../../experiments/over-pulse/README.md)
recovered eight of nine eligible held views from pulse spacing and
nine from timing. These views cover six moments on two dates.
Timing recovered only six of 45 development views. Both new rules
require two overlapping rows in advance, so the original splitting
question remains open.

[Without the row count](../../experiments/over-pulse/blind.md), timing
recovered 12 of 13 confirmed overlaps but split four singles incorrectly.
A minimum-gap screen gave 10 exact decisions in 11 on confirmed views
and 30 in 97 across all scorable held views. The larger comparison
includes reference rows without cross-tag confirmation.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with
[every click listed once](../../experiments/s19a-rows/README.md) the minimum
gap gives 10 of 13 and timing 12 of 19.

[Checking the proposed split on a second tag](../../experiments/over-pulse/peer.md)
left seven reciprocal pairs under the minimum-gap rule. In five the
split matched both annotations. In two it matched only one. At every
fixed peer in these seven pairs the timing test admitted all legal splits.
