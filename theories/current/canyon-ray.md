# T-2826 · What can a 100 m hydrophone line rule out?

[#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826) · @gulldan with OpenAI Codex · 25 December 2026 · [Evidence and replay](../../experiments/canyon-ray/README.md)

**The spacing of two pulses stayed exactly 1,797 samples on four hydrophones. That puts a strong limit on a surface echo. It still leaves both one and two emitters possible.** This is a selected example in one [Gulf recording](../../SOURCES.md#s1812g-gulf-receivers). We do not know that a whale made either sound.

[An earlier calculation](https://github.com/DenisSergeevitch/whales2human/pull/2812) put a second source a third of the way from a receiver towards a mirror image above the sea surface. Its pulse could arrive just when and from where a surface reflection would arrive. A more distant hydrophone was predicted to help in a particular geometry. Here the distant hydrophones are real. The [initial attempt](../../experiments/canyon-ray/README.md#how-the-example-was-found) to predict a reflection on them **failed**, 154 double matches against a median of 182 with the later prediction displaced in time. We then looked for strong counterexamples to that interpretation.

## Listen along the cable

The four nominal depths are 275, 250, 200 and 175 m. Each pulse reached the shallower hydrophones earlier by almost the same amount per metre. The table gives [measured sample numbers](../../experiments/canyon-ray/witness.txt) relative to the first peak on the deep receiver. One sample is 102.4 microseconds.

| Receiver above the deep one | First | Second | Difference |
|---|---:|---:|---:|
| 0 m | 0 | 1797 | 1797 |
| 25 m | −40 | 1757 | 1797 |
| 75 m | −119 | 1678 | 1797 |
| 100 m | −155 | 1642 | 1797 |

A reflection from the surface would ordinarily take a shorter detour to the upper receiver. A direct comparison of the intervals eliminates unknown emission time. We can also eliminate unknown range. [The inequality](../../experiments/canyon-ray/proof.md) allows imperfect geometry and separate errors at every mark. The statements below depend on **which errors we allow**. None of the error budgets is an observed instrument guarantee.

* **At ±5 ms per mark**, straight paths and constant sound speed, the timing rules out both a surface return and the one-third placement on the 75 and 100 m baselines in this example. It does so at both baselines in 19 of 669 selected pairs, falling to zero at ±10 ms. Selection favored similar intervals.
* **At that same ±5 ms, another placement works.** Let the cable tilt 25.8° from vertical. A source 19.52% of the way to the image fits all eight marks to 4.74 ms. The two sources are 82.7 m apart and there would be 180 ms available after hearing the first sound. This is an allowed extreme in a constructed example. We have no measurement of such a tilt or response.
* **At ±1 ms**, the 25 and 100 m measurements together exclude every position along that image ray that would reproduce the return at the deep receiver. A closer replacement would cause more curvature. One position has to fit both baselines. [The exact calculation](../../experiments/canyon-ray/curvature-plan.md) gives a sufficient exclusion through 1.401 ms. At 1.402 ms the bound stops deciding. This does not show a solution exists at 1.402 ms.

### What if sound bends?

[One further test](../../experiments/canyon-ray/layers-plan.md) allows horizontally layered water with sound speed nonincreasing with depth and at least 1400 m/s. The later ray to the upper receiver must go up to a flat surface and then down, without an extra turn. At ±5 ms a surface return would require at least **15.98 m of horizontal offset** across the nominal 100 m span. A nearly vertical cable with ≤10 m offset would exclude it. The actual offset is unknown. An unrestricted profile between 1400 and 1600 m/s defeats this particular bound even for a vertical line. We do not know the local path or profile on this date.

## Why this cannot count speakers

Put one source at 5 m depth, 940 m horizontally from the vertical cable. Emit twice, 184.006 ms apart. Now move only the second emission 10° around that cable at the same radius and depth. All distances to all receivers on the line stay exactly the same. The second source is 163.85 m from the first and could emit **74.77 ms after the first wave reached it** at 1500 m/s. Both constructions [fit the eight marks](../../experiments/canyon-ray/geometry.txt) within 0.503 ms after one shared time shift. Neither predicts all amplitudes or proves an animal responded.

This symmetry survives adding any number of hydrophones on the same line. Even one receiver off the line leaves a mirror symmetry about the plane containing the line and that receiver. The next test should include two receivers off the line in different planes through it, surveyed positions, calibrated time errors and independent evidence of which source emitted. The decisive observation would be disagreement at those extra receivers, with known-source controls to measure how often the wrong pulse is paired. No current caller or listener label is revised here.
