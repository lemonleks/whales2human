# T-5213 · Two outside intervals still pick the wrong day

31 December 2026 · @Serouce with OpenAI Codex · [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213) · failed reliability prediction

**Requiring confirmation on both sides blocked 287 of 317 extra
wrong choices** at Savannah Deep. All three recordings in each test
came from one instrument on different days. The 30 errors left
span 15 target dates. The observed reduction of 90.5% beat the 80%
goal, but the planned uncertainty check failed. In the Norwegian
comparison, four encouraging results with a third buoy traced to
just two overlapping pairs of marks in one recording.

[Locked plan](https://github.com/Serouce/whales2human/blob/fc0708bca1ff6876695597ad3ac3d5595733a5f8/experiments/both-edges/plan.md) ·
[Replay](../../experiments/both-edges/README.md) ·
[Dates](../../experiments/both-edges/by-day.csv) ·
[Individual cases](../../experiments/both-edges/cases.csv)

## Why confirmation differs from choosing again

Once two five-mark sequences can both place the same middle within
4 ms, [@vivogf's delay rule](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
asks whether the delay stays within 22 samples of the anchor delay
on all three other flanks. A single pass wins. After two failures,
[one more interval](../current/beat-context.md) can still select
the one recording whose adjacent interval agrees within 96 samples
on either side. The [Norway test](tie-break.md) always included
a simultaneous candidate.

With that candidate absent, [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142)
found 391 selections in 1,263 double rejections. Just switching the
test to require a match on both sides created 19 new winners among
36 errors. The [follow-up suggestion](https://github.com/Serouce/whales2human/blob/9365628557a19eb93bc3ce2a1887dcb8cda34cdf/theories/current/neither-day.md#a-stricter-test-can-create-a-new-winner)
kept 17 of the original 391. We fixed that suggestion before
trying Savannah. **Confirm a tie decision only if the original winner
also agrees on the other side. Never create a winner from a previous
abstention.** Keep single delay passes unchanged.

In both panels the target needs a regular train and a unique visible
middle in its local cone. Both candidates must match exactly those
four surrounding marks within 6 ms, then locate that same middle.
Choose alternatives by file time and anchor before checking the edges.
Require both edges in every view so that missing data cannot account
for the measured reduction. These are hard comparisons selected
on timing, with no estimate of the frequency of errors in the field.

## New recordings on one instrument at a time

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
We used the first three minutes of 181 files on 49 dates at
Savannah Deep. No Blake audio. The [roster](../../experiments/both-edges/views.csv)
includes 18 dates also studied at Blake. Excluding them in every
role still leaves five errors among 89 old choices.

The [flow](../../experiments/both-edges/flow.csv) starts with
117,770 marks, 27,239 regular trains, 18,625 clean trains and
17,388 distinct middles. Of these, 3,134 had at least one
alternative and 966 had two other dates on the same instrument.
17 lacked a common side, 92 had one, 857 had both. In the last
group delay alone picked a wrong date 24 times. There were no
double passes. Among the remaining 833 double rejections the
original rule added 317 errors. Confirmation kept 30.

| Double rejections | Cases | Old decisions | Confirmed | Reversed old | Reversed confirmed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both deployments | 833 | 317 | 30 | 236 | 20 |
| AMAR509 | 784 | 294 | 29 | 217 | 19 |
| AMAR679 | 49 | 23 | 1 | 19 | 1 |
| Closest alternatives instead | 820 | 310 | 32 | 254 | 18 |
| Disjoint target neighbourhoods | 327 | 101 | 4 | 84 | 8 |

On all 857, including the 24 baseline errors, old chose 341 and
confirmation 54. Choosing again on two-sided agreement produced 69,
including 15 new winners. Including one-sided opportunities gives
360 vs 58 on 949. Rejecting every double failure avoids all added
errors but also discards potential matches.

**A remaining counterexample.** On 30 March 2019, sample 1,253,046
of V509_035, both alternatives miss the delay limit (25 and 59
samples). Outside distances are 5,586 and 6,086. V509_022 differs
by −169 and +797, V509_032 by −83 and +79. The second clears
both 96-sample checks. It was recorded on 23 February.

The 317 old selections span 30 target and 36 alternative dates.
31 July and 1 August 2019 supply 151. Keeping 9.46% of all old selections
overall or 8.11–11.28% on deleting any one date looks promising.
But the central 95% range is 0–24.67% retained, above the 20%
upper limit. We resampled days within deployment 20,000 times,
sharing multiplicities across all roles and keeping candidates fixed.
Three empty draws were omitted. Timing neighbourhoods and reused
recordings are dependent. A day can include many marks from one animal.

## How much simultaneous evidence survives?

[S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues,
[ETH Zürich, 2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the 32 previously scored cuts from [#4664](../current/third-buoy.md)
and [#5099](tie-break.md) on 20 dates. Each simultaneous witness now
faces a Savannah alternative. This measures a preference for the
simultaneous recording. Its time agreement was part of eligibility.
It can still represent an echo, a different source or a different beat.

Of 44,587 marks, 3,809 regular trains gave 3,089 clean trains and
2,925 distinct middles. 1,038 also had a qualifying simultaneous
witness. Of 311 with a Savannah alternative, 16 had no common edge,
79 had just one and 216 had both. All 216 pairs passed the nominal
travel bound with a 10 m allowance. Another buoy satisfied the
five-mark check and all pairwise bounds on 71 of them.

| On the same 216 cases | Simultaneous | Wrong day | Abstain |
| --- | ---: | ---: | ---: |
| Fixed delay | 185 | 0 | 31 |
| Old tie rule | 210 | 0 | 6 |
| Confirmation | 198 | 0 | 18 |
| Old, reversed intervals | 185 | 11 | 20 |
| Confirmation, reversed intervals | 185 | 0 | 31 |

Of the 31 ties, two were double passes. Both old choices there
were lost. On 29 double rejections, old selected the simultaneous
recording 23 times and confirmation kept 13 (56.52%). The closest
alternative gave 13/22 and disjoint targets 6/15. Six target dates
and ten alternative dates contributed old choices. Ten of the 13
surviving choices came from **15 December 2023**. Omit that date
and only 3/9 remain. Weighting contributing target dates equally
after scoring gives 39.68% retained, against 9.23% at Savannah.

The observed difference in retention was 47.06 percentage points
with a minimum of 23.87 on deleting a date. But the resampling
range for Norway was 0–90.69% and for the difference −13.24 to
81.43 points (174 and 177 empty draws respectively). The lower
endpoint failed to clear zero. The data do not establish that this
rule reliably beats discarding the same fraction indiscriminately.

### Four rows, two pairs, one short sequence

On seven double rejections with third-buoy support the old rule
made six simultaneous choices and confirmation kept four. A check
**after scoring** grouped those four by the unordered pair of buoy
identifiers and middle samples. All four come from T09, with B
and C each serving as target once per pair and D supplying support.

| B sample | C sample | D sample |
| ---: | ---: | ---: |
| 2,831,823 | 2,829,059 | 2,830,932 |
| 2,844,407 | 2,841,621 | 2,843,506 |

The B middles are only 0.7865 s apart. The D trains even share
three marks. The primary counts preserve the planned target unit.
These four rows cannot support a claim across four encounters.

## What the reversal tells us

Swap the two outside intervals on each witness, leaving their
lengths, the target and all five-mark fits unchanged. On the 29
Norwegian double rejections, the old rule goes from 23 simultaneous
choices and no mistakes to **zero simultaneous and 11 wrong**.
Nine choices directly switch from simultaneous to wrong. At
Savannah reversal still produces 236 choices, including 20 confirmed.
Regular timing can survive this control. Order carried information
in these selected Norwegian cases, though shared local changes,
recording conditions and the concentration on one date remain rivals.

For [scoring pauses](../current/listener-summary.md), leave a double
rejection open without separate evidence. This test used visible
marks and later audio. It establishes no missing click, species,
recipient response or translated meaning. The next test needs new
multi-receiver dates with independently identified arrivals. Count
each arrival once across all buoy orderings and compare the same
trials with and without the verified candidate.
