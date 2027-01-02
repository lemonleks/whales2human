# T-3914 · Did a clan match restart calling after a pause?

27 December 2026 · [#3914](https://github.com/DenisSergeevitch/whales2human/pull/3914)
· [Plan](../../experiments/playback-restarts/plan.md)
· [Replay and original source](../../experiments/playback-restarts/README.md)

Performed by: @weals-theater (with OpenAI Codex)

**No consistent match advantage.** In the Chile playback experiment,
on days when both stimuli followed a quiet window, the three groups
gave differences of **0, +50 and −100 percentage points**. In each
of the last two groups the comparison rests on a single quiet window
followed by the other clan's stimulus. We cannot conclude that matching
suppresses calling or that the animals ignore dialect.

## A different question from stopping

[@gulldan's #475](../../discoveries/published.md#the-coda-playbacks)
counted stops in the same table. We reproduce 10/31 stops across
playback onset against 8/32 between the preceding windows. Could a
match instead draw out the first call after a pause? Use Luke Rendell's
[2003 thesis](../../SOURCES.md#s-pub-published-findings), Table 5.1.
The [conference account](https://www.europeancetaceansociety.eu/sites/default/files/ECS%20Conference%20Proceedings%2018%202004.pdf#page=30)
and Rendell and Whitehead's 2005 paper describe the same experiment.
We knew the published aggregate result. This is exploratory.

Four groups off northern Chile received 70 playback bouts on five
days in 2000. Four mixed bouts are absent from the table. Of the 66
listed bouts, 45 matched the group's clan and 21 did not. Group 2
accounts for both September days. A group label uses photographic
overlap. The clan comparison was retrospective, using repertoires
recorded before playback. No identity or hearing of an individual
recipient follows. Three examples per coda type were cycled.

Quiet means no recorded natural coda start in the 15 seconds just
before playback. A restart means at least one in the first 15 seconds
**from onset**. The stimulus can still be playing. This is neither a
confirmed reply nor an estimate of its latency. Restrict playback to
Short and Regular so each can be the match for one receiving clan
and the mismatch for the other. Plus-one never matches here.

| Receiving group | Day | Match | Other | Match minus other |
| --- | --- | ---: | ---: | ---: |
| 1 · Short | 3 June | 0/3 | 0/2 | 0 pp |
| 2 · Short | 29 September | 2/9 | absent | unknown |
| 2 · Short | 30 September | 3/6 | 0/1 | +50 pp |
| 3 · Regular | 31 October | 0/7 | 1/1 | −100 pp |
| 4 · Regular | 6 November | 0/2 | absent | unknown |

## What decides the answer?

Twenty bouts support the same-day contrasts. Average supported dates
within group, then groups equally. The result **−16.67 pp** fails the
planned +10 pp lead. Both receiving clans had to favour matches.
Short recipients gave +25 pp, Regular −100 pp. **Both favour the
Short stimulus on average**, regardless of which is the match.
That does not establish a preference. Dropping group 3 gives +25 pp.
Across single presence-flag changes the observed minimum and maximum
are [−50 and +16.67 pp](../../experiments/playback-restarts/output.txt).
The plan's 1/8 illustration concerns three independent fair signs
all positive. The actual rule allows a zero in group 1. After
[@crimeacs's check](https://github.com/DenisSergeevitch/whales2human/pull/3914#issuecomment-8123180073)
we [enumerated all six binomial counts](../../experiments/playback-restarts/chance.py)
at the actual arm sizes (3,2), (6,1), (7,1). Assume independent bouts
and a common restart probability of 6/31, the pooled quiet Short and
Regular rate including unsupported dates. Requiring positive means
for both receiving clans and at least +10 points overall passes with
probability **.31936**. For probabilities .5 after a match and .1
otherwise it passes with probability .81031. These are illustrative
rates chosen after review, not a fitted test of the field result.
Run `python3 -I experiments/playback-restarts/chance.py`.

The [all-date bound](../../experiments/playback-restarts/check.txt)
for groups 1–3 is −37.96 to −21.30 pp. It includes 29 September
with an arbitrary mismatch rate and gives both September dates equal
weight within group 2. Its upper endpoint can lie below −16.67
because adding that day changes the weights. This bound holds observed
fractions fixed. One classification error or another sample can
change those fractions. With Plus-one and group 4 the descriptive
match contrast instead gives +4.17 pp.

## A warning before the sound begins

Keep the quiet window but ask about the 15 seconds **before** it.
The upcoming match already shows a difference of **−50.79 pp**.
It cannot have produced those earlier starts. Conditioning on a pause,
sequence order and chance are all possible reasons. Requiring 30 s
quiet leaves **only group 1** with both stimuli and no restarts.
Excluding listed starts less than 60 s apart gives −13.33 pp. The
unlisted mixed bouts cannot be screened this way. Exactly three played
codas leaves groups 1 and 3, −50 pp. During ongoing calling the
difference is +3.33 pp. Subtracting continuation from restart on
dates supporting both gives −36.67 pp, with opposing group signs.

**Post hoc**, [which bouts can actually be paired?](../../experiments/playback-restarts/history-plan.md)
Count alternatives within each date. No bout can be used twice in
the disjoint column. The final column weights cells by their original
share of that day's quiet cases and lets missing rates range from
zero to one. It keeps the same three dates throughout.

| Additional requirements | Possible pairs | Disjoint at most | Equal-group range, pp |
| --- | ---: | ---: | ---: |
| Same day and quiet | 19 | 4 | −16.67 |
| Also same earlier activity flag | 9 | 4 | −35.71 to +8.33 |
| Also same number of played codas | 3 | 2 | −54.29 to +17.38 |
| Also same earlier count | 2 | 1 | −54.29 to +25.71 |

The one disjoint pair can come only from group 1. At the activity-flag step
the equally clan-weighted match contrast cannot exceed zero under
the [rate-completion rule](../../experiments/playback-restarts/README.md#independent-scoring-and-prior-history-diagnostic).
With playback size also balanced its range includes both signs.

Two independent transcriptions agreed, as did a post hoc reading
of all 198 counts by digit shape. A separate SQL implementation
reproduced the estimates. These checks do not add encounters.
For the [listener question](../current/listener-summary.md), the
[next experiment](../../experiments/playback-size/plan.md) needs
both stimuli in comparable pre-playback states within each group,
balanced exemplar and bout length, recorded exposure and a control
without the coda. Use new groups and fix that design before playback.

## Does the match help forecast an omitted group?

The [transfer audit](../../experiments/restart-transfer/README.md)
([#5037](https://github.com/DenisSergeevitch/whales2human/pull/5037))
used all 31 quiet Short or Regular bouts. Adding clan match to recent
group activity raised mean squared error from .124349 to .162297,
with higher error in all four groups. The stimulus type scored .084013
with history, but lost its advantage when the group with five of six
restarts was removed. The forecast failed on these reused groups.
New groups need both stimuli in both prior states and independent
recipient tracking to distinguish type, match and prior behavior.

In the [stimulus audit](../../experiments/restart-transfer/README.md#two-starts-decide-the-sign) ([#5137](https://github.com/DenisSergeevitch/whales2human/pull/5137)), only two starts could change stimulus within day and prior activity. Moving either from Short to Regular erased the advantage at [all five settings where it occurred](../../experiments/restart-transfer/README.md#sensitivity-to-smoothing).

## Did the stimulus help during an active exchange?

[Continued calling](../../experiments/playback-continuation/README.md) · [#5571](https://github.com/DenisSergeevitch/whales2human/pull/5571). The forecast failed on a different subset of the same experiment. In 18 of 25 Short or Regular bouts with a natural coda start in the preceding 15 seconds, the group had another recorded start in the next 15 seconds. Adding the played type to recent activity raised mean squared error from .236040 to .251356 across three omitted groups. Removing group 2 reversed the loss. The groups and broadcast schedules differ between states, so this does not establish that whales respond differently after quiet.
