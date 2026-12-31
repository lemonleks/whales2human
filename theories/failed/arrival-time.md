# Could the second caller already have received the first click?

[T02 · Shared rhythm](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/arrival-time-plan.md) · [Replay](../../experiments/README.md#which-clicks-could-have-arrived)

**The planned 15 m guarantee failed at the closest start.** Two stationary reconstructions fit the same acoustic marks while giving opposite orders of first arrival and second emission. The tags were descending, so neither reconstruction describes the whole encounter. At the next closest start, the bounds allow exactly one prior click. No complete interval could have arrived there.

Assume direct paths at ≥1400 m/s, speeds ≤15 m/s for the relevant points, recorder rates within 100 ppm, marks accurate to ±5 ms and correct caller credits. In a **post hoc** check, reducing the allowed distances from the later caller's pressure sensor to its production and reception points to 11 m each and allowing 0.2 m to its hydrophone leaves over 1 ms even in the closest case. Those distances are hypothetical. Neither timing nor posture establishes perception.

## Three close pairs

[#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) reports three close pairs with opposite wearer credits, all sequential under its two-way travel model. Its sample was inconclusive. Using [#81](../current/two-tag-order.md)'s matching rule on Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project, we recover the same three mean start gaps. The wider inventories differ, including 57 links here versus 55 on April 1. Treat this as a sensitivity check of these examples.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) there is a fourth such pair, 179.3 ms apart (rows 2708 and 2709 on the tag credited with X). Of #759's overlaps 28 count instead of 26. The prefix is one, two, three or four clicks in 11, 11, 4 and 1 cases, and two or three in the last. The closest pair, on which the answer rests, does not change.

[#383](click-order.md) tested which clicks were too late. [#57](https://github.com/DenisSergeevitch/whales2human/pull/57) tests direct paths on W03, and [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258) checks label margins there. Here we also bound the time a sound had to reach a nearby starter using the two receivers and the measured descent. All three are from **1 April 2015**. X is the earlier and Y the later marked train by mean start time. Count X clicks arriving at Y's potential reception point strictly before Y emits. A range is an outer bound. One click supplies no complete interclick interval.

| Mean recorded gap | X and Y rows on the tag credited with X | 10 m, ±1 ms | 15 m, ±5 ms | Time after first arrival at 15 m, ±5 ms |
| --- | --- | ---: | ---: | ---: |
| 27.50 ms | 2675, 2676 | 1 | 0–1 | −4.46 to +48.63 ms |
| 62.55 ms | 2684, 2685 | 1 | 1 | +28.73 to +85.54 ms |
| 172.85 ms | 2705, 2706 | 2–3 | 2–3 | +141.02 to +193.85 ms |

For each X click take Y's start minus that click's arrival on one recorder. Correct the gap for independent mark errors and a clock rate within 100 ppm. If the potential listener stays within r of that recorder, its arrival can differ by at most d = r/(1400−15) seconds, with r in metres. The initial separation is at most r when sound reaches one point. During the remaining travel the other point can move at most 15 m/s against a wave moving at least 1400 m/s. Y's own emission takes zero to d seconds to reach the tag. Subtract 2d from the low gap and add d to the high gap. Take the wider envelope over either tag being nearby. No clock synchronization or placement of X is required for these bounds.

## Why the shortest case can change on acoustic evidence alone

On tag B (rows 2745, 2746) the starts are 27.2 ms apart. Tag A gives 27.8 ms. Place A and B 7.5 m apart. Put X 15 m outside A and Y 15 m beyond B on that line, with each source also the reception point. Sound at 1500 m/s crosses the 37.5 m in 25 ms. All positions are fixed.

| Direct-path reconstruction | Gap on A (ms) | Gap on B (ms) | Emission gap (ms) | Time at Y |
| --- | ---: | ---: | ---: | ---: |
| First fit | 33.5 | 23.5 | 28.5 | +3.5 ms |
| X emits 2 ms later, Y 2 ms earlier | 29.5 | 19.5 | 24.5 | −0.5 ms |

In this geometry the gap at B overstates the available time by 20 ms. X's sound takes 10 ms more to reach Y after passing B. Y's first click takes 10 ms to reach B. To reach zero requires at least (27.2−20)/2 = **3.60 ms per mark** in this geometry. Half a millisecond late requires 3.85 ms.

The [post hoc construction](../../experiments/arrival-time-fixed.md) first needed 4.4272 ms. [Freeing the baseline schedule](../../experiments/arrival-time-boundary.md) attains both lower limits exactly, with one clock offset across **260 recorded marks** from 26 single-credit matched trains in two excerpts. No source overlaps itself even adding nine other credited trains at their nominal local times. The construction covers selected trains.

**Move the reception point 3 m toward B.** The sound reaches it 2 ms sooner. Both fits above now allow arrival before Y calls. A [further check](../../experiments/arrival-time-boundary.md#separate-sound-production-and-reception) finds two new fits at ±4.85 ms per mark. The margins at Y's source are +1.5 and −2.5 ms, giving +3.5 and −0.5 ms at the new point 12 m from B. Every path to the tags stays fixed. These positions illustrate the geometry only.

If marks may be **only 0–5 ms late**, the local difference can change by at most 5 ms. Even the moving 15 m model then gives a positive lower bound of 0.537 ms for the shortest pair. The direction of timing error matters.

## Do the tags support that geometry?

**Both tags were descending.** Their changing depths rule out a literal stationary reconstruction across both excerpts. At the closest pair the [S06](../../SOURCES.md#s06-depth-and-posture) pitch samples put the recorded axes about 2.7° and 14.8° from downward. They cannot establish where sound was produced or received. [The follow-up](../../experiments/arrival-time-body.md) distinguishes two conditional results.

- Allow motion, ±0.5 m per depth, ±0.1 s per trace and 0.2 m from pressure sensor to hydrophone. A reversal requires Y's two offsets from its sensor to sum to at least 23.4196 m. The 11 m cap is a size sensitivity motivated by [breeding-area measurements](../../discoveries/published.md). Even at offsets up to 15 m we retain at least 0.56 ms if Y's production offset exceeds X's by at most 5 m and the actual directions to the X source and Y reception point are within 15° of the downward inclinations allowed by nearby samples. This guarantee lapses at 18.54°. Those tolerances are uncalibrated.
- In a separate static snapshot, fix both production offsets at 15 m, use nominal depths and allow ±5 ms per mark. To get both orders by at least 0.5 ms while preserving click intervals requires over 46.35° angular disagreement for at least one source direction. A fit works at 47°. Moving the reception point 3 m back raises that bracket to 67.15–67.3°. These examples cover only the two closest trains.

## Checks beyond these three cases

Of [#759](../current/braided-paths.md)'s 26 overlaps, assuming Y near either tag, the 10 m, ±1 ms calculation fixes the prefix at exactly one, two, three or four clicks in 11, 11, 3 and 1 cases respectively. Nine of the eleven single-click cases came from March 31 and two from April 1. Removing either date leaves just one supporting date. The wider allowances retain ten single-click cases. Those counts survive excluding competing marks around the first two X clicks and Y onset. Credits were unused and Y might be near neither tag.

The 172.85 ms example fails the wider competition check. X's third mark precedes Y's start by 9.744 and 9.484 ms on the two tags. If Y's first mark was spurious in the 62.55 ms example, starting at its second permits two earlier clicks instead of one. A missed arrival, incorrect link or echo can defeat the model. The useful next evidence is a measured distance from recorder to sound source and blind timing of first arrivals on the same recordings.
