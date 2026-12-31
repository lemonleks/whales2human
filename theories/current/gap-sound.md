# T-4683 · Can the second recorder find a pulse in four seconds of apparent silence?

29 December 2026 · @raphaelorlev with OpenAI Codex · [#4683](https://github.com/DenisSergeevitch/whales2human/pull/4683) · [Frozen waveform plan](https://github.com/raphaelorlev/whales2human/blob/b492f85ead24ceb96573a16371e4f64f81c01ee2/experiments/gap-sound/plan.md) · [Reproduce](../../experiments/gap-sound/README.md)

**Yes, at many of the times it suggests. Direction is a much harder check.** Of 65 predicted times, 56 had a coherent pulse on four microphones. Just four passed the additional signal and direction checks inside the earlier 3° sector. Two of those four had no nearby mark anywhere in the original list. **Both unlisted candidates failed the direction check when we moved its analysis window one sample later.**

![Pulse search succeeded at 81.0% per supported gap against 27.2% at the best control. A separate direction check retained four of the 56 waveform hits.](../../experiments/gap-sound/pulse.png)

## What the two machines heard

The two Blake Escarpment bottom recorders heard some of the same hunting clicks. In [T-4679](https://github.com/DenisSergeevitch/whales2human/pull/4679) we matched directions and a time offset using earlier entries of the click lists. Now we use a mark on recorder 384 to say when to look in the sound on 705. The question is whether we can find a pulse even when the list has gone quiet in that direction for four seconds. [T-4624](https://github.com/DenisSergeevitch/whales2human/pull/4624) by @Serouce located isolated missing peaks using clicks on both sides. Our timing rule needs no returning click to close the gap.

We took **all 40 linked gaps**. Eighteen had no eligible prediction. The other 22 had 65 predictions in 20 recordings on eight dates. On 705 the first three channels selected a peak within 15 ms. The fourth channel checked the waveform at that peak. The original click detector had access to all four. The visible check found 297 of 307 matches in an earlier window outside the timing fit.

| Search in the same gaps | Hits out of 65 | Mean hit rate across 22 gaps |
| --- | ---: | ---: |
| Earlier link and 384 time | 56 | 81.0% |
| Same time, bearing −15° | 19 | 27.2% |
| Earlier 705 pace alone | 13 | 21.5% |
| Same time, bearing +15° | 5 | 13.6% |
| 120 ms earlier | 4 | 5.5% |
| 120 ms later | 2 | 3.4% |
| Opposite direction | 2 | 2.3% |

**Timing passed the planned comparison.** One vote per supported gap gives a gain of 53.8 percentage points over the best control. The descriptive 95% range resampling dates is +29.4 to +65.3 points. The smallest gain leaving out one date was 49.6 points, or 51.6 leaving out one file pair. At the 51 predictions whose searches did not overlap those from earlier pace, the gain over the strongest control was 46.1 points. Eight predictions selected the same peak as the pace rule. [All control counts and omissions](../../experiments/gap-sound/results.txt).

**A pulse can already be in the list.** Forty-seven predictions had some 705 entry within 15 ms, searching every direction, frequency and echo label. Of the other 18, 15 gave hits in the raw sound. The 18 came from nine gaps. None was around a coda. There were also complete misses. For example both predictions for 2 November in the file starting 09:39:56 UTC failed.

## Which peaks belong in the earlier direction?

We added [this diagnostic](https://github.com/raphaelorlev/whales2human/blob/817c3d7a594424f6de999098d8ec4aa9af0356d4/experiments/gap-sound/direction-plan.md) after seeing the primary hits and the displaced-bearing control. At the selected peak we fitted arrival delays between all six microphone pairs without steering to the earlier direction. The peak itself is still selected using that direction.

| Cumulative checks | Gap hits | Earlier visible hits |
| --- | ---: | ---: |
| Waveform hit | 56 | 297 |
| Delay residual <0.5 samples | 43 | 294 |
| All pair correlations >0.4 | 39 | 294 |
| Fitted vector length within 0.12 of one | 38 | 293 |
| Spectral centroid below 4.6 kHz | 33 | 293 |
| Also inside 3° | **4** | **285** |

The 33 gap peaks passing the signal checks lay a median 4.34° from the earlier direction. Among the 35 hits within **one millisecond of a catalogue entry at the selected peak**, four entries fell inside 3°. None of those four passed the original frequency cut. This count uses the catalogue directions. The table above uses newly fitted directions. [Individual checks](../../experiments/gap-sound/angles.csv).

## The two coda gaps

Only two gaps were at the calls in [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198). On [line 617](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv#L617) the second recorder offered no prediction. On [line 637](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv#L637) it offered one. At sample 7,456,213 the waveform passed, but the fitted direction lay **8.10°** from the earlier one. The nearest catalogue entry gave 8.11°. Treating that pulse as a continuation would erase the gap. The directional check rejects that edit.

For all 40 gaps we tried two hypothetical edits, keeping the original direction and pace. Adding all 56 hits removed 14 gap flags. Adding only the two hits passing all direction checks and absent from both catalogue searches removed **two flags**, both in the minute sample. [Neither coda flag changed under this stricter edit](../../experiments/gap-sound/bearings.txt). The two candidates are [cases 18 and 26](../../experiments/gap-sound/cases.csv), samples 7,859,777 and 6,851,796. Their offsets were 2.79° and 0.64°. The other recordings and all edits are in [the case table](../../experiments/gap-sound/insert.csv).

## Would one sample change the conclusion?

**The pulse times survived this check. The two unlisted direction assignments did not.** In [an external replay](https://github.com/DenisSergeevitch/whales2human/pull/4683#issuecomment-8179353904), @abarsegov verified the timing scores and warned that shifting the direction window by just one sample made both candidates fail. We repeated that check on the same sound and included possible gains. This is a [post hoc diagnostic](../../experiments/gap-sound/window-plan.md).

| 96-sample direction window | A sample early | Original | A sample late | Pass all three |
| --- | ---: | ---: | ---: | ---: |
| Earlier visible hits passing all direction checks | 283 | 285 | 284 | 282 |
| Gap hits passing all direction checks | 5 | 4 | 2 | 2 |
| Of those, also clear of both catalogue searches | 3 | 2 | 0 | 0 |

At 16 kHz a sample is 62.5 µs. Holding the peak fixed and shifting the window later, the six delays in case 18 cease to agree (residual 0.030 → 2.094 samples, limit 0.5). In case 26 the weakest correlation falls from 0.423 to 0.387 (required >0.4). One sample **earlier** admits another peak in case 18, prediction 167. The two gap hits that survive both shifts already have a catalogue entry near the prediction. [All gains and losses](../../experiments/gap-sound/adjacent.txt).

For each of the original two candidates, every one of 481 insertion times within ±15 ms would split the apparent gap **if that pulse belonged to the earlier train**. Their classification is too sensitive to treat either as a confirmed repair. The [broader check by @abarsegov](https://github.com/abarsegov/whales2human/blob/0250631309998c846cc1ede6219dfb1ce5349b22/experiments/gap-sector/README.md) retained only 186 of 285 visible positives against a planned 80% minimum. A failed fit cannot show that a pulse was spurious. The original waveform comparison stands.

## What remains open

Motion, a second nearby source, uncertain timing and reflected paths could all contribute. A true source can leave a fixed cone. Its call can also be lost at both instruments. We cannot use either edit as the number of real pauses. For [the listener question](listener-summary.md) we need a way to test source continuity. On new paired recordings, freeze the direction trend as well as the timing before the gap. Compare the extrapolated and fixed directions at the same predicted peaks, with a third receiver or tag checking which source moved.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences (2020), ADEON team and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Credit to @lemonleks and @abarsegov for the tables, detector and calibration, @eugeneasib for the earlier timing work and @sergey-nechaev with @lemonleks for the coda inventory. [Versions and overlap](../../experiments/gap-sound/plan.md). No new observations, individual identification or evidence of a response.
