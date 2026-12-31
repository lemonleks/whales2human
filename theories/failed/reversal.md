# T02 · Can the other voice forecast a reversal before the next call?

@admitricks with OpenAI Codex · [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089)
· [Shared rhythm](../current/shared-rhythm.md) · Exploratory

**Retire the motion-adjusted rule. Keep the simpler comparison open.**
On six later recording dates, B reversed in **10 of 28** turns when
A and B had changed pace in opposite directions, and **7 of 20** when
they agreed. Giving A a vote improved the average probability score,
but all the later improvement came from agreement. Raising the probability
of reversal after disagreement made both forecasts worse on average.

## What can be known before B returns?

Suppose B makes three clicks with gaps of 200 and 180 ms. B sped up.
A then makes gaps of 150 and 170 ms. A slowed down. As soon as A's third
click arrives at the recorder, predict a higher chance that B will slow
down in its next opening. The [first test](veto.md) waited for two
clicks of that return and tried to predict milliseconds. Here we know
neither the start of the return nor its pace. We predict the direction
of the change from its first gap to its second, conditional on a marked
return within eight seconds.

The main forecast uses B's earlier rhythm, call activity, spacing of
starts, earlier tag motion and A's two gaps **without their order**.
Swap A's gaps and those inputs stay identical. Let p be its probability
of reversal. Add 10% of the distance from p to one if A disagrees
with B, or to zero if A agrees. This makes exactly one change to the
forecast. The alternative local forecast starts with B's recent reversal
rate in that excerpt, adding one reversal and one repeat for stability.
It uses up to ten preceding B openings. Give A the same 10% vote.

