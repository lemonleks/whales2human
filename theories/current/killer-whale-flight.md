# T-2592 · Killer whales covered more distance than usual during a playback; that the pilot whale sound was the reason is not shown

**Yes to a playback, kind open.** While pilot whale sounds were played, eight tagged killer whales covered on average about 400 m more in 15 minutes, in a straight line, than expected from their own ordinary swimming (+0.45 m/s, 95% range +0.16 to +0.71, p = 0.002; p is the chance of a gap this large from ordinary swimming alone). We measured distance in any direction, not flight. Noise from the same loudspeaker may also have moved them, but that rests mainly on one whale. The difference between the two sounds is not settled (+0.41 m/s, −0.05 to +0.88, five whales).

The gain was carried by four of the eight whales. Three swam as usual and one slowed down strongly. So how other whales would react remains open too: judged by the spread between whales, the range is −0.26 to +1.16 m/s, and a test that counts each whale as one observation gives p = 0.20.

Owner: @NikitaZhidkov, with Claude Code. [Pull request #2592](https://github.com/DenisSergeevitch/whales2human/pull/2592). [Plan and program](../../experiments/killer-whale-flight/plan.md), pushed as commit 315025c before the score. Claude reviewed it in a second, separate run, and the page was [corrected](#corrected-after-the-review) after that. No person has checked it.

## The claim we tested

[Selbmann et al. 2026](../../SOURCES.md#s2592k-killer-whales-hearing-pilot-whales) put sound and movement tags on eight killer whales off Iceland and played them 15 minutes of pilot whale sounds. Five of the whales also heard noise at the same level. The paper reports fast movement away from the sound: 2.7 m/s while travelling, instead of 1.5 m/s without a sound and about 1.6 m/s with noise. It judged that four of the eight turned away. We had read this before we wrote the plan, so this tests a known claim.

Whales also speed up by themselves, and a whale that is slow now tends to be faster later. The paper's movement model did not separate the whales, so a few animals were counted as 24 data points. We compared each whale with itself: how far does it usually get in 15 minutes, given how it swam in the 15 minutes before?

## Result by whale

Speeds are straight-line distance over 15 minutes, in m/s. "Excess" is what is left after the forecast from the whale's own ordinary swimming. The last column is the same for noise.

| Whale | Before | During pilot whale sound | Excess | Excess with noise |
| --- | ---: | ---: | ---: | ---: |
| oo21_184a | 0.67 | 1.54 | +0.91 | +0.95 |
| oo21_189a | 0.96 | 0.84 | +0.06 | +0.30 |
| oo21_199a | 0.52 | 0.77 | +0.03 | – |
| oo21_202b | 0.52 | 1.48 | +0.82 | – |
| oo22_228a | 1.66 | 3.09 | +1.63 | +0.05 |
| oo23_181a | 0.99 | 2.28 | +1.17 | +0.47 |
| oo23_181b | 1.95 | 0.39 | −1.06 | – |
| oo23_188a | 0.26 | 0.63 | +0.04 | −0.04 |

The gain is not the same as swimming away. The whale with the largest gain, oo22_228a, made no clear turn away from the pilot whale sound. The paper describes it as speeding up while moving past the loudspeaker.

Two records are weak, and the plan named them beforehand:

- **oo22_228a** is short, 29 positions. It has only 8 ordinary 15-minute windows to forecast from, where most whales have 175 or more, so its usual spread is borrowed from all whales. These windows also overlap, so its usual speed is itself uncertain. The random draws behind our p values and ranges do not include this, so its gain of +1.63 m/s, the largest of all, is less sure than it looks. @DenisSergeevitch pointed this out in review.
- **oo23_181b** had a faulty tag. Its track is drawn as straight lines between sightings. It has 44 ordinary windows.

| Planned check | Excess, m/s | p |
| --- | ---: | ---: |
| All eight whales | +0.45 | 0.002 |
| One whale left out, weakest case (without oo22_228a) | +0.28 | 0.058 |
| Without the two weak records | +0.51 | 0.002 |
| Start taken 5 minutes later | +0.58 | < 0.001 |
| Start taken 5 minutes earlier | +0.01 | 0.96 |
| The 15 minutes before the sound | +0.06 | 0.64 |
| Pilot whale sound minus noise, five whales | +0.41 | 0.080 (t = 1.26, 2.13 needed) |

All conditions for "the whales moved" were met, one of them by a hair: the earlier start only had to stay above zero. The conditions for "it was the pilot whale sound" were not. That difference also hangs on one whale: without oo22_228a it falls from +0.41 to +0.12 m/s.

The rule was measured beforehand on made-up experiments at ordinary moments of the same records. With no reaction it says "moved" in 0.7%. With a reaction of the published size it says so in 91% to 97%. It finds "pilot more than noise" in 60% to 88%, so a miss there is quite possible. A plain test on 24 steps would have said yes in 13% with no reaction, and in 65% if the sounds started after slow spells. This is our own simple test, not the paper's model, whose error rate we did not measure.

## How soon?

| Minutes after the start | Pilot whale sound, excess m/s | p | Noise, excess m/s | p |
| --- | ---: | ---: | ---: | ---: |
| 0–5 | +0.20 | 0.169 | +0.39 | 0.028 |
| 5–10 | +0.35 | 0.027 | +0.38 | 0.049 |
| 10–15 | +0.75 | < 0.001 | +0.15 | 0.42 |
| 15–20 (sound off) | +0.54 | 0.002 | +0.23 | 0.23 |
| 20–25 | +0.25 | 0.12 | −0.16 | 0.47 |
| 25–30 | +0.26 | 0.12 | −0.22 | 0.30 |

By the planned rule (first block with p at or below 0.05) the gain shows at 5–10 minutes with pilot whale sound and already at 0–5 minutes with noise. In the five whales that heard both, the first ten minutes look much alike: +0.37 and +0.59 with pilot whale sound, +0.39 and +0.38 with noise. Only the third and fourth pilot whale blocks survive a correction for looking at six. The gain was largest at 10–15 minutes and faded within about 10 minutes after the sound. The delay is **not** measured: positions come every 5 minutes, the marked start can be off by a few minutes, and whale oo22_228a was fast from the first block.

Two checks chosen after the score suggest that the gain grew during the sound. The third 5 minutes were faster than the first by 0.53 m/s more than usual (p = 0.005). And a steady gain of 0.45 m/s from the first second would have passed the limit in the first block in 89% of cases, but did not.

## Attempts to break it, chosen after the score

- **Two more counts.** The same agent wrote a second program, and the reviewer wrote [another from the plan](../../experiments/killer-whale-flight/check.py) before opening ours. Both give the same eight numbers.
- **The whales had slowed just before.** In the last 5 minutes before the sound they were 0.29 m/s slower than expected (p = 0.045). A rebound could then look like a reaction. A forecast that uses each of the last three steps still leaves +0.55 m/s (p < 0.001). The dip also explains part of the zero with an earlier start.
- **Other hours, other habits.** With only ordinary windows within 2 hours of a sound: +0.52 m/s, or +0.48 by the reviewer's program, which keeps the planned weights.
- **No fitted weights.** Against the 15 most similar ordinary moments of the same whale: +0.53 m/s (p < 0.001).
- **One extreme whale.** The median whale: +0.44 m/s (p = 0.002).
- **Noise alone**, same method, five whales: +0.35 m/s (p = 0.044), and +0.21 (p = 0.19) with the start taken 5 minutes later. Without oo21_184a it is +0.20 (p = 0.26), so it rests on one whale. The same five whales had +0.76 with pilot whale sound. This leans towards the paper's reading without showing it.
- **Plain mean speed**, without the paper's sorting into states: 1.46 m/s with pilot whale sound, 1.38 with noise, 0.95 at other times.

## The published evidence for swimming away

The table has no place of the loudspeaker, so we could only recount the paper's own direction score (below zero means further from the loudspeaker than foreseen). Its numbers come out as printed: means −82.2 with pilot whale sound and −25.5 with noise, difference −82.1 ± 35.5 with order in the model, published p = 0.02.

**Order counts at least as much as the kind of sound in this score.** The paper reports the effect itself: the second sound a whale heard got the lower score (−112.8 ± 39.5, p = 0.004), perhaps because the first one had made the whales more sensitive.

| Whale | First, then second sound | Change of score |
| --- | --- | ---: |
| oo21_184a | pilot, noise | −62 |
| oo22_228a | pilot, noise | −12 |
| oo23_188a | pilot, noise | −30 |
| oo21_189a | noise, pilot | −38 |
| oo23_181a | noise, pilot | −277 |

The score fell in all five whales that heard noise, and in 6 of the 7 with two sounds. The exception is oo21_199a, which heard the rising tone second (+22).

- **An exact test that allows for order** asks whether the score fell more when the pilot whale sound came second. It did: an effect of −61, p = 0.20. With five whales this test can never go below 0.10. So five pairs cannot settle it either way.
- **The published kind of test is too generous with so few whales.** It says yes in 18% of tables of pure noise.
- **Single whales weigh a lot.** Without oo23_181a the difference is −59.7 ± 48.2. The paper notes that the noise mean would be above zero without oo21_184a, which was already close to the loudspeaker.

These checks were chosen after the score, except the 18% and a swap test that ignores order (p = 0.81). That one was in the plan, but it cannot be read as evidence against the paper, because order has a strong effect here.

## What it means here, and what it does not

- **A yardstick.** These killer whales covered a few hundred metres more than usual during a 15-minute broadcast, and the change seems to have built up over minutes. Reaction times of trained dolphins (0.175 to 0.213 s, the mean times of the [fastest of three](../../SOURCES.md#s81d-dolphin-response-time) answering a tone) say nothing about a change of this kind. A listener test that looks only at the first seconds would miss it; one that looks at 15 minutes needs to know the whale's ordinary swimming well (its spread is about 0.4 m/s).
- **May carry over to sperm whales:** the method, and the warning that one's own habits and any sound from a boat can pass for an answer.
- **Does not carry over:** the size, the delay and the reason. This is another species hearing a rival species for 15 minutes, not a sperm whale hearing a coda of a second or two.
- **Not shown:** that the whales knew the sound for pilot whales, were afraid, or that the sound and not the boat ahead of them was the cause. The paper says too that it cannot rule out the boat. We did not run the paper's movement model again.

## What made the sampled displacement larger?

On six usable tags and dates from this same panel, [#3055](https://github.com/DenisSergeevitch/whales2human/pull/3055) matched each 15-minute playback window to ordinary windows with similar earlier movement. Of the +0.473 m/s chord-speed gain, +0.402 m/s came from faster steps between five-minute fixes and +0.072 m/s from a straighter sampled route. The contributions differed by +0.330 m/s (frozen 95% date interval +0.042 to +0.615). An expanded interval computed after scoring spans −0.077 to +0.708 m/s, and a Student t interval spans −0.098 to +0.759 m/s. The ordering beyond these six trials remains undecided. Noise showed the same ordering in four trials (+0.426 m/s speed, +0.147 m/s straightness). The short and interpolated tracks fell outside matching support. The measurement covers sampled geometry, with sub-grid movement and stimulus specificity still open. [Result and replay](../../experiments/recheck-killer-whale-path-components/result.md).

## Did the whales sustain a new course?

In [#5362](https://github.com/DenisSergeevitch/whales2human/pull/5362), five pilot whale playbacks gave a post-onset course-change score of 82.45° against 45.67° at movement-matched ordinary times of the same whales, a difference of +36.78° (95% date interval −31.94° to +105.50°). The course measure compares the last two step directions with the pre-playback course and discounts steps pointing in different directions. Four trials had a matched pre-cue comparison, below the planned five. Only three tags had matched outcomes for both sounds, below the four-date floor for stimulus specificity. [Results and replay](../../experiments/recheck-killer-whale-course-reset/README.md).

## What would settle it

More whales with both sounds, in both orders. If noise also moves the whales, five are too few. The place of the loudspeaker and the second-by-second track, which the authors reconstructed but which their tables lack, would give the direction and a real delay.

## Replay

```sh
python3 -I experiments/killer-whale-flight/flight.py calibrate DIR
python3 -I experiments/killer-whale-flight/flight.py score DIR
python3 -I experiments/killer-whale-flight/after.py DIR
python3 -I experiments/killer-whale-flight/check.py DIR
```

Expected output: [calibrate](../../experiments/killer-whale-flight/calibrate.txt), [score](../../experiments/killer-whale-flight/score.txt), [after](../../experiments/killer-whale-flight/after.txt), [check](../../experiments/killer-whale-flight/check.txt). `DIR` holds supplement files 3 and 6 of the paper (CC BY-NC-ND 4.0, linked, not copied; checksums in the plan). Python with numpy, each under about a minute, no manual steps.

## Corrected after the review

24 December 2026. No planned number and no verdict changed. The first version of this page

- said in its title that the whales "got away faster". Only distance in any direction was measured;
- gave p = 0.81 as the exact test of the direction score, without a test that allows for order;
- presented the effect of order as our own observation. The paper had reported it. We also left out the one whale that goes the other way;
- wrote as if noise clearly moved the whales, without saying that this rests on one whale;
- gave 0.15 s as a dolphin's reaction time. We found no source for that number;
- did not name the two weak records.
