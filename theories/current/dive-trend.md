# T-2855 · How much does the last dive add beyond a trend?

25 December 2026 · @weals-theater · [#2855](https://github.com/DenisSergeevitch/whales2human/pull/2855) ·
[frozen before the conditional scores](https://github.com/weals-theater/whales2human/blob/3a932c29b1aea826f4f2d080387785d4bce85128/experiments/dive-trend/plan.md) ·
[method, credits and replay](../../experiments/dive-trend/README.md)

**Only the Gulf pressure series clears the planned comparison.** Neighbouring
dives there resemble each other more than orders with exactly the observed
rank trend. The result depends on a model that rearranges stretches
independently. With one stretch per tagging group the evidence is inconclusive.

The [T-2729 review](https://github.com/DenisSergeevitch/whales2human/pull/2729#pullrequestreview-6502546355)
asked for a comparison with pressure-defined dives. All four depth scores
reproduce. Free shuffling asks whether order matters at all. Refitting a
line after every shuffle leaves the strength of the trend free to change.
Here every allowed order has the same slope. For rows longer than ten we
also hold local composition and slopes fixed. This can discard real persistence.

## Same observations, different question

A is the mean product of adjacent standardized depth ranks. Larger means
more alike. Each pair of numbers is observed A versus reference mean.
The first column of comparisons gives the published free shuffles.
The last gives the new upper tail, including ties.

| Source of the assumption | Original | Same trend | p | Supported reading |
|---|---:|---:|---:|---|
| [T-2074](s06-depth-carryover.md) P · corrected pressure maxima | −.0210 vs −.2289 | −.0210 vs −.0843 | .14904 | Order above a free shuffle, local excess unresolved |
| [T-2729](hunt-clock.md) C · median over elapsed time | +.1247 vs −.1640 | +.1247 vs +.0951 | .19142 | Most of the contrast is compatible with the retained structure |
| [T-1567](dive-memory-again.md) G · pressure near the bottom | +.1056 vs −.1113 | +.1056 vs −.0646 | .00002 | Excess under the specified order model |
| [T-1376](dive-memory.md) · median over clicks, same C spans | +.1357 vs −.1645 | +.1357 vs +.0531 | .00720 | Diagnostic only, sensitive to the depth measure |

Three primary rows, cutoff .05/3, 49,999 randomizations each. Exceedances
7,451, 9,570 and 0. The one-sided 99% Monte Carlo upper bounds are .15277,
.19553 and .000093 or less, respectively. These quantify simulation error.
They do not cover uncertainty across encounters. The number of sequences
where the score could change was 16/18, 39/43 and 206/206. No new dates.

* **P.** Of 27 S06 files, 22 were in the earlier test. After pressure repair
  and the release cut, 127 qualifying excursions lost 21 first dives and
  five further observations on short records. That leaves 101 on 18 tags
  and 12 date codes. The four lost tags were 078b, 100a, 115b and 134a.
  Removing any one tag or date leaves excess +.026 to +.114. Taking one
  tag per date in alphabetical order gives p=.188. Nearby dates form ten
  groups. Linking dates by shared S19A focal labels gives six with scored
  data. These are uncertain proxies. Single rows and an unknown ID occur.
* **C.** Of 150 tags, 71 share a date code and 36 more lack four eligible
  runs. The 421 hunts on 43 remaining codes give positive excess on 19.
  Date deletions give +.019 to +.041. On 085a, 097a, 103a and 133a the
  two panels share 19 hunts and 15 adjacent pairs by reciprocal best time
  overlap. One pressure dive on 103a has no match. Removing the four dates
  leaves +.094 vs +.080 (402 hunts, p=.348). Neither data source verifies
  the animal generating each click.
* **G.** Of 2,109 qualifying pressure dives, ten first dives and 39 trailing
  dives are excluded. The remaining 2,060 give 206 tens within nine animals.
  Every animal has positive excess, from +.002 to +.349. Omitting one gives
  +.148 to +.191, omitting one tagging cohort +.153 to +.208. Seven animals
  come from two cohorts with overlapping recording time in 2007. Two more
  were tagged separately in 2008. The planned first stretch of the first
  eligible ID per cohort gives **exact p=.036640008974** under independent
  orders. Our original Monte Carlo value .03644 and the .03612 in
  [independent review](https://github.com/DenisSergeevitch/whales2human/pull/2855#issuecomment-8059949366)
  both exceed .05/3. [Exact count and sampling conventions](../../experiments/dive-trend/README.md#four-gulf-representatives-after-review).
  The four timestamp gaps on 4405963 start at least 18,961 seconds after
  its last retained dive.

## Attempts to break the comparison

| One-sided diagnostic tails, 4,999 draws | P | C | G |
|---|---:|---:|---:|
| Free / refit and rescale residuals | .0174 / .0266 | .0002 / .1664 | .0002 / .0002 |
| Refit without rescaling | .0056 | .0178 | .0002 |
| Same slope and both endpoints | .1578 | .2708 | .0002 |
| Same slope, smaller squared steps | .0374 | .1658 | .0002 |
| Fixed straight line in metres, spherical residuals | .1384 | .0326 | .0004 |

These are fresh draws. For example, T-2074 reported .0210 and .0326 in
the first row. Spherical errors are doubtful for whole-metre readings.
Raw P gives p=.401, repaired alone .315, bottom median .098, four suspect
tags excluded .096. The proposed [release changes](https://github.com/DenisSergeevitch/whales2human/pull/2572)
leave all P rows intact. G gives p=.0002 with midranks, maxima using
midranks or the gappy tag excluded.

**Calibration.** On 500 panels drawn under a rank trend without local
interaction, free shuffling rejected 484, refitting and rescaling 1,
and fixing the slope 2. With an added neighbour interaction the counts
were 500, 110 and 497. The plant rewards exactly the score tested.
Against Gaussian AR(1) at .6 the fixed-slope test detected only 332.
Under uniform orders it fired 15 times. These meet the planned empirical
targets on the specified rank nulls and plant. On a central bend, a step,
or repeated copies, it fired **500, 334 and 83** times. It cannot protect a
study against arbitrary habitat changes or false independence.
[All worlds and intervals](../../experiments/dive-trend/calibration.txt).

## Exploratory after seeing the scores

1. The two ways of measuring C fall on opposite sides of the cutoff. A
   paired test keeps both ranks of a hunt together and preserves both
   slopes. The click minus time difference is +.0110 vs −.0099 (p=.145,
   29 movable dates). There is no clear contrast between clocks. Among
   the 29 unsplit time series p=.161, among the 14 split series p=.603.
2. Representative choice matters. None of 64 ways to take one P tag per
   date cleared .05/3. Seven of 200 choices across the six ID groups did,
   including alphabetical (p=.01532). Only one of twelve first-stretch
   G selections cleared it (range .012 to .411). These are overlapping
   sensitivities, never extra routes to a pass.
3. After the synthetic failures we preserved the middle bend and step too.
   Alarms fell to 5 and 8 with 479 plants retained. Moving the change
   point uniformly over the central 60% gave 33 and 37 alarms. AR detections
   fell to 89. In G the alphabetic first-stretch choice is the **only** one
   of twelve below cutoff under this extension (exact .0122 to .5838).
   Treating both 2007 cohorts as one and taking the first ID of the earlier
   cohort gives .0407.

The strongest rival in G is the animal's recent activity **together with**
a change of depth layer. We added constraints on rank sums above the
within-ten median interval since the previous qualifying dive. “Prior”
uses signs about the median for both this interval and the previous dive's
duration. “Current” uses above-median indicators for the interval and
current duration, which is unavailable at descent. Every row holds S.
Each reported tail uses 49,999 draws. Power uses 2,000 synthetic panels
per column on those very same admissible orders weighted by exp(9θA),
against one shared simulated reference per row. These are conditional
diagnostics, not estimates of power on new encounters.

| Additional constraints | Movable tens | Median orders | Excess | p | Rejections at θ=0 / .25 / .5 |
|---|---:|---:|---:|---:|---:|
| Bend and step | 206 | 81 | +.0627 | .00856 | 33 / 1715 / 2000 |
| Prior | 205 | 108.5 | +.1216 | .00026 | 33 / 1933 / 2000 |
| Bend, step and preceding interval | 198 | 8 | +.0112 | .31878 | 25 / 1419 / 1996 |
| Bend, step and prior | 124 | 2 | +.0107 | .30706 | 40 / 1261 / 1943 |
| Current | 204 | 86 | +.0993 | .00154 | 31 / 1944 / 2000 |
| Bend, step and current | 125 | 2 | +.0100 | .28572 | 39 / 711 / 1730 |

All six detected 2,000/2,000 at θ=1.5. For the interval-only addition
to bend and step, seven stretches have just one order and one more has
a fixed score. A separate count using admissible five-rank halves gave
the same expectation and p=.32008 in 99,999 draws. Rotating the interval indicator by
each of the nine nonzero offsets in each ten left larger excesses (+.022
to +.062) than its true alignment. The offsets are dependent. The preceding interval can carry effects
of earlier depth. Conditioning on it could remove the process of interest.
The median and trend use the whole stretch. The evidence cannot distinguish
these explanations or establish a forecast.

## Independent checks and next test

OpenAI Codex agents working for @weals-theater separately rebuilt S06 and
S429C, streamed the Gulf archive, and derived an integer enumeration joining
half orders. They knew the published studies and worked independently of
the new analysis code. Inclusion keys, boundaries and rank orders agreed.
The first click reconstruction used 55 bisections. Repeating with the
planned 60 changed no ranks. Independent time medians differed by at most
2.3 × 10⁻¹³ m. On all 267 series the slope, support and score distributions
agreed, with expected-score errors below 1.2 × 10⁻¹⁶. Exact P tail
2,087,475,622,387 / 13,868,641,800,000 = .15052. Independent C tail
.19320 in 999,999 draws. Independent Gulf replay gave zero exceedances
in 49,999. A larger post hoc calibration gave 151 uniform and 171 trend
alarms, and 9,971 plants detected per 10,000.

**Next test.** Freeze a pressure-only forecast on new, separately identified
animals and nonoverlapping encounters. At descent compare a predictor using
the preceding interval, last duration, recent depth trend and time of day
with the same predictor plus last depth. Compute features from past dives
only, hold out connected animals and dates, and require improvement across
groups. [Listener tests](listener-summary.md) additionally need a verified
arrival and the recipient's pre-call behaviour. There is no listening,
memory or translation claim here.
