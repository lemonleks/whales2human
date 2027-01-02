# T-300 · Most buzz starts followed earlier activity

The [Norwegian plots](../../SOURCES.md#s300f-norwegian-depth-plots)
reveal **31 turns in 499 minutes**. Nineteen turns escaped the net
reversal test. Adding the other whale's buzz flag directly to the
recipient's history improved the 2019 forecast. But **144 of 150**
marked decisions already had a buzz start somewhere in the caller's
preceding four minutes. Using that older activity alone gave almost
the same score. We cannot distinguish a response to this particular
start from shared foraging.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 21 December 2026 UTC
· [Exploratory plan](../../experiments/buzz-ffi-plan.md)
· [Replay](../../experiments/README.md#norwegian-turns-between-minute-readings)

## What changed between readings?

At [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) row
14380, 255b had descended 103 m in the last minute. The next
minute ended 57 m deeper. Yet the plotted whale turned about 48 s
in and climbed 11.8 m before that minute ended. Its companion had
a buzz start at row 15384. The selected control at 14436 had zero
starts and did not turn. The control was already slowing more.
Adding the buzz moved the probability of picking the turn from
.40 to .50. In another match on 255b, the **unmarked** minute
14437 turned and the marked minute 14322 did not.

We kept [the original decisions and marks](buzz-level.md#what-if-we-only-knew-the-endpoints)
and applied [the continuous turn rule](../../experiments/buzz-turn-plan.md#freeze-the-direction-before-the-turn)
to chart vertices. Require sustained travel and no visible turn
at the decision, ≥10 m back from the next minute's extreme and
≥3 m in that direction during the final 15 s. A's mark is a start
in a measured minute ending 60 to <120 s before B's decision.
Zero permits ongoing clicking. The plots give neither a matched
train on B nor a verified arrival.

| Earlier four bins on A | Zero starts in cue bin | Start in cue bin |
| --- | ---: | ---: |
| No starts | 12 turns / 260 | 1 / 6 |
| At least one start | 9 / 89 | 9 / 144 |
| All | 21 / 349 | 10 / 150 |

These descriptive rows repeat whales, dives and activity. Only
12 of 14 net reversals met the full rule. **Nine of 22 endpoints
within 10 m** concealed a turn. A 20 m retreat left 17 turns.
Dropping the final motion gate gave 33.

## Does the mark beat prior slowing?

Require B to travel the same way before the cue as well. Match
[as before](../../experiments/buzz-slowing-plan.md#if-there-is-no-qualified-sample)
on B, direction, depth and slowing at both times with ≥5 minutes
between decisions. Of 396 eligible minutes, 23 turned. Only 5 of
42 matches had exactly one turn. The date counts in order below
are 1/8, 0/7, 3/21 and 1/6. Conditional Brier loss for slowing
alone versus adding the mark was .160 vs .250, undefined,
.293 vs .275 and .360 vs .250. Even choosing matches with hindsight
gives at most 2 + 0 + 4 + 1 = **7 informative pairs**, below the
required 10. Removing the pace tolerances gives 9, removing separation
gives 8 and removing both gives 11. The planned comparison is
**inconclusive**.

## Can the unmatched minutes help?

After seeing the matching shortfall, we [held out whole dates](../../experiments/buzz-ffi-plan.md#after-scoring-the-four-dates).
Use the [original fits](../../experiments/buzz-level-plan.md#contest-and-decision)
with the plotted turn as target. Add B's final 15 s fraction at
decision and signed last 15 s and 60 s changes at t−180. The
original model adds A's flag to both histories. The later check
adds just the flag to B's history, also estimating expected flag
probability from B alone. The last column replaces the new flag
with the fraction of the previous four bins with starts. Both later
comparisons followed inspection of earlier scores. Lower log loss
wins. Average recipients within dates, then dates equally.

| Held out | Turns / minutes | B | Both | Both + flag | B + flag | B + earlier fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 6/65 | .30161 | .30489 | .30514 | .30099 | .30726 |
| 244/245 | 8/86 | .28834 | .31605 | .31390 | .29060 | .28430 |
| 255 | 12/302 | .26072 | .35860 | .36496 | .24848 | .25005 |
| 259 | 5/46 | .44062 | .48418 | .47510 | .42201 | .42169 |
| 2019 | 31/499 | .32282 | .36593 | .36477 | .31552 | .31583 |
| With pre-cue travel | 23/396 | .33982 | .38137 | .38096 | .33546 | .33447 |
| 2017, trained on all 2019 | 14/137 | .50834 | .53043 | .53156 | .52497 | .50654 |

**The two-history update loses to B on every 2019 date.** Even
assigning each turn a flag and each non-turn a zero with hindsight
only gets to .33821. This minimizes loss row by row because the
fixed update increases log odds with the flag. No retiming of the
binary flag alone can beat B here with those fits and rows fixed.

**B plus the flag saved .00730**, positive after dropping each date
(.00354 to .01049). Errors at .5 went from 37 to 35, compared
with 59 to 67 for both histories. Yet 442/1,999 rotations within
recipient and UTC hour matched or beat B plus the flag. Their exact
mean loss was .31751. Using the entire hour's flag rate gave .31656,
a retrospective check using future data. Requiring pre-cue travel
and removing date 259 reversed the gain (.24857 to .25013).
On both earlier dates combined only 1/30 marked vs 13/107 other
minutes turned. Too few events to judge transfer. The advantage
does not pass the timing control.

### Does timing matter within a dive?

In a [later check](../../experiments/buzz-within-plan.md) following
@Waland2's [#547](https://github.com/DenisSergeevitch/whales2human/pull/547),
we held B's forecast and expected flag probability fixed. Rotate
A's flags among the same recipient's eligible minutes in one dive.
A dive here is an uninterrupted series of baseline minute readings
≥20 m, possibly partial. Then keep travel direction and B's two
previous buzz flags fixed too.

| Preserved on B | Movable minutes / turns | Mean rotated loss | Rotations as good as .31552 / 1,999 |
| --- | ---: | ---: | ---: |
| Dive | 415 / 25 | .32069 | 86 |
| Dive and direction | 250 / 15 | .31802 | 261 |
| Both plus two prior flags | 171 / 9 | .31638 | 665 |

The actual mark beat 95% of shifts only under the loosest control.
Finer comparisons also leave fewer turns where the flag can change.
Dropping 259 under the strictest comparison put the actual loss
.00101 above the mean rotation. On the 396 decisions with pre-cue
travel, 331, 706 and 956 shifts matched or beat the real timing.
On the coarser black trace the counts were 97, 119 and 1,100
(430, 551 and 1,275 requiring pre-cue travel). Shared dive phase
and recipient activity remain plausible explanations.

### Does the most recent minute matter?

**A flag three minutes earlier beat the cue.** Following
@weals-theater's [#903](https://github.com/DenisSergeevitch/whales2human/pull/903)
on the timing of feeding before descent, we [compared the same five
minutes](../../experiments/buzz-within-plan.md#does-the-most-recent-minute-matter)
before each turn forecast. Keep B's fitted history and expected
flag probability fixed. In the same update use the cue flag, one
of the four previous flags, or the fraction of all five with a
start. The fraction retains the amount of activity and discards
its order. Only 188 of 499 decisions, including 16 of 31 turns,
had both kinds of flag.

| Decisions | B alone | Cue | 1 min earlier | 2 | 3 | 4 | Fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2019, 499 | .32282 | .31552 | .31845 | .31899 | .31160 | .31622 | .31563 |
| Pre-cue travel, 396 | .33982 | .33546 | .33812 | .33547 | .32856 | .33728 | .33456 |
| Black line, 816 | .24146 | .23767 | .23837 | .23970 | .23509 | .23730 | .23730 |
| 2017, 137 | .50834 | .52497 | .50815 | .51332 | .51060 | .49612 | .51005 |

The cue beat the fraction by .00011 on all four 2019 dates
combined. It lost on dates 244/245 and 259 and after omitting
either 241 or 255. Choosing one lag per date for both recipients
gives 625 schedules. **269 matched or beat the cue**, including the
cue itself. This count compares forecasts. It gives no probability
under random timing. These dates were already examined. The
three-minute advantage supplies a counterexample to recency and
does not establish a response delay.

## Coverage limits the comparison

Use the black pressure line and the magenta line showing depth during
clicking. Of 1,726 original decisions, 112 lacked a baseline plot
for 259a, 756 fell outside a single panel, 325 had gaps over 3 s
and 34 failed the renewed motion or depth checks. The dense sample
**depends on continued clicking**, including after prediction.
The black line alone admits zero five-minute windows at this cap.
Treat these as retrospective scores on selected records.

- Allowing 6.1 s gaps gave 35/820 and seven informative matches.
  Black alone gave 33/816. B plus flag saved .00379 on black alone,
  yet the earlier fraction again did as well (.23732 vs .23767).
  Moving the combined plots −3 or +3 s gave 31/493 and 30/493
  turns at the original cap, with three and four informative pairs.
- For 2017, 91 of 343 decisions fell outside, 108 failed coverage,
  seven failed motion or depth. The original exposure clocks passed
  without searching offsets. These are [previously seen dates](buzz-mean.md).
- A separate PDF reader agreed on every eligible row and turn at
  both tested resolutions. Subsecond rounding changed one retreat
  by .32 m and 18 final motion values by over .1 m (maximum .85 m).
  The check uses the same source times and verifies the score
  equations separately. Neither implementation recovers the
  original unplotted samples.

Seek new dates with pressure recorded independently of click activity
and the same feeding train traced from one wearer to the other.
Leave the [arrival question](../../experiments/buzz-slowing-plan.md)
open.

## Did the train reach the other tag?

**No feeding arrival is verified.** One 2017 marked turn had
matching rapid sequences, but both whales were buzzing. Which
one came first depends on how depth is used to set the clocks.

Following [#505](https://github.com/DenisSergeevitch/whales2human/pull/505)
by @weals-theater, we aligned [click lists](../../SOURCES.md#s300t-time-and-depth-at-clicks)
to the plots. We knew the turn outcomes and the earlier search for
shared patterns. [Plan and changes](../../experiments/buzz-ffi-arrival-plan.md)
· [Replay](../../experiments/README.md#pulse-checks-before-plotted-turns).

Look for 20 consecutive clicks on both tags with gaps ≤100 ms.
Require gaps to agree within 2 ms, all paired times within 2 ms
of a common offset and that offset within ±5 s. Start on A
inside the earlier cue bin. We also tried ±60 s, widening the
bin by 5 s each side and reversing B's intervals. This tests
compatibility. Detection lists can omit arrivals, include the
wearer's own clicks or contain copies. A zero is no proof of silence.

| Recording | Covered decisions | Marked turns | Close forward match before a marked turn |
| --- | ---: | ---: | --- |
| 255 and 259 | 348 | 7 | 0, including wider bin |
| 241 | 65 | 2 | Excluded by clock check, 0 on alternative clock |
| 244/245 | 86 | 1 | No 244a list |
| 182 and 186 | 137 | 1 | 1, also matches in reverse |

All seven marked turns on 255 and 259 had a rapid segment on A.
Allowing ±60 s produced four forward matches and five reversed.
The ±5 s test also matched 15 of 109 marked **non-turns**.
The raw tag-on times gave zero close forward matches before the
nine searchable 2019 marked turns.

### Four of seven misses had no nearby rapid candidate

[After @abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/300#issuecomment-7919635759)
we [checked the lists](../../experiments/buzz-ffi-arrival-plan.md#what-could-the-seven-misses-exclude)
before comparing rhythm. For the seven 2019 turns, six had at least
one B detection within 5 s of a rapid start on A (plus the 2 ms
tolerance). **Only three had a rapid start on B that close**, all
on 259b (rows 16432, 16554, 16565). None matched forward. Row
16554 matched in reverse. At 60 s the counts were seven with a
detection, six with a rapid candidate and four with a forward match.
No amount of relaxing rhythm agreement alone can fix missing
candidates at the original time limit.

We reproduced the contributor's [measurement control](https://github.com/abarsegov/whales2human/blob/05e56ae2796467b33e5d00b5302f6e82341133dd/experiments/rapid-results.md).
On 5 September 2019, **both tags were on one whale**. Among 558
comparable minutes across all phases, both flagged the same 230
feeding minutes. List 248b had a rapid start in 229 of those and
248a in 16. Of 213 with starts on b only, 212 still lacked one on
a after widening both bin edges by 5 s.

On a separate grid of 534 minutes covering the overlapping click
lists, only 14/237 rapid bins on b matched a, versus 14/15 in the
other direction. Reversing the receiving intervals gave 12 and 11.
The minute labels may share processing. This single attachment
cannot separate recording, annotation and extraction differences
or estimate detection rates across whales. **Zero verified arrivals
does not rule out exposure.**

### The ambiguous July 2017 overlap

The original clock fit failed for 182a. On the
[published recording clocks](search-time.md#recording-origins)
the cue at 182b row 20867 began at 20:22:16.2 UTC. A turn on
182a followed row 19661. The [buzz annotations](../../SOURCES.md#s101b-buzz-tables)
put A's buzz 17.9–30.2 s into the cue bin and one of B's own
buzzes at 3.1–27.3 s. All 26 matching windows began at 19.60–19.92 s
on A and 16.85–17.47 s on B. **Each falls inside the respective
wearer's annotated buzz.** These overlapping windows do not give
26 distinct exchanges. The longest match had 24 clicks. Reversing
the gaps yielded 30 matches of length 20. One of 20 deliberate
clock shifts gave 55. There was also a close match before an
unmarked turn on 182b at row 20874.

The compatible offsets put B first by 2.38–2.75 s. That order
is conditional. Minimizing each tag's median absolute depth error
in the preceding ten minutes shifted B relative to A by +3.8 s.
Then 26 of 63 matches allowed B to come second. Allowing a constant
depth bias by centering the residuals gave +.5 s, with zero of 32
in that order. The following ten minutes gave +2.4 vs +1.0 s.
The cue bin itself gave +12.6 vs −.1 s. These are sensitivity
checks with correlated depth products. Neither the direction nor
the source of a received buzz is established.

### Clock exclusions

Fit an integer adjustment within ±120 s of attachment on the first
half, check the second half separately. For 2017 we started with
the rounded attachment minutes. The initial 182a fit failed
(late median error 69.93 m). T-127's 16:55:53 origin gave 4.44 m
and passed. The initial 241b fit gave 10.55 m and failed. Using
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)'s
4230.11 s after the fitted 241a origin reduced that to .27 m but
left **482 first-half observations**, below the planned 500. The
alternative clock stays excluded. Keep the original location of
every movement decision. No extra dates or new sound assignments.

### Could these pulses travel between the whales in time?

**None of 5,404 candidate windows fit the estimated direct path
under the main assumptions.** The first ±5 s timing screen was too
narrow. Following @eugeneasib's
[#649](https://github.com/DenisSergeevitch/whales2human/pull/649),
we reopened the full ±60 s search at row 19661. The
[reconstructed positions](../../SOURCES.md#s300a-buzz-arrival-audit)
put 182b and 182a about 18 km apart. At
[1,500 m/s](https://oceanservice.noaa.gov/facts/sound.html), sound
would take about 12 s. The range is an estimate, and the clicks alone
cannot establish which tag recorded an emission.

Use A's position at the buzz start and interpolate B's between
the two flanking buzz starts. Adding plotted depth differences
gives 18.07 km. Using either B endpoint or the annotated start
depths changes this by less than .01 km. Positions at nearby signal
starts give a wider horizontal range of 18.04–18.34 km. One such
position was over four minutes after the cue bin began.

For an illustrative direct path, take 18.0–18.5 km, allow 1 km
error at each end, speed 1,400–1,600 m/s and ±2 s relative clock
error. Thus B minus A on the working clocks must lie between
16/1.6 − 2 = **8 s** and 20.5/1.4 + 2 = **16.64 s**. All 20-click
matches from the full minute also fit inside the one annotated
A buzz. None had a compatible delay in this interval. The closest
ones on either side ended at −2.38 s or began at +16.99 s. Direct
timestamp subtraction independently recovered that gap. The
initial 18.2 km upper bound gave the same decision.

| Assumption changed | Forward windows | B intervals reversed | Longest forward run |
| --- | ---: | ---: | ---: |
| None | 0 | 0 | — |
| Allow 3 km per endpoint | 20 | 6 | 26 clicks |
| Use the extreme +12.6 s clock correction instead of ±2 s | 23 | 30 | 24 clicks |

With the other bounds fixed, a relative clock allowance of **2.35 s**
would admit a forward match. All five other local clock estimates
gave zero. Every forward match under either relaxation fell inside
B's own annotated buzz. For the original 26 windows even the
extreme clock change at 1,500 m/s needs at least 1.37 km slack
per endpoint. At 1,600 m/s, 1 km per endpoint and that same
correction, 22 pass the minimum travel time. The result depends on
assumptions about clocks, positions and direct propagation. No
arrival is verified, and missed pulses or later echoes remain possible.
[Plan](../../experiments/buzz-range-plan.md) ·
[Replay](../../experiments/README.md#travel-time-on-the-july-overlap).

### Motion between position estimates

**One of the 5,404 windows fits only under a wider timing allowance
for the caller's positions.** Following @weals-theater's
[#953](https://github.com/DenisSergeevitch/whales2human/pull/953),
we allowed both whales to move at up to 10 m/s. Use all 11 fixes
on 182b (A) and 23 on 182a (B) within 300 s either side of bin
start. Then substitute 11 [minute positions](../../SOURCES.md#s148m-norwegian-minute-records)
on A. These may share the underlying track. B lacks minute positions.

Take the chord between each pair of fixes at the recorded depths
on a sphere of radius 6,371 km. For the first pulse, widen each
distance in metres by 2,000 plus 10 times the combined age in
seconds of both fixes, counting absolute time in either direction
and two extra seconds per tag. Keep the same ±2 s relative clock
and sound speeds. A candidate must fit all 253 distance bounds.

| Positions on A | Fits at 10 m/s | Least speed allowance for any first pulse |
| --- | ---: | ---: |
| Signal starts | 0 | 70.84 m/s |
| Minute starts | 0 | 27.09 m/s |
| Minute starts ±60 s | 1 | 9.19 m/s |
| Anywhere inside the minute | 0 | 16.14 m/s |

The surviving match spans 19.551–19.984 s on A and 36.545–36.978 s
on B after 20:22:16.2 UTC. All 20 pulses fit a common offset near
16.992 s under that allowance. Both sequences sit inside their
wearers' [own buzzes](#the-ambiguous-july-2017-overlap) (S101B rows
2629 and 2485). No reversed sequence passed in 4,874 comparisons.

Adding 60 s to the age also allows a position from **before** the
minute. After seeing the match we took the farther edge of each
minute instead. Even the first pulse then failed. These speeds
measure the allowance required by the calculation. No track
precision or reception is established.
[Plan and follow-up](../../experiments/buzz-range-plan.md#allow-motion-between-fixes)
· [Replay](../../experiments/README.md#travel-time-on-the-july-overlap).

## Does later feeding carry more weight?

**Retire this recency rule.** Giving later marked minutes more
weight made next-minute turns harder to predict than simply counting
marked minutes. Reversing the order did better. Two dates favored
each direction, so this supplies no reliable alternative delay.

@TeaOwl with Codex · [#3355](https://github.com/DenisSergeevitch/whales2human/pull/3355) · [Plan](../../experiments/buzz-turn-recency-plan.md)
· [Replay](../../experiments/README.md#norwegian-turns-between-minute-readings)

The [five-minute comparison above](#does-the-most-recent-minute-matter)
already found that a flag three minutes earlier beat the latest one.
We asked whether a steady preference for newer marks still helps when
the number of marked minutes and their absolute spacings stay fixed.
Unlike [#613](buzz-order.md), the endpoint is a turn in B's plotted
depth, not another buzz. This is exploratory on the same four
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) deployments.
Use the [S164F assignments](../../SOURCES.md#s164f-double-deployments)
and [S300F plots](../../SOURCES.md#s300f-norwegian-depth-plots) above.
We knew the earlier scores. No new encounter or verified reception.

Use the black trace with the 6.1 s gap limit to include pressure
between detections. Of 8,774 B minutes, 1,796 lacked usable B history,
2,359 were shallow, 1,912 failed travel, 976 lacked A history and five
lacked follow-up. Of 1,726 candidates, 112 lacked a panel and 756
fell outside one. Eleven failed depth or travel again and 31 were
slowing or turning. Keep 816 decisions with 33 turns. Require a
retreat of at least 10 m from the next minute's extreme and 3 m
in the last 15 s. Later pressure is used to determine coverage
and outcomes only.

Use [@sergey-nechaev's plot audit](../../experiments/buzz-marks/README.md)
on the ten pages from [#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334).
Restoring 140 flags on 244a and 117 on 255b changes neither decisions
nor turns. Turns after a marked latest minute go from 10/237 to
11/284. A zero can include ongoing feeding. A's last minute ended
60 to under 120 s before prediction. Shared dive phase or prey,
uncertain sources, echoes and unknown travel time preclude attributing
movement to a particular sound.

### Keep the amount fixed

Refit [#300's forecasts](../../experiments/buzz-within-plan.md)
on the other three deployments with both directions and overnight
records together. From B's movement, strokes and buzz history estimate
turn log odds and the probability q of A's latest flag. Add log(1.5)
times the difference between A's five-minute marked fraction and q.

For the proposed update also add log(1.5) times the dot product of
the five flags from oldest to newest with (−2, −1, 0, 1, 2) divided
by six. Reversal negates this extra term. A second control averages
loss over all 120 position permutations. Scores are natural log losses,
averaged within recipient, then date, then equally over dates.
Earlier and later columns show turns per decision by the sign of the
dot product. Ties leave the fraction, later and reverse forecasts identical.

| Date group | Turns / rows | Earlier | Later | Fraction | Later emphasis | Reverse | Permuted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 8/113 | 0/16 | 2/19 | .261934 | .260413 | .263572 | .261987 |
| 244/245 | 9/123 | 4/31 | 2/31 | .235325 | .237316 | .233597 | .235468 |
| 255 | 10/495 | 2/66 | 0/57 | .180380 | .179677 | .181596 | .180581 |
| 259 | 6/85 | 2/15 | 1/24 | .257654 | .260491 | .255032 | .257759 |
| All | 33/816 | 8/128 | 5/131 | .233823 | .234474 | .233449 | .233949 |

Thirteen turns have nonzero order and all four groups have both
signs, clearing the support rule. Instead of saving .001, the update
costs .000651 against the fraction and loses both controls. Omitting
each date in order gives savings of −.001375, −.000204, −.001102
and +.000078. On 244a row 5458 the history 11100 lowered the forecast
before a turn, increasing loss from 2.427 to 2.613. In the opposite
direction 245a row 6013 had 00001 and turned, reducing loss from
2.692 to 2.567.

B alone scored .236098. The latest minute scored .233820 and the
one three minutes earlier .231792. On the original black sample
without repair those scores were .241461, .237669 and .235087,
reproducing the earlier ranking. A failure of this timing rule
does not reject all information in the amount of activity.

| Check | Rows | Fraction | Later emphasis | Reverse |
| --- | ---: | ---: | ---: | ---: |
| Original flags | 816 | .237304 | .238087 | .236770 |
| Repaired, earlier travel required | 643 | .252622 | .253815 | .251731 |
| Repaired, combined trace | 499 | .314290 | .315216 | .313813 |
| Repaired, graph −3 s | 817 | .217321 | .217559 | .217353 |
| Repaired, graph +3 s | 812 | .205394 | .205802 | .205246 |
| Exclude affected dives instead | 586 | .232769 | .232149 | .233671 |

Exclusion reverses the direction but saves less than .001 with
only six turns of nonzero order. Do not compare absolute losses
across samples.

### Would a gentler preference help?

The proposed oldest weight is .2 − 2/6, below zero. After seeing
the scores we [planned a slope check](https://github.com/TeaOwl/whales2human/commit/e0814fd33418efeda3eb667170ab734ee57cdb40).
Multiply the extra term by a common factor. At zero, the derivative
of loss is the weighted average of that term times the fraction
forecast probability minus the observed outcome, with the difference
taken before multiplying. It is +.00051237. The second derivative
averages the squared term times p(1−p), so loss cannot decrease for
any positive factor, including all factors up to .6 that keep every
weight nonnegative. This holds on the full repaired sample with
these fits fixed. Without 259 the derivative is −.00022644 and the
argument fails.

A separate scan reconstructed choices, flags, turns and predictors.
A second PDF reader checked turns. A separate score equation solver
and explicit permutations reproduced the losses. Finite differences
checked the slope. These overlapping decisions still represent only
four deployments. Seek fresh synchronized pairs with arrivals and
pre-cue paths before testing a different order rule.

### How much of the gain comes from turns near B's own buzz starts?

After [the 2017 example](https://github.com/DenisSergeevitch/whales2human/pull/3358),
we [checked](../../experiments/buzz-turn-recency-plan.md#attribution-check-after-the-2017-example)
the already scored 2019 trials. The latest flag and the five-minute
fraction both improved on B alone in aggregate. Could that entire
advantage come from turns during B's own hunting?

Use the [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) circles
on B's validated black-trace panels. Two readers agreed within .003 s
on the horizontal centers of 1,114 circles on nine pages. That checks
extraction only. True clock error and the spacing of depth vertices
are much larger. All 33 extremes had 30 s of plot on both sides.
The first furthest vertex can be slightly before the decision since
the starting depth uses the last available vertex.

Replace each forecast with B alone only on turns with a start in
[−15, 15) seconds around that extreme. Keep the original denominators
and all 783 nonturns. Positive values give log loss saved over B
alone. This attributes past errors using later events. It cannot
be run as a forecast.

| Date group | Nearby / turns | Of nearby, A marked | Latest before → after | Fraction before → after |
| --- | ---: | ---: | ---: | ---: |
| 241 | 2/8 | 1 | −.001197 → −.002438 | −.004253 → −.003197 |
| 244 | 8/9 | 1 | −.002184 → .001166 | −.001706 → .000076 |
| 255 | 8/10 | 3 | .004124 → .003977 | .003590 → .003525 |
| 259 | 1/6 | 1 | .008369 → .005203 | .011469 → .009121 |
| Equal dates | 19/33 | 6 | .002278 → .001977 | .002275 → .002381 |

Rotating starts within each centered minute by the same 0 to 59 s
gave 15.97 coincidences on average. **24 of 60** rotations reached
19 or more. Remaining savings averaged .001564 and .002031, with
42 and 33 rotations respectively at or below the observed values.
These are descriptive controls, including identity. The overlapping
decisions do not yield 60 independent samples. Omitting one date
from scoring left .000902 to .003449 for latest and .000135 to
.004241 for fraction. Shifting the graph −3 and +3 s gave 22/34
and 18/32 coincidences, leaving .002917 and .001765 for latest,
.002822 and .002413 for fraction.

**The narrow substitution did not erase either gain.** On 259b,
row 16565 had a start 5.44 s before the extreme. Rows 16432, 16554
and 16640 also had marked A minutes and profitable turn forecasts,
but their nearest B starts were 19.98, 25.43 and 17.24 s earlier.
In a post hoc check using the full [−30, 30) seconds, **28 of 33**
turns had starts. Latest savings fell to .000425 and fraction to
.001399. Only one of the five other turns had a marked A minute
(244a row 5519). Without date 255 the wider latest comparison
changes sign. Indeed, on 255 all ten turns were replaced and
the .004395 saved by latest there comes entirely from nonturns.

Thus positive aggregate savings can coexist with very little evidence
about an individual turn outside B's own feeding activity. A plotted
start says nothing about buzz duration. Neither a missing circle nor
a start outside the chosen window establishes inactivity. Prey,
shared dive phase and unmeasured travel time remain alternatives.

### Does the extreme fall inside a buzz?

**Eight of 33 extremes fall inside a BUZZ interval on B.** These
eight turns account for 90% of the aggregate saving from the latest A
flag. This is an exploratory attribution of errors on the same four
dates. It leaves the failed order comparison intact.

[After scoring the plots](../../experiments/buzz-turn-recency-plan.md#event-times-after-the-plot-analysis)
we read [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
from Burslem, Miller and Isojunno, with credit to the 3S field and
annotation teams. All 2,912 BUZZ entries on the eight study tags have
positive durations. Use GMTtime through GMTtime plus duration,
excluding the endpoint. The check uses annotated intervals on the
same recordings. An annotation does not establish who heard a sound
or resolve every click within a train.

#### Which 257 minutes?

[@aklto's #3271](https://github.com/DenisSergeevitch/whales2human/pull/3271)
reported 141 and 116 additions. [@Waland2's #3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
motivated this independent forecast check. We reproduced 141/116
by converting S300F overview pages 218 and 298 to SVG and applying
the merged slow-click-hunt-over reader on printed hours. The same
overview pages with the [#2964 reader](../../experiments/buzz-marks/README.md)
gave 140/117, as did the original detailed repair. Only two added
flags differ. Here is the nearest start relative to the S160W
minute boundary in seconds. Positive falls inside this minute.

| Tag and one-based row | PDF overview | SVG overview | Event time |
| --- | ---: | ---: | ---: |
| 244a 5379 | −0.039 | +0.080 | −0.559 |
| 255b 14429 | +0.017 | −0.059 | +0.041 |

Round event starts to milliseconds for the minute join. Adding starts
only to finite zero flags on those two tags reproduces **every**
detailed repair. This is agreement about bins under the archived
clocks, not evidence of millisecond accuracy in the water. Replacing
the detailed flags with SVG changes six B predictor vectors and eight
five-minute A histories, including one latest flag. All 816 outcomes
are unchanged. With SVG the later tilt still loses to equal weights
(.234273 vs .233649) and reversal (.233302). The derivative stays
positive at .000485. Event times restore the original scores exactly.

#### Loss attribution by date

Use the plotted first furthest vertex, as above. Substitute B-only loss
at overlapping turns with weights and fits fixed. These future events
are available only for scoring. Four of eight overlapping turns have
A's latest flag set.

| Group | Overlap / turns | Latest saving left | Fraction saving left |
| --- | ---: | ---: | ---: |
| 241 | 1/8 | −.003241 | −.004001 |
| 244 | 3/9 | −.003316 | −.000822 |
| 255 | 2/10 | .004509 | .003974 |
| 259 | 2/6 | .002992 | .006910 |
| Equal dates | 8/33 | .000236 | .001515 |

Latest saving falls from .002278 to .000236. Omitting either 255 or
259 from this last comparison makes it negative. Requiring coverage
throughout ±3 s leaves four overlaps and .000736 latest saving.
Allowing any intersection gives 14 and .000368. Shifting all extremes
by each integer second from −30 through +30 gives 5.16 overlaps on
average, 14 of 61 shifts at least eight and mean remaining latest
saving .001670. The shifts share events and include zero.

The earlier 15 s proximity check missed 259b row 16640. Its buzz
started about 17 s before the extreme and continued for another
42 s after it. Conversely 255b row 14505 nominally falls less than
0.01 s before the end, too close for confidence. An independent
minute join, score-equation fit and second PDF extraction reproduced
the labels and losses. The difference between near starts and
ongoing intervals limits what a minute flag can establish.

## Two winning clocks share one turn

**Later feeding marks beat the two alternatives at only two of
60 minute origins. Both wins depended on the same turn.** At the
other 58 origins the later weighting lost to both equal weighting
and reversal. So the ranking can change with the clock. These are
two July 2017 deployments viewed repeatedly.

@TeaOwl with Codex · [#3358](https://github.com/DenisSergeevitch/whales2human/pull/3358) · [Plan](../../experiments/buzz-grid-origin-plan.md)
· [Replay](../../experiments/README.md#norwegian-turns-between-minute-readings)

[The 2019 test](https://github.com/DenisSergeevitch/whales2human/pull/3355)
found that emphasizing the newer of five feeding marks raised forecast
error. We tested whether the direction of that comparison holds for
every minute origin. This parallels the [May clock check](buzz-blocks.md)
on other animals. The 2017 results above were known. This is exploratory.
S148M was unavailable for this run, so the forecast uses only the
plots. It tests the weighting rule with a different baseline.

### What counts as a turn?

Use [Kvadsheim et al., S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
Appendix B pages 94/110 and 132/148. Both directions share a clock
relative to the [S101T](../../SOURCES.md#s101t-paired-tag-times)
first pass used above. Keep each deployment intact across midnight.
Read B's black pressure line and A's plotted buzz starts. Require
360 s of A history and 300 s of B history plus 60 s of B follow-up.
Use the last vertex available by each boundary. No gap exceeded 6.1 s.
B must be at least 100 m deep, travel at least 20 m each minute for
two minutes in the same direction and continue at least 3 m over
the last 15 s without backing off more than 2 m from the extreme
in that interval. Over the next minute require a retreat of at least
10 m from the new extreme with at least 3 m back in the final 15 s.

Every integer second in joint coverage belongs to one grid by its
remainder modulo 60. Counts sum over grids. Overlapping windows
can score the same physical turn many times.

| B | Covered seconds | Fail depth or travel | Fail recent motion | Eligible seconds |
| --- | ---: | ---: | ---: | ---: |
| 182a | 11,702 | 8,514 | 254 | 2,934 |
| 182b | 11,703 | 10,903 | 124 | 676 |
| 186a | 11,105 | 6,610 | 128 | 4,367 |
| 186b | 11,163 | 4,634 | 216 | 6,313 |

A's five binary flags run from 360 s before the decision up to
but excluding 60 s before it. Predict from their fraction, B's depth,
its recent movement and feeding history, and the current depth gap.
Train penalized logistic regression on the other deployment using
its chosen grid. Keep this fit fixed across forecasts. To favor later
marks, add log(1.5) times the dot product of oldest-to-newest flags
with (−2, −1, 0, 1, 2) divided by six to fitted log odds. Subtract
that term for reversed order. Reversal keeps the number and absolute
spacing of marks. A zero allows ongoing clicking.

### Scores across origins

Average natural log loss first within recipient, then equally over
recipients, dates and grids. Lower is better. Each grid had both
recipients and at least one turn per deployment. The ranges below
are over grids. The nonzero column counts turns for which order
can change the forecast.

| Deployment | Decisions | Turns | Nonzero | Fraction | Later | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 53–65 | 5–13 | 0–6 | 1.024585 | 1.028766 | 1.020423 |
| July 5–6 | 174–183 | 2–5 | 0–3 | .174209 | .174752 | .174287 |
| Equal dates | | | | .599397 | .601759 | .597355 |

Errors are large on July 1. A few decisions on 182b carry half
that date's weight. At −6548 s on 182b, 11100 preceded a turn.
Loss rose from 6.091 to 6.293. The later rule lost to both alternatives
on 57 grids for July 1 and 43 for July 5–6. Letting dates choose
origins separately gives 3,600 schedules. Later loses to both on
3,498, beats both on 73 and lies between on 29. These counts are
sensitivity checks. They cannot supply independent significance tests.

| Common origin in s | Fraction | Later | Reverse |
| --- | ---: | ---: | ---: |
| 0 | .470681 | .470411 | .471308 |
| 1 | .569845 | .573380 | .566687 |
| 51 | .514948 | .514823 | .515419 |
| 52 | .640449 | .644457 | .636793 |

Changing the grid changes training rows and eligible turns as well
as cue bins. After seeing the two wins we [planned a check](https://github.com/TeaOwl/whales2human/commit/d3cb1934355c2209c53839148176a00ebb98677a)
replacing the later forecast by the fraction at one turn at a time,
without changing any other prediction or weight.

| Origin | B | Decision second | A flags | Saving on grid after replacement |
| --- | --- | ---: | --- | ---: |
| 0 | 182a | −15780 | 00010 | −.000067 |
| 0 | 182a | −13080 | 00010 | −.000067 |
| 0 | 182a | −6780 | 00110 | −.000065 |
| 51 | 182a | −15789 | 00010 | −.000267 |

Each row alone removes the corresponding win. All four still qualify
and turn a second later with unchanged flags. A second earlier only
−13080 changes outcome. A subsequent inspection found the first and
last rows share the same unique depth maximum at **−15775.168 s**.
From there 182a climbs 29.14 or 21.62 m by the respective endpoints.
Thus either winning clock relies on one and the same turn.

### Timing checks and limits

At the [#127 recording origins](search-time.md#recording-origins),
220 of 222 plotted starts have an [S101B](../../SOURCES.md#s101b-buzz-tables)
start within 3 s. The worst discrepancies on 182a/b are both below
.045 s. The exceptions on 186a/b are 8.75 and 17.94 s at −9108.25
and −10213.66 s. We initially included a legend symbol per page
outside every forecast window. Removing these changed no forecasts.
Using S101B instead also leaves 58 common grids losing to both
alternatives. Moving A marks by −3 or +3 s leaves 55 or 59.
Requiring earlier sustained travel leaves no turns on at least
one date for origins 28 through 43. We abstain on that comparison.

An independent scan of PDF operators and a separate solution of
the fit equations recovered all 14,290 decisions and turn labels.
Six five-bin A histories changed at rounded boundaries. Both readers
found the same two winning origins and the same shared maximum.
The records may reuse the same annotations. They cannot establish
direct arrivals, exclude echoes, identify who heard a sound or
separate shared prey from a response. The invariant ranking fails.
Do not select a preferred clock from these dates.

### Was 182a already pursuing prey?

The turn shared by the two winning common grids falls **inside
182a's own annotated buzz**. That gives a competing explanation
for the movement. We cannot date prey capture or establish whether
the other animal's earlier sound reached this tag.

After identifying the shared peak we [planned an attribution and
click check](https://github.com/TeaOwl/whales2human/commit/b31de2597a8404f963ec2c6dd2664351ff7013c3).
The strong prediction that this one peak also accounts for all
73 wins with separate clocks **failed**. On 182a, 29 decisions
from −15804 to −15776 s use the same maximum. For all 3,600
schedules, score the fraction instead of later weighting there
alone, keeping training, membership and averaging fixed. Of the
73, 17 lose the win over the fraction and **56 still beat both**
controls. No new wins appear. With origins 0 and 1 s respectively
the saving over the fraction drops from .000350 to .000013 but
remains positive. This intervention uses hindsight.

On the [#127 clocks](search-time.md#recording-origins), times
relative to the first pass in seconds, the [S101B](../../SOURCES.md#s101b-buzz-tables)
btab entries give the following sequence. Rows are one-based
positions after the header.

| Wearer | Row | Start | End | Interpretation |
| --- | ---: | ---: | ---: | --- |
| 182a | 2463 | −16031.5 | −16015.0 | Last own start before the −15789 decision |
| 182b | 2606 | −15946.0 | −15936.2 | Mark in the fourth of the five bins on both grids |
| 182a | 2464 | −15780.6 | −15765.5 | Includes the −15775.168 maximum |

The later 182a buzz begins 8.4 s after one forecast and .6 s before
the other. Moving 182a by +3 s changes the second ordering. Neither
±3 s change moves the maximum outside that buzz or produces overlap
with the earlier 182b buzz. Those are stress tests, not calibrated
uncertainty intervals.

We also checked [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
on those clocks. Over ±300 s around the maximum, the median absolute
difference between listed depths and interpolated black pressure
was 3.22 m on 182a (1,856 times) and .68 m on 182b (1,218).
Nineteen overlapping rapid windows of 20 listed clicks on 182a
span the maximum. These windows can come from one run.

During row 2606, 182b has 261 overlapping windows with gaps ≤100 ms.
Only 11 distinct finite-depth times on 182a fall in that interval.
There is no candidate 20-click rapid window starting on 182a even
when extending the interval 60 s on both sides. The nearest such
window ends 69.93 s before the start. This is insufficient coverage
for matching. It cannot demonstrate acoustic silence.

Using the [earlier timing criteria](#did-the-train-reach-the-other-tag),
we also moved 182a by every nonzero multiple of 10 s through ±100 s.
At +80 s the earlier own series can be compared to row 2606.
There are 4,705 compatible window pairs forward and 3,883 reversing
the 182a gaps within a ±5 s search. The +70 s control gives one
reversed match. All other shifted comparisons give zero matches.
Large numbers of overlapping matches can arise between different
bouts. A separate score solver, table scan and direct interval
intersection check reproduced the attribution and match counts.