[Initial plan](https://github.com/admitricks/whales2human/commit/7183c34a0598ad9cda81c48d2c5feb8210b3dde1)
· [All decisions in order](../../experiments/reversal-plan.md)
· [Frozen scorer](https://github.com/admitricks/whales2human/commit/88a933d6e4a1416ce8e6d523c8f2a2890bafd30b).
After the first development result we added simpler controls because
the original baseline lost to a constant 50%. The local baseline won
that comparison. We [recorded the local update](https://github.com/admitricks/whales2human/commit/5a92d80c356d5b7d593d2a9e6385133927a94e69)
before applying it or scoring later recordings. Neither panel is new
field evidence. Earlier work includes [#88](third-click.md),
[#156](timing-risk.md), [#697](rhythm-bend.md) and [#781](even-opening.md).

## What improved?

Mean squared probability error (Brier loss), lower is better. Each
scoring date has equal weight. Rotation gives each A direction to
other turns in its recording and local role, averaging losses across
all nonzero cyclic shifts. Singletons stay fixed. The last column
shows the gain over history after deleting each date in turn with
forecasts fixed. These are sensitivity ranges, not confidence intervals.

| Panel and baseline | Turns | History | With A | Rotated | Gain | Delete one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier, motion | 158 | .258419 | .241072 | .248639 | +.017346 | +.014400 to +.020797 |
| Later, motion | 48 | .235775 | .230920 | .234738 | +.004855 | −.001707 to +.008766 |
| Earlier, local | 158 | .210072 | .201301 | .206125 | +.008771 | +.005297 to +.010925 |
| Later, local | 48 | .245419 | .236504 | .242802 | +.008915 | +.003837 to +.011974 |

Both panels had at least 40 turns, four dates with both cues and ten
observations per cue and outcome. We required .005 gain, positive gain
after each deletion and lower loss than rotation in both panels.
**Only the local update passed those numerical criteria.** It lost
to simply using the earlier training dates' mean reversal rate on the
later panel (.236504 vs .203762). Omitting motion from the main model
also did better there (.182707), and adding A then hurt (.183703).
On earlier dates the no-motion scores were .262223 and .244747.
We cannot establish a reliable listener forecast.

### Why a different weight cannot rescue the main rule

With answers visible, the best single later weight would be 15.18%,
giving .005495 gain. But **no single weight meets both requirements**.
To gain .005 overall requires 10.623% to 19.738%. With 12 April 2016
removed, any positive gain needs a weight below 1.010%. These intervals
do not overlap. All six turns on that date have an unidentified focal
animal and none passed the pulse check below.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
no weight gives a gain without 12 April 2016: the limit is −9.856%, not
1.010%. The rule stays retired.

For outcome y, disagreement D (one or zero) and weight w, gain is
2w times the date-balanced mean of (D−p)(y−p) minus w² times the
mean of (D−p)². The two means later are .0362011 and .2384786.
The [checker](../../experiments/reversal_check.py) solves for the roots
and checks losses directly between the intervals. The joint bound was
a [post-score diagnostic](../../experiments/reversal-plan.md#can-changing-just-the-weight-satisfy-both-conditions).
It applies to this frozen p and one shared weight only. Allowing separate
weights for agreement and disagreement gives a hindsight ceiling of
.018097, with **zero** weight on disagreement. No alternative weight
was used to revise the forecasts.

### Which turns did the work?

On the earlier dates, 24/70 reversals followed disagreement and 17/88
followed agreement. On the later dates, those rates converged to 36%
and 35%. With the original date weights, agreement contributed +.007645
and disagreement −.002790 to the main gain. For the local version the
contributions were +.009322 and −.000407. The only later date with
agreement alone had two turns and no reversal. Restricting to the five
later dates with both cues lowered the local gain to .003837. Weighting
individual turns equally instead of dates gave −.002014 for motion
and +.001435 for local. Grouping dates by focal ID, counting the unknown
as one group, gave +.007096 and +.010395. These are descriptive checks.

* On [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 3012, 3013
  and 3014, disagreement raised the main forecast from 46.5% to 51.9%.
  B repeated its direction. Pulse spacing supported the annotated pairing.
* On lines 3096, 3097 and 3099, disagreement raised it from 4.2% to
  13.7%. B reversed. This was the largest improvement. Pulse measurements
  did not qualify. CSV lines include the header.

## Where the observations came from

The [Dominica Sperm Whale Project recordings retagged by Assayag, Gero,
Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment) supply
the timing and labels. [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supply depth and posture. [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
supply an overlapping annotation check only. One view per date.
All excerpts, other tags and reannotations from that date stay together.
The first seven dates use the development split. All later dates were
already studied, including 12 April 2016 outside S01. There is no
reserved sample. All gains below are history minus updated loss.

| Date | Tag | Reversals after agreement | After disagreement | Motion gain | Local gain |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 2/2 | 2/2 | +.018254 | +.004607 |
| 2014-04-24 | 114b | 0/5 | 0/1 | −.003356 | −.003509 |
| 2014-04-29 | 119a | 0/3 | 1/2 | +.035026 | +.029611 |
| 2015-03-02 | 061b | 8/46 | 10/43 | −.003109 | −.004153 |
| 2015-03-19 | 078a | 0/8 | 4/7 | +.022537 | +.018972 |
| 2015-03-26 | 085a | 5/15 | 5/12 | +.017757 | +.005487 |
| 2015-03-31 | 090a | 2/9 | 2/3 | +.034317 | +.010380 |
| 2015-04-01 | 091a | 3/6 | 4/12 | −.014698 | −.006381 |
| 2015-04-07 | 097a | 1/2 | 1/3 | −.004025 | +.003709 |
| 2015-04-10 | 100b | 3/4 | 3/8 | −.011837 | −.001751 |
| 2016-04-12 | 103a | 0/3 | 1/3 | +.037668 | −.000423 |
| 2016-04-24 | 115b | 0/2 | — | +.002020 | +.034306 |
| 2016-05-12 | 133a | — | — | — | — |
| 2016-05-13 | 134a | 0/3 | 1/2 | +.020004 | +.024029 |

From 3,933 rows, 862 are alternate views. Earlier/later selected
streams have 2,462/609 codas, 14,020/3,437 declared clicks and 101/52
REC excerpts. These are partial annotations. The 158/48 outcomes use
416/123 distinct codas across 35/17 excerpts. An excerpt need not be a
separate encounter. Repeated wearers include 078a and 085a, 091a and
097a, and 114b and 133a. The fitted model leaves the scored date and
matching focal IDs out of development training. No later data enter fits.

We checked 1,507/381 nonfocal starts. In order, 956/249 lacked an
immediately preceding focal B, 4/2 had invalid or tied gaps, 220/48
failed spacing, 108/23 had competing or tied starts, and 4/0 lacked
eligible sensor coverage. No further cases were lost to the preset
credit exclusions. Forecasts require B then A within eight seconds
in one REC, gaps 10–600 ms, prior B3 at least 100 ms before A1 and
no intervening start through A3. Take the first subsequent marked B.
Earlier agreement/disagreement issued 129/86 forecasts. Missing within
eight seconds were 33/11, early returns under 100 ms were 7/5 and
tied starts 1/0. Later the counts were 28/31 issued, 8/2 missing and
0/1 early. Missingness differs by cue and could bias the comparison.
An unmarked return cannot establish silence.

## Challenges to the pairing

In 99,999 independent sets of cyclic offsets, including zero, the
fraction matching or beating the main score was .084 earlier and .158
later (local .232 and .150, plus-one ranks). Only 113/158 and 21/48
turns were in groups with both A signs. The rotations test timing within
a role and recording, with no guarantee of exchangeability. The table
gives gains for the same fixed rules. Selection on later marks is an
audit, unavailable when predicting.

| Check | Earlier n | Motion | Local | Later n | Motion | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No shared rows | 118 | +.013740 | +.003611 | 33 | +.000986 | +.011819 |
| Both earlier changes over 2 ms | 132 | +.016757 | +.011543 | 38 | +.006459 | +.006774 |
| 250 ms clearance | 131 | +.015923 | +.006681 | 42 | +.006699 | +.011323 |
| No competing mark within 10 ms | 132 | +.013950 | +.006142 | 34 | +.000972 | +.007009 |
| Matching S01 roles and starts | 112 | +.017306 | +.009136 | 35 | −.006532 | +.008752 |
| Complete B gaps without dual focal match | 154 | +.018614 | +.009572 | 46 | +.004733 | +.008308 |
| Pulse spacing supports both Bs | 77 | +.020452 | +.015967 | 22 | −.011930 | +.002223 |

Following [#176](../current/alternating-voices.md), compare spacing of
pulses **inside** clicks, independent of the tested ordering of gaps
between clicks. Of 158/48 triples, 77/22 put the Bs together, 2/1
favored A with the returning B, none favored A with the previous B,
50/12 were ambiguous and 29/13 lacked usable measurements. The
[plan](../../experiments/reversal-plan.md) gives the bands. On the
77 earlier supported triples, rotation beat both updated forecasts.
Only seven of 22 later supported triples had a variable cue under
rotation. Pulse similarity can recur across animals and cannot verify
identity. We used the [#207](../../experiments/translator/README.md)
credit screen as extended in [depthsign.py](../../experiments/depthsign.py).
Another sensor claiming the same call is never a second observation.

Depth, pitch, roll and heading use nominal tag seconds before A starts
at 10 Hz (12.5 Hz on 134a), stopping 30 s before file end or a known
[release flag](../../experiments/bend.py). Moving the history window
one second earlier gave +.017295/+.006901. Holding out matching
social units gave +.016357/+.005341. Removing March 2 from training
and scoring gave +.020339/+.004088. Swapping A's gaps flipped every
cue without changing baseline inputs. Hiding later starts and tails
left the main inputs unchanged. Full click timing is unavailable past
missing intervals, including line 396 with 54 declared clicks and
40 gap columns. We stop marking competing pulses there.

An earlier A3 on the recorder cannot prove a direct path to B. There
are no waveform checks of echoes, masking, clipping, clock drift or
filter delay here. Posture estimates and release screens cannot confirm
attachment. The timing of the next annotated call rules out an already
marked start within the lead margin, but not earlier preparation.
Test the local comparison on new synchronized recordings with
independently localized sources, both orderings on each date and
continuous coverage of B before and after the cue.

## Replay

OpenAI Codex designed the test and wrote both analyses. From the root
with Python 3.12, curl and a clean virtual environment, store all inputs
and case details outside the checkout. Allow about 635 MB for the data.
The [fetcher](../../experiments/reversal_fetch.py) uses the pinned
[CSV manifest](../../experiments/lead-runs/inputs.tsv) and
[S06 v2 sensor hashes](../../experiments/frame-qc/files.tsv).
If byte ranges are unavailable, place the same named files from the
linked source archive under the external S06 directory. No new
annotation or manual decisions are needed.

~~~sh
python3 -m pip install numpy==2.3.5 scipy==1.16.3
python3 -I -B experiments/reversal_fetch.py ../turn-inputs
python3 -I -B experiments/reversal.py ../turn-inputs --later --rows > ../turn-both.txt
python3 -I -B experiments/reversal_check.py ../turn-inputs ../turn-both.txt --later
~~~

The [scorer](../../experiments/reversal.py) prints each tag's exclusions,
then case or local-case, tag, previous B / A / returning B line numbers,
disagreement, reversal, p, updated probability, shifted loss and pulse
class. The [independent SQL check](../../experiments/reversal_check.py)
rebuilds all 206 triples from source, verifies signs, local probabilities
and shifted losses, and recomputes both scores and weight ceilings from
the printed probabilities. It does not refit the main model. Expect
the four scores above and later main roots .10622538 and .19737505
with deletion limit .01009629. This is an arithmetic check on reused
recordings.
