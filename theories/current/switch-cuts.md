# T-3891 · Joint changes depend on which voice stays in place

27 December 2026 · [#3891](https://github.com/DenisSergeevitch/whales2human/pull/3891)
· [Plan](../../experiments/switch-cuts/plan.md)
· [Replay and counterexample](../../experiments/switch-cuts/README.md)
· Exploratory audit of 13 reused Dominica dates

Performed by: @weals-theater (with OpenAI Codex)

**The same 139 joint changes in 1,897 paired steps fall on both
sides of the .05 cutoff.** Keep one voice fixed in each file as
[@makifag did in #3106](../../experiments/listed-types/README.md#both-repairs-at-once).
Giving each other voice a chance to stay where it was moves the
one-sided tail from **.042 to .061**. Requiring every voice to
keep its number of changes gives **.097**. Letting the first voice
move too brings that last tail back to **.044**. The apparent
coordination remains an open lead.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired 120 joint changes
are left, and the five tails are .034, .051, .068, .031 and .038 in the
order of the table below, so they still fall on both sides of .05. With
the joined codas cut apart too 109 are left, and all five lie above it
(.062, .081, .098, .059 and .067). Without the 77 changed rows they are
.030, .044, .070, .028 and .027. The apparent coordination remains no
more than an open lead.

## What changes in the comparison?

A step runs from a recorded voice's coda to its next one. A pair
means two voices' steps overlap by more than half the shorter step.
A joint change means both leave their previous coda type. They
can go to different types. As in [#1752](joint-switch.md), allow
for step length, early position and each voice's own change rate.
The adjusted score is **+.04951**. Every draw refits the model.

Keep coda times in place. Imagine writing each voice's labels
around a circle and cutting it open at a random point. The old
comparison fixed the first eligible voice in file order and moved
**every** other cut by at least one position. A uniform random
start must also allow the original position, separately for each
voice. With all cuts available, on average **45.24 of 146** moving
voices change their number of switches. To prevent that, cut at
a change if the original last and first labels differed, otherwise
at a repeat. Only 91 voices can still vary their switch pattern.

| Cuts allowed | First voice | One-sided tail | 95% simulation interval |
| --- | --- | ---: | ---: |
| Exclude each original cut | Fixed | .04215 | .03936–.04498 |
| **All cuts, primary** | Fixed | **.06065** | **.05734–.06400** |
| Keep change counts | Fixed | .09685 | .09274–.10099 |
| Keep change counts | Free | .04360 | .04077–.04647 |
| [All cuts, post hoc](../../experiments/switch-cuts/support.txt) | Free | .04160 | .03883–.04441 |

Each row uses 19,999 draws. The [original 2,000](../../experiments/switch-cuts/output.txt)
reproduce .040. Intervals measure simulation error only. The primary
interval lies above .05 as predicted. Freeing the first voice
assumes its starting point too is random. Shared activity, real
beginnings of exchanges and annotation choices can break the
random-start assumption in either comparison.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the primary
interval is .0474 to .0535, which includes .05. With the joined codas
cut apart too it is .0770 to .0846, above it as predicted.

A [separate implementation](../../experiments/switch-cuts/README.md#independent-reconstruction)
gets the same score and a primary tail of .05605 in 39,999 new
draws (simulation interval .05379–.05833). **Post hoc**, keeping the
last eligible voice fixed instead of the first gives .0417 in 9,999
draws with all cuts allowed. In [all 79 files with several eligible
voices](../../experiments/switch-cuts/compare.txt), the first and last
also have the earliest and latest observed starts among them. These
roles may reflect where an excerpt begins. Neither identifies an
initiator. Choosing the anchor after looking at the scores would
let us choose which side of .05 to report.

In four [artificial files with independent starts](../../experiments/switch-cuts/README.md#does-the-counterexample-survive-the-fitted-statistic),
excluding zero rejects 16 of 256 equally likely cases at .05, even
with the original refitted statistic (post hoc). This is a possible
failure on that layout. It gives no false alarm rate for real calls.

## Where the signal sits

On 2 March 2015 the score is −.00245 over 1,133 pairs. Dropping
that date's pairs from the averages leaves +.12657 and tail .0020.
Dropping 26 March instead gives +.02848 and .1905. These checks
keep the fit and scaling on all dates. [Refitting without each
date](../../experiments/switch-cuts/output.txt) leaves the observed
score positive throughout. Repeated steps and pairs on one date
do not provide independent trials.

With the second catalogue field the primary tail is .0850. With
the original field on a [restricted sample](../../experiments/switch-cuts/plan.md#input-sensitivities)
excluding both ends of listed duplicate pairs and several recording
faults, 121 joint changes in 1,683 pairs give +.04697 and .0728.
Dropping rows can create new neighbours.

[S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al.
and [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag
et al. share Dominica Sperm Whale Project recordings. The roles
may merge animals or split one. Neither independent sources nor
hearing are verified. No listener or progress claim follows.
On new continuous recordings, identify callers independently and
choose in advance whether the first voice has a reason to stay
fixed. Compare changes with shared activity and with each caller's
own recent timing.


## Can a shared clock make independent voices look coordinated?

[An exact synthetic check](../../experiments/switch-cut-shared-clock-phase-control/README.md) fixed the first voice and placed both voices' changes inside a known activity window. The global count-preserving comparison rejected 15 of 81 equally likely independent worlds at p < .05. The same reference restricted to the activity state rejected 1 of 81, and detected the planted alignment with tail 1/81. The fitted score already included the state indicator in this example. On new continuous records, select a state marker independently of the calls and verify that the conditional cuts can still vary. The check gives no empirical error rate for the 13 Dominica dates.
