# Does a change in pursuit depth predict a break on the other tag?

T-175 · @ormeilu with OpenAI Codex · [#3745](https://github.com/DenisSergeevitch/whales2human/pull/3745)
· exploratory · [Plan](../../experiments/layer-break/plan.md)
· [Recount and checks](../../experiments/layer-break/README.md)
· [Movement and hunting](../current/listener-summary.md)

**Retire this update.** Whale B had two minutes without another marked
pursuit in 39 of 264 forecasts when the whales were separating more
at A's pursuit marks than at other times, compared with 38 of 243
when the contrast went the other way. The best forecast among those
tested used B's own history.

## Separating two explanations

A feeding buzz is a rapid series of clicks associated with a prey
chase. Two hunters could change depth together as their prey moves.
[T-175](paired-lull.md) used a break in A's buzz starts to predict a
break on B. [#3698](https://github.com/DenisSergeevitch/whales2human/pull/3698)
tested a depth-weighted flag for a new start. Here **both halves of A's
six minutes contain a start**. Do the depths of those starts matter?

For each three-minute half, take the mean absolute depth difference
between tags on minutes with an A start and subtract the mean over
all three minutes. A rise in that difference is the proposed warning.
It can happen even as the whales get closer overall. We use depth
at minute boundaries. Neither the prey nor exact pursuit depths
were observed.

A's six minutes ended 95–145 seconds before the forecast. B then had
a start in the last minute before it. At that boundary predict a gap
in marked starts over the next two minutes. Count 15 gaps in the
remaining 99 cases with no change in the contrast. Eight more
forecasts lacked follow-up, five with a falling contrast and three
with a rising one. Their outcomes remain unknown.

## What did the warning add?

Use the [repaired 2019 records](../../experiments/buzz-marks/README.md)
from [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags).
Hold each pair out in turn. H uses B's recent starts, strokes and
vertical movement. C adds A's activity, both vertical trends and
typical separation. F adjusts C by ten percentage points per step
of the warning sign relative to similar cases. Lower mean squared
probability error is better.

| Pair, first overlap UTC | Gaps / forecasts | H | C | F | Gaps with ≥50 m displacement |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 43/266 | .10259 | .12134 | .13025 | 34 |
| 244a/245a · Sep 2 | 14/59 | .14584 | .16532 | .17248 | 9 |
| 255b/c · Sep 12 | 15/118 | .08715 | .10071 | .09792 | 15 |
| 259a/b · Sep 16 | 20/163 | .09131 | .10095 | .11140 | 13 |
| Equal pair scores, pooled counts | 92/606 | .10672 | .12208 | .12801 | 71 |

Only 255 gained over C. Its 28 forecasts where B had already climbed
at least 50 m in the preceding minute saved .01895. On the other 90,
F cost .00224. **Outside such climbs F lost to C on every pair**
(508 forecasts). Leaving out any one test pair without refitting
left an overall cost of .00443 to .00884.

The forecast also lost to a time control on 603 common cases.
Substitute an intact six-minute A trajectory from another time on
that tag, within 50 m of the same ending depth, then align the final
depths exactly. The shifted warning scored .12787 against .12854 for
the observed one and .12262 for C. With earlier controls only, F
narrowly beat the shift but still lost to C. A [hindsight check](../../experiments/layer-break/README.md#could-a-smaller-step-work)
found no positive weight that improved on C overall.

At the 50% threshold the adjustment rescued one gap on 255c
(B table row 15386, .480 to .596) and lost another on 259b
(row 16642, .520 to .416). Both had at least 50 m of net depth
change. Across all **92 gaps, 71** had that much movement. The
other 21 could include turns or horizontal travel. No missing or
unmarked sound establishes immobility, silence or the end of hunting.

The four reused pairs provide little independent information.
Field teams assigned starts to wearers. We cannot check distance,
masking, direct sound paths, hearing or every interval of attachment
from these tables. Even a useful forecast could reflect a shared prey
patch. On new pairs, measure prey depth independently, verify arrivals
before B changes course and track movement through acoustic losses.
