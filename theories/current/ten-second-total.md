# Early starts do not reliably predict more codas over ten seconds

[T-1239](https://github.com/DenisSergeevitch/whales2human/pull/1239) · @storozhukkk with OpenAI Codex · 22 December 2026
· [Frozen plan](../../experiments/ten-second-total/plan.md)
· [Decisions and correction](../../experiments/ten-second-total/decisions.md)
· [Replay](../../experiments/README.md#t-1239-ten-second-totals)

**Inconclusive.** After another voice began a series of clicks (a coda),
the tag wearer often started one in the first second. Did that leave
more starts in total ten seconds later? The estimate changed sharply
with the weight given to four dates with just six comparisons. The
two original May checks went in opposite directions. The [final check
with earlier controls](#final-check-with-earlier-controls) found fewer
starts after the cue in both panels.

## An early start can replace a later one

[#737](wearer-join.md) found an early excess. [#929](catch-up.md) and
[#949](catch-up-forecast.md) examined the timing of the next start
after a coda ended. [#1027](voice-dependence.md) showed how sharing
a start and keeping separate rhythms can produce a later dip and
rebound. Here we count **every** wearer start following another voice's
onset, including second and third starts. A start moved from second
three to second one leaves the ten-second total unchanged.

| Marked starts on the wearer's tag | First second | Next nine | All ten |
| --- | ---: | ---: | ---: |
| [2014–16](../../SOURCES.md#s19a-retagged-deployment), 302 cue windows | 145 | 436 | 581 |
| Matched controls | 101 | 457 | 558 |
| Difference | +44 | −21 | +23 |
| [May 2018](../../SOURCES.md#s04-may-recordings), 69 cue windows | 32 | 106 | 138 |
| Matched controls | 17 | 112 | 129 |
| Difference | +15 | −6 | +9 |

These are pooled window counts. Windows can overlap or reuse a
control. The difference of +23 divided by 302 is **+0.076** per
comparison. The planned analysis gives each **date** equal weight so
that the 186 comparisons from 2 March 2015 do not dominate.

## The frozen test

We predicted at least **+0.20** starts per cue, one extra per five
cues. The average date had 2.085 starts per cue window and 1.605 per
control, **+0.480**. The central 95% of 10,000 whole-date resamples
ran from **−0.008 to +1.061**. This descriptive interval includes
zero. The separate May test also failed its requirement of a positive
difference on both dates. Either failure blocks a positive verdict.

| Date | Comparisons | Cue starts | Control starts | Difference per comparison |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 11 | 15 | −0.400 |
| 2014-04-24 | 3 | 6 | 6 | 0 |
| 2014-04-29 | 1 | 2 | 0 | +2.000 |
| 2015-03-02 | 186 | 370 | 357 | +0.070 |
| 2015-03-19 | 30 | 48 | 47 | +0.033 |
| 2015-03-26 | 25 | 50 | 46 | +0.160 |
| 2015-03-31 | 24 | 43 | 40 | +0.125 |
| 2015-04-01 | 6 | 12 | 12 | 0 |
| 2015-04-07 | 1 | 3 | 0 | +3.000 |
| 2015-04-10 | 8 | 19 | 19 | 0 |
| 2016-04-12 | 4 | 5 | 8 | −0.750 |
| 2016-04-24 | 0 | — | — | — |
| 2016-05-12 | 2 | 6 | 4 | +1.000 |
| 2016-05-13 | 2 | 6 | 4 | +1.000 |
| 2018-05-20 | 45 | 103 | 90 | +0.289 |
| 2018-05-23 | 24 | 35 | 39 | −0.167 |

In the main panel B started more often in 114 comparisons, equally
often in 85 and less often in 103. On S19A line 248, the cue was
followed by zero marked starts versus three at its control. Both had
two in the previous ten seconds. In May the corresponding tally was
25, 20 and 24. On 23 May the first second still favoured the cue
6 to 4. The remaining nine seconds went 29 to 35.

## Trying to break the prediction

All contrasts below are means of date differences. The interval before
the cue already favoured cue windows slightly in the main panel.
In that panel the first second added +0.215 and the next nine added
+0.264. The latter sign differs from the pooled count because of the
small dates. In May those parts were +0.186 and −0.125.

| Planned contrast | 2014–16 | May 2018 |
| --- | ---: | ---: |
| Previous ten seconds | +0.024 | −0.043 |
| Previous second | +0.008 | +0.021 |
| Ten seconds after onset | +0.480 | +0.061 |
| Bring the first eligible control start forward | +0.480 | +0.061 |
| Allow all control starts through second 11 | +0.327 | −0.069 |
| Ignore the first 200 ms on both sides | +0.301 | +0.104 |
| Require later other-voice coverage on both sides | +0.497 (269) | +0.123 (56) |
| Disjoint ten-second follow-ups | +0.704 (81) | −0.089 (14) |

The first timing control moves an existing late start to +0.5 s
when the cue has an early start and its control lacks one. All 54
moves in the main panel and 12 in May came from within ten seconds,
leaving totals unchanged. A stronger challenge credits every control
start in second 11, even if none would move. This bounds the number
that could enter under up to one second of advance. It cannot rule
out larger shifts or shared activity. Dropping one main date at a
time gave +0.270 to +0.582, including +0.514 without 2 March.

### Why six comparisons matter

**Post hoc.** The two dates with one match contributed (2 + 3) / 13
= +0.385 to the +0.480 estimate. Removing both left **+0.113**
over 300 comparisons on 11 dates. Removing the two dates with two
matches as well left **−0.085** over 296 comparisons on nine dates.
This diagnoses sensitivity to weighting. The original verdict stands.

Requiring identical previous counts for each role gave +0.112
(219 matches, 11 dates) and +0.004 (43 matches, both May dates).
Keeping only matches within one uninterrupted annotation segment
gave +0.480 (206) and +0.008 (57). These are subsets of the original
matches. We never picked replacement controls in these checks.

The ten-second follow-ups in a pair are separate. In 71 main and
26 May matches the earlier follow-up could overlap the history used
to select the later window. Keeping only anchors **over 21 s apart**
separates the entire history and follow-up spans. This review check
gave −0.278 (225 on seven dates) and +0.075 (41 on both May dates).
Date composition changes too. The seven retained dates already gave
−0.109 before the separation filter. We cannot attribute the change
to overlap alone.

## Final check with earlier controls

**The proposed increase did not survive.** The [last rule](https://github.com/storozhukkk/whales2human/blob/1a3586f2c4019a38d99b9aa9c1452d4fff25019c/experiments/ten-second-total/decisions.md#final-past-control-check--22-december-2026)
was committed after seeing the original results and before this
recount. We returned to the same [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S04](../../SOURCES.md#s04-may-recordings) records. We matched
each cue anew, using only earlier controls whose full observation
ended before the cue history began. No two retained windows in a
recording could share even an endpoint. The [replay](../../experiments/README.md#t-1239-ten-second-totals)
checks all 112 spans.

| Date | Pairs | Starts after cue | Starts at control |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 2 | 4 | 4 |
| 2015-03-02 | 28 | 46 | 47 |
| 2015-03-19 | 4 | 6 | 9 |
| 2015-03-26 | 6 | 12 | 11 |
| 2015-03-31 | 4 | 6 | 5 |
| 2015-04-10 | 2 | 5 | 6 |
| 2016-04-12 | 1 | 0 | 2 |
| **2014–16** | **47** | **79** | **84** |
| 2018-05-20 | 6 | 12 | 14 |
| 2018-05-23 | 3 | 4 | 5 |
| **May 2018** | **9** | **16** | **19** |

On the seven main dates, the pooled first second favoured cues
17 to 15 and the next nine seconds favoured controls 69 to 62.
There were 17 increases, 10 ties and 20 decreases. At S19A line
1783 both windows had one prior wearer start and two prior
other-voice starts. The cue was followed by zero wearer starts
versus three in the earlier control.

Giving each date equal weight yielded 1.592 vs 2.002 starts,
**−0.410** against the proposed **+0.20**. The central 95% of
whole-date resamples ran from −1.012 to +0.048. Every single-date
omission stayed negative (−0.520 to −0.145), including −0.472 without
2 March. The two timing controls gave −0.410 and −0.685. In May
both dates gave −0.333, but 23 May fell short of five matches.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
this check gives −0.534, and the resamples run from −1.042 to −0.107.
With the joined codas cut apart too, and starting as in S01, it gives
−0.594 (−1.125 to −0.125). The rule asked for a rise, so nothing is
gained.

The original +0.480 covered 13 dates. Keeping just the seven dates
represented here, the original matches already gave **−0.109**
(287 pairs). The last check also changes control direction and
prevents reuse, so the reversal cannot be attributed to overlap
alone. This post hoc result weakens the extra-start prediction.
It does not establish suppression. The original verdict remains
inconclusive.

## Which comparison is possible?

We used the released Focal labels for another voice (A) and the
wearer (B). At A's annotated onset, B had finished its latest marked
coda. Find a control in the same recording with the same time since
B's last ending, no recent A onset and similar prior counts for
both roles. Control moments can come later. This is a retrospective
comparison with [explicit exclusions](../../experiments/ten-second-total/decisions.md#coverage).
A control can have an A start after the anchor.

Both series use the same receiver clock. There is no measured
reaction threshold. Close marks can coincide under annotation error.
As in [#1138](matched-join-witness.md), we lack independently verified
speakers across the comparison. The labels cannot establish attachment
through every window, true silence, direct paths, missed quiet calls,
masking, echoes or what the whale heard. A can include multiple animals.
Repeated individuals, group activity or movement could link the counts.
Both collections were previously studied. Neither confirms an effect
on new animals.

A decisive test needs new, continuously annotated recordings with
independent voice assignments, movement and several matched windows
per day. Fix the comparator on earlier encounters, then check whether
an early excess survives to ten seconds on the new dates.
