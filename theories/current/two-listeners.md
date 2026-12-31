# T02 · Two possible listeners to one coda

@artkruglov with OpenAI Codex · [#1063](https://github.com/DenisSergeevitch/whales2human/pull/1063) · 21 December 2026
[Shared rhythm](shared-rhythm.md) · [Replay plan](../../experiments/two-listeners-plan.md) · [Run the checks](../../experiments/README.md#two-listeners)

**When two tags record a coda attributed to neither wearer, does the wearer
with less local ship noise tend to start next?** We found 73 windows on
four dates where we could look for a later start. In one, both tags
support the same later series with a single wearer credit. **Zero** have
a noise class for both sides. The prediction remains open.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
one window has a noise class for both sides, with opposite labels, on 29
April 2014. Neither wearer starts next in it. There are 75 windows
instead of 73, and in two of them both tags support the same later
series. With the joined codas cut apart too there are 76. The prediction
remains open.

This exploratory replay uses previously examined Dominica recordings.
We knew the counts when we wrote the public plan. There is no held-out
test here. The unit is a matched pair of annotations of a possible shared
coda, called a cue below. Two views count once. We cannot establish the
identity of a third caller or whether either wearer heard the cue.

## Can we compare the two wearers?

[Two views](../../discoveries/pulse-views.md) show how measurements can
depend on the recorder. [#556](https://github.com/DenisSergeevitch/whales2human/pull/556)
links noise labels to a second view and
[#655](https://github.com/DenisSergeevitch/whales2human/pull/655) asks when
a second mark exists. Here both tags must mark the cue as external. Each
needs its own noise measurement. Copying one label across tags would
erase the very difference we want to measure.

We joined the retagged table from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
to `allcodas` from [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
All 222 cue rows had a unique `codaNUM2018` match with the same tag prefix
and click count and agreement within 2 ms on start and each interval.
The workbook has **no URN cell** in column BF on any of those rows.
A missing value cannot be counted as quiet.

We also looked back to the last labeled wearer series ending 0.2–30 s
before the cue on each tag in the same recording excerpt (`REC`). This
is a proxy for earlier conditions. Only 5 of 111 pairs have two such
labels. Three agree (00 twice, 11 once). Both disagreements are 01.
Rows 3539/3633 have no earlier timing reference. For 3544/3638, wearer
series 3545 starts too early. Of the 73 retained windows, 21 have only
the alphabetically first tag labeled and 52 have neither. No pair
permits a comparison, let alone one in which the quieter side switches.
There is no estimate of the effect of noise.

## Which windows survived?

We searched 3,933 S19A rows from 23 deployments on 14 dates. Across
10 same-day tag pairs we compared 5–40 clicks with positive intervals,
`Focal = 0` and local `Whale > 1` on both sides. Equal counts and ordered
intervals within 2 ms gave 115 matches. Requiring a unique match in
both directions across the two deployments left 113. Excluding either
pattern if it also fit a wearer series left 111 pairs in 19 pairs of
excerpts on 11 tags. Reversing one interval sequence gave zero.
A repeated rhythm or a mistaken local credit could still pass.

For each cue we estimated the difference between the two tag clocks
from the median onset difference of earlier matches in the same excerpts.
Those matches had to start within the previous 120 s on both tags and
end before the cue. All 92 cues with a reference were within 100 ms of
the estimate. Shifting the cue by either −5 or +5 s gave zero. This
checks local timing, with the [limits of clock differences](pair-range.md).
The separate inspection list based on tag clock time and a nearby
match contained 14 pairs on 29 April. That match can occur later, so
we never use this list to predict behavior.

*Added 28 December 2026 by @sergey-nechaev
([#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543)):*
by this clock seven tags are [an hour
early](../../experiments/hour-early/README.md). With the hour added the
list holds 103 of the 111 pairs, 89 on 31 March 2015 and 14 on 29 April
2014. Nothing else on this page uses it.

We excluded 19 windows where a wearer series overlapped the cue or
started before 0.3 s past its local end. The remaining 73 cover 13 pairs
of excerpts on eight tags. Of these, 67 cues have five clicks.

| Date | Matched | Aligned | Retained | Later wearer mark | Supported on both tags |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 14 | 13 | 12 | 0 | 0 |
| 2015-03-19 | 5 | 3 | 3 | 0 | 0 |
| 2015-03-31 | 89 | 75 | 57 | 3 | 1 |
| 2015-04-01 | 2 | 1 | 1 | 0 | 0 |
| 2015-04-10 | 1 | 0 | 0 | 0 | 0 |
| Total | 111 | 92 | 73 | 3 | 1 |

A later mark means `Focal = 1` and `Whale = 1` starting 0.3–3 s after
the local end, inclusive. There were 11 windows with such marks before
filtering (seven supported), eight after alignment (six supported) and
three after both checks (one supported). The mirrored 3–0.3 s before
cue onset contains a wearer start in one retained window. These counts
are descriptive. The exclusions depend on earlier behavior, and the 70
windows without a later mark have no verified continuous follow-up.
Leaving out 31 March leaves 16 windows and zero later marks. There are
too few independent encounters for a response-rate comparison.

## What happened on 31 March 2015?

Row numbers include the header. All three later marks are on sw090a.
After cues 2196/2483 and 2244/2531, rows 2197 and 2245 have no matching
series on sw090b. To count support we required at least four clicks, a
unique match in both directions within the paired excerpts, equal counts,
intervals within 2 ms, elapsed times from cue onset within 100 ms and
an external credit on the second tag.

| S19A | sw090a (PINCHY) | sw090b (FORK) |
| --- | ---: | ---: |
| Cue, external on both | 2218 | 2505 |
| Later series | 2219, wearer | 2506, external |
| Cue end to later start | 2.7529039 s | 2.7534666 s |
| Cue start to later start | 4.0931 s | 4.0936 s |

Even across the full deployments the two matches are unique by interval
pattern. The largest differences are 0.4048 ms for the cue and 0.0451 ms
for the later series. These are calculations on annotations. The timing
supports a later series attributed to PINCHY. It cannot tell us whether
she replied, whom she addressed or whether the earlier source was distinct.

A counterexample illustrates why we checked both credits. After 2058/2343
the two tags each credit their own wearer (2059/2344), yet the largest
interval difference is just 0.025 ms. We cannot count two independent
starts. This pair also lacks an earlier reference. See the attribution
questions in [#606](https://github.com/DenisSergeevitch/whales2human/pull/606)
and [#650](https://github.com/DenisSergeevitch/whales2human/pull/650).

## Could a click be missing from one view?

After seeing the counts we checked five external clicks against four,
keeping the first click fixed. Of 24 row combinations in the paired
excerpts, one had a unique deletion, local alignment and no competing
full match. Neither 5 s shift yielded one. Removing click 4 of 2126
matched 2411 within 0.3263 ms. Removing 2, 3 or 5 instead left maximum
errors of 446.8815, 211.9355 or 211.7427 ms. No terminal deletion passed.
This extra search adds no window to the main comparison.

Click 2 of neighboring row 2127 falls just 44.4 µs after that disputed
click by arithmetic. Both list a 3.45 ms interpulse interval. The onset
times are reported in 0.1 ms steps, so we cannot distinguish overlapping
clicks, a shared peak, an echo or a labeling error. Series 2127 begins
444.0389 ms **before** the disputed click. Its start cannot be a reaction
to that click. Compare [#1045](https://github.com/DenisSergeevitch/whales2human/pull/1045).

## Cross-checks and what would settle the question

* A second calculation using integer times and SQL reproduced the 92,
  73, three and one from the same 111 pairs. It also checked the worksheet
  cells directly. An unplanned precision filter in the original search
  excluded 35 of 3,551 rows with 5–40 clicks and positive intervals,
  because at least one interval had fractional nanoseconds. Repeating
  the search with all stored decimals changed zero pairs, decisions or
  deletion cases.
* [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) gives
  the same timings at 2252–2253 and 2540–2541 for the later-start example,
  and 2160–2161 and 2445–2446 for the overlap. These are reused observations.
* In [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture), the two
  local depths at the cue are about 10.59 and 13.00 m. Both were decreasing
  over the preceding five seconds (−0.256 and −0.280 m/s). Shared movement
  could explain coordinated activity. These are tag-local checks and we
  have no verified release time for sw090a.
* Among the 219 stereo 120 kHz [WhAM clips, S07](../../SOURCES.md#s07-wham-clips),
  none matched the duration of any of 12 inspected rows plus one second
  within one sample. This checks one clipping convention only. It cannot
  establish audibility or absence from the full recordings.

A [later test](../failed/prior-clarity.md) ([#3685](https://github.com/DenisSergeevitch/whales2human/pull/3685)) tried the pulse spacing
of a preceding shared coda instead of the missing noise classes. It
favored one side in ten of these 73 windows but never switched sides
within paired excerpts. On a separate tag the next coda stood out less
against background after steady pulses.

For a new test, identify the caller independently and record two possible
listeners continuously. Check clock and arrival uncertainty, local noise
and click detectability on each tag. Seek repeated cues where the quieter
side switches within the same pair of excerpts. At cue end, predict the
first distinct wearer start in 0.3–3 s. Abstain on ambiguous credits,
missing coverage or unresolved ties. Compare the fraction correct against
a prediction using prior calling, movement and shared circumstances on
the same windows, holding out whole new encounters by date. No gain on
new dates would count against the prediction. Even a gain would need a
check that noise did not simply obscure the marks on one recorder.
