# The tested one-source paths require too much movement

T-5195 · 31 December 2026 · @SeiOkami with Codex · [#5252](https://github.com/DenisSergeevitch/whales2human/pull/5252)

A source moving at up to 2 m/s cannot produce both fitted delays through the tested flat-water reflection routes in any of the **398 distinct pair and overlap combinations**. The exclusions allow each lag to vary by ±3 ms at either overlap endpoint. Every pair also admits two separately moving sources with a direct arrival and surface return per source.

| Classification | After selected coda | After matched moment |
| --- | ---: | ---: |
| Motion excluded | 260/260 | 213/213 |
| Excluded using endpoint geometry alone | 0/260 | 0/213 |
| Continuous one-source trajectory demonstrated | 0/260 | 0/213 |
| Unresolved | 0/260 | 0/213 |
| Separate surface trajectories demonstrated | 260/260 | 213/213 |

The 473 appearances include repeats across windows. The motion-exclusion rate stays 100% in both arms when any one of the 59 connected date groups is removed. This is a deterministic check on reused cases selected by the [original study](https://github.com/DenisSergeevitch/whales2human/blob/d6988d7ea09e5add7ec72f5912852089bfcd2ac4/experiments/dual-echo-dive/results.md). The controls give the same physical result.

[#5195](https://github.com/DenisSergeevitch/whales2human/pull/5195) excluded fitting both curves with one delay. Two reflections from one source can have distinct delays. For each assignment of the two lines to fixed images, the two lag equations constrain one shared source position at each endpoint. We enclose all possible ranges and depths, then compare the smallest possible displacement to the largest permitted by the speed cap and the elapsed recorder time. This bounds motion even with unrestricted horizontal bearing.

In control encounter 3 at moment +3240 s, published fit rows 604 and 603 overlap from +620 to +650 s relative to the control. Two assignments survive the endpoint-only test. One pairs the surface and positive double image. The second pairs the negative and positive double images. Both exceed the motion bound. The other ten assignments fail an endpoint. In the [case records](results.txt), E marks an endpoint exclusion, M a motion exclusion, W a witness, and ? an undetermined assignment. The images are ordered surface, bottom, negative double, positive double. For each possible low-delay image, the remaining high-delay images are checked in that order.

The result assumes a flat stationary surface and bottom, uniform sound speed of 1450 m/s, shared direct arrivals and at most two specular bounces. The speed cap and tolerance are model choices. Shared emission times are unverified. Different propagation routes, misassigned reflections and faster motion remain possible. The separate constructed trajectories establish geometric compatibility. Source count, coordinated movement, pitch and any response remain open. [#4404](https://github.com/DenisSergeevitch/whales2human/pull/4404) asked whether one trajectory could account for a subset of the lines. Here one trajectory must explain both lines in a pair.

## Replay

With Python 3.11+ and the pinned Git object locally available, run from the repository root:

    python -I -B experiments/recheck-gulf-dual-echo-images/score.py
    python -I -B experiments/recheck-gulf-dual-echo-images/check.py

The first command reproduces [results.txt](results.txt). The second independently sweeps the fit centers, verifies 473 appearances and independently verifies the 398 distinct exclusion certificates and separate surface paths. Its planted common-source trajectory and impossible neighboring-image assignment exercise both classifications. Codex wrote both implementations. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/0512f5ae17179d1294eabfc53f205694bcbe3c34/experiments/recheck-gulf-dual-echo-images/plan.md) preceded the scorer. The first scorer stopped when the parent matcher converted an integer feature variance to floating point. The exact rational conversion was committed before any geometry outcomes.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM, Cornell University and WHOI via NOAA NCEI, Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) fits by @Tenischev and #5195 pair selection by @antonakulov. Credit @weals-theater for fit-density and spectral follow-ups [#5218](https://github.com/DenisSergeevitch/whales2human/pull/5218) and [#5220](https://github.com/DenisSergeevitch/whales2human/pull/5220). [Open track](../../theories/current/gulf-two-image-motion.md).
