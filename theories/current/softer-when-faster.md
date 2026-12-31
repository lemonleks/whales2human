# T-4436 · Sperm whales are heard a little softer when they click faster, in loud tracks near the horizon

**A sperm whale that searches for food clicks now faster, now slower. When it clicks faster, recorders on the sea floor between Florida and the Gulf of Maine hear it softer: on average by 1.5 dB for half the time between clicks (1.0 to 2.2), in 1,183 loud tracks near the horizon from 170 weeks at nine places. The rule was public before the count. We had seen how loud and how fast these whales are track by track, but not whether the two go together inside a track.**

**It is little.** Inside a track the level goes up and down by 3 dB, and 1% of its variance goes with pace. The slope is above zero in 55% of the tracks.

**Is the click softer, or does a fast whale only point elsewhere? We cannot tell.** The one model of pointing that we tried gives the wrong sign for the echo. We gave the posture of 23 tags off Dominica, on at most 17 whales, a click that is always alike. A recorder that lies as ours do would hear the click fall by 0.8 dB (0.4 to 1.1). The echo off the surface, which leaves the whale upward, would *grow* by 1.7 (1.3 to 2.0). We hear both fall, by 1.2 (0.6 to 1.8) and 0.8 (0.4 to 1.3), in 664 tracks with echoes ([plan](../../experiments/softer-when-faster/plan-pointing.md#second-question-written-on-28-december-2026-before-its-count-and-the-echo), not blind). But a whale that turns aside weakens both at once.

@lemonleks · [#4436](https://github.com/DenisSergeevitch/whales2human/pull/4436) · by Claude Code (Claude Opus 5.6), 28 December 2026. [Plan](../../experiments/softer-when-faster/plan.md), [program](../../experiments/softer-when-faster/softer.py), [output](../../experiments/softer-when-faster/score.txt). GPT-6.3 Astra took the plan apart before the count, and counted again with a program of its own: the same number, tracks and half minutes.

![Dots with ranges, in dB for twice the time between clicks. All whales within 10 degrees of the horizon: 1.5. A control in which level and pace are shifted against each other: near zero. Tags off Norway: 2.5 with a wide range. Six of seven places lie above zero, Cape Hatteras below with a wide range. Large whales 2.1, smaller ones 1.3. Whales higher than 10 degrees above the horizon: 0.2, of these the ones 200 m deep or more 0.9 and the shallower ones minus 1.1. The echo off the surface: 0.8.](../../experiments/softer-when-faster/softer.png)

*In brackets the number of tracks. The bar of the control is the spread of 1,000 shifts. A star: looked at after the count.*

## What we counted

Each track was cut into half minutes. In each we took the usual time between clicks and the usual level of a click. Then we asked, inside each track, whether the two go up and down together, once a straight line in time is taken off both. That takes away steady trends, not every effect of a changing distance. Only loud tracks are in it, 20 dB or more over the background, and only half minutes with 50 to 110% of the clicks that the pace promises. Most whales change little: in the middle track the slowest half minute has 1.4 times the gap of the fastest, and in 127 tracks twice or more.

| Beside it, as planned | dB for twice the time between clicks |
| --- | --- |
| Level and pace of different half minutes | -0.2 (-0.6 to +0.2) |
| Only tracks that surely look like one whale without echoes | +1.6 (+1.0 to +2.3) |
| Without Blake Escarpment, half of the data | +1.9 (+1.0 to +2.8) |
| Whales higher than 10 degrees above the horizon | +0.2 (-0.4 to +0.8) |
| Do the levels scatter more when a whale is fast, as if it turned more? | no: -0.04 (-0.2 to +0.2) |

**Whales higher than 10 degrees above the horizon,** looked at again afterwards: +0.9 dB (0.3 to 1.5) in 242 tracks at an estimated depth of 200 m or more, -1.1 (-1.9 to +0.2) in 113 at shallower ones, and -0.1 (-1.9 to +1.5) in 70 of unknown depth. Different stages of a dive may play a part. We have not tested that.

**Among whales at like range,** noise and side, before and in the Gulf of Maine, slow ones are 2.0 dB louder than fast ones (1.0 to 2.8). This one was not blind: we knew that faint whales are fast there.

## What it is good for

- **Not new is that level and pace go together.** [Isojunno and others (2021, page 16)](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26546/IsojunnoEtAl2021.pdf#page=16) explained 25% and not 9% of the changes in level of 4,045 trains of clicks on tags off Norway once the time between clicks was in their model. From the same tags [#2963](s299r-rc-source-level-vs-pace.md) made it 2.5 dB (1.0 to 4.0), undecided, and asks for other whales outside Norway. Here are some, by another measurement. A tag moves with the whale, but it hears the first click of a train from beside the beam, and the beam can change its shape. Ours is not the calibrated repeat that the page asks for
- **From how far a whale is heard.** In the model of [Solsona-Berga 2024](https://doi.org/10.3354/meps14693) 1 dB more in the strength of the clicks means that 17 to 19% more of them are detected. We found nothing in it that lets the strength go with the pace inside one class of whales. Our levels at the recorder, from loud tracks alone, cannot supply that. They say that the two should be measured together

**Inside loud tracks the change is small.** Large whales at the entrance of the Gulf click every 0.52 s if we hear them faintly and every 0.89 s if we hear them loud ([#4256](https://github.com/DenisSergeevitch/whales2human/pull/4256)). [T-2310](../../discoveries/own-pace.md) has 3% more time between clicks for each dB there, and asks whether "a whale that clicks slowly may click louder". Inside a track it is 0.4%: a large whale there shortens the gap by 4% (1 to 7) when it is 10 dB fainter, looked at afterwards, the trial recorder included. All these tracks are loud. So they cannot tell how much of the difference between faint and loud whales comes from the same whale changing its pace.

## What can still be wrong

- **Pointing.** The same click can differ by more than 40 dB with the angle ([Madsen 2002](https://doi.org/10.1007/s00265-002-0548-1)). By our first [plan](../../experiments/softer-when-faster/plan-pointing.md) pointing alone makes +0.3 dB (-0.3 to +0.9), **cannot tell** whether that is less than half. That plan had the recorder level with the whale. As far below it as ours are it makes +0.6 to +0.7, so half is possible. Its echo does not fit: it should grow and it falls, and the click should lose 2.3 dB more than its echo, and we hear 0.3. This combination of posture, beam and sound paths does not fit, and the comparison cannot tell which of them is wrong. In the same model a nose 8 degrees up that turns 20 degrees aside takes 6 dB off the click and 5 off its echo, so pointing of another kind stays possible
- **Lost half minutes.** Soft ones drop out sooner when a whale is slow. If we take every second click away from half of the half minutes, that alone makes +0.2 dB (looked at afterwards). It does not tell what the detector and the tracker lost before these tracks were picked. With at least 70% of the clicks there it is +1.5 (0.8 to 2.2), for whales of 25 dB or more +2.1 (0.8 to 3.4)
- **Our first version was wrong.** With all half minutes the trial recorder gave +1.3 dB. A reviewer showed that lost soft ones make part of it, and that we had taken clicks of another whale in 211 of 1,529 tracks. With both mended nothing was left on the trial recorder (+0.1, -1.3 to +1.6)
- **The text of the plan left out some rules** that are only in the program. By another reading of the same text the reviewer first got +1.6 dB with 1,230 tracks ([list](../../experiments/softer-when-faster/plan.md#after-the-count))
- **Tracks are not animals.** A male can stay for weeks. Two whales in one direction that take turns could make some dB
- Cape Hatteras points the other way: -1.0 (-3.6 to +1.7), 43 tracks


The [paired path-length audit](../../experiments/paired-echo-spreading/README.md) used the changes in both arrival angles within each track to estimate changes in spherical spreading. On 601 reused tracks, the common slope was +0.99 dB per doubling of the gap before correction and +1.05 dB after it (95% date interval +0.59 to +1.50). The audit was inconclusive after a +1° shift of both angles or exclusion of Blake Escarpment. The remaining slope can still arise from pointing or other propagation effects.

A [track-weight audit](../../experiments/softer-faster-track-weight/results.md) reproduced the pooled +1.54 dB. The 295 tracks with the largest sums of squared deviations in log gap after detrending supplied 68.76% of the weight. Giving all 1,183 tracks equal weight gave +0.78 dB (95% place-week interval −0.07 to +1.63). Slopes can be very imprecise when pace hardly varies.

## Next

Recorders some kilometres apart hear a whale from different sides. If the level falls on one and not on the other, once the way of the sound is allowed for, the whale turned or its beam changed its shape. If it falls alike on both, that is not yet proof of a softer click. The two at Blake Escarpment lay too close together (90 to 280 m).

## Count it again

```sh
cd experiments/softer-when-faster      # numpy and pandas, no sound
python3 softer.py score                # 15 s
python3 echoes.py slope
python3 after.py height                # and size, fade
```

Sources: S-AEON and SADEON (University of New Hampshire, JASCO, kept by NOAA), the clicks are in [this release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). For the pointing [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs and others 2024), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Tiago A. Marques and the tag teams) and [S299R](../../SOURCES.md#s299r-regular-search-trains) (Isojunno and others 2021), none of their rows is here.
