# Could two returning callers be told apart by the timing of five clicks?

**Relative spacing matched the caller labels in 8 of 14 comparisons.
Duration alone matched 11.** And when an incoming call resembled the
tag wearer's old rhythm, increasing the predicted chance of that whale
calling next helped on two early dates together but hurt on three later
dates together. Retire this rule for the common 1+1+3 pattern.

The [5R1 follow-up](#can-5r1-name-a-returning-caller-or-reject-a-stranger)
named the caller on two of four return visits. The only outsider
was rejected with one list of candidates and misnamed with another.
The [pulse test](#can-pulses-inside-a-click-identify-a-returning-whale)
used fluke identifications. Every tag comparison against the six
earlier profiles also accepted a wrong name.

[With a recent reference](duet-recent.md) the nearest name was
right on 17 of 20 New Zealand returns. Only eight were unique
matches, and six other whales each got a single wrong name.

In a [separate test on 60 incoming calls](unfamiliar.md) a second
tag let us check the apparent caller. All nine pulse matches
preceding a wearer turn pointed to the wrong name. Removing the
real name preserved the improvement in forecast error.

T-785 · [#785](https://github.com/DenisSergeevitch/whales2human/pull/785)
· @Waland2 with OpenAI Codex · exploratory reanalysis ·
[Plan and decisions](../../experiments/duet-plan.md) ·
[Replay and all misses](../../experiments/README.md#t-785-returning-callers)

## Hold the two whales and the recording conditions together

A coda is a short series of clicks. In 1+1+3 the last three clicks come
in a cluster. Could two individuals who share that rhythm differ
consistently in how they space the clicks? [Gero, Whitehead and Rendell](../../SOURCES.md#s24g-identity-cues)
report evidence for individual differences particularly in a more regular
pattern, 5R1. We separated the two types in advance.

Imagine two whales recorded together on Monday and again on Friday.
On Friday someone groups the calls correctly by speaker but hides
the names. Link Monday's two groups to Friday's. Both possible answers
use the same recordings, dates, social unit and coda type. A shift
common to both speakers that day cancels in the comparison.

For each call subtract the mean log gap from each of its four log gaps.
Average these vectors by caller within the recording. Compare both
assignments by total squared distance to the most recent earlier
recording shared by the pair. The simpler comparison just keeps the
ordering by geometric mean duration. This asks less than recognizing
a stranger ([#166](remote-voice.md), [#592](https://github.com/DenisSergeevitch/whales2human/pull/592)).
Unlike [#486](https://github.com/DenisSergeevitch/whales2human/pull/486),
it requires the two labels to share a recording on **both** days.

| Later date | Pairs | Correct by spacing | Correct by duration |
| --- | ---: | ---: | ---: |
| 2005-02-03 | 3 | 3 | 3 |
| 2005-02-07 | 1 | 0 | 1 |
| 2005-02-17 | 1 | 1 | 1 |
| 2008-05-03 | 1 | 0 | 0 |
| 2008-05-04 | 3 | 2 | 3 |
| 2009-01-31 | 2 | 0 | 0 |
| 2010-03-04 | 2 | 2 | 2 |
| 2010-03-30 | 1 | 0 | 1 |
| **1+1+3, equal weight per date** | **14** | **45.83%** | **75.00%** |

**Every spacing success was also a duration success.** On 7 February
the two groups (catalogue keys 891–892 and 885–887) reversed under
spacing compared with 3 February (843–855 and 818–819). The swapped
assignment cost .00865 less. Duration favored the recorded assignment
by .02213 in its own units. Even larger samples failed. The groups
starting at keys 2004 and 1990 on 4 May 2008 had 11 and 15 calls.
Both methods reversed them against 27 and 16 calls on 31 January 2009.

The planned requirements were 65%, a ten-point lead over duration and
above half after every target-date deletion. Dropping one target date
gave 38.10–52.38% for spacing. Removing trials touching one date on
either side gave 33.33–61.11%, and removing one individual gave
37.50–80.00%. With at least three calls in each of the four groups
(post hoc), spacing matched 3/7 and duration 4/7 on five dates.

Randomly reassign whole profiles among the individuals recorded together,
sharing the permutation for each date, unit and identical roster, including
when a target becomes a reference. Of 9,999 draws, 6,273 did as well for
spacing (plus-one tail .6274, required ≤.05). An exact recount gave
5,027,904/7,962,624 for spacing and 442,512/7,962,624 for duration
(.0556, post hoc). These are label controls. Repeated animals, unequal
sample sizes and selective attribution limit exchangeability.

**5R1 is unresolved.** Spacing won all three comparisons and duration
none. All three link the same two IDs on four dates, using 82 calls.
Six of 48 relabellings did as well. The floor was three distinct pairs
and six target dates. The two rhythms also have different rosters.

## What held over days?

**The order of the two durations was more stable than the names
it would suggest on their own.** In a [post hoc split](../../experiments/duet-plan.md#how-short-are-the-comparisons)
of the same [S82R](../../SOURCES.md#s82r-recording-identifiers)
comparisons, the longer caller often stayed longer. A short
reference interval also tends to keep the social unit, season
and equipment together. We cannot isolate a time effect.

| Time since shared recording | 1+1+3 spacing | Duration | Target dates |
| --- | ---: | ---: | ---: |
| 1–7 days | 2/4 | 4/4 | 2 |
| 8–30 days | 4/4 | 4/4 | 2 |
| Over 30 days | 2/6 | 3/6 | 4 |

The 8/8 within 30 days cover six pairs but only four target dates
(six required). Just 240/41,472 whole-roster relabelings preserve
a perfect duration result. This descriptive count comes after
seeing the outcomes. Drawing one target call from each caller
and matching them jointly gives 86.4% by duration vs 75.0% by
spacing with equal dates. Given just one call and the two names,
duration scores 63.4% vs 55.9% for spacing. Dropping one date
gives 59.6–67.9% for duration, crossing the 60% goal.

**How much did we give away?** On each recording take every
whale with a qualifying call of the same type and unit in the prior
30 days. Build each reference from all its calls on its latest
such day. Replacing only the references in the eight pair tests
drops duration to 6/8. On 3 February 2005 and 4 May 2008 the
ranking reverses for one pair each. The earlier recordings shared
by two callers can differ from either caller's latest day.

Now hold the same **16 returning groups in seven recordings** on
six dates fixed. A group contains all eligible calls from one
catalogued ID in that recording. Hide its name. Minimize total
squared distance, using each name at most once.

| Information supplied | Duration | Spacing | Duration, entire recording right |
| --- | ---: | ---: | ---: |
| Give the returning names, remove newcomers | 12/16 | 7/16 | 5/7 |
| Use all recent names, still remove newcomers | 6/16 | 7/16 | 0/7 |
| Include newcomers, give just the number returning | 6/16 | 6/16 | 0/7 |

On **7 February 2005** (first key 885), two returning callers
kept the order seen four days earlier. Their geometric mean coda
durations were 1.021 and 1.141 seconds vs 1.088 and 1.202 before.
With four candidates, both went to other whales at .960 and 1.156
seconds. A correct ordering can coexist with two wrong names.

**All eligible recordings.** Of 50, exclude 22 with no recent
candidate and seven with one. The other 21 have 262 calls on 14
dates. Give the true number of returning groups, choose that many
distinct names and leave the rest unassigned. Duration named
10/27 returns (208 calls, ten IDs) and gave false names to 4/7
unavailable groups (54 calls, four IDs). These four errors cover
every recording mixing returns and newcomers. For the other three
groups the supplied count forced abstention. With equal recording
weights within date, then equal dates, duration scored **28.3%
vs 29.9% uniform**, well below 75%. Spacing scored 44.0% (11/27).
[Every assignment and baseline can be replayed](../../experiments/README.md#recordings-within-30-days).

Here “unavailable” applies to the **1+1+3** reference list.
[Checking every coda type](unfamiliar.md#does-an-unfamiliar-rhythm-mean-the-caller-is-missing)
showed that six of the seven groups had another type on file
one or ten days earlier. Only one lacked a recent label across
all types. The type-specific assignments above are unchanged.

Letting each group take a name independently gives spacing 16/27
(60.4% with date weights), duration 11/27 (36.6%). Uniform gives
33.3%, recency 28.6%, prior count 13.7% and the best fixed
preference 50.3%. Spacing gets 10/17, 5/8 and 1/2 in units F, J
and U. On the seven common recordings it drops to 9/16 (54.2%).
Both rules always name unavailable groups in this forced choice.

For **5R1** the two short pair comparisons were 8 and 10 days
apart within one pair. Spacing got both, duration neither. With
a single call and two names they scored 88.5% and 45.6%.
Of 35 recordings eight had multiple candidates. Given only the
number returning, spacing named 5/7 and duration 1/7. The four
unavailable groups were all in recordings with zero returns.
Only two dates supplied returning groups. This remains unresolved.

These day-scale tests need known grouping, and catalogue labels
can depend on acoustic judgments. The [photo-linked check](duet-recent.md)
covers another signal and longer intervals. No day-scale result
establishes how whales hear one another.

## Can one call be attributed to the wearer?

For each tagged whale B, use its latest historical 1+1+3 comparison with
each of three companions. Each comparison votes +1 if the call is closer
to B and −1 otherwise (ties zero). Average the votes. A positive sign
predicts the wearer. A negative sign predicts another whale, whose
identity may be completely unknown. Check against the **focal credit**
on B's tag, never the name attached to the deployment.

| Date and tag | Wearer calls correct | Other calls correct | Balanced accuracy | Duration |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-24 · 114b | 15/19 | 11/22 | 64.47% | 9.09% |
| 2015-03-31 · 090a | 86/91 | **1/104** | 47.73% | 47.60% |
| 2015-04-10 · 100b | **0/27** | 52/61 | 42.62% | 84.21% |
| 2016-05-12 · 133a | 2/10 | 15/15 | 60.00% | 0% |
| 2016-05-13 · 134a | 11/11 | 1/6 | 58.33% | 50.00% |

Average the two hit rates within date, then average dates. **54.63%**
beat duration (38.18%) and always guessing one class (50%) but missed
60%. Dropping one date gave 52.17–57.64%. The same wearer on 114b and
133a went from 15/19 to 2/10. Four wearers, five dates, 366 decisions,
no ties. None of these credits independently localizes the source.

## Did another whale's call predict B taking the next turn?

Wait 400 ms after click five of an incoming 1+1+3. Given an immediate
next marked start in the same excerpt within six more seconds, forecast
whether it belongs to B. The baseline knows both roles' recent calling,
the four gaps in order, pressure at the decision and change over the
past two seconds. Multiply B's odds by 1.5 raised to the spacing vote.
Use the same update with duration and with the spacing vote reversed.

| Tag | B next after positive vote | B next after negative vote | Baseline | Spacing | Duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| 114b | 3/5 | 1/5 | .14390 | .14049 | .13130 |
| 090a | 9/37 | — | .16891 | .16283 | .15614 |
| 100b | 0/2 | 2/25 | .01608 | .01677 | .01356 |
| 133a | — | 1/3 | .32253 | .32242 | .32291 |
| 134a | 0/2 | — | .00116 | .00251 | .00053 |
| **All, equal-date Brier error** | **12/46** | **4/33** | **.13051** | **.12900** | **.12489** |

The raw difference mixes dates. **All 37 cues on 090a favored B**,
and only two dates had both signs. Lower Brier error means better
probabilities. The .001510 saving fell short of .005 and lost to
duration. The reversed vote scored .13341. Pooling turns gave
.11510 → .11208. At probability .5, spacing corrected two decisions
(rows 3404 and 1971), raising correct calls from 66 to 68 of 79.

- **Later dates reversed the gain.** Development saved .004747 over
  47 turns. The three already studied later dates lost .000647 over
  32. Dropping one date from the combined result with forecasts fixed
  left .000369–.002227. Searching the update strength in hindsight
  saved only .001698 at about 1.48 times the log odds adjustment.
  **No common nonnegative strength can reach .005 on these forecasts.**
  As a post hoc bound, split strengths from 0 to 20 into steps of .01,
  plus one interval from 20 to infinity. Each probability changes in
  only one direction, so each binary squared error does too. Let each
  turn independently take its better endpoint in each interval. Even
  the best interval under that advantage saves at most .00176.
- **One early start mattered.** At S19A row 3404, a unanimous vote
  lifted B's probability from .440 to .541. B started .751125 s after
  click five. Requiring over one second removed just this turn and
  reversed the saving to −.000702. At row 3412 a unanimous negative
  vote lowered .382 to .292. B still came next at row 3413.
- **The particular call mattered little.** Rotate the votes in order
  within each excerpt. Only 7/19 excerpts had varying votes. Of 9,999
  rotations, 6,679 matched the saving (plus-one tail .668). Enumerating
  all shifts of the varying excerpts gave 72,180/107,640. Using the
  whole excerpt's mean vote saved .003700, a retrospective diagnostic
  that uses future information. Duration saved .005625 but varied in
  only three excerpts. Its mean vote saved .005292 and 163/414 shifts
  did as well as its actual placement.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired a gain of −.0009
to +.0014 is left, and with the joined codas cut apart too −.0008 to
+.0015. So one omission turns it into a loss. Without the 77 changed
rows it is a loss throughout (−.0015 to −.0008).

## Coverage and limits

- [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
  include 4,930 historical codas (26,369 clicks). Exclude 3,291 anonymous,
  20 unclear and 575 other lengths. From 1,044 named fives remove six
  conflicting credits (same day, all four gaps within 2 ms) and one exact
  repeat. Of 635 remaining 1+1+3s, 339 contributed across 13 recordings,
  11 dates, seven IDs and seven pairs. The 29 shared pair-days include
  15 first observations. Using exact conflicts only left all decisions
  unchanged. Historical keys do not supply turn times.
- [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  supply tag times and labels. Screen all 23 views for conflicting
  wearer credits (109 rows). Use one view per date. [S01](../../SOURCES.md#s01-dominica-dialogues)
  separates three truncated training sections as in [#366](local-turn.md).
  [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture) supply
  pressure. Fit the baseline on other development dates only, excluding
  repeat wearers. Use no spent date for fitting or selection.
- The five test views have 650 codas, 3,600 marks and 49 excerpts.
  Exclude 227 other types or lengths, five disputed and 52 collisions.
  Of 366 calls, 158 are wearer calls. From 208 incoming calls exclude
  56 with a call in progress, 46 with another onset through decision,
  five with unusable history, five without another start, 14 too late,
  one disputed next credit and two competing marks. No further losses
  to pressure coverage. The 79 turns span 19 excerpts.
- No scored cue matched a focal five on another same-day tag within
  2 ms on all gaps. Ten candidate links in the five test views all
  involved 5R2. The field labels can depend on acoustic attribution.
  Errors, echoes, distance, tag position or incomplete annotation
  could change the results. No assumption of silence, direct arrival,
  hearing or a response follows from the order on one tag.

Codex designed and ran the study. A [second implementation](../../experiments/duet_check.py)
read workbook XML, used six log ratios and a dot product to recover
every assignment, then decimal times and a separate Newton fit to
check every tag decision. All four probabilities on each of 79 turns
agreed within .00000012. This checks arithmetic on reused observations.

## Can 5R1 name a returning caller or reject a stranger?

**Only two of four returns were named correctly.** The single correct
rejection disappeared when we changed which three historical callers
could be chosen. Retire this library rule. The original three successes
above are still one pair. Neither member of that pair supplied a
qualifying tag query.

We asked a different question after seeing those successes. At the
end of a deployment, given the social unit and a group of 5R1s credited
to one whale, can we give its historical ID or say unknown? This
[follow-up](../../experiments/duet-plan.md#5r1-follow-up-before-scoring--2026-12-21)
is exploratory. Using a group already sorted by caller helps the rule.

Use the same [S82R](../../SOURCES.md#s82r-recording-identifiers) veto.
Of 291 historical 5R1s, one belonged to an ID with fewer than three
calls. Average calls within each date then dates equally for each of
12 IDs. For every ID with multiple dates, measure how far each day
lies from its other days. Set the cutoff at the 24th of 31 distances
(75th percentile). Use the nearest ID within .141191 for relative
spacing or .033470 for log duration, rejecting ties. The later tags
never set these cutoffs.

Screen all 23 [S19A](../../SOURCES.md#s19a-retagged-deployment) views
on 14 dates. Of 247 focal 5R1s, 53 had competing credits on another
tag, five failed the release buffer and three failed the
[S58B](../../SOURCES.md#s58b-spectral-labels) check on coda number,
name, focal status, type and duration. This left 186 calls on 11 tags
over nine dates. Six tags had no qualifying same-unit library. Only
five had at least two candidates. The 61 calls gave five decisions
on five dates. A dash means the rule abstained.

| Date · tag | Unit · credited ID | Calls | Nearest by spacing (distance) | Accepted | True name removed | Duration accepted |
| --- | --- | ---: | --- | --- | --- | --- |
| 2014-04-24 · 114b | J · Jocasta 5987 | 7 | 5987 (.151314) | — | — | 5987 |
| 2015-03-19 · 078c | F · Tweak 6070 | 7 | 5727 (.176115) | — | already absent | 5563 |
| 2015-03-31 · 090a | F · Pinchy 5560 | 20 | 5560 (.024687) | 5560 | 5563 | 5727 |
| 2015-04-10 · 100b | J · Sophocles 5979 | 9 | 5979 (.048346) | 5979 | — | — |
| 2016-05-12 · 133a | J · Jocasta 5987 | 18 | 5979 (.098047) | 5979 | 5979 | 5979 |

**Changing the cutoff cannot rescue this rule.** The plan required
three correct returns, rejection of the outsider and at most one false
name when the right answer was removed. Reaching three requires
accepting 114b at .151314. By then three wrong alternatives already
qualify without the true name, at .038394, .144162 and .098047 on
090a, 100b and 133a. Even separate cutoffs for F and J would leave
both J errors. Forcing a choice gave 3/4 correct vs 2/4 by duration.

At the fixed cutoffs, duration got one return right, rejected no
outsider and supplied 3/4 false names after removal. Averaging return
accuracy and outsider rejection gave 75% vs 12.5%. **One whale
determines half this score.** Four of 12 whole-name permutations
within F and J did as well for spacing, all 12 for duration. Omit one
test day and spacing gives 66.7–83.3% or becomes undefined without
Tweak. Weight the three returning individuals equally and their
accuracy is 66.7% vs 16.7%. At the single-call level spacing gave 20
right, 15 wrong and 19 unknown on 54 returns vs 16, 22 and 16.
It misnamed 2/7 outsider calls vs 4/7. These calls share encounters.

### A different list of three names changes the answer

In [Beslin's 2015 photo-ID roster](../../SOURCES.md#s785b-dominica-roster),
F and U were grouped together. This suggested a **post hoc** check.
The original F library was 5560, 5563, 5727. Pooling all six historical
F and U names misidentified Tweak as 6035 (.111316). That ID does
not appear on the season roster. Restrict the pool to the three
historic candidates on that roster (5560, 5562, 6058) and spacing
still misidentifies Tweak, now as Canopener 6058 (.125515). Pinchy
stays correct under both changes. Season membership does not say who
was present at any one call.

### Do the signatures travel between recording systems?

The [field supplement](../../SOURCES.md#s24g-identity-cues) documents
the same LOGGER / AQ-4 setup in 2008 and 2010, the two seasons of
the original 3/3. Tables S4 and S5 also agree with our yearly counts
for Jocasta (6, 12, 15) and Pinchy (29, 10, 6, 10). Those cross-checks
do not independently locate the caller.

Only Sophocles and Jocasta had three or more calls each on two
historical setups and later tags. In that order the counts were
10 and 6 on H4 / C55 (2007 and 2009), 13 and 27 on LOGGER / AQ-4,
then 9 and 25 on tags. Compare the two assignments of date-averaged
profiles **post hoc**. Spacing swapped the IDs from H4 to LOGGER
and from H4 to tags, keeping them from LOGGER to tags. Duration kept
all three. Dates, callers' circumstances and equipment change together.
This loses the original shared-recording control and cannot isolate
a microphone effect.

Giving each tag excerpt equal weight left all five spacing decisions
unchanged. Dropping each of 24 historical dates and recalibrating
never changed the Pinchy, Sophocles or Tweak decisions. The 2014
Jocasta abstention changed twice, once to each name. Her 2016 error
became correct only without 31 January 2009.

The [#166 timing check](remote-voice.md) found 13 matches on 31 March 2015
for Pinchy (090a to 090b), seven under the tighter check. Both views
picked Pinchy on both subsets. No other test day supplied a match.
Matching on the same four gaps already selects for agreement.
At ±2 ms per gap, five of 16 extreme profiles changed to 5563.
At ±.2 ms on the seven close matches, none could change. Even on
all 13, keeping changes within each call's observed largest gap
discrepancy **forces agreement** with fixed links. The possible
mean log gaps lie in a four-dimensional box. Centering is linear,
squared distance to 5560 is convex and its difference from each
competitor's squared distance is affine. All corners favor 5560
within .028632 of it, well inside the cutoff, so the whole box does.
Two receivers of these same calls give no independent confirmation.

### Do pulse intervals and spectra help?

The historical library lacks matched spectra. On the 11 eligible
tags alone, compare each returning whale to the most recent strictly
earlier tag for each candidate, across units. All 186 calls had
[S19A](../../SOURCES.md#s19a-retagged-deployment) within-click pulse
intervals and [S182C](../../SOURCES.md#s182c-click-spectra) spectra.
Add the three distance ranks with equal weight.

- TBB (097a vs 091a, six days apart) ranked first on each measure
  among eight candidates.
- Jocasta (133a vs 114b, 749 days apart) ranked second by spacing,
  first by pulse interval and third by spectrum among nine.
  Spacing alone chose 5560 and spectra alone chose 5586.

Combined ranks and pulse intervals alone tied at **2/2**. There
were fewer than three returning callers on three test dates.
Acoustic attribution can itself use pulse intervals. The added
value of combining channels remains unresolved.

**No 5R1 next-turn score.** Even before the later exclusions, zero
dates combined an incoming 5R1 with a wearer in a historical 5R1
pair sharing a recording. Three were required. The original 79
turns above remain the behavioral test.

Codex independently rebuilt the five decisions and 61 single-call
results from XML and decimal times in the [recount](../../experiments/duet_check.py).
Separate checks of reciprocal matches, the corners, channel ranks and
system assignments agreed. This reuses the same field observations.

The [Dryad listing](../../SOURCES.md#s24g-identity-cues) describes
the interval data from the same study. [Quintanilha et al.](../../SOURCES.md#s785q-reconstructed-labels)
reconstructed clip labels by index from the earlier catalogue.
Neither provides an independent location for these tag calls.

## Can pulses inside a click identify a returning whale?

**Five of six returning whales matched their own earlier recordings.
All six also matched at least one wrong whale.** The two tag-only 5R1
successes above motivated a check with independent photographs. The
new comparisons use **echolocation clicks**. There is no observed
listener or next turn here. They test a possible way to assign the
source, leaving the coda and behavior results above unchanged.

One click contains several pulses. Their separation, the inter-pulse
interval (IPI), [varies with size](../../SOURCES.md#s91g-pulse-interval-size). Two
similar-sized animals may sound alike by this measure. A whale may
also grow between visits. The [plan](../../experiments/duet-plan.md#a-different-test-of-identity-using-pulses-inside-clicks--2026-12-21)
fixed a simple rule after reading the studies, before computing
matches. At the end of a recording period compare the two IPI
summaries. Within .20 milliseconds inclusive, call them the same
whale. Outside that range, call them different.

Compare each query to its own reference and every other reference.
The hardest alternative is the other whale closest to the **original**
reference in IPI, chosen without the query. Split ties equally.
We required at least 75% each for recognizing returns, rejecting
other whales and rejecting these closest rivals. Balanced accuracy
averages the first two rates. Guessing one class gives 50%.
The last column shows how often only the correct name qualified.

| Reference → query | Same accepted | Different rejected | Closest rival rejected | Balanced | Unique correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica, earlier towed → tag | 5/6 | 19/30 | **1/6** | 73.3% | 0/6 |
| All pooled towed → tag | 7/9 | 47/72 | 2/9 | 71.5% | 0/9 |
| First → last towed year | 5/6 | 20/30 | 0/6 | 75.0% | 0/6 |
| Kaikōura, first → last period | 12/32 | 849/992 | 19/32 | 61.5% | 1/32 |
| Same, at least a year apart | 9/29 | 704/812 | 19/29 | 58.9% | 1/29 |

Each row reuses whales within that population. The 992 different
pairs come from just 32 animals. Leaving out each animal on both
sides in turn gave balanced accuracy ranges of 67.5–82.5%,
67.9–75.0%, 72.5–80.0%, 60.1–62.6% and 57.1–59.9% respectively.
All exceeded the planned 50% floor. Shuffling whole query identities
gave upper tails of .100, .0108, .050, .00073 and .00736 (required
≤.05). Differences in size alone could produce an association.
Always naming the closest whale, sharing ties, gave 2, 4, 3, 5
and 3½ correct names respectively. **No row met all the criteria.**

### What changed between recorders?

[Bøttcher et al., S785P](../../SOURCES.md#s785p-pulse-intervals-across-receivers)
used fluke photographs. The study selected the start of echolocation
in lone animals or occasionally with a dependent calf. On tags it
used strong, consistent clicks and skipped ambiguous periods. This
provides a separate identity check, though selecting clicks still
depends on acoustics, including a 2–5 ms search range. Neither
a photograph nor these summaries verifies the emitter of every click.

The study reports 6,710 clicks in 57 towed recordings and 18,733
across 98 dives on 14 tag deployments, after excluding low signal, clipping and
buzzes. The comparison uses up to three minutes after onset. Use
the envelope median in Table II. Fig. 4 has 15 annual medians for
six of the nine whales. The latest pre-tag year was 2010 for five
and 2008 for whale 9. Tag years were 2014–15. The pooled comparison
can include 2015 on both sides.

- Whale 2 differed from its reference by .468 ms and matched three other whales. Whale 7
  was within .015 ms of itself and .006 ms of whale 6. Such a tiny
  ordering can change with graph precision. Both alternatives
  sit well within the tolerance.
- **Growth alone cannot explain every miss.** In a separate 2016
  check the authors used inter-click gaps to synchronize the two
  recordings (Table III). For whale 4 the tag and remote medians differed
  by .08 ms on 414 identical clicks over five dives. For whale 5 the
  two estimates on the same 46 clicks over two dives differed by
  **.92 ms**. The tag median was closer to whale 4's remote value
  (.25 ms away). Sample size, viewing angle and detection of
  different pulses could all matter. These are two animals.
- **Post hoc.** Let the tag add any common offset and allow any
  tolerance that retains five of six returns. At best this rejects
  3/6 close rivals. Even shifting each reading favorably and
  choosing among plausible rivals gives at most 4/6. For the pooled
  nine, the corresponding limits are 5/9 and 5/9. None of the
  [six published measurement choices](../../experiments/README.md#pulse-verification)
  met all the fixed-rule requirements on the pooled records.

### Could one growth correction fix it?

[Miller, S785M](../../SOURCES.md#s785m-kaikōura-returns) studied
photo-identified males using a different IPI estimator, the peak
of an averaged cepstrum. The researchers selected the target by
level or stereo bearing and averaged recordings within six months.
Table 2.1 covers 32 whales over .48–14.73 years. Its counts sum to
275 recordings. The methods mention 279 and two uncertainty
exclusions. We cannot account for the other two from the table.
Keep HR110's .48 year entry despite the nominal six-month minimum.
The ≥1 year subset has 264 recordings. Calendar spans can overlap
across individuals. These are retrospective comparisons.

Only HL190 matched uniquely. LNL160 moved 1.021 ms away from its own
reference and matched three wrong names. Widening the tolerance to
keep 24/32 returns requires at least .671 ms and rejects at most
506/992 other pairings. The requirement was **744**.

**Post hoc bound.** Give the rule the true elapsed time for each
query, even with its name hidden. Assume all whales grow at the
same nonnegative rate. Subtract the expected change over that
time from the query before comparing with every candidate.
Search all rates and tolerances while retaining at least 24 true
matches. At best **700/992** different pairs can be rejected. Let
each reading and elapsed time round in its own favor and the upper
bound becomes **702/992**. For spans ≥1 year the corresponding limits
are 574 and 579 of 812, short of 609. This leaves open growth that
depends on size or differs by individual. The [calculation](../../experiments/README.md#pulse-verification)
uses the outcomes to bound this family of rules.

### Does a recent reference help?

In Miller's Fig. 2.3, nine whales have 45 period means altogether.
After a whale is independently confirmed, replace its old reference
with its latest mean. For the 18 intermediate visits after the
second, **12 matched the recent reference and just one matched
the first**. Give the eight eligible whales equal weight and this
becomes 61.5% vs 6.3%. The gain exceeded ten points and stayed at
least 48.8 points after any one whale was removed, but 61.5% missed
75%. Allowing .01 ms error per reading against the update gave
57.3% vs 12.5%. Both references gave 6/9 at the second visit. The
already studied final visits gave 7/9 vs 1/9.

Across all adjacent visits the recent reference matched 8/8 within
one plotted year, 14/17 over one through three years and 3/11 beyond
three. The eight short comparisons involve five animals. Can the
rule reject others at those dates? [Growcott, S785G](../../SOURCES.md#s785g-kaikōura-dates)
shows overlapping observations by calendar year. Among the five
histories we could align unambiguously, three span both equipment
periods, but at most three returning whales have a short comparison
with any dated alternative. Four were required. Stop before scoring
rejection. These same-whale matches cannot establish identification.

The [short-return test](duet-recent.md) addresses that missing
comparison with later seasons, other photo-IDs and individual
recordings in Dominica. The fixed rule failed on similar rivals.

The [replay](../../experiments/README.md#pulse-verification) distinguishes
automatic extraction from manual calendar checks. Independent
calculations verified the counts and bounds on the same publications.
The evidence supports keeping fresh, independently confirmed measurements
for comparison. It does not justify assigning calls to a whale by IPI.

**Next test.** Seek continuous, independently localized recordings
with several returning pairs and unfamiliar callers from the same
units on different receivers. Assign sources blind to rhythm and
pulse spacing. Freeze the eligible roster before testing. For turns,
require both vote signs within bouts and compare the same recipient's
next starts at similar calling pace and movement.
