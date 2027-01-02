# Does an inverted return after 11 ms identify a second source?

@wargoblin with OpenAI Codex · exploratory replay · 1 January 2027 UTC

This is a retrospective check of a known result. We saw both recordings,
the delay windows, all fits and alternative settings before this commit.
The unit is **one selected minute on one date**, with 13 repeated
opportunities. No animal identity, recipient, behavior or response horizon.
See the [question guide](../../theories/current/shared-rhythm.md),
[T-5418](../../theories/current/paired-surface-lags.md) for a different
arrival assignment and [T-5438](../../theories/current/blake-fronts.md)
for overlapping arrivals. Here we test an isolated inverted copy and a
single continuous motion across the minute. Prior use of these recordings
provides no independent replication.

## Reconstruct the minute

Use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
at Blake Escarpment, 29 October 2019. University of New Hampshire and
JASCO Applied Sciences (2020), Jennifer Miksis-Olds and the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Files A then B, SHA-256

```text
b61145841925a3e16d2c56fa30e694ab137bae4fa00bb647bb8b45e75aa23691  AMAR384.20191029T220618Z.flac
fb035ff75fbf4b4346e4f155557e52b9e0e733a2df5b716497ffcd0a39b7e0d4  AMAR705.20191029T215958Z.flac
```

* Use native signed 24-bit values at 16 kHz, all four channels, zero-based
  frames. Take first differences (initial zero). At i sum squares over all
  channels and frames i−6 through i+5, zero padding. Divide by the median
  energy every eighth frame starting at each file second, including partial
  seconds. Take local energy maxima (middle rounded down on flat tops)
  at least 12 dB above that reference. In descending energy, earlier first
  on ties, suppress peaks less than 80 frames away. Retain those at least
  128 frames from edges. Chain consecutive peaks at most 640 frames apart
  and query the first in each chain. Require 848 frames on both sides.
* Scan both files. Use B heads b in [329,389) seconds for motion. Report
  independent A counts in [0,60) and equal-width reverse searches.
  At each head compare frames −32 through +31 with copies shifted by
  178 ± 8 whole frames on B and 190 ± 8 on A (negate centre for reverse).
  Centre differences per channel per patch. Choose the most negative
  normalized dot product after concatenating channels, earliest lag on
  ties. Require ≤ −0.65 overall, ≤ −0.50 on at least three channels at
  that lag, late energy ≥ 3 dB and no full-scale sample in either patch.
* For every B pass project its head to A via the earlier two-site fit
  b − 329×16000 − 4091.8701423245 − 0.0000225643×(b − 6840830).
  Choose the highest normalized energy within 32 frames of the nearest
  integer (first tie). No late information in this step. Report A failures
  and retain even weak minima for the conditional timing comparison.
  Refine each site's signed minimum within ±2 samples in steps of 1/16,
  interpolating the late differences with a not-a-knot cubic spline on
  [−256,256) relative to the integer late centre. Recenter per shift.
  Divide frames by 16 for ms. The grid does not measure uncertainty.
  Abort on checksum, coverage or event mismatch.

## What would refute compatibility?

Verify fixed numerical examples. The replay starts from the published
positions and velocities, not a search for a best fit. Use the
[SAR40CTD](../../SOURCES.md#sar40ctd-two-processed-ar40-profiles)
BLE cast, sensor one, [BLE profile method](../ble-profile/plan.md)
with Mackenzie speed at metre boundaries 0 through 868 instead of layer
centres. Linear speed between boundaries. B at (0,0,868), A at
(273.765878511, −30.458805562, 868) metres, positive depth down.
The previously fitted A minus B clock term is −156.432794771 ms.
These constants and the choice of minute already use this deployment.

1. For each B arrival time b/16000 − 509 s recover the early launch by
   subtracting B travel time. Check constant straight motion with speed
   ≤ 3 m/s. Integrate rays through the profile using their horizontal
   slowness. Require each path to reach the receiver within 2 mm in
   horizontal range and each early B time within 0.002 ms. Early rays can
   turn underwater. The same launch gives the second arrival by one
   reflection at depth zero. For the rival, two separate points emit
   simultaneously and each reaches both stations directly.
2. Compare predicted late minus early at each station to the refined
   spacings. Compare early travel time A minus B plus clock term to
   (a − b + 329×16000)/16 ms. Report median absolute errors, A hits at
   0.25 and 0.50 ms and early difference hits at 2 ms. Check the joint
   0.50 ms (both gaps) and 2 ms criterion for every event. One miss
   defeats full coverage. Also score the fixed A search centre 190/16 ms
   to show how much the lag window alone buys.
3. The surface trajectory used B early directions and B gaps for either
   all 13 or the first five in B time order. Test the latter on the
   remaining eight, conditional on their observed B heads. Predict A
   before consulting its late lag. The rival used both sites on all 13
   and has twice as many trajectory parameters. This is a timing
   counterexample only. Perfectly synchronized launches are a strong
   assumption. Neither model predicts polarity, waveform or detection.
   Other caps, directions, layers and lag windows were explored.
   No significance test, held date or claim of uniqueness.

If the same constraints admit both explanations, keep the source count
open. A future test would freeze timing windows without seeing the new
site and use synchronized sensors with independently known launches.
