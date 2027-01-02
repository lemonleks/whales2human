# Does one hunter improve the next-minute forecast for another?

1 January 2027 · [T-5551](../../theories/current/common-prey.md)
· [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
· @eugeneasib with OpenAI Codex · [Field specification](field-plan.md)
· [Original simulation](README.md) · [Replay](#replay)

**The small improvement reversed when we left out 2005.** The field
recordings support a forecast comparison. They do not identify the
effect of a shared prey patch. We found no verified minute with both
whales and a contemporaneous local prey measurement for both.

## What was predicted?

At the end of each minute on B's clock, forecast at least one annotated
feeding buzz start on B in the next 60 seconds. A buzz marks an attempt.
The data do not establish success. Compare the last two flags on B
with the same history split by whether A had a buzz start during B's
current minute. The pair labels identify tag wearers. Detection by a
listener and the arrival time of a sound are unknown.

We used 16 Norwegian tags in seven reused deployment blocks from 2005,
2017 and 2019. There were 11,082 eligible directed forecasts, 2,822 with
a current mark on A and 2,836 with a subsequent mark on B. Multiple A
tags can share B's outcome. There are only **8,001 distinct B minutes**
and 22 ordered pairs. Adjacent forecasts share history. We held out whole
blocks in both directions. Trials in the same year can still share
conditions, observers and individuals.

We retained the [simulation's](plan.md) binary histories, smoothing,
five-example rule and Brier score. Lower squared probability loss is
better. We averaged within direction, then across directions within
each held block, then equally across blocks. Training pooled eligible
rows outside that block. The archive has too few independent encounters
for the simulation's 32/16 split or its threshold calibration.

| Forecast comparison | Without A | With A | Improvement | Blocks improved |
| --- | ---: | ---: | ---: | ---: |
| B history | 0.141222 | 0.140840 | +0.000382 | 5/7 |
| B history and depth proximity | 0.140863 | 0.139837 | +0.001026 | 5/7 |

The second comparison adds the same indicator to both fits. Are starting
depths within 100 m? Use the last native A start at or before B's start.
Depth on A can be nearly a minute old. This is a coarse dive context,
not a measurement of prey or horizontal range. Neither primary fit had
to fall back to the unsplit forecast.

[One pair per deployment](pairs.md) removes repeated B minutes in
all nine panels. The gains change sign across pair selections, with
and without depth. All three panels remaining without 2005 give
negative gains under both readings.

### Counterexamples and dependence

| Held group | Directed rows | Gain | Gain with depth |
| --- | ---: | ---: | ---: |
| 2005, 199 | 4,464 | +0.000490 | +0.001605 |
| 2017, 182 | 558 | +0.001127 | +0.001518 |
| 2017, 186 | 535 | +0.000638 | +0.000749 |
| 2019, 241 | 1,980 | +0.000209 | +0.003651 |
| 2019, 244/245 | 602 | −0.001898 | −0.002028 |
| 2019, 254/255 | 2,465 | −0.001106 | −0.000518 |
| 2019, 259 | 478 | +0.003217 | +0.002203 |

* Omitting one block and **refitting every remaining fold** gave
  −0.000809 to +0.000927 without depth and −0.000432 to +0.001655
  with depth. Both minima followed removal of 2005. Without 259 the
  first gain was also negative. Block jackknife standard errors were
  0.001276 and 0.001458. Seven heterogeneous groups make these rough
  sensitivity summaries. They cannot establish a population effect.
* Weighting rows equally gave +0.000134 and +0.001315. Holding out
  years instead of blocks gave +0.000767 and +0.001634. Changing
  the depth cutoff to 50 or 200 m gave +0.000879 and +0.002776.
* On the **same 10,970 eligible rows**, swapping in A's activity five
  minutes earlier reduced the gain from +0.000469 to +0.000112 without
  depth. With depth, the older flag did **better**, +0.001496 against
  +0.001086. Slow changes in foraging activity remain plausible.
* Exploratory clock check. Moving A's window one second earlier changed
  73 of 11,081 common flags. Gains remained positive. These shifts
  test sensitivity and do not estimate the clock offset.

[Full scores](field.txt) · [Independent recount](field_check.txt).
The [field specification](https://github.com/eugeneasib/whales2human/blob/44d50fb80f5185febbe15615344280a008352f49/experiments/common-prey/field-plan.md)
discloses the initial pilot. The work is exploratory. The [movement
and hunting guide](../../theories/current/listener-summary.md),
[repeat-buzz comparison](../../theories/current/repeat-eligibility.md),
[earlier paired forecasts](../../theories/failed/paired-foraging-four.md)
and [depth comparison](../../theories/current/prey-profiles.md) concern
related questions on overlapping material.

## Which minutes were supported?

Isojunno and the 3S teams supplied [S148M](../../SOURCES.md#s148m-norwegian-minute-records).
Wensveen and colleagues supplied [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
We use their finite flags and baseline selection, including both native
A bins when necessary. These retrospective masks can use information
after prediction. The predictors use no later starts. Baseline can
include time after exposure. Exploratorily trimming each 2019 tag
before the first positive SEL increment or NS flag left 8,083 rows
and gains of +0.000919 and +0.001332. Ignoring baseline selection
while keeping finite coverage gave 13,920 rows and gains of +0.000518
and +0.001247.

We rebuilt start flags on the same UTC grid from Burslem, Miller
and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Among 16,352 finite native flags, 140 zeros on 244a and 117 on 255b
had a listed start. Of these, 220 were baseline. This reproduces the
[plot repair](../buzz-marks/README.md) and [timestamp audit](../buzz-key/README.md)
on the selected tags. A first check using broad published clock
intervals missed some affected minutes. We therefore applied the
original dive rule to the event discrepancies. Removing runs at or
below 15 m in the water column (depth ≥15 m, as in T-2964) with at
least five discrepancies left 10,389 rows, with gains +0.000308 and
+0.001001. Eight repaired baseline minutes remained in the native
selection. A stricter exclusion of every affected run and every
remaining discrepancy left 9,996 rows and gains +0.000708 and +0.001456.
A missing mark in both exports can escape every check.

## Does the pattern of missing minutes matter?

As an additional replay, we took consecutive nonoverlapping 120-minute
windows within each pair's continuous baseline runs on whole UTC
minutes. Both tags had to cover all 120 minutes. This gave 39 paired
windows across seven blocks. Triples can reuse a tag across pairs.
We scored both directions at indices 1 through 117, giving 9,126
forecasts and a gain of +0.001154 on complete windows. The grid,
sample and averaging differ from the primary analysis.

We repeated the simulation's 12, 30, 60 and 90 minute deletions with
200 masks per condition, holding observations fixed. Masks operate on
a pair-window, with roles reversed together. Average over represented
directions of windows within each held block, then over blocks.
The numbers below refer to deleting half of each record.

| Pattern | Mean usable rows | Median gain | Positive gains / 200 |
| --- | ---: | ---: | ---: |
| Scattered independently | 555 | −0.000481 | 90 |
| Separate continuous gaps | 2,826 | +0.000441 | 135 |
| One shared gap | 4,301 | +0.000840 | 191 |

Scattered losses often break B's three required consecutive minutes.
With 90 minutes scattered, only 45/200 masks kept all seven blocks and
81% of held predictions used the fallback. The [distribution across
masks](gaps.txt) measures missingness sensitivity conditional on these
recordings. No new animal observations or response labels arise from
resampling. False alarm and detection rates from artificial mechanisms
cannot be estimated here.

## Where were the prey observations?

**Norwegian trawls.** Vollen, Harbitz and Vihtakari's
[Egga Nord 2019 report](../../SOURCES.md#s5551e-egga-nord) lists 116
tow entries including one interrupted tow. Table 10 reports 99
*Gonatus* squid at three of six midwater stations. Table 9 aggregates
bottom catches. Neither table places individual squid near a tagged
whale. No midwater tow overlapped any of the **5,525** eligible 2019
cue windows, even shifting the windows by two hours either way.
Six bottom tows overlapped in time on the published minute clock.

We also checked Vihtakari's [redfish station extract](../../SOURCES.md#s5551r-redfish-surveys).
All 109 successful Egga bottom stations match the report's times
after truncating seconds. They are part of the 278 August–September
stations from five cruises, not additional observations. Positive
mass in any of three reported redfish categories occurred at 70 of
109 Egga stations. By starting bottom depth the counts were 3/3 below
400 m, 20/20 at 400–<500 m, 33/41 at 500–<700 m, 13/36 at 700–<1,000 m
and 1/9 at 1,000 m or deeper. These are survey catches, unadjusted for
effort or catchability. Actual diet and prey available in the water
column remain unknown.

Across all five cruises, 11 distinct bottom stations overlapped a cue
minute in time. Three had positive redfish biomass. Even the nearest
station start was **216.7 km from the later deployment point** for
its pair. That is an anchor distance, not the whale's position at the
tow. Using [3S deployment records](../../SOURCES.md#s164f-double-deployments),
we also explored a generous 10 km neighbourhood. Subtract the entire
tow length from the anchor distance and allow travel from tagging to
the last overlapping instant. The smallest required mean speed across
comparisons was 9.94 m/s. This is a scenario, not a measured swimming
speed. We cannot verify a shared location. Even this screen allowed
tows ending after forecast time. We never supplied their catches to
a predictor.

**Azores.** The [Tønnesen and Zaffina teams' data](../../SOURCES.md#s5551a-azores-echo-windows)
let us check local variation in echoes of possible prey on a single
whale. We read the derived daytime table. In 58 attempts on 11 dives,
36 windows had echoes. There were 150 window counts in total, with
possible reuse. On nonempty windows the median nearest range was
26.11 m and the median window mean depth was 614.93 m, spanning
411.52–680.83 m. The [authors' code](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/azores.py#L353-L378)
counts from 10 s before buzz start to 10 s after buzz end. Thus windows
can overlap, depend on duration and include observations after onset.

Of 47 adjacent pairs only 20 had both depths. Eighteen differed by
at most 100 m, compared with 36 of all 50 measurable within-dive
pairs, including neighbours. Weighting ten informative dives equally
gave 93.3% versus 82.0%. The difference came from only three dives
and ranged from 8.15 to 12.59 percentage points under dive deletion.
This can reflect dive geometry or shared echoes. There are no matching
non-attempt windows or paired wearers here. We did not transfer these
depths to Norway. [Prey checks and sensitivity](prey.txt).

**Closest direct comparison.** [LoVe monitoring](../../SOURCES.md#s5551l-love-monitoring)
measured a scattering layer and sperm whale activity together in 2015.
Published ten-minute click summaries do not assign minute-level attempts to
two individuals. The observed layer can itself move as a whale approaches.
Egga section 2.4 reports continuous 38 kHz logging. We could not verify
a matched track and backscatter series from the public summaries.
The next useful test needs independently timed prey profiles and
tracked positions for both animals, including effort before the cue.
Compare the previous minute's profile with the current profile to
avoid mistaking prey movement caused by hunting for a common driver.

## Replay

Use CPython 3.12.16 with NumPy 2.3.5, pandas 3.1.2, rdata 1.1.0,
pyreadr 0.5.9 and Poppler pdftotext 25.03.0. Use the filenames below
in an external directory D. Check the original terms in the linked
register. The readers enforce SHA-256. No R code is executed.

* [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
* [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
* [experiment_clean.RData](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
* [tag.pdf](https://kudos.dfo.no/dokument/b6ca79ed-c868-4904-9a63-f446ad01e882/filer/6d368b7c-e3ed-4b8b-a33a-9aa1ecc8b27a.pdf)
* [egga.pdf](https://www.hi.no/resources/Toktrapport-EggaN2109.pdf)
* [redfish_station_data.rds](https://github.com/DeepWaterIMR/ref-index-paper/raw/56d4baba5b14aafd924b9ee415bd60c703ba215f/data/public/redfish_station_data.rds)
* [azores_derived_buzz_metrics.csv](https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e/results/azores/azores_derived_buzz_metrics.csv)

From this directory, set D to the absolute path of that directory.

```sh
work=$(mktemp -d)
for name in field field_check prey gaps
do
    python -IB "$name.py" "$D" > "$work/$name.txt" || exit 1
    diff -u "$name.txt" "$work/$name.txt" || exit 1
done
python -IB field_tests.py
```

Expect four empty diffs and six passing tests. [field.py](field.py)
uses the verified [T-3375 reader](../buzz-key/sources.py). A separate
[standard-library implementation](field_check.py) reads primitive XDR
vectors, bins starts by integer remainders and scores using fractions.
All 14 block contrasts agreed to 12 decimals. [gaps.py](gaps.py)
checks the full window and two masks per setting with direct loops.
[prey.py](prey.py) reads the reports and derived tables. A separate
local pass using an alternative R reader, interval searches and the
spherical cosine rule agreed on the 11 time matches, three positive
catches and closest distance. [Tests](field_tests.py) cover time
boundaries, missing bins, masks, the training fallback and both score
transcripts. All checks reuse the same underlying observations.
