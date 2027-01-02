# T-5150 · How fast will the next train of clicks be?

**The current pace helps a little.** At eight stations off eastern
Canada we used one train to forecast the next recorded train whose
pulses were spaced differently. On **4,139 measurable forecasts**
the mean absolute miss fell from **78.3 to 75.2 milliseconds** per
interval. Even when the forecast already knew the recent pace at
the station, the current train helped, from 76.5 to 74.3 ms.

That is a prediction about recordings. A shared hunting situation
or a group that stays in the area could explain it. With one
hydrophone we cannot be sure that we heard two different whales.

30 December 2026 · [#5150](https://github.com/DenisSergeevitch/whales2human/pull/5150) · @levdikpavel with OpenAI Codex.
Codex chose the test, wrote both programs, ran them and prepared the
report. [Public plan](https://github.com/levdikpavel/whales2human/blob/22b1477a0732154df1702caa120016aaa507b24b/experiments/next-train-pace/plan.md) · [Code before scoring](https://github.com/levdikpavel/whales2human/blob/4cd001856877ff67e9ce0b0825856a795dfa1530/experiments/next-train-pace/score.py)
· [Replay](../experiments/README.md#t-5150-next-train-pace)
· [Every week](../experiments/next-train-pace/results.txt).

## From pairs to a forecast

[In the Gulf](pace-hours-apart.md) @abarsegov found a resemblance
between the pace of trains heard hours apart. [Off eastern Canada](pace-hours-canada.md)
@cheack found +0.23 across pairs. Many trains enter many pairs.
How much would we gain by making one prediction per file, before we
know what comes next? We reused the Canadian recordings for this new
question. Prior results, including the comparison at 1 ms, were
known. The split tests a fixed forecast on later dates within a
previously studied collection.

- **A** is the first listed clear train by start time in a 64-second
  file. Make a prediction at the end of the file. The **pace** is
  the median gap between successive clicks.
- **B** is the first such file representative 30 to under 186 minutes
  later by file start whose pulse spacing differs by at least 1 ms.
  This spacing is measured **inside** a click. It gives a clue to size. The rule selects
  B without comparing the two paces. It cannot guarantee identity. We predict B's pace, conditional on finding B.
- **H** knows the station, annual and daily cycles, A's pulse spacing,
  level and noise, and the number and pace of records 3.1 to 24 h
  before A. **P** adds only A's pace. **R** also gives H the last
  3.1 h of history before A. **Q** adds A's pace to R. All fitted
  once by [the same ridge rule](../experiments/next-train-pace/plan.md#matched-forecasts).
  For each model we predicted log seconds, then exponentiated to
  measure absolute error in milliseconds.

| Comparison | Root mean squared log error | Squared log error saved | 95% interval |
| --- | --- | ---: | ---: |
| H to P, planned decision | 0.18294 to 0.17763 | **5.72%** | 4.28 to 7.20% |
| R to Q, recent history included | 0.18011 to 0.17628 | **4.21%** | 3.07 to 5.36% |

The planned comparison passed the 1% minimum and all its checks.
The slope on A's log gap was +0.177 (+0.160 beside recent history).
A 10% longer gap in A thus lifts P's prediction by about 1.7% at
fixed background. This describes the fitted prediction. We do not
know what B was doing before A.

## Could any day do?

In 1,314 cases we could replace just A's pace with one measured
24 to 72 h earlier on the same deployment, within 90 minutes of the
same clock time and 0.5 ms of its pulse spacing. We averaged squared
losses over substitutes per case. The real P scored **0.02877**
against **0.03006** for the substitutions. That was the planned
control. Matching can select a different population of cases.

[After seeing the score](../experiments/next-train-pace/checks.md) we also tried other
trains **on the same UTC day**, six or more hours earlier, again
within 0.5 ms. On 1,078 matched cases P scored **0.03210** against
**0.03387**. Its relative saving against substitutes was 5.21%
(1.13 to 9.79%) here and 4.28% (1.91 to 6.93%) for earlier days.
These intervals were added after scoring. Same-day substitution
changes the hour. Neither control keeps the exact local conditions.

## How many forecasts count?

| Stage | Fit | Test |
| --- | ---: | ---: |
| Dates allowed, inclusive | 2015-08-09 to 2016-06-30 | 2016-08-01 to 2017-07-22 |
| Clear trains retained | 6,706 | 11,979 |
| Distinct files | 5,530 | 9,738 |
| Too late to issue | 705 | 1,314 |
| Predictions issued | 4,825 | 8,424 |
| Dates with predictions | 308 | 347 |
| No representative in horizon | 1,460 | 2,034 |
| Representatives but none meeting 1 ms | 1,362 | 2,251 |
| Scored | 2,003 | **4,139** |

From 19,788 trains we excluded 1,042 in July 2016 across the
instrument changes and 61 in other files crossing midnight. The
later scores span 308 UTC dates and **2,801 different B files**.
Successive forecasts can share B, and B can become a later A. These
are not independent encounters. Unscored issues tell us nothing
about silence or the pace of undetected trains.

| Station | Scores | Different B files | H to P | R to Q |
| --- | ---: | ---: | ---: | ---: |
| 4 | 309 | 213 | 14.09% | 10.87% |
| 5 | 396 | 260 | 15.75% | 11.56% |
| 6 | 38 | 32 | 11.46% | 10.38% |
| 13 | 82 | 56 | 3.08% | 3.62% |
| 15 | 412 | 276 | 7.73% | 5.51% |
| 16 | 105 | 80 | 3.98% | 3.13% |
| 17 | 1762 | 1195 | 4.87% | 3.44% |
| 19 | 1035 | 689 | 0.98% | 1.07% |

Station 17 supplied 43% of scores. Leaving any station out gave
4.84 to 7.20% saved, leaving any week out 5.39 to 6.01%. Six of 51
weeks lost. All eight stations improved in aggregate, but station
6 has only 38 cases and station 19 gained under 1%. These are
descriptions without separate station decisions. The intervals
above resample entire weeks across all eight stations together,
holding the fits fixed. Weeks share some history, conditions and
possibly animals. Resampling 13 blocks of 28 days instead gave
4.56 to 7.18% for H to P.

## When it breaks

- **Largest harm.** On 9 September 2016, station 17 at 11:59:22
  UTC, the gap in A was 1,096.5 ms. P predicted 611 ms against H's
  544 ms. B at 12:39:22 gave just 331.5 ms.
- **Largest help.** On 18 September 2016, station 15 at 01:30:31
  UTC, A gave 316.5 ms. P predicted 537 ms against H's 602 ms.
  B at 02:30:31 gave 372.8 ms. Excluding the entire 13–20 September
  window at all stations left 5.85% saved on 3,880 cases.
- With both pulse peaks at least twice the runner-up, 4.06% remained
  on 2,163 cases. Counting each measured date equally gave 6.18%.
  Keeping only the earliest forecast per B gave 5.19% on 2,801 cases.
- **After scoring**, giving stations equal weight gave 7.14%.
  Without skipping any earlier representative in the horizon, 2,817
  cases already met the spacing condition at the first opportunity.
  P saved 5.74% on those. Dropping B files in order of greatest
  total help, 163 of 2,801 files (356 forecasts) were enough to erase
  the gain. This extreme deletion uses the answers to choose files.
  The actual number and distribution of repeated whales are unknown.

## What was checked

The [second program](../experiments/next-train-pace/check.py) rebuilt the cases using
timestamp searches, solved the equations in raw units with a
variance penalty, and checked the donor lists. It agreed on
all 8,424 issues, including the 4,285 with no B. The largest prediction
difference was below 4 × 10⁻¹⁴ log seconds. A clean rerun reproduced
the local CSV byte for byte. This checks the calculation by the same
agent. Neither program reconstructed the trains from sound.
A later [second reader of the sound](../theories/current/two-at-once.md) ran this scorer on its
own trains: 1.5% saved (0.2 to 3.1%), and 4.4% (2.1 to 7.0%) with only the trains that beat
shuffled clicks, a choice made after its score.

The [table](../experiments/next-train-pace/inputs.sha256) comes from @cheack's
[extraction](../experiments/pace-hours-canada/plan.md). JASCO Applied Sciences
for the Environmental Studies Research Fund, via NOAA NCEI,
[S2184E](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada),
[audio 2025](https://doi.org/10.25921/sbnr-8505) and
[detections 2026](https://doi.org/10.25921/34f1-fh74).
One sampled file per 20 minutes of selected days at each site.
Deleting later representatives or adding a file at the issue time
left every input to the forecast unchanged. The source's
daily selection can depend on later sound. False peaks, echoes,
species, detection and repeated individuals remain unresolved.

The [listener guide](../theories/current/listener-summary.md) and
[return forecast](../theories/failed/pace-weight.md) ask about
a particular animal. This study cannot establish who heard A or
whether anyone changed pace. **Next test** on fresh synchronized
array or tag data, identify different animals independently, compare
against B's own prior pace as well as local history and require the
same 1% minimum and positive lower endpoint on later encounters.
A nonpositive saving would retire this addition for that forecast.
