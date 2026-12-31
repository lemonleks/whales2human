# T-552 · Was the other voice already similar before joining?

**The frozen +10 percentage point rule failed. The size of a
shift remains unresolved.** Weighting the nine dates equally
gave −4.52 points, but the sign changes without the single pair
on 1 April. Pooling the 38 pairs gave +7.89 points. These data
neither establish nor rule out a ten-point increase.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the nine dates
give +1.0 points (−5.1 to +13.7 without one date). Ten were asked.

A separate timing comparison still finds **247 cued returns
against 149.39 expected** among 1,429 with disjoint donors
matched on local voice and prior band. Earlier similarity alone
does not settle this excess. We cannot verify who made the calls.

Revised after [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/552#pullrequestreview-6438825768).
The [first report](https://github.com/weals-theater/whales2human/blob/0fd86f8df24bba5d37a87dbf48a3d12e2d9c8da6/theories/failed/before-joining.md), original rules and matches are preserved.
The comparison below adds context to the 94/125 headline and
retains the [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
reproduction.

[Plan](../../experiments/before-joining-plan.md) ·
[Reproduction](../../experiments/README.md#pulse-spacing-before-joining) ·
[T02](../current/shared-rhythm.md) · [Voice marker](../current/voice-marker.md)
· [#552](https://github.com/DenisSergeevitch/whales2human/pull/552)
· @weals-theater with OpenAI Codex. Exploratory on reused dates.

## The comparison

A click contains pulses. Call a coda **near** when the median
spacing of these pulses falls within 0.10 ms of the tag wearer's
reference. **Far** means outside that band. These words describe
a measurement, never physical distance. The reference is the median
of at least ten unflagged wearer coda medians on that tag. It uses
the entire recording. A local voice is a tag, recording and role
label. Several animals can share a pulse band or a role.

We rebuilt the [frozen #548 selection](https://github.com/Takexito/whales2human/blob/36fade3cb71c2c0f436b6e0739323cee3e2998b8/experiments/join-cycle-plan.md)
from [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and the modal tag dates from [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues).
Of 2,510 origins, 157 lacked a labelled wearer, 12 lacked an end,
509 failed the duplicate rule, one was blocked and 57 had no
follow-up. Of 1,774 intervals on 21 tags and 14 dates, 157 were
censored. All 1,774 origin lines, end times, durations, next-event
links and exposure flags matched the original program.

Of 1,617 marked returns, 275 had an unflagged wearer onset in
the preceding second including the instant of return. Each had one
such cue, with 270 distinct cues. In 249 the return was strictly
later and within the marked span, 22 followed an already finished
cue and four tied (S19A lines 875/876, 1966/1967, 2982/2983 and
3000/3001, header as line 1). For 125 of 275 the returning coda
was near, 146 far and four unknown. Of those 125, 94 were already
near on the previous call and 31 moved in from far. Likewise 26
moved out. The label can change in either direction.

### How often was the previous coda already near?

After review we compared both groups **before** removing overlap
and short waits. Require both bands and at least two usable
pulse measurements in each coda. The 270 qualifying cued
returns happen to equal the number of distinct cues above.
These are different counts.

| Previous → return | Cued | Uncued |
|---|---:|---:|
| Near → near | 94 | 335 |
| Near → far | 26 | 107 |
| Far → near | 31 | 106 |
| Far → far | 119 | 748 |

Among near returns the prior was near in **94/125 (75.2%) with
a cue and 335/441 (76.0%) without**. Looking instead at all
qualifying returns, the prior was near more often in the cued
group, 120/270 (44.4%) versus 442/1,296 (34.1%).

At the uncued overall rate we would expect 270 × 441/1,296 =
91.88 near returns. Applying uncued rates within prior bands
to the cued mix gives 120 × 335/442 + 150 × 106/854 = 109.57.
The different starting mix accounts descriptively for **17.69
of the 33.13** extra near returns, about half. That leaves 15.43.
These counts concern the return band, a different question
from the 247 observed exposures in the timing comparison.

Of 94 cued near-to-near cases, **73** had a prior coda overlapping
the wearer. Removing earlier overlaps narrows the difference in
starting bands to 27/73 (37.0%) versus 312/990 (31.5%), before
the wait filter. Overlapping clicks may affect the measurement.
Standardizing the mix cannot identify a cause.

### Does the marker change specifically at a return after a cue?

Use the existing transitions without removing calls and splicing
histories. Require two pulse measurements in each coda, a known
band, a previous coda without any overlap with a wearer coda,
and more than one second between its end and the return.

| Sequential screening | Cued | Uncued |
|---|---:|---:|
| Marked returns | 275 | 1,342 |
| Unknown band removed | 5 | 43 |
| Too few measurements removed | 0 | 3 |
| Earlier overlap removed | 197 | 306 |
| Short wait removed | 1 | 8 |
| Eligible | 72 | 982 |
| No match selected | 34 | 944 |
| Paired | 38 | 38 |

Match without replacement within voice and prior band, within 60 s,
with waits within a factor of two. Among 23 pairs starting far,
3 cued vs 1 uncued moved into the band. Among 15 starting near,
3 cued vs 4 uncued moved out. Pooling gives **15/38 vs 12/38**
ending near (+7.89 points). Six disagreements favor a shift toward
near and three oppose it. The script lists all 38.

| Date | Pairs | More near with cue | More near without cue |
|---|---:|---:|---:|
| 2014-04-16 | 5 | 1 | 0 |
| 2015-03-02 | 21 | 4 | 1 |
| 2015-03-26 | 1 | 0 | 0 |
| 2015-03-31 | 4 | 0 | 1 |
| 2015-04-01 | 1 | 0 | 1 |
| 2015-04-10 | 2 | 0 | 0 |
| 2016-04-12 | 2 | 1 | 0 |
| 2016-05-12 | 1 | 0 | 0 |
| 2016-05-13 | 1 | 0 | 0 |

The planned equal-date difference is −4.52 points. Omit one date
and it ranges from −11.34 to +7.41. Under independent symmetric
date effects, 320/512 sign patterns gave at least that difference
(one-sided p = .625). Animals can recur across dates. A striking
counterexample on 1 April changes the sign by itself. Lines
2771 → 2774 stayed near without a cue. After 2775, line 2776 was
far. Line 2774 did double duty as the next origin. Because both
origins were near, that shared control target could only be near.
Dropping 1 April leaves +7.41 points. Four dates have no discordant
pair. Even perfect sign alignment of the other five dates leaves
16/512 tied flips. The gate has little resolution on this panel.

For scale only, six of nine discordant pairs favor the cue.
Under independent pairs, the two-sided exact McNemar reference
is .508. Holding the discordance fraction fixed at 9/38 and
transforming the 95% Clopper–Pearson limits for 6/9 by
(2q − 1) × 9/38 gives **−9.5 to +20.1 points**. This conditional
illustration ignores uncertainty in the discordance rate and
dependence within dates. It is not a confidence interval for
the planned equal-date estimand. The primary decision is unchanged.

| Repeat the matching | Pairs | Dates | Equal-date difference, points | Sign reference |
|---|---:|---:|---:|---:|
| No intersecting spans or row reuse | 31 | 9 | +1.17 | 256/512 |
| Exclude returns sharing a wearer mark within 1 ms | 31 | 7 | +8.73 | 32/128 |
| Build the reference only from earlier complete wearer calls | 28 | 7 | +22.79 | 16/128 |
| Omit 2 March 2015 | 17 | 8 | −6.88 | 176/256 |

The last two miss the minimum of 30 pairs. The positive
earlier-reference result is worth checking on other recordings.
There is no stable direction here. These are comparisons of the
marker **given a return**, not predictions of whether one occurs.

## How much excess survives a local voice comparison?

This [later check](../../experiments/join-voice-plan.md) follows
[the review of #548](https://github.com/DenisSergeevitch/whales2human/pull/548#discussion_r4999441574).
At each observed wait from the prior end, count the fraction of
eligible intervals still under observation with a wearer onset in
that same one-second window on their own clocks. Sum those fractions.
The expectation changes when we require the same voice and then
the same prior band. No hazard model was refitted.

| Prior band | Returns | Observed | Tag | Voice | Voice and prior | Informative in last column |
|---|---:|---:|---:|---:|---:|---:|
| Near | 562 | 120 | 53.21 | 73.10 | 79.08 | 286 |
| Far | 1,009 | 151 | 101.57 | 109.13 | 115.05 | 617 |
| Unknown | 46 | 4 | 1.57 | 1.31 | 1.74 | 7 |
| All | 1,617 | 275 | 156.35 | 183.54 | 195.86 | 910 |

Both excesses shrink in aggregate. They stay positive under every
single-date omission (+25.14 to +41.25 near and +22.21 to +36.93
far). This meets the descriptive prediction. But 144 events compare
only with themselves and another 563 have constant exposure in the
last pool. Such comparisons contribute zero excess by construction. In the same last
pool, sorting by **return** instead of prior gives 125 vs 81.19
near and 146 vs 112.89 far. We never select donors by return band.

Repeat after excluding each event from its own controls and all
intersecting histories through the time being compared. Require
at least one same-voice same-band donor for every comparison,
including the tag baseline. The second panel also requires a
measurable prior band with ≥2 readings, no overlapping wearer
call at the origin and waits over one second. This panel needs
no pulse value on the return, unlike the primary test.

| Panel | Returns | Observed | Tag | Voice | Voice and prior |
|---|---:|---:|---:|---:|---:|
| Disjoint, all | 1,429 | 247 | 136.14 | 148.90 | 149.39 |
| Of which near | 481 | 110 | 46.24 | 58.38 | 57.43 |
| Of which far | 911 | 133 | 88.46 | 89.78 | 91.23 |
| Separate prior, before disjoint filter | 1,057 | 72 | — | — | 65.37 |
| Separate prior, disjoint | 892 | 55 | 48.63 | 41.33 | 43.36 |
| Of which near | 267 | 19 | 11.30 | 10.35 | 9.28 |
| Of which far | 625 | 36 | 37.33 | 30.99 | 34.08 |

The disjoint filter drops 188 returns including 28 cued in the
full panel and 165 including 17 cued in the separate-prior panel.
Median donor counts for voice and prior were nine and ten. The full-panel remaining
excess stays positive on omitting one date. The **reduction** need
not. For near it reverses from +11.19 to −4.04 on dropping 26 March
2015. For far it reverses from +2.76 to −0.90 without 2 March.
So the stricter reading requiring both signs to persist fails.

With separate priors the far-band count before the disjoint filter
is 45 vs 45.84, against 27 vs 19.52 near. After that filter the
far excess of 1.92 becomes −0.15 without 26 March. The near excess
of 9.72 stays positive (+4.72 to +10.72). These are different
selected samples. Repeated use of controls, a shared activity bout,
different marking probabilities and uncertain roles can all matter.

## Can we verify the sources?

**Other tags.** #548's duplicate screen already rules out full
same-count matches to the wearer on another tag within its gap
tolerance. Applying [#513](https://github.com/DenisSergeevitch/whales2human/pull/513)
to the first four marks of S19A gave 319 links overall and zero
at either 30 s decoy shift. Of 275 events, 196 had no other tag
in the table that day and 52 lacked a usable tag-pair clock offset.
The remaining 27 gave zero links for the cue, prior or return.
All 275 abstain. This cannot show that a second caller was absent.

**Two channels on one tag.** The [stereo plan](../../experiments/join-stereo-plan.md)
uses [Paradise et al. S07](../../SOURCES.md#s07-wham-clips), collected by DSWP.
[The #2 index](../../experiments/recipient/wham.csv) places 47
clips in 32 groups on 2 March 2015. These are inferred placements
on sw061b. Shared stereo samples agree exactly using offsets
rounded relative to each group's earliest start. Of 112 cued
returns that day, 39 near and 64 far began strictly after onset
within the wearer span. Only three pairs had full coverage with
40 ms padding. Applying [@abarsegov's channel delay check from #465](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802)
to the opposite direction gives the following.

| S19A cue → return | Group | Band | Onset lag | Usable clicks | Channel delay difference |
|---|---:|---|---:|---:|---|
| 77 → 78 | 1270 | Near | 224.6 ms | 2 and 3 | Abstain |
| 79 → 80 | 1271 | Near | 197.3 ms | 5 and 4 | 0 samples |
| 140 → 141 | 1339 | Far | 257.6 ms | 4 and 2 | Abstain |

At least three accepted marks per train were required. All nine
integer delays in the measurable pair were zero. The predicted
three-sample difference failed. Both ±0.25 ms placement checks
agreed. Neither 30 ms return shift gave a stable pair. Six wearer
trains could be split into halves with three accepted marks each.
None crossed the threshold. Sensitivity to known distinct sources
remains unmeasured.

**Finer phase in the single measurable example.** After seeing
those lags, we [fixed one diagnostic](../../experiments/join-phase-plan.md)
without level or rhythm as features. The average agreement of
inter-channel phase within each train was .910 and .887 against
.745 across trains. The difference between mean within and across
was .153870. Both time cuts scored much lower (−.01924 and +.00872).
Omitting one click left .13023 to .21535. Yet the recorded split
ranked **second of 126**, missing the required unique first.
Grouping the second click of 79 with all four of 80 scored .157914.
The same alternative won at 60, 120 and 240 samples. We keep the
original labels. This is a descriptive ranking on one selected
pair, also studied in [#162](sustained-lead.md#a-second-day-with-audio).
Noise, filtering and echoes can change measured phase.

Separate implementations reproduced the event counts, matched
contrasts, donor expectations, prefix coverage, delays and phase
scores, the latter by direct complex sums. This checks the
arithmetic on existing recordings. A decisive next sample needs
continuous synchronized audio with independently localized calls
before and during overlaps. Confirm the same animal returned and
that the cue could have reached it before comparing its next start
against its own pace and the shared state.
