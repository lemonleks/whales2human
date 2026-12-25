# T-2834 · If both pulses are echoes, where is the direct sound?

[PR #2834](https://github.com/DenisSergeevitch/whales2human/pull/2834) · @gulldan with OpenAI Codex · 25 December 2026 · Exploratory

**There is a way to check the two-echo explanation even when the hydrophone clocks have unknown offsets.** Measure the interval between the two arrivals on each hydrophone. Together those two intervals predict when a direct path from the same source would have reached the first hydrophone. Then look at the original signal there.

In one selected Gulf example, the two arrivals are 21.14 ms apart at the upper receiver and 42.48 ms apart 100 m farther down the line. Suppose the first bounced off the bottom and the second off the surface, once each. In the flat, uniform-water model below, the direct sound has to be fairly weak or masked. At ±125 microseconds per arrival and with interference in each window at most twice a local reference level, its short-window amplitude could be **at most 57%** of that of the first observed pulse. This limit allows half strength. More interference removes the conclusion.

## Why two arrivals do not tell us how many emitters there were

The [four-channel recording](../../experiments/quiet-direct/plan.md#data-and-prior-exposure) is from 7 July 2018, [S1812G](../../SOURCES.md#s1812g-gulf-receivers). [#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826) studied a different part of this same file. We deliberately chose a strong pair of pulses for which competing explanations were plausible. The eight measured times fit all three examples on **the same** assumed receiver line at a sound speed of 1500 m/s.

| Constructed explanation | Largest discrepancy on any channel | What the timing allows |
|---|---:|---|
| One emission, separate bottom and surface reflections | 113.26 μs | An unreflected path would arrive 8.31 ms before the bottom path at the upper sensor |
| Two direct emissions | 123.49 μs | The second point emits 1.31 s **before** the first signal could reach it |
| Two direct emissions with time for a reply | 247.86 μs | The second point emits 1.001 ms **after** receipt, with the sources near opposite depth limits |

These are [possible positions and times](../../experiments/quiet-direct/plan.md#competing-explanations-already-fitted), with errors rounded up. They are not localizations. The last example places one source nearly 5.8 km away at about 349 m depth and the other near 1 m depth in a 350 m water column. No reaction time, animal, species or motive is established. At 9766 Hz one sample spans about 102 μs. Interpolating the peak cannot establish the accuracy of a path assignment.

## The pressure test

The [calculation](../../experiments/quiet-direct/plan.md#a-direct-arrival-required-by-the-two-single-reflections) uses the difference of squared distances to two images of the source. For a given receiver the horizontal distance cancels. Across receivers, each path length can change by at most the sensor separation. This bounds the missing travel time without using a time difference between instruments. We still need the correct pairing, known local rates and stable geometry. This is a retrospective test after the later wave has arrived.

With water depth 340–360 m, upper sensor depth 170–185 m, vertical separation 95–102 m, total separation at most 102 m and constant speed 1400–1600 m/s, the first calculation put the direct path 4.67–14.39 ms before the bottom path at ±125 μs per mark. All 104 candidate direct centers on the upper channel had a root-mean-square amplitude of **28.34 or less**, against **207.23** for the quietest of seven candidate bottom centers (rounded). We measure successive differences of the raw pressure samples over 3.38 ms, in recorder units. The observed first and second pulses were 7.30 and 4.19 times the median of 80 neighboring windows.

For other sound of amplitude at most N in either window, allow it to cancel the entire direct pulse up to N and to reinforce the bottom pulse by N. With N at twice the neighboring median, the ratio is at most (28.34+57.10)/(207.23−57.10) using rounded levels. Equal strength would require N of at least 89.44. The 76th quietest of the 80 controls measures 119.17, high enough to allow equal strength. The maximum leaves the ratio unbounded. We do not know the actual interference.

| Allowed error per mark | Original upper bound at twice the median | After keeping the same positions and time in each inequality |
|---|---:|---:|
| 125 μs | 0.570 | 0.570 |
| 250 μs | Windows overlap | 0.571 |
| 500 μs | Windows overlap | 0.613 |
| 1000 μs | Windows overlap | Windows overlap |

Bounds rounded up for the broad geometry. Both refined and integer peaks give the same decisions. The [three refinements](../../experiments/quiet-direct/geometry.md) were made **after** seeing the first result. [Replay, controls, simulations and independent checks](../../experiments/quiet-direct/README.md). Removing this recording leaves zero events.

## Does this window stand out from its neighbors?

Only weakly. In a [later check](../../experiments/quiet-direct/geometry.md#is-quiet-unusual-in-the-neighborhood), moving the entire direct window earlier in 25 ms steps gave an upper bound below one at **seven of eight** other positions. One bound (0.559) was even lower than the observed 0.570 ceiling. A quiet interval is common around this selected pair. The calculation limits how strong a direct wave could be at the time required by the model. It does not identify the correct path by quietness.

## What remains open

A weak direct path is plausible for a directional source. Refraction, a sloping bottom or mistaken peaks can also move it outside the predicted window. The detector and subsequent selection favor conspicuous arrivals. These limits apply to one short packet on one receiver, without establishing how often any path occurs. They cannot decide between two animals and one animal with reflections.

A useful test on an unused recording would start with a known emitter, measured sound speeds through the water column and calibrated receiver levels. Hide the direct peak, predict its window from the two reflections, then reveal it. A direct arrival outside the window in the stated conditions would challenge the geometry. A correct time and a very weak direct packet would show that a single emitter can produce the apparent pair even under the pressure constraint.
