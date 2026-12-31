# T-300 · A feeding buzz did not reliably predict another whale levelling off

When one whale began a rapid series of feeding clicks, a second whale
sometimes went from steady climbing or diving to almost no net change
in depth. That happened in **28 of 546** forecasts after a buzz (5.1%)
and **53 of 1,180** without a marked start (4.5%). Giving the buzz
extra weight made the prediction worse on **three of four tag pairs**.
The second whale's own history gave the lowest average error.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots the buzz makes the forecast worse on two
pairs, and on average it saves .0006 instead of costing .0002. With the
affected dives left out it is three pairs again, and a cost of .0003. Two
losing pairs retire the rule, so it stays retired.

Retire this specific adjustment. The [continuous turn test](#does-the-other-whale-reverse-direction)
below found five informative comparisons. Prior slowing made the same
choices as the buzz in all five. [Matching on earlier slowing](#does-the-buzz-add-anything-beyond-prior-slowing)
left one informative comparison in 18 pairs. [Moving the minute boundary](buzz-origins.md)
assigned two different adult buzzes to the same calf turn. Neither
arrival was verified. Triggering on [the whale’s own slowing](buzz-braking.md)
exposed two May comparisons that a buzz update made worse.
Across [30 tests](buzz-grid.md), a uniform increase in turn odds
matched or beat the mark every time in May. Without May the mark
always made the average forecast worse. [Comparing two moments on
one whale](buzz-choice.md) cancels that general increase. Recent
marks lost on both dates with turns under all five movement scores.
Across [300 forecasts with disjoint windows](buzz-blocks.md), all
15 gains of at least .01 involve the same calf turn. None had
enough marked decisions and turns across dates.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · [plan and decisions](../../experiments/buzz-level-plan.md)
· [commands and all misses](../../experiments/README.md#buzzes-during-vertical-travel).

## What counts as levelling off?

Take a whale B at least 100 m deep. For two minutes it has moved
at least 20 m each minute in the same vertical direction. Will it
finish the next minute within 10 m of its present depth? A turn
within that minute can give the same result as swimming horizontally.

At B's minute boundary, use the latest complete minute on A that ended
at least 60 seconds earlier. In 2019 the gap was 66.2–113.8 seconds.
A mark means at least one terminal buzz start assigned to A by the
source team. Zero starts can include continued clicking. A buzz may
indicate a prey pursuit. It does not establish capture. We have no
pulse times or waveforms here to check echoes, precise alignment,
direct paths, separation or whether B heard A.

Compare three probabilities on identical minutes. Start with B's
depth, recent vertical changes, fluke strokes and buzz history.
Then include A's movement and earlier buzz activity and the difference
in depth. Finally raise the odds for a buzz and lower them for a
zero. The ratio at equal history is 1.5. A separate model estimates
how predictable A's mark was, so expected marks change the forecast
less. All fits use earlier deployments only. The
[fixed regression and score](../../experiments/buzz-level-plan.md#contest-and-decision)
give each whale equal weight in its pair and each pair equal weight.
Lower log loss is better. Counts below are unweighted.

## Test on four 2019 deployments

[Wensveen et al. and the 3S-2019-OPS team, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
identified the wearers and audited their click trains. Use their
baseline mask and the four pairs of [#160](https://github.com/DenisSergeevitch/whales2human/pull/160).
Keep both directions and overnight rows together. Exclude the
[S164F double deployments](../../SOURCES.md#s164f-double-deployments)
identified in [#164](two-tags.md). We used only b and c in experiment
8. Dates below are the first deployment dates in each pair.

| Pair, 2019 | Small changes after buzz | After zero starts | B alone | Both histories | Add buzz |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29, 241a/b | 17/229 | 21/479 | .186651 | .191804 | .189515 |
| Sep 1, 244a/245a | 3/39 | 14/191 | .256623 | .264476 | .266231 |
| Sep 12, 255b/c | 1/184 | 12/398 | .104863 | .102579 | .103561 |
| Sep 16, 259a/b | 7/94 | 6/112 | .224367 | .237791 | .238337 |
| **Total counts, equal-pair losses** | **28/546** | **53/1,180** | **.193126** | **.199163** | **.199411** |

Of 8,774 B minutes, 1,796 lacked eligible B history or period,
2,359 were shallow, 1,912 failed the travel rule, 976 lacked eligible
A history and five lacked B follow-up. All support floors passed.
The update reduced loss on 1,155 rows and raised it on 571. Of the
1,155 improvements, 1,127 were downward adjustments when
there was no mark and B continued to move more than 10 m net.
At a 0.5 cutoff no model predicted any of the 81 events. The test concerns
the quality of low probabilities, including the size of each miss.

- **A counterexample.** After a buzz on 255c (mtab row 15684), 255b
  had climbed 57.2 then 23.8 m by row 14680. The update raised the
  forecast from 28.3% to 37.0%. B reversed and went 23.4 m deeper.
  A reversal can still miss the target by a wide margin.
- **A costly zero.** At 245a row 6152, B had climbed 26.7 then
  34.4 m. With zero starts on 244a row 5517 the probability fell
  from 7.6% to 5.8%. B went just 2.3 m deeper.
- **A success.** At 259a row 16339, a buzz on 259b row 16636 raised
  the prediction from 5.3% to 7.5%. After climbing 88.8 then 70.1 m,
  B climbed only 0.9 m.

## Could a different comparison rescue it?

- **Earlier movement.** When B had yet to slow across its last two
  minutes, loss rose from .178545 to .180856 on 870 forecasts.
  Slowing within a minute remains invisible.
- **Timing.** Cycle A's flags among eligible minutes within direction
  and UTC hour, holding the histories fixed. In 1,582 rows the block
  contained both flags. Of 1,999 rotations, 196 did at least as well
  (plus-one tail .0985, mean loss .200867). This tests local order
  imperfectly since gaps separate eligible rows and relocated flags
  can disagree with the surrounding activity.
- **Dependence.** Dropping one pair gave savings from −.001094
  (omit 241) to +.000254 (omit 244/245). Dropping one hour of one
  pair gave −.001175 to +.000538. Counting only the first minute of
  each of 311 runs improved .255680 to .254370, still worse than
  B alone (.239912). Of 57 events with an adjacent earlier forecast,
  only the later window had a mark in five cases, only the earlier
  in six and 46 tied. Runs can start at a coverage boundary.
- **Post hoc checks.** Removing 241 erased the first-minute gain
  (.241696 to .242334). Pooling all 1,726 minutes gave a small gain
  (.173685 to .173256). The only winning pair provided 708 minutes.
  The 2019 baseline can resume after exposure. Restricting both tags
  to their first baseline block gave .191983 to .191590 on 1,132
  minutes, still worse on three pairs. Even choosing the best common
  nonnegative weight on the full test outcomes saved just .000014
  against both histories (weight .0778 on the log odds scale).
  None met the .001 target consistently. These are sensitivity checks.

## Earlier observations and limits

[Isojunno and the field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
supply development minutes. Use Start_UTC within this release only.
The [2005 hour discrepancy](buzz-depth.md#hour-labels) precludes
assuming absolute agreement with attachment times. Use the
[2005 pair](../../SOURCES.md#s95t-norway-deployment-clocks) 199a/b and
[2017 pairs](../../SOURCES.md#s101t-paired-tag-times) 182a/b and 186a/b
before the experimental runs. Holding out each pair in turn gave
the following errors.

| Held out | Small changes / forecasts | Both histories | Add buzz |
| --- | ---: | ---: | ---: |
| 2005 Jul 18 | 15/278 | .216309 | .216896 |
| 2017 Jul 1 | 11/98 | .399404 | .400778 |
| 2017 Jul 5 | 7/245 | .127214 | .127610 |

Of 6,123 rows the same exclusions in order were 2,914, 1,382,
1,068, 136 and two. The adjustment lost here too. The
[second calculation](../../experiments/buzz_level_check.py) by Codex
used another reader, matched forward from A and solved the regression
equations separately. All 2,347 matches, outcomes, probabilities
and losses agreed within 1e−8.

This exploratory reanalysis shares observations with
[T-95](shared-foraging.md), [T-174](gulf-ascent.md),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163),
[#179](https://github.com/DenisSergeevitch/whales2human/pull/179) and
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194).
Four test pairs leave considerable uncertainty. Dive phase, prey or
disturbance could affect both whales. A decisive follow-up needs new
pairs with acoustic arrivals measured at B, prey depth and continuous
tracks to distinguish a sustained change from a turn already underway.

## What the continuous records show

**Two apparent hits were turns.** On two occasions a calf finished the
forecast minute within 10 m of its starting depth. In both minutes it first
went over 23 m deeper. The original endpoint counts both as hits, so
it cannot distinguish a turn from staying at one depth.

This [follow-up plan](../../experiments/buzz-arrival-plan.md) checked
two 2016 encounters off Dominica, new to T-300 and already used by
[#291](https://github.com/DenisSergeevitch/whales2human/pull/291)
and [#305](https://github.com/DenisSergeevitch/whales2human/pull/305).
[Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers) supply
acoustic marks and wearer information. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
supply continuous pressure. **No buzz could be verified on both an
identified caller and the recipient.** We could retest the motion
criterion, but the original model needs complete histories, including
strokes and observed zero-start minutes. We have no new log-loss score.
The [release search](../../SOURCES.md#s300r-receiver-search) is bounded
by what was publicly accessible.

Use the first whole minute on the calf's file clock 120 to <180 s
after each mark. This places the mark in a completed minute with a
further minute of separation. Collapse duplicate decisions. Keep the
two 20 m changes and 100 m threshold. Check every pressure sample
from two minutes before to one minute after. Compare all eligible
minutes on the same track, including marked ones. These overlapping
comparisons cannot estimate the effect of receiving a buzz.

| Mark used | Eligible decisions | Ended within 10 m | Stayed within 10 m at every sample | All travel minutes, small endpoints |
| --- | ---: | ---: | ---: | ---: |
| Apr 24, observed on calf A's tag | 4 | 0 | 0 | 2/56 |
| May 12, adult tag, literal centres | 6 | 0 | 0 | 2/16 |
| May 12, same marks, corrected | 9 | 2 | 0 | 2/16 |

### April 24 · Sound on the calf's recorder

The authors assigned buzzes using the pulse spacing of neighbouring
clicks. Fig. 3m–p shows six blue clusters on the calf's recorder,
at about **2823, 9228, 9411, 15487, 15564 and 15820 s** in 115a.
Each has blue points in the corresponding angle panel. These are the
same clicks plotted twice. The first visible point approximates
receipt at the recorder. A direct path, exact first arrival, hearing
and the adult's identity remain unresolved. Exclude two red calf buzzes.

The second same-date file, 115b, lasts 9,494.8 s. The six clusters span
12,997.8 s. At most five can fit under any constant time shift, even
granting the entire file. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
has 45 coda rows for 115b and none for 115a to match across devices.
There is no basis here to assign the six sounds to 115b.

Two decisions lacked sustained travel. In the other four, the calf
climbed **84.6, 99.1, 16.3 and 97.8 m** respectively. It was already
slowing in the third case. Moving the marks five minutes earlier
left no eligible movements, and five minutes later gave 0/3. Both
±20 s checks gave 0/4. All 60 choices of integer minute phase gave
zero small changes on four or five decisions. This one calf offers
little power to test a rare event.

### May 12 · Two wearers, uncertain reception

Use Jocasta's adult marks and calf J's pressure. Nine cross-tag coda
matches with four or more clicks and each gap within 2 ms place the
adult clock 109.24–109.38 s ahead. Use 109 s as in #305. These codas
cannot verify the path of a subsequent buzz. Moving Fig. 1d circles
right and down by the .229 point stroke width reduced adult depth
error from 8.08 to 0.23 m. It moved marks 16.2 s later. Of 119,
78 literal or 79 corrected marks fall on the calf's record. The
corrected marks give 69 unique decisions. Of these 57 are shallow
and three fail prior travel, with full pressure coverage for the nine
remaining. Literal centres give 71 decisions, 62 shallow and three
failing travel.

Just one corrected mark (2597 s) overlaps a loud adult search strip
on the calf (2574–2629 and 2638–2774 s), even allowing 20 s.
It cannot identify the caller. At the corresponding 2760 s decision
the calf had descended 22.0 m then climbed 17.8 m, failing eligibility.
Unmarked intervals do not establish absence of sound.

| Decision, calf file s | Initial depth | Deepest point | Time to deepest | Final depth |
| ---: | ---: | ---: | ---: | ---: |
| 4980 | 262.40 m | 287.04 m | 30.16 s | 258.70 m |
| 15240 | 124.18 m | 147.83 m | 33.92 s | 122.84 m |

The corrected comparison gave 1/3 small endpoints five minutes earlier,
0/3 five minutes later and 0/7 or 2/8 at −20 or +20 s. Only 22 of 60
phase choices gave any small endpoint. Of 492 overlapping decisions
across those choices, 40 had small endpoints and **none** stayed
within 10 m throughout. These are repeated measurements on one day.

### Clock checks and next test

Fit each Fig. 1 trace to its own pressure by minimizing first-half
mean absolute error over integer offsets 0–3500 s. Offsets were 10 s
(115a, 10 Hz), 2342 s (133b, 12.5 Hz) and 1 s (133a, 10 Hz). Later
errors were 2.30, 0.16 and 0.16 m. April is less precise. Allowing a
linear rescaling of plotted depth fitted on the first half lowered
its later error to 0.96 m. All decisions use the original sensor
depths. The [independent recount](../../experiments/buzz-arrival-plan.md#decision-record)
recovered the six April times within 0.1 s of the first extraction.
This measures agreement reading the plot, not acoustic precision.

On new paired tags, match the adult pulse train on the recipient's
audio with clock and echo checks. Compare the original endpoint and
maximum displacement over the whole minute with the same prior
movement controls. [Replay](../../experiments/README.md#receiver-and-continuous-depth-check).

## Does the other whale reverse direction?

**The turn test is inconclusive.** In the Gulf of Mexico a whale
turned in **4 of 49** minutes following another whale's possible
feeding buzz, compared with **1 of 49** similar minutes without
a visible mark. Only five comparisons distinguished the predictions.
In all five, the whale's own slowing picked the same minute as the
sound, including the wrong one. That simpler comparison was chosen
after seeing the turns.

The [two Dominica turns](#what-the-continuous-records-show) suggested
the question. We [fixed the test](../../experiments/buzz-turn-plan.md)
before scoring the Gulf, a different encounter already examined
for [large rises](gulf-ascent.md) and [companion choice](trio-choice.md).
One group on one day can suggest a test. It cannot establish that
whales respond to one another.

### What would count as a turn?

At a minute boundary, take a whale at least 100 m deep that climbed or
descended at least 20 m in each of the last two minutes. In the last
15 seconds it must still have travelled at least 3 m that way and
finished within 2 m of its furthest point in that direction. This
screens out visible reversals. It allows a whale that has slowed.

Follow every depth reading over the next minute. A descending whale
must end at least **10 m above its deepest point** in that minute
and climb at least 3 m in the final 15 seconds. Reverse the signs
for a climbing whale. A whale can pass without crossing its starting
depth. For example, the top whale at local minute 773 continued
upward for about 21 s, then ended 14.3 m below its shallowest point.
Its net change was only 8.4 m.

### The Gulf comparison

The [SWSS team, S174G](../../SOURCES.md#s174g-gulf-trio) plotted
three tagged whales together on 11 September 2002. Use one marked
companion during the minute beginning three minutes before prediction.
The triangles may indicate feeding buzzes. The figure has no explicit
key. A control has neither companion marked. A blank cannot establish
silence. The two-minute gap leaves room for timing error. No paired
pulse, direct path, caller audit or reception can be verified here.

[Marques and Thomas, S300L](../../SOURCES.md#s300l-gulf-depth-series)
provide a second plot with three-second depths. Its deployment date
is inferred. Following [#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
and [#334](https://github.com/DenisSergeevitch/whales2human/pull/334),
use top, middle and bottom as B, C and A and add 37,732 seconds.
Each has 5,851 uninterrupted readings in the window used. Mean
absolute depth disagreement with SWSS was 15.76 m in the alignment
period and 16.41 m later, against 58.10 m later for the rival mapping.
Use the SWSS curve only to check alignment. All movements come from
the finer plot. The gap between plots warrants caution at a 10 m cutoff.

Across the 269 shared minute boundaries per whale, 15 decisions lacked
edge coverage, 138 were shallow, 409 failed sustained travel and eight
failed the final movement check. Of 237 remaining, ten had two marked
companions (one turn). Before matching, there were 4/53 turns with
one marked companion and 10/174 with neither.

Pair minutes of the same whale moving the same way, within 150 m in
depth and the same broad exposure category. Favor similar recent
movement, companion depths and movement, prior marks and proximity
in time. No minute used twice within a whale. Four single-mark and
125 no-mark minutes went unmatched. When just one minute of a pair
has a turn, give the marked minute a 60% chance against a 50% tie.
This tests which minute to favor, leaving the overall probability
of turning unspecified.

| Recipient panel | Matched pairs | Turn only after mark | Turn only in control | Neither |
| --- | ---: | ---: | ---: | ---: |
| Top | 17 | 2 | 0 | 15 |
| Middle | 13 | 1 | 0 | 12 |
| Bottom | 19 | 1 | 1 | 17 |
| All | 49 | 4 | 1 | 44 |

Mean squared probability error (Brier) fell from .25 to .20 on the
five disagreements. Omitting any one recipient gave .16–.227. We
required at least ten disagreements. Of 268 joint circular shifts
of the three mark series, **40** matched or beat the observed
6.12 percentage point difference after rematching. This preserves
the pattern of marks but can break links to the dive phase.
Shifts and overlapping minutes are dependent.

### Could the whale's movement already tell us?

The [additional check](../../experiments/buzz-turn-plan.md#decision-log-and-additional-falsification)
favored the minute in which the last 15 s accounted for a smaller
fraction of the previous minute's movement. The two fractions below
use only past depths. Times are local minutes since midnight.

| Recipient | Marked minute / control | Mark on | Final quarter shares | Which turned |
| --- | --- | --- | --- | --- |
| Top | 773 / 772 | Middle | 22% / 28% | Marked |
| Top | 786 / 785 | Bottom | 8% / 29% | Marked |
| Bottom | 814 / 847 | Top | 22% / 27% | Marked |
| Middle | 823 / 826 | Top | 11% / 64% | Marked |
| Bottom | 862 / 698 | Top | 18% / 27% | Control |

- At 862 the bottom whale continued climbing another 24.2 m. In
  control minute 698 it turned and ended 14.2 m deeper. Both rules
  missed it. Slowing picked the marked side in 29/49 comparisons
  overall and all five disagreements. Both scored .20. Combining
  the two bets scored .1716 by increasing confidence to 69.2%.
  Giving slowing alone that confidence gives the identical score
  here. These examples cannot separate the two cues.
- Two marked turns reached their extreme at the decision itself
  (786 and 823). Their onset could already be underway. When the
  two windows in a pair shared no interior (≥5 min apart), each
  side turned once in 20 pairs. Both rules scored .26 and combining
  them scored .287.
- All four marked turns fell in the broad airgun experiment interval
  (12:16 to before 14:20 local, including an interruption). Outside
  it, only the control turned in 25 pairs. The interval does not
  measure individual exposure. Shared prey and dive phase remain
  possible explanations.
- Moving the clock −30 s gave 3 vs 0 turns in 46 pairs. At +30 s
  it was 1 vs 1 in 47. None of 21 alignments at 3 s intervals gave
  more than six disagreements. Requiring 36 of 37 outline
  pixels instead of 31 gave 4 vs 0 in 49. Removing the final speed test gave 4
  vs 1 and requiring a 20 m return gave 3 vs 0.

### The two calf records revisited

Use [S300R](../../SOURCES.md#s300r-receiver-search) at 10 and 12.5 Hz.
The cue minute must also fit. In April, 281 boundaries lost 5 to
coverage, 137 to depth, 83 to travel and one to the last 15 s check.
In May the corresponding counts were 272, 44, 204, 9 and 1.

| Evidence on the calf clock | Turns after mark | No plotted mark |
| --- | ---: | ---: |
| April, adult buzz on calf A's tag | 0/4 | 1/51 |
| May, corrected adult marks and calf J | 3/7 | 1/7 |
| May, remove both motivating turns | 1/5 | 1/7 |
| May, uncorrected marks | 1/4 | 3/10 |

The two original turns were at calf seconds 4,980 and 15,240. The
other marked turn was at 11,940 s. Moving marks five minutes earlier
left no marked April minute and gave 1/3 in May. Moving them five
minutes later gave 0/3 in April and 1/2 in May. April lacks an identified caller and continuous acoustic
labels. May lacks confirmed reception. These are descriptive counts.

### What if we only knew the endpoints?

On the [original Norwegian pairs](#test-on-four-2019-deployments)
we can ask a narrower question. Does the whale end at least 10 m
past its starting depth in the opposite direction? This misses turns
that finish near the start. Keep the original history model, eligibility,
timing, 1.5 odds and weights. Refit for this target using only the
[earlier deployments](#earlier-observations-and-limits). A single
marked start suffices. This differs from the repeat test in
[#179](https://github.com/DenisSergeevitch/whales2human/pull/179).

| Pair | Net reversal with mark | Zero starts | Recipient log loss | Both histories | Add mark |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 25/229 | 43/479 | .255345 | .259041 | .258958 |
| 244a/245a | 1/39 | 11/191 | .178612 | .184624 | .183861 |
| 255b/c | 5/184 | 13/398 | .106327 | .111985 | .111562 |
| 259a/b | 9/94 | 5/112 | .177841 | .186127 | .189032 |
| Total counts, equal-pair loss | 40/546 | 72/1,180 | .179531 | .185444 | .185853 |

The update improved three pairs slightly but **lost overall**. Omit
259 and it saved .000423. Other omissions lost .000573–.000799.
The recipient alone won on each pair. Prior to transfer, holding
out each training pair gave 41 events in 621 trials and loss .363227
to .366665. In 2019, hourly rotations matched or beat the update
257/1,999 times. Without prior slowing it lost .001057 on 870 trials.
Retire the fixed net reversal adjustment. This does not settle the
continuous turn question.

[Replay and independent checks](../../experiments/README.md#reversals-during-vertical-travel).
Next, use new encounters with both pulse trains and continuous depth.
Match on slowing measured before the buzz as well as at the decision,
keep nonoverlapping windows and verify arrival before the turn.

The [Norwegian depth plots](buzz-ffi.md) later showed 31 turns in
499 covered decisions. The net rule captured 12. Adding the mark to
the recipient's history alone helped in 2019 but failed the timing
control and lost in 2017.

### A third whale on 12 September

**Seven of eight net reversals followed a slowdown already visible
in the recipient's last minute.** In the eighth, both companions
had buzz starts. The two flags cannot distinguish a caller for that
case. There are too few reversals for the [planned minimum of 20](../../experiments/buzz-third-plan.md).

This sensitivity check follows @storozhukkk's
[#481](https://github.com/DenisSergeevitch/whales2human/pull/481),
which used 255d to study staying near a depth. The
[cruise records](../../SOURCES.md#s164f-double-deployments) identify
three whales b, c and d. Tags a and b were on the same whale.
[Wensveen et al., Table 1 note 2](../../SOURCES.md#s160w-norway-2019-paired-tags)
report a depth sensor failure on d during baseline. We cannot certify
any cutoff before it. All comparisons reuse the same encounter.

**Ignore d depth altogether.** At each eligible decision on b or c,
require measured starts or zero on both companions using the original
lag. Use the recipient's own history alone for the reversal and expected
flag models, trained on the same 621 earlier minutes. Update the odds
as before with the other b/c tag's flag, d's flag or their mean.
Measure log loss per whale, then average the two. Lower is better.

| Same recipient decisions | Turns / decisions | Own | Other b/c flag | d flag | Mean flag |
| --- | ---: | ---: | ---: | ---: | ---: |
| b | 3/155 | .10024 | .09959 | .10590 | .10238 |
| c | 5/151 | .11956 | .11978 | .12699 | .12286 |
| Both recipients | 8/306 | .10990 | .10968 | .11645 | .11262 |
| Flags disagree | 3/116 | .12077 | .12096 | .13878 | .12871 |
| Drop last hour on d | 7/233 | .11527 | .11367 | .12068 | .11673 |
| First in each eligible run | 0/28 | .21044 | .21759 | .25772 | .23602 |
| No prior slowing | 1/143 | .08581 | .08668 | .09443 | .09016 |

All three turns on disagreement minutes followed a mark on d alone
(3/95 vs 0/21). But the update raised many false forecasts too.
At c row 15370, d row 15829 had a start and b row 14361 had zero.
The forecast rose from .609 to .693 without a reversal. At b row
14373, the only turn without prior slowing, both flags raised .023
to just .032. All four forecasts missed it at .5. Across 306 minutes
they made 11, 12, 13 and 13 errors in table order. The last row and
the d timing control were [added after seeing the losses](../../experiments/buzz-third-plan.md#after-the-shared-minute-comparison).
Rotating d marks within recipient and hour matched or beat actual
timing 436/1,999 times.

**If we keep the questionable pressure series**, the original two-tag
model gives opposite impressions across the two additional pairings.
Both reuse the same 106 decisions and 11 reversals on d.

| Pair | Mark | Zero | Own | Both histories | Add mark | Rotations as good / 1,999 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b/d | 9/125 | 5/136 | .20046 | .20401 | .19958 | 6 |
| c/d | 9/123 | 7/130 | .21055 | .20566 | .20753 | 467 |

The b/d update saves less than .001 over the recipient alone and
loses to it after trimming either 30 or 60 minutes from d. The c/d
update loses to both histories after either cut. Excluding prior
slowing leaves 6/126 and 5/122 turns respectively. **Inconclusive**
in each comparison. No additional date, verified arrival or continuous
turn. Keep the original four-pair result unchanged.
[Replay and exclusions](../../experiments/README.md#third-norwegian-tag).

## Does the buzz add anything beyond prior slowing?

**Still unresolved.** The [new search](../../SOURCES.md#s300a-buzz-arrival-audit)
yielded no new paired recording with a verified buzz arrival and
continuous depth. We cannot score the requested arrival forecast.
On the existing records, the only informative Gulf comparison went
against the buzz. In May off Dominica the mark agreed with the
whale's movement. Neither comparison establishes reception.

### A Virginia pair with audio on both tags

The [VACAPES field report](../../SOURCES.md#s300e-virginia-pair)
documents **two different sperm whales carrying acoustic tags on
7 May 2025**. Its cover identifies both whales together. Tables
5–6 give these estimated wear windows in GMT.

| Whale | Recording | Start on 7 May | Estimated end | Audio |
| --- | --- | ---: | --- | ---: |
| HDRVAPm156 | DTAG 338, pm25_127a | 19:15 | 8 May 08:54 | 240 kHz |
| HDRVAPm155 | CATS 002, pm250507 | 16:58 | 9 May 07:43 | 96 kHz |

The table times suggest **819 minutes together**. The DTAG duration
column gives 945 minutes, implying 11:00 on 8 May, 126 minutes
later. The fleet report repeats the discrepancy. Appendix C also
lists CATS 002 beside HDRVAPm154 on 7 May. We use the cover and
deployment table attribution provisionally. Neither tag-off time
was observed.

Figures 12–13 show each wearer's own buzzes. Figure 12 uses
uncalibrated depth after a calibration error. Even spreading the
shorter DTAG interval and the 2,325 CATS minutes over the entire
raster widths gives about 34 and 95 seconds per column. These
figures cannot supply the required 3 s pressure grid or show the
same feeding train arriving on the second tag. No raw audio or
sensor files found. The June 3 pairing also fails because its
DTAG was unrecovered.

The next check is to verify the recording clocks, CATS wearer and
pressure calibration on the original files, then trace the same
pulse train across both recordings before scoring any movement.
[Source check](../../experiments/README.md#virginia-deployment-check).

### Azores buzzes attributed to other whales

In [Fernandes, Table 4.1](../../SOURCES.md#s300n-azores-buzz-labels),
`nfbz` marks a buzz attributed to a whale other than the tag wearer.
The two recordings are **23 days apart**. Each is a separate lead
for finding the arrival on a receiver.

| Azores tag | Date | All buzz labels | Other whale | Possibly another whale | Longest depth span at clicks |
| --- | --- | ---: | ---: | ---: | ---: |
| sw20_161a | 9 June 2020 | 418 | 40 | 9 | 248.54 s |
| sw20_184a | 2 July 2020 | 63 | 1 | 0 | 213.54 s |

The thesis gives counts. I could not find the two annotation files,
paired audio or an identified sender for any of the 41 labels.
Even with exact times, [depth at clicks](../../SOURCES.md#s300t-time-and-depth-at-clicks)
never covers 300 s with gaps at most 3 s on either tag.
Both dates are excluded before scoring. To test these cases we need
the original timed labels, audio on both whales to check the same
train, and continuous pressure on the receiving tag.

### Why 328 nonfocal buzzes do not supply 328 arrivals

The [3S click-train release](../../SOURCES.md#s300a-buzz-arrival-audit)
has a field called `Focal`. It stays constant within each of 15 tags.
Table 3 in Isojunno et al. marks two *whales* as nonfocal in the
exposure study. Their 328 BUZZ rows could be mistaken for sounds from
other whales. Compare elapsed starts and durations to the same tag's
[earlier buzz table](../../SOURCES.md#s101b-buzz-tables).

| 2017 tag | Focal | BUZZ rows | Same start | Also same duration | Longest continuous half-second depth series |
| --- | --- | ---: | ---: | ---: | ---: |
| July 1, 182a | No | 141 | 141 | 141 | 58 s |
| July 1, 182b | Yes | 87 | 87 | 87 | 41.5 s |
| July 5, 186a | No | 187 | 183 | 179 | 80 s |
| July 5, 186b | Yes | 279 | 278 | 277 | 24.5 s |

**Every one of the 694 intervals fits inside a buzz on the same
tag**, allowing 1 μs at the end for numerical precision. Differing
splits account for some apparent extra starts. For example, entries
20682 and 20684 both fit in 186a buzz 61. The records lack a
cross-tag pulse match. Even counting every contiguous full 500 ms
depth bin, no tag supplies the 300 s required here. Calculated travel
time in [#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
can challenge an impossible order. It cannot establish an arrival.

### Compare similar movement before the mark

The [plan](../../experiments/buzz-slowing-plan.md) preserves the
[turn definition](#what-would-count-as-a-turn) and changes how
minutes are matched. For each minute of prior travel, divide the
absolute change over the final 15 s by the absolute change over
60 s. Steady speed gives .25. A lower fraction suggests slowing.

Compare the minute immediately **before** the possible buzz window
and the minute immediately before the forecast. Require sustained
travel in the same direction at both times. Match fractions within
.10 at both times. Keep the original depth, direction and exposure
criteria and separate the two five-minute windows in each match.
Movement after the possible buzz could already include a response.
We ask what the buzz adds at decision time, without estimating cause.

Given one turn in a pair, favor the minute with the smaller final
fraction at 60%. Then multiply the marked minute's odds by 1.5.
Lower Brier error is better. Keep the dates separate.

| Existing record | One mark / no mark / two marks | Pairs | Different outcomes | Slowing alone | Add mark |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Gulf](../../SOURCES.md#s300l-gulf-depth-series), possible creaks | 24 / 104 / 5 | 18 | 1 | .160 | .250 |
| [April](../../SOURCES.md#s300r-receiver-search), unknown adult on calf recorder | 0 / 30 / 0 | 0 | 0 | — | — |
| [May](../../SOURCES.md#s300r-receiver-search), adult tag only | 4 / 4 / 0 | 3 | 1 | .160 | .0947 |

In the Gulf, 104 of 237 previously eligible minutes failed the added
travel check. Exclude five double marks. The top, middle and bottom
whales supplied 3, 4 and 11 matched pairs. All but one pair had no
turn on either side. In April and May the extra minute of coverage
leaves 55 and 13 otherwise eligible decisions. The travel check
removes 25 and 5 respectively. One May pair turned on both sides
and one on neither.

- **Gulf, bottom whale.** After the middle whale's mark, the bottom
  whale continued downward at minute 766. It turned in unmarked
  minute 810. The fractions before the cue window were .2140 and
  .2143 and by prediction time were .1824 and .1796. The buzz
  cancelled a correct preference for 810. A change of just 7.9 cm
  to one prior sample would tie the preferences. Adding 10 cm to
  the depth 15 s before 766 reversed the movement ranking. The
  errors became .360 and .479. Subtracting 10 cm left them unchanged.
  This is a sensitivity check, not a calibration estimate.
- **May, calf J.** File minute 199 turned and control 82 did not.
  Both rules favored 199 (.2462 vs .3251). Raising confidence from
  60% to 69.2% produced the entire apparent gain. The comparison
  provides no evidence for choosing a different minute.
- **April, calf A.** Allowing every whole-second decision consistent
  with the six received marks rescued only the third event, near
  file second 9411. None of its 31 overlapping windows turned. Shifting
  all marks by −20 or +20 s gave 11 or 37 eligible windows for that
  same event, again without a turn. The caller remains unknown.

### A one-second record failed the Gulf clock check

The [254c profile](../../SOURCES.md#second-by-second-depth-on-254c)
has 42,289 consecutive seconds. Could we use it to revisit the
middle whale's turn at minute 823? Following @weals-theater's
[#1020](https://github.com/DenisSergeevitch/whales2human/pull/1020),
compare it with the first 5,851 plotted depths on C. Split after
2,925 readings. In each half require median absolute disagreement
≤5 m and 90th percentile ≤15 m. C beat A and B on median error
every time. **None of the three alignments passed.**

| Origin of the numerical series | Depth correction | Early median / 90th (m) | Late median / 90th (m) |
| --- | ---: | ---: | ---: |
| 10:34 local | None | 17.50 / 26.00 | 18.90 / 29.34 |
| 32 s later, best median on first half | None | 13.12 / 28.16 | 15.94 / 31.98 |
| 15 s later, after the first two failed | −14.76 m | 2.93 / 12.80 | 5.24 / 12.81 |

The last row transferred the correction for C from
[#996](https://github.com/DenisSergeevitch/whales2human/pull/996)
and [#344](https://github.com/DenisSergeevitch/whales2human/pull/344).
Two different pairs of readers agreed on the late median to within
.001 m. We did not score turns on this series. The result concerns
agreement between two depth products that may share measurements.
It cannot establish which clock or depth is correct. The original
informative pair after controlling for slowing was on the bottom
whale, a different recipient.
[Plan](../../experiments/buzz-slowing-plan.md#the-gulf-middle-whale-at-one-second)
· [Replay](../../experiments/README.md#one-second-gulf-clock-check).

### Could the matching algorithm have hidden a benefit?

Enumerate **all** allowable pairs with different outcomes, even if
a minute appears more than once. In the Gulf, all six favor the
unmarked minute and slowing picks it each time. Five reuse minute
810 and the sixth uses 730. The single marked turn (top, 786) has
no qualifying control. The largest possible set without reuse is
**two**, well below the planned ten, even if we choose pairs with
knowledge of the outcome. Dropping the fraction limits increases
the maximum to three. Dropping separation alone leaves two.

There are four such May comparisons, at most three without reuse.
The only one where the mark beats a contrary movement prediction
uses minute 83 against 198. Minute 83 is **one of the two turns
that suggested the hypothesis**. Removing that example leaves
no such win on the nominal clocks.

The Gulf conclusion about *which side turned* is sensitive to the
clock. Subtracting 30 s gave one marked turn in 18 matches, adding
30 s one control turn in 21. None of 268 joint timing shifts could
supply more than four informative comparisons without reuse.
The lack of support persists. [Replay and independent recount](../../experiments/README.md#buzzes-beyond-prior-slowing).

A decisive test needs fresh paired audio with the same pulse train
identified on both instruments, measured arrival before the turn,
continuous pressure, audited comparison windows and enough separate
turns for the two forecasts to disagree across dates.
