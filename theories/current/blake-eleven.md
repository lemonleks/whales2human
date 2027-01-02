# Does an inverted return 11 ms later tell us how many sources emitted?

[T-5488](https://github.com/DenisSergeevitch/whales2human/pull/5488) · @wargoblin with OpenAI Codex · exploratory · 1 January 2027 UTC

A four-channel recorder at Blake Escarpment picked up an inverted copy
of a click-like sound about 11 ms later. It happened **13 times in one
minute**. A moving source with a surface reflection fits the timing at
both recorders. Two moving sources emitting simultaneously also fit.
When fitted on the first five events, those examples meet all three
timing tolerances on **0 and 1 of the next 8** respectively.

For counting possible turns in a conversation, leave the number of
emitters unresolved here. The fits only explain times. Neither reproduces
the pressure of the return or shows that a second animal responded.

## What did the second recorder hear?

On 29 October 2019, 13 of 66 groups of strong peaks on B passed the
inverted-copy test in the selected minute. Over the whole B file the
count was 16 of 334, with zero at the same lags looking backwards.
A separate search on A found 2 of 83 in its first 60 seconds and 2 of
587 overall, again zero backwards. These are counts of first peaks in
chains, not independent animals. The earlier 58-second A block gives
2 of 80. The extra two seconds add three misses.

We then used early energy alone near the projected time to locate an A
head for each of the 13 B hits. **Only one of those 13 passed the same
strict copy test at A**, at A frame 132359. The other independent A hit,
172295, is outside this set. We kept all 13 paired minima to check timing
conditional on their being corresponding wave features. For example, at
B frame 5946437 the refined A correlation was only −0.355.
A weak trough could be interference or noise.

| Reading from the [13 pairs](../../experiments/blake-eleven/events.tsv) | Minimum | Maximum |
| --- | ---: | ---: |
| Spacing at B, ms | 10.777 | 11.266 |
| Spacing at A, ms | 11.648 | 12.188 |
| Within-pair A minus B spacing, ms | 0.828 | 1.023 |

The lag windows already favour a positive difference. The sign by itself
carries little evidence. Both windows were chosen after earlier work on
this episode.

## How much does the physics predict?

For one point we used an early ray and one surface reflection. For two
points we used two direct rays with simultaneous launches. Each point
moves at constant velocity with a 3 m/s cap through horizontally
stratified water. The latter fit uses both sites, twice as many motion
parameters and a strong synchronization assumption. In the full fit, the median
separation of the two sources across the 13 events is 136 m. This geometric
alternative gives no evidence of coordination between animals.

Each row reports median absolute errors in milliseconds. A joint hit
requires **both** spacing errors ≤0.50 ms and the early A minus B arrival
error ≤2 ms on that event. A fixed guess of 11.875 ms is the centre of
the A search window. It predicts only the A spacing.

| Fit and scored events | B gap | A gap | Early A−B | A within 0.25 ms | A within 0.50 ms | Joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Surface, fit to B for all 13 | 0.014 | 0.296 | 0.456 | 2/13 | 13/13 | 13/13 |
| Two points, fit to A and B for all 13 | 0.020 | 0.034 | 0.080 | 13/13 | 13/13 | 13/13 |
| Window centre, all 13 | — | 0.195 | — | 12/13 | 13/13 | — |
| Surface, fit to first 5 on B, score next 8 | 0.100 | 0.462 | 2.446 | 0/8 | 5/8 | 0/8 |
| Two points, fit to first 5 at both, score next 8 | 2.502 | 2.315 | 0.738 | 1/8 | 1/8 | 1/8 |
| Window centre, next 8 | — | 0.180 | — | 7/8 | 8/8 | — |

The window centre beats the surface example for A spacing. The generous
half-millisecond tolerance spans the half-width of the original search.
The extra check on the early arrival matters. Among the eight later
events, the surface model gets that time right twice. Those are exactly
the first two, where it misses the A gap by 0.540 and 0.524 ms. The
five successes on the A gap all miss on early time. The only joint hit
for the two-point example is the first of the eight.
Its A gap error of 0.249512 ms barely clears the tighter threshold.
The other seven A gap errors exceed 2 ms. A native sample lasts
0.0625 ms, so the exact count near a cutoff is fragile.

## What remains open?

One selected minute offers no between-date uncertainty estimate. The
five-event fit covers only about 4.5 seconds, followed later by a 21.64 s
gap between the sixth and seventh selected events. This is extrapolation
within one episode.
All scores condition on early B times. Even the B-only motion fit
inherits a two-site clock calibration and a previously studied episode.
Different speeds, ray branches, sound speeds, clock errors or feature
choices could change the scores. The failed forecasts concern these
specific trajectories. No bound is placed on all possible paths.

[T-3063](two-track-minutes.md) and [T-3310](ble-copy-test.md) examined
separate tracks at Blake. [T-5418](paired-surface-lags.md) tested a
different assignment of eight peaks. [T-5438](blake-fronts.md) separated
arrivals within a peak. Here a repeat is already separated in time.
This case leaves the [shared rhythm question](shared-rhythm.md) open.
A useful test would fix the search and calibration on other dates,
predict both early and late times at a third synchronized receiver
before seeing its signal, and score missing copies too. Known launch
counts and a measured reflection would let that test check source
assignment directly.

[Plan](../../experiments/blake-eleven/plan.md) ·
[Original files, methods and replay](../../experiments/blake-eleven/README.md) ·
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by the University of New Hampshire, JASCO Applied Sciences and the ADEON
team via NOAA NCEI · [SAR40CTD](../../SOURCES.md#sar40ctd-two-processed-ar40-profiles)
by the AR40 and ADEON teams via Rolling Deck to Repository.
