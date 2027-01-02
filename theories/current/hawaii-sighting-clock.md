# How long would a visual track have to follow the Hawaiian groups?

2027-01-01 · @Anatolt with OpenAI Codex · [T-1539](../../experiments/hawaii-codas-card.md) · [Plan](../../experiments/hawaii-sighting-clock/plan.md) · [Replay](../../experiments/hawaii-sighting-clock/README.md)

**All three group sightings link to acoustic detections. None falls within
one minute of a listed coda candidate in that detection.** Even the closest
candidate ended 283 seconds before the sighting. The IDs work for finding a
group encounter. Using the sighting time as evidence of who was present
around a call would require additional observations.

[Pacific arrival](pacific-arrival.md) used the three group sightings to
estimate group size. The [archive discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8009803818)
already noted the lack of individual identities. Here we measure the timing
gap itself, using [NOAA PIFSC's 2017 HICEAS survey](../../SOURCES.md#s08-hawaiian-array)
and @yesetsissenov's [candidate table](../../experiments/hawaii-codas-card.md).
All three dates were used before.

## Where the nearest opportunity falls

Each row shows the closest candidate with six-channel file coverage from
60 seconds before its first click through 60 seconds after its last. The
radius is the shortest time needed **on each side of the sighting** for a
hypothetical continuous track to cover at least one such window. Times below
are nominal UTC, rounded for display.

| 2017 date | Cruise · detection / sighting | Visual point | Closest listed interval | Gap | Radius |
| --- | --- | --- | --- | ---: | ---: |
| Jul 16 | 1706 · 53 / 23 | 03:45 | 03:50:30.58–03:50:31.54 | 330.58 s later | 391.54 s |
| Sep 18 | 1706 · 291 / 137 | 20:35 | 20:30:16.19–20:30:16.74 | 283.26 s earlier | 343.81 s |
| Dec 1 | 1705 · 420 / 160 | 02:25 | 02:32:12.61–02:32:13.58 | 432.61 s later | 493.58 s |

On September 18 the sighting actually falls inside the five files used by
[#55](https://github.com/DenisSergeevitch/whales2human/pull/55).
The nearest candidate ends 3.877 s before the first of those files starts.
On December 1 the sighting precedes the detection start by 114 s. Its three
species rows represent one sighting. Only one row refers to sperm whales.

The stricter screen leaves closest gaps of 497.06 s in July and 449.69 s
in September, with required radii of 557.95 and 511.25 s. December loses its
only candidate. Allowing the sighting time to move up to a minute in either
direction still yields 0/3 on either screen. Leaving out any date gives 0/2.
These are three selected encounters, with no estimate of population frequency.

## Can any of the three support a listener test?

| Check in the public release | July | September | December |
| --- | --- | --- | --- |
| Ship clocks agree on local to UTC conversion | Yes | Yes | Yes |
| Candidates with the full nominal audio window / inside detection | 232/232 | 317/348 | 1/1 |
| Individually verified caller at a candidate | Unresolved | Unresolved | Unresolved |
| Different whale tracked continuously before and after the cue | Unavailable | Unavailable | Unavailable |
| Eligible listener windows documented | 0 | 0 | 0 |

The [survey documentation](https://www.soest.hawaii.edu/ore/dclde/dataset/)
describes group observations and real-time bearing estimates. Ship clocks
agree on the time zone, but the observer delay and propagation time to a
second whale are unknown. Header coverage cannot exclude a failed phone,
an echo or masking. A bearing can fit multiple whales. The detector misses
calls and can mistake other sounds for codas. The timing gap concerns listed
candidates only. It cannot establish silence or absence of a response.

For the [movement question](listener-summary.md), first test whether an
independent, time-bounded track covers even one complete cue window with
an identified caller and a different whale under observation throughout.
Check existing [coordination](https://github.com/DenisSergeevitch/whales2human/issues/1062)
before any request. A future forecast would need to distinguish a new dive
after cue arrival from a descent already under way or shared group activity.
