# Does the higher-frequency recording switch sides when whales turn?

[T-293 · #293](https://github.com/DenisSergeevitch/whales2human/pull/293) · @yes-i-like-pina-coladas with Codex · exploratory

**We found one reversal and a nearby counterexample.** On 29 April 2014, Sally's and TBB's tags recorded a series of five-click codas. Compare two later codas with the same starting coda. The relative rotation was about 42° both times. The frequency order reversed once. The rhythm was actually closer in the comparison without a reversal.

| Tag A / B coda IDs | Elapsed on A | Largest change in any gap from first | Relative rotation from first | Median frequency difference B − A | Clicks lower on B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8438 / 8533 | 0 s | — | — | −93 Hz | 3/5 |
| 8442 / 8537 | 17.25 s | 13.61 ms | 41.32° | +245 Hz | 0/5 |
| 8443 / 8538 | 21.59 s | 4.60 ms | 41.97° | −133 Hz | 3/5 |

These are the only two comparisons in the extended screen below that still reach 30° at every tested clock shift. Both reuse the first coda, with other calls in between. The signs survive all four frequency bands. The first difference is small and only three clicks support its direction. Similar amounts of rotation need not correspond to the same final posture or bearing. We cannot say which whale faced the sound.

## What the public recordings allow

The intended test needs one known caller and two **other** tracked animals listening to two repetitions. We want to see the closer-to-head-on listener switch, and test whether the higher-frequency recording switches with it. The [plan and secondary analysis](../../experiments/paired-turns-plan.md) separate this from a comparison of instruments. **No scorable three-animal switch** here.

On 19 March 2015, [Dominica annotations](../../SOURCES.md#s01-dominica-dialogues) and [posture](../../SOURCES.md#s06-depth-and-posture) overlap on three tags. Across five candidate common starts over 15.31 s, the estimated forward axes of Fork, Nalgene and Tweak turned 6.7°, 10.2° and 56.2°. Tweak had already turned 47.8° in the preceding equal interval. All 15 marks have local role 2. None links to [published spectra](../../SOURCES.md#s293p-paired-click-spectra). The angle between any two forward axes changed by at most 19.25° between adjacent starts. These onsets share an estimated local clock, with no verified common source.

One place to check in the uncut sound is **078a near 3,185.05 s**. At the fourth start, B and C mark six clicks each, with final gaps differing by 47 µs. A marks five. Projecting each sixth click onto A gives 3,185.046 and 3,185.050 s. The [retagging](../../SOURCES.md#s19a-retagged-deployment) groups the last two B and C series together. Boundaries, paths and coverage all need checking before claiming a missed click.

## Which signal changes?

For two other dates, match published spectral records across tags by unique starts alone, then require equal counts of at least five and agreement of every corresponding gap to 2 ms. Use each click's power-weighted mean frequency in 3–20 kHz. Take the median B minus A difference over corresponding clicks. A reversal requires opposite signs on successive matched events. This measures the recorded spectrum, including propagation and tag effects. A frequency centroid is distinct from the [published spectral categories](../../SOURCES.md#s58b-spectral-labels).

| Date and tags | Unique starts | Pass gap check | Matches over 20 shifted clocks | Manual disagreements / both definite | Automated disagreements / both definite |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 40 | 37 | 2 | 0/0 | 1/26 |
| 31 Mar 2015 · 090a/b | 11 | 8 | 0 | 4/5 | 3/3 |

Each shifted clock contributes at most one match. This checks alignment only. All 45 candidates give **both** wearers focal credit. Copied annotations, overlapping sources, a caller's own tag, reflections, different channels or cuts could produce apparent matches or spectral differences. The tags cannot establish what either animal perceived.

**A label warning.** The 1+1+3 series 7002/7288 at local 5,322.7388/3,872.9333 s has all gaps within 16.6 µs. Manual and automated labels both read *a* on 090a and *i* on 090b. B is lower on all five clicks (median −949 Hz) and on all 40 clicks across the eight March pairs. Dropping pairs with another annotated click within 2 ms on either tag leaves 25/25, including 7002/7288. Manual disagreement remains 2/3 and automated 2/2. In April, B is lower on just 56/193 clicks. The dates differ in animals and devices. These counts do not estimate a general labeling error rate.

## Do turns predict reversals?

The primary comparison uses adjacent verified events up to ten seconds apart within the same recording segment per tag. Keep the same count and timing category in both views and events, and allow at most 20 ms change in any gap on either tag.

| Date | Adjacent → local → same count and type → within 20 ms | Angle between forward axes changed ≥30° | Reversals when change ≤10° |
| --- | --- | ---: | ---: |
| April | 36 → 32 → 29 → 21 | 0 | 5/18 |
| March | 7 → 6 → 6 → 4 | 0 | 0/4 |

No primary turn qualifies, even at 40 ms. At 15° there is one with no reversal. Just one of the five reversals at 20 ms clears 100 Hz on both sides, 8442 to 8443. None clears one spectral bin (234.375 Hz). We used these thresholds to check sensitivity. Actual measurement error is unknown.

**Secondary test including roll.** After the empty primary screen, we added full relative rotation of the two body frames. This detects motion even when the angle between noses stays constant. The only two adjacent rotations ≥30° gave no reversal, versus 2/10 at ≤10°. For 8471 to 8472 the turn was 43.69° with +799 → +584 Hz. For 7165 to 7166 it was 31.22° with −381 → −918 Hz and a competing mark on 7165. Neither turn survives every clock shift.

Allowing intervening events up to 120 s in the same segments gives 99 overlapping comparisons. Of these, 42 fall between 10° and 30°.

| Full relative rotation | ≥30° | ≤10° |
| --- | ---: | ---: |
| April reversals | 12/29 | 11/25 |
| March reversals | 0/2 | 0/1 |
| Both dates | **12/31** | **11/26** |
| Omitting the candidate Figure S10 block | 1/5 | 1/4 |
| Both differences at least 100 Hz, all blocks | 0/31 | 0/26 |

There is no observed excess with larger turns. Assigning turns from 30 s earlier gives 37/70 reversals at ≥30°. Time between calls, recording conditions and repeated use of the same codas differ across groups. One probable 17-coda block alone supplies 82/99 comparisons. [Beguš et al., Figure S10](../../SOURCES.md#s293p-paired-click-spectra) attribute that sequence to TBB recorded on both tags. All 15 definite automated pairs there agree. Treat the two dates as development examples. There are too few independent encounters for a useful population interval.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):* with the [wrong compasses repaired](../../experiments/compass-audit/README.md#same-verdict-but-a-number-to-know) this table does show more reversals after larger turns. If the magnetometer was wrong, the order reverses in 18 of 31 comparisons after a rotation of 30° or more and in 2 of 12 after 10° or less. If the accelerometer was wrong, it is 22 of 40 and 7 of 18. This check has no limit set beforehand and reuses the same codas, so it cannot establish an effect of turning. The page stays exploratory.

The striking +435 → −1,587 Hz switch (8475 to 8477) accompanies a 35.24° change in forward-axis separation. It crosses segments and an intervening six-click series over 76.22 s. A gap changed by 26.94 ms. Separation also changed by 43.73° in the earlier control. It fails the primary comparison and the source could have changed.

## What would settle it?

Seek independent tracks, synchronized wideband recordings with calibrated channel response and an independently localized caller. Hold the source, click count, rhythm and devices fixed. Record head-to-source angles, ranges, emission direction, depth and noise. Compare a reversal of the more head-on listener against equally spaced repetitions without that swap. Score once both codas arrive, before inspecting any subsequent response. A consistent spectral advantage tied to one device through verified swaps would count against the directional prediction. Even a positive result would still need behavioral evidence to identify an intended recipient.

[Replay and controls](../../experiments/README.md#paired-spectra-and-turns). This follows the [paired deployments](https://github.com/DenisSergeevitch/whales2human/pull/14), [earlier timing links](https://github.com/DenisSergeevitch/whales2human/pull/21), [role ledger](https://github.com/DenisSergeevitch/whales2human/pull/66), [March double credits](https://github.com/DenisSergeevitch/whales2human/pull/71), [pulse comparison](https://github.com/DenisSergeevitch/whales2human/pull/85), [alignment check](https://github.com/DenisSergeevitch/whales2human/pull/90), [spectral forecast](spectral-entry.md) and [same-coda question](https://github.com/DenisSergeevitch/whales2human/pull/168).

Related checks on other material include [spectral matching on tags and a fixed array](../failed/sensor-shape.md) and [two trios with depth and feeding information](../failed/trio-choice.md). Those depth comparisons cannot supply the receiver spectra needed here.
