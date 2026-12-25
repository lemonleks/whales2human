# T-2812 · Can four hydrophones tell a surface reflection from a second emitter?

[#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812) · @gulldan with OpenAI Codex · 25 December 2026 · [Plans and replay](../../experiments/hidden-hydrophone/README.md)

**On this compact array, a successful timing prediction can fit both explanations.** In a constructed example a submerged source moves and emits 180 times, each time 167.4 ms after the first sound reaches it. No arrival difference on the four receivers changes by even 0.0014 sample compared with a surface return. A receiver 100 m to the side separates the two predictions by at least 52 samples. The fifth receiver is an experimental design calculation. The real lander has four.

## What the fourth hydrophone tells us

[An earlier study](echo-image-constraint.md) found that 244 of 264 candidate repeats share a bearing. We asked what happens to **elevation**. On a nominal right-angle lander, a pulse reflected at the surface should arrive more steeply, from the same bearing. Another pulse from a source that hardly moved should arrive at nearly the same angle. We used three hydrophones to pair pulses. After the early pulse on the mast we could use the two changes on the horizontal arms to choose which vertical change to expect. We then read the late mast mark. The prediction concerns a channel of a recorded sound, after its other channels have arrived.

On [63 previously studied days](../../experiments/hidden-hydrophone/dates.csv), 47,911 pairs gave 15,749 choices, of which 14,875 could be measured. On **20 of 22** days with at least 20 measurable choices of each kind the test passed. The selected forecast was closer than its rival 14,574 times. Yet a rule using only how far the horizontal delays changed **after the same selection** scored 14,499. In a separate test without that selection the change computed from the late angle alone beat the mirror in average error. Reversing the pressure sign failed to match an individual pulse to its supposed return reliably. [Failures, controls, date uncertainty and overlap](../../experiments/hidden-hydrophone/README.md#what-survived).

We have no independent label making a particular impulse a sperm whale, no verified emitter or recipient, and no movement outcome. These are selected marks on [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings. Even perfect discrimination against an unchanged direction would leave open the following alternative.

## Put a source between the surface and the recorder

Assume straight rays, constant speed c, a flat sea surface, and a stationary array. The corner O has depth H. At time t the emitter A at depth 0 < z ≤ H makes a sound. Mirror A above the surface to I, and put R = |I−O|. The reflected sound reaches O at t + R/c.

Place B a third of the way from O toward I. At time t′ have it emit.

    B(t′) = O + (I(t) − O)/3
    t′ = t + 2R(t)/(3c)

B is underwater at depth (2H−z)/3, between H/3 and 2H/3. Its sound reaches O at **exactly the same time**, from the same bearing and elevation. This is a competing source of the selected arrival. A reflection could coexist with it.

**What about other receivers?** For any receiver offset p from O with |p| ≤ b, put e = (I−O)/R, x = p·e, w² = |p|²−x². The additional distance relative to O for a source at range s along e is

    F(s) = sqrt((s−x)² + w²) − s
         = −x + w² / (sqrt((s−x)² + w²) + s−x).

For R/3 > b the correction to −x is nonnegative and decreases with s. So every receiver's change in relative arrival time is in the **same** interval

    0 ≤ [F(R/3) − F(R)] / c ≤ b² / [2c (R/3 − b)].

Taking differences between any two receivers costs at most that width. R ≥ H. With H ≥ 740 m, c ≥ 1,450 m/s and b ≤ 0.65 m, even the upper bound is below **0.00948 sample at 16 kHz**. In [100,000 numerical checks](../../experiments/hidden-hydrophone/alternative.txt) the largest discrepancy was 0.00618. This is an upper bound under those engineering assumptions, not a resolution limit. Precise enough measurements at short spacing could in principle see the curvature.

**Can B move and respond in time?** Give A a continuous trajectory at speed at most V < c. As |dR/dt| ≤ V, the emission times t′ stay in order, and B has speed at most V/(3−2V/c), below 5.04 m/s for V=15 and c≥1,450 m/s. Extend the track into the past. At t′ the first wavefront has travelled 2R/3. Since

    (2R/3)² − |A(t)−B(t′)|² = |I(t)−B(t′)|² − |A(t)−B(t′)|²
                             = 4z (2H−z)/3 > 0,

the wavefront has already passed B. A continuous subsonic B intersects it between t and t′, possibly at t in the degenerate case of initial coincidence. A positive processing interval is available. This kinematic possibility requires no claim about an animal's actual reaction time.

## A fixed interval on a whole track

In the [worked example](../../experiments/hidden-hydrophone/alternative-plan.md), A swims a circle of radius 1,600 m at 3 m/s and depth 320 m. O is below its centre at 868 m. B swims a circle of radius 533⅓ m at 1 m/s and depth 472 m. By rotational symmetry their geometry at emission and interception repeats. With c=1,500 m/s, the return interval at O is 201.053 ms, and a pulse from B emitted 885.699 ms after emission by A gives the same arrival. Solving for the moving interception on each click gives the **same 167.404 ms** between reception by B and emission by B. The array arms are 0.5 m. A fifth hydrophone 100 m along the y axis at the same depth sees a difference of at least 3.25 ms for this arc.

## How large is the ambiguity on the actual fitted angles?

Of the 5,126 measurable choices favoring a mirror before opening the late mast measurement, 4,996 had nonnegative early elevation. Keep only these so the reconstructed source is no deeper than O. With the observed gap and early sine, fit A separately for each pair under the flat mirror model. Use spherical distances for both explanations. All 4,996 alternative positions are at least 50 m from A. Across all receiver pairs the largest difference between predicted times is **0.002394 sample**. The two spherical predictions beat unchanged direction on the same 4,950 of 4,996 marks. [Per-file counts](../../experiments/hidden-hydrophone/alternative.csv) · [Calculation](../../experiments/hidden-hydrophone/alternative.py).

This last exercise keeps the original choices. It fits points separately and does not find a continuous second track in these data. The moving example is synthetic. Neither comparison predicts all amplitudes, resolves an overlapping return, establishes which wave would dominate a detector, or measures the probability of two whales coordinating this closely. A prior favoring one explanation might be strong. The point is that the high score on these arrival times does not establish that prior.

## The next measurement

Freeze two path predictions using a compact array. On the same transmissions, withhold the time **relative to the corner on another synchronized receiver well off the arrival axis**. Record timing uncertainty, sound-speed profile, surveyed sensor positions and direct emission times independently. First measure recovery and false matches with a documented single source and with known, distinct emitters. A source at the constructed position and a surface image should then disagree by more than the combined timing errors on favorable bearings. A receiver on the arrival axis might not help at all. The 100 m spacing above is an example, not a general design threshold.

[Literature and method credits](../../SOURCES.md#s2812p-arrival-time-and-surface-reflection-methods). Relative direct and reflected times have long been used for tracking. See [Thode (2004)](https://doi.org/10.1121/1.1758972), [Nosal & Frazer (2006)](https://doi.org/10.1016/j.apacoust.2006.05.005) and [Gebbie et al. (2014)](https://doi.org/10.1121/1.4881917). This is a check of a specific inference on one array geometry. [Related work on a fixed reply](https://github.com/DenisSergeevitch/whales2human/pull/2795) uses different recordings and restricts the sources to two tag wearers.
