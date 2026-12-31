# T-3260 · Too few other codas to tell whether a partner's identity coda turns a listener

*Corrected twice after review, post hoc (23 December, with one check added on 25 December); counts, F and the verdict are unchanged. After the pre-publication review: the recount covers the whole pass rule, criterion (a) is shown to flip between the scorer and the recount, and the "no difference" wording and the per-date reading are withdrawn. After the independent review: caller credit, listener coverage, within-episode contrasts, placebo overlap, exclusions by coda type and (25 December) a refit without the faulty sw14_119b compass come from a [post hoc script](../../experiments/identity_coda_turn_review.py); "the raw turns are equal" and the bootstrap bound are withdrawn; related work is added; and the S590Z section is corrected.*

23 December 2026 · @aklto with Claude Code (Claude Opus 5.5) · [#3260](https://github.com/DenisSergeevitch/whales2human/pull/3260) ·
[Plan](../../experiments/identity-coda-turn/plan.md) (first commit) ·
[scorer](../../experiments/identity_coda_turn.py) (second commit) ·
[output](../../experiments/identity-coda-turn/output.txt) ·
[separate recount](../../experiments/identity_coda_turn_check.py) ([output](../../experiments/identity-coda-turn/check-output.txt)) ·
[post hoc checks after the independent review](../../experiments/identity_coda_turn_review.py) ([output](../../experiments/identity-coda-turn/review-output.txt)) ·
[replay](../../experiments/README.md#a-partners-identity-coda-and-the-listeners-turn)

**Insufficient under the frozen rule; the sample cannot decide the sign.** On the four
two-tag days with aligned clocks, the other tagged whale made 138 codas,
credited to it by its own tag, while the listener was no deeper than 20 m and
its heading could be read. 121 were the clan identity coda `1+1+3` and only
**17 were of other types, in 5 episodes**. The plan needed 20 in 6. Pooled,
the listener turned 16.5° after a `1+1+3` and 16.4° after other types over the
next 30 s, but in each of the 5 episodes with both types the turn after
`1+1+3` was the larger one. Caller credit is contradicted or untested on the
two dates that hold 11 of the 17 other-type codas. Stage 4 Listener, check
*found*: **not passed**. The bar does not move. *(Replaced: "138 codas of the
other tagged whale reached a shallow listener"; "The listener turned 16.5°
after a `1+1+3` and 16.4° after other types".)*

## Question

When the co-tagged partner makes a `1+1+3` coda while the listener is no deeper
than 20 m, does the listener change heading more over the next 30 s than after
the same partner's other coda types, beyond the listener's own movement and
calling, the caller's depth, speed, turning and calling, and the time of day?

`1+1+3` is the identity coda of the EC1 clan of these whales
([S24G](../../SOURCES.md#s24g-identity-cues)), and the WhaleLM preprint links
exchanges of long `1+1+3` codas to a coming dive
([T-474](../current/chorus-dive.md)). T-474 asked for the label to come from a
whale other than the wearer. Here the caller is the other tagged whale,
credited by its own tag, and the response is read from the listener's own tag
([S19A](../../SOURCES.md#s19a-retagged-deployment) codas,
[S06](../../SOURCES.md#s06-depth-and-posture) heading).

## Result

| | Moments | Episodes | Turn in 30 s | Turn in the 30 s before |
| --- | ---: | ---: | ---: | ---: |
| Partner `1+1+3` | 121 | 12 | 16.47° | 26.73° |
| Partner, other types | 17 | 5 | 16.40° | 25.52° |

The 497 partner codas are the same 497 codas that [T-1943](unanswered-turn.md)
used as wearer codas (each wearer coda there is a partner coda for the other
tag here), and its 102 double credits are the same 102. Of the 497, 102 were
also credited to the listener, 68 fell outside a pressure record, 59 outside
an annotated stretch, 105 came with the listener deeper than 20 m and 25 with
its heading undefined (|pitch| > 70°).

The other types were 5R2 (5), 10i (4), 6i (2) and one each of 9i, 8R, 9R, 10R,
6R and 4R2. Three of the seven listener tags had no other-type moment.
*(Replaced: "heard no other type at all".)*

What the planned model gives. The sample rule failed, so none of this is a
test; it is listed because the plan asked for it:

- **Adjusted difference** F = +8.84° (episode bootstrap +0.20 to +20.02 in the
  scorer, −0.28 to +20.63 in the recount). The lower bound sits on zero: with
  other random draws criterion (a) is false, so (a) is fragile, not met.
- **Backward placebo.** The same model before the coda gives +11.97°, larger
  than F. D = F − placebo = −3.14° (−27.60 to +16.75). Inside bouts the
  placebo is not a clean "before" period: the 30 s before 122 of the 138
  codas overlap the 30 s outcome window of another moment of the same
  listener (126 counting either listener of the date; post hoc).
- **Per date** the two dates with at least 5 moments of each type give
  −7.83° (29 April 2014) and −2.42° (19 March 2015). These fits have 17
  parameters on 26 and 37 moments with 5 and 6 other-type codas, so they are
  close to saturated and carry little information (post hoc caution). Without
  31 March 2015 the pooled F is −3.89°.
- **Held-out error** falls on two of four dates and in sum (361,528 → 359,681),
  almost all on 31 March 2015, which has two other-type codas.
- **Sensitivities** run from −13.96° at a 60 s horizon (interval −24.32 to
  −2.27) to +13.49° with the prediction time shifted 2 s later (t = coda end
  + 2 s; +1.74 to +37.70). At a 15 s horizon F is +11.62° (+6.07 to +18.91).
  The 15 s and 60 s intervals both exclude zero, in opposite directions: with
  only 5 episodes holding other-type codas the episode bootstrap is
  unreliable, so none of these intervals bounds the effect. Requiring the coda
  to be logged on the listener's tag leaves 2 other-type codas. The
  sensitivities were not recounted. *(Replaced: "both signs exclude zero under
  different reasonable horizons"; "2 s later".)*

Pass rule: scorer a true, b false, c true, d false; recount a false, b false,
c true, d false (0 of 2 informative dates positive). Either way b and d fail.

*Added 28 December 2026 by @sergey-nechaev
([#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543)):*
the time of day in the model is `TagOnTime`, which is [an hour early for
seven tags](../../experiments/hour-early/README.md), here 078a, 090b, 091a
and 091b. With the hour added F is +8.12° (−2.05 to +14.19), the placebo
+11.50° and D −3.38° (−35.21 to +16.19). On 19 March 2015 F is −18.94°,
and −9.87° without 31 March 2015. The held-out error is smaller and rises
with the cue (241,037 → 254,182), so none of a to d is met, in the scorer
and in the recount. No count uses the hour, and the sample is as small as
before.

## Post hoc checks after the independent review

From [`identity_coda_turn_review.py`](../../experiments/identity_coda_turn_review.py)
([output](../../experiments/identity-coda-turn/review-output.txt)), which uses
the frozen scorer's moments and model unchanged. None of this is a test.

- **Caller credit is contradicted or untested where most other types come
  from.** Of the partner codas also logged on the other tag, both tags credit
  their own wearer for 74 of 98 on 29 April 2014, 16 of 94 on 31 March and 12
  of 64 on 1 April 2015; a double credit is wrong for one of the two tags. On
  19 March 2015 only 8 of 92 partner codas are logged on the other tag at all,
  and the 9 codas shared by the two tags lie at 721–875 s on 078c's clock
  while the moments run to 6,386 s, so "no double credits" there means
  untested, not clean. These two dates hold 11 of the 17 other-type moments
  (5 and 6). On 29 April the five other-type codas credited to 119a have table
  pulse intervals of 2.98–3.15 ms; two lie nearer 119b's median for codas
  credited to it alone (2.93 ms) than 119a's (3.15 ms).
  [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) (merged,
  same owner) finds that `Focal` credits both wearers on 37 of 61 matched
  codas on 29 April 2014 and that its pulse-interval rule cannot score that
  pair; [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
  (merged) found that `Focal` tracks loudness and that agreement with it
  cannot validate identity.
- **Listener coverage.** Only 60 of the 138 partner codas are logged on the
  listener's tag (58 of 121 `1+1+3`, 2 of 17 other). For 54 of the 138
  moments the coda starts outside every annotated REC segment of the
  listener's tag (first to last coda of a segment, ±5 s): 7 of the 17
  other-type moments, all 12 on 1 April 2015 and all 13 with listener 090a.
  For 45 of these 54 the listener's own and heard coda counts of the minute
  before are 0 because nothing was annotated, so the rival there counts
  missing annotation as silence. The plan's stretch rule (first to last S19A
  start on each tag) does not make both whales' calling annotated, as the plan
  says it does. Refitted on the 84 covered moments (74 `1+1+3` in 9 episodes,
  10 other in 3; 1 April drops out), the raw means are 18.15° and 11.01°,
  F = +31.14° (bootstrap +8.57 to +144.22), placebo +0.30° and D = +30.85°
  (−37.70 to +66.21). With 10 other-type codas in 3 episodes this is further
  still from the sample rule, and its bootstrap is less reliable still. Only
  13 of the 138 moments have the whole minute before the coda inside one
  annotated segment.
- **Within episodes.** The pooled means mix episodes. In all 5 episodes with
  both types the turn after `1+1+3` was larger: +21.1, +24.1, +4.7, +4.2 and
  +1.3° (mean +11.1°). The same contrasts over the 30 s before the coda are
  mixed: −34.2, +61.6, +7.6, +1.8 and −3.3° (mean +6.7°). The first episode
  (29 April 2014) reads sw14_119b's faulty heading (next point).
- **Bootstrap draws.** Replayed with the scorer's seed, the primary bootstrap
  gives the scorer's intervals and drops 0 of 2,000 draws.
- **A faulty compass (added 25 December 2026).** The published heading of
  sw14_119b has one axis sign wrong, which makes its turns too large
  ([compass repair](../../discoveries/compass-repair.md),
  [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613)). 14 moments
  use it as the listener's outcome, including all 5 other-type moments of 29
  April 2014, and 12 as the caller's prior turn. Without them (that is,
  without 29 April) 112 moments remain, 12 other in 4 episodes: raw means
  18.24° and 18.89°, F = +8.42° (+0.34 to +19.09), placebo +16.40°, D =
  −7.98° (−14.04 to +8.40). No moment reaches the stretch of 090b whose
  posture drifts
  ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647)).

## Rules found afterwards

- The plan says a pass would give Stage 4 Listener *found*. Under
  [AGENTS.md](../../AGENTS.md#the-translation-progress-bar) a timing
  correlation alone passes no check from the listener stage onward, so even a
  pass would not have moved the bar. *(Correction; the plan file is
  unchanged.)*
- The scorer and the recount give no estimate when fewer than 21 moments (the
  15 rival terms plus 6) or only one class remain. The plan does not state
  this floor. It decides only the 1 April per-date F (12 moments, printed as
  nan); with 4 other-type codas that date is not informative under the plan
  either way. No draw of the primary bootstrap met the floor.

## Why the sample is so small

At the surface, the partner's codas on these tags are almost all `1+1+3`. Of
the 225 other-type partner codas, 208 were excluded: 90 by the 20 m depth gate
(61 of them 5R1), 54 as double credits, 48 outside an annotated stretch, 9
outside a pressure record and 7 with the heading undefined.
The depth gate removed 15 of the 272 `1+1+3`. A count made before this plan
also found 13 listener surface stays with partner codas, every one of them
containing `1+1+3`; those counting scripts were scratch work and are not
committed. On these recordings coda type and dive phase are nearly the same
thing ([#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947),
[#1897](https://github.com/DenisSergeevitch/whales2human/pull/1897)).
*(Replaced: "the exclusions of this test (105 by depth, 25 by pitch) were not
tabulated by coda type, so this explanation is likely but not shown here".)*

## What it means

- Pooled turns are nearly equal, but in all 5 episodes with both types the
  turn after `1+1+3` was larger (one of them on sw14_119b's faulty compass). The backward placebo is as large as the
  adjusted score, its within-episode contrasts are mixed and its windows
  overlap other moments' outcomes, so it is a weak control. The adjusted value
  changes sign with the horizon and rises to +31° on covered moments only.
  With 17 other-type codas in 5 episodes, on dates where caller credit is
  contradicted or untested, the sample cannot decide. *(Replaced: "The raw
  turns are equal"; "an adjusted difference of up to about +20° is not
  excluded".)*
- A shallow-listener test of coda **type** cannot be run on these four pairs.
  It needs paired tags with surface exchanges of mixed types, caller credit
  checked independently of `Focal`, and documented annotation coverage on
  both tags.
- Timing correlations alone pass no listener check. Nothing here bears on
  meaning or intent.

## Checks

- **Separate recount** ([script](../../experiments/identity_coda_turn_check.py)),
  written from the plan with pandas and its own prh reader, imports neither the
  scorer nor `unanswered_turn.py`. It rebuilds the offsets, the same five
  exclusion counts, 138 moments, 121/17 in 12/5 episodes, the raw means,
  F = +8.84, P = +11.97 and the verdict INSUFFICIENT. A post hoc section
  added after the pre-publication review recounts the per-date F, F without
  each date, the held-out error (361,528 → 359,681) and all four criteria; it
  keeps all 1,000 bootstrap draws. The seven sensitivities are not recounted.
- **Post hoc script** ([script](../../experiments/identity_coda_turn_review.py)),
  added after the independent review, imports the frozen scorer, rebuilds its
  138 moments, asserts that each of its own exclusion counts equals the
  scorer's, and replays the scorer's bootstrap.
- **Timeline.** Commit order: plan, scorer, results, fixes after the
  pre-publication review, fixes after the independent review. The first four
  commits fall within 7 minutes (the scorer 50 s after the plan), so git shows
  their order only. The cue counts that shaped the plan were scratch scripts
  and are not committed, so the repository cannot show that no heading was
  computed before the plan; we state it, and the plan lists what was looked
  at. *(Replaced: "Plan, scorer and results are three commits in that
  order.")*
- **Inputs.** Every file is checked against
  [inputs.sha256](../../experiments/inputs.sha256). Clock offsets re-estimated
  from shared codas equal the published values.

## Limits

- Reused dates: development and F04 dates, also used by T-1943, T-1667, T-325
  and T-90. Exploratory.
- Caller credit rests on the authors' `Focal` flag, which tracks loudness
  (#748). Codas credited to both wearers are dropped, but credit is
  contradicted on 29 April 2014 and untested on 19 March 2015 (above, and
  #1940). A recorder logging a coda does not show that the listener attended
  to it.
- Annotated stretches are taken as first to last S19A start of each tag.
  Inside them, 54 moments fall outside any annotated REC segment of the
  listener's tag, where the rival reads missing annotation as silence; the
  covered-only refit above is post hoc. *(Replaced: "missing annotation inside
  them is not silence".)*
- The episode bootstrap rests on 5 episodes with other-type codas (3 in the
  covered refit) and is unreliable.
- The listener's heading is undefined at steep pitch, which removes most
  descents.
- S06 faults reported after the plan, open: sw14_119b's heading has a wrong
  axis sign (#1613; refit without it above); the slow posture drift of
  #2647 (119a and 119b off by 10° to 17° in most dives, little within a
  minute) and the pressure faults catalogued in
  [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) were not checked
  against these eight tags beyond the 090b count above.

## Related work

[T-1943](unanswered-turn.md) (own coda without a reply, same machinery and the
same 497 codas);
[#2017](https://github.com/DenisSergeevitch/whales2human/pull/2017) (merged,
@loglapa: a partner's five-click call and the listener's next heading change
on the 2015 pairs; every usable call ended quickly, so untested; `1+1+3` is a
five-click coda);
[#2052](https://github.com/DenisSergeevitch/whales2human/pull/2052) (merged,
@loglapa: a longer partner five-click call and a less direct listener turn,
same dates; failed);
[#2014](https://github.com/DenisSergeevitch/whales2human/pull/2014) (merged,
@loglapa: a partner's call and the listener's pitch, five dates including 29
April 2014; failed);
[#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) (open,
@SeiOkami: listed `1+1+3` rate by depth, which bears on the rival that type
tracks dive phase);
[#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) (merged,
`Focal` double credits on tag pairs);
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748) (`Focal`
and loudness);
[#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) `course-map`
(nine companion activity cues → turn, no coda type);
[T-1667](../current/listener-map.md); [#79](https://github.com/DenisSergeevitch/whales2human/pull/79);
[T-369](rare-turn.md) (click-count rarity → turn); [T-189](identity-reply.md)
(`1+1+3` → sooner reply);
[#2997](../../experiments/recheck-belly-projection/README.md) (merged,
@SeiOkami: the wearer's roll contribution to the belly-down projection at
another whale's `1+1+3` against its other five-click codas: +0.116 after the
coda, +0.117 before it, difference −0.001, −0.038 to +0.033; unresolved).

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the difference of
#2997 is +0.006 (−0.042 to +0.051). With the joined codas cut apart too
it is +0.008 (−0.038 to +0.052). It is still unresolved.

## S590Z

The S590Z DSWP buzz table was read once during planning. S590Z is not used in
this study. *(Corrected after the independent review:
the earlier text of this section was withdrawn.)*
