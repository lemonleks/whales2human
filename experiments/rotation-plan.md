# T02 · Can a turning receiver explain both paths through B’s next pulse?

21 December 2026 · @GusevV1987 with Codex.
[PR 443](https://github.com/DenisSergeevitch/whales2human/pull/443)
shows that two fixed sources can appear to change together when
their receiver turns. Here we ask a different question. Can
**any** rotation up to a specified speed reproduce the recorded
delays on both paths, including B's next arrival?

This is an **exploratory geometry check** on previously scored
recordings. The first interval and two-gap timing scores, paths,
and many individual lags are known. We have tested our geometry
on invented sequences. We have not applied it to these recordings.

## The single test

At B4 plus 20 ms, use the earlier delay marks on A and B.
Afterwards condition on the measured time of B5 on the first
phone. Test its signed inter-phone delay against the range possible
for **two fixed incoming directions and a single turning baseline**.
This is a feasibility check conditional on detecting and assigning
B5. It cannot predict when the pulse will arrive, identify animals
or show that one heard the other.

Keep the previously scored primary paired cases, with no new lag,
time, or species selection. Count missing follow-up separately.
Keep one assignment of each path within each history. Across
cases allow different directions and receiver motions.

- **California** · All 21 original nonpilot files and all scored
  paired rows of [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279).
  [Detector, split and manifest](https://github.com/GusevV1987/whales2human/blob/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments/cc-pace-lock.md).
  Five A and four B marks plus B5 at 96 kHz. Expect 102 scored
  returns on four dates. NOAA SWFSC CCES, 2018, 9.1 m on the
  contributing drifts 4 and 17, one recorder. [S279A, S279R and
  S285A, file versions and terms](https://github.com/GusevV1987/whales2human/blob/719a25b225def51a97621d873544abd339d39185/SOURCES.md#s279a-california-current-audio).
  No filename in this sample is in the two panels of PR 443 at
  [its scored revision](https://github.com/vezmenov/whales2human/tree/72d655fa888bcc7a1985f002ab24241c609f9001/experiments).
  Dates and equipment overlap.
- **Mediterranean** · Separately use the 45 scored primary cases
  in the second 50 kHz WAV of [PR 421](https://github.com/DenisSergeevitch/whales2human/pull/421),
  including both path orders. Four A and four B marks plus B5.
  Here the original selection also requires B6. Never use B6 in
  the fit. One anonymous clip, 1.83 m, [Poupard et al., S2BM](https://github.com/GusevV1987/whales2human/blob/16ff264c37f7fa24bb3072af64a7e41631443e12/SOURCES.md#s2bm-bombyx).
  [Detector and versions](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/bombyx-plan.md).
  The two studies use different detectors. Never pool them.

## What would count against the explanation?

For each case use the channel 0 sample times exactly. The signed
lag is channel 1 minus channel 0. Allow each lag an independent
error of **25 µs**, a sensitivity scale informed by the
[second-band comparison in PR 443](https://github.com/vezmenov/whales2human/blob/72d655fa888bcc7a1985f002ab24241c609f9001/theories/current/shared-drift.md).
Use 1,500 m/s and the stated spacings. The two directions can
be anywhere in three dimensions. Assume far-field straight rays,
constant separation, synchronized channels, no differential
instrument delay beyond the error allowance, and one effective
axis at each pulse. These are model assumptions, not measurements.

Limit the axis speed to **1.26 degrees/s**. This includes the
maximum speed of a one-degree sine with a five-second period
(2π/5 degrees/s). Allow any initial angle, path and phase under
the cap. No limit on acceleration. This family includes much
more than the sine example. It is not a field limit on motion.

Count an **added contradiction** only if all three statements hold.

1. A and B before B5 fit jointly.
2. B alone, including B5, fits.
3. A and B through B5 provably do not fit jointly.

A single such case is sufficient to exclude this model on that
tuple only. If the history or B alone already fails, the other
path cannot receive credit for an added contradiction. Count
those failures separately, including their intersection. Demand a
checked feasible construction or an infeasibility certificate for
each decision. An unresolved numerical search is an abstention.
For the number of added contradictions give the lower count and
an upper count allowing every still-possible unresolved case.
Report by recording date, each omitted date and greedy disjoint
histories in forward and reverse B4 time order, with no reuse of
any channel 0 mark including B5 within a file. No frequency claim
about independent whales. An explicit fit is a rival explanation,
not evidence the receiver actually turned.

## Checks fixed before application

For each fixed direction s and each receiver axis u use unit
vectors. The lag equals (spacing / sound speed) times u·s.
Use one common matrix of inner products. Its diagonal is one
and it is positive semidefinite. Consecutive axes must have
inner product at least the cosine of the allowed turn, capped
at 180 degrees. A fit in higher dimension can be folded into
three dimensions by aligning all components perpendicular to
the span of the two sources. This preserves the lag predictions
and can only shorten the turns. Verify this step and both
certificate types on known cases before using field data.

Repeat at 0.63, 2.52, 5.04 and 10.08 degrees/s separately and
at 1.26 degrees/s with a 100 µs lag allowance. For any primary
added contradiction challenge the **full** exclusion once more
with 100 µs lag errors, a 2.52 degree/s cap, 200 µs extra turn
time on every step and a scale of 1,400 m/s divided by 10 m
in California or 1.83 m in the Mediterranean. Only exclusion can
be decisive under this extra-time relaxation. Show at least one
example from each available outcome. Recheck the results from
the recordings and independently check the geometry.

Changing propagation, a path switch, motion of a source, changing
phone separation and selection by the detector remain alternatives.
Even a contradiction cannot identify which of them occurred.
No field data, per-case ledgers or locations will be submitted.
