# Can the last completed file stand in for the other tracks?

31 December 2026, @antonakulov with OpenAI Codex, follow-up to T-4784.
Exploratory audit on spent recordings. No new listener or progress claim.

## Contrast and scope

On exactly [T-4784's](../../discoveries/depth-from-clicks.md) Blake Escarpment
encounters, can current companion depths still save 5% of squared error
against the same predictor fed one earlier file's track depths?
[Shared hour](../../discoveries/shared-hour.md) and
[T-4486](../../theories/current/depth-companion-hour.md) suggest that much
of the gain might persist on a different array and without a current depth
from any track. I expect the current advantage to shrink below 5%.
A persistent feeding layer, recurring animals (even B itself), tracking
and shared propagation errors compete with moment-specific information.
The test asks about substitution, not the conditional effect of adding
both features. H and every substitute still use current company to
select cases and to count companions.

Already seen before freezing this plan were published scores (23.65%
against H, 338 earlier-only shifts), related findings, schemas, example
records, file schedules and a rough coverage expectation near 98%.
No lag score inspected. Local records only, no claim to an unused split.
[Listener guide](../../theories/current/listener-summary.md). Neither a
caller nor a recipient is identified. No sound arrival or response test.

## Reproduce before substituting

Use the [original plan and its exact issue dates](../depth-from-clicks/plan.md)
and [implementation](../depth-from-clicks/score.py). All BLE files in the
tables, UTC start through 2018 for fitting (501, 508, 384), 2019–20 for
evaluation (384, 705). Keep each file intact across midnight. Within each
split, join consecutive UTC issue dates across recorders before dropping
missing targets. Keep these block labels even for subsets and across
missing dates in a subset. All simultaneous views stay together. The
same animals may recur across files and blocks.

- Use T-2986's echo-screened, deduplicated local track IDs within one
  recorder and file only. Require fit >=70 and day kind other than
  "other" (blank allowed), steady >=60 and 0.5 <= uneven <10.
- At t = 60(m+1) seconds after start, zero-based m >=1, t+60 <= listed
  seconds, require first centre +150 <= t for B and all its companions.
  Valid means >=15 clicks with interval, loud, bearing and height present.
  B needs valid m-1 and m. Take every other valid m with depth and angular
  separation >=15 degrees from B. For elevations h,j and bearing difference
  d, require sin(h)sin(j)+cos(h)cos(j)cos(d) <= cos(15 degrees).
  Require at least one. A is their unweighted mean depth. Issue even
  without y, B's depth in m+1. Score and fit only if that number exists.
- H takes both intervals, both counts and both levels for B, companion
  count and sine and cosine of UTC issue time in seconds times 2 pi/86400.
  P adds A alone. Reconstruct the two original fits once on all 1,115
  scored development rows. Equal file mass, equal rows within file.
  Minimize weighted MSE plus the sum of squared slopes on weighted
  population-standardized features (constant maps to zero, intercept free,
  [penalty 1](../depth-from-clicks/development.md)). No clipping.
  Require 2,034 training issues, 3,583 evaluation issues, 2,085 scores,
  334 files, 35 scored dates and 23 scored blocks, H/P RMSE rounding
  to 178.27/155.77 m, saving 23.65% and raw A slope 0.22459852 at
  displayed precision. Stop on disagreement.

## One older observation per focal file

For each focal file, choose the latest **eligible** donor file whose
start is 600 through 3600 seconds before its start and whose start plus
listed seconds is no later than the focal start. Both endpoints inclusive,
no rounding, same split, midnight allowed. Measure file age start to
start to follow the recording schedule. Also test a full gap below.
Use all listed files with the same fit and day screens, even if no
forecast was issued there. D is the unweighted mean of all nonempty
published track depths in the donor's whales table after the same steady
and uneven screens. One median per track, no minute validity, onset,
direction, companion or target requirement on this already completed
file. Skip empty donors, abstain if none qualify. Never join identities.
Report unmatched measured cases, issue coverage, unique donors and gaps.

P_prev = P + beta_P (D - A) on the same deployment.
P_cross uses only the opposite deployment of BLE2018-384 and BLE2019-705.
For cross matching alone subtract 51 seconds from 384 times following
[T-2986](../whale-minutes/check.py#L322-L336) and its
[clock comparison](../whale-minutes/two.txt). Never shift H, labels or
blocks. Arrays have separate hydrophones and tilts, roughly 281 m apart
by clicks, and may hear the same whales. Compare no bearings across them.

## One decision

Within each matched measured subset, reweight equally by focal recording,
then equally by row within it. Let h,p,l be MSE for H, P and the lag
substitute. Report their roots, savings 1-p/h and 1-l/h, fraction
(h-l)/(h-p) retained (undefined for zero denominator, never clip),
difference (l-p)/h in percentage points and **increment I = 1-p/l**.
Bootstrap the same way as T-4784. For each comparison restart CPython
Random(2331), draw 20,000 times with choices from chronological scored
blocks present, as many blocks as present with replacement. Pool complete
file losses with multiplicity, no refit. Take zero-based sorted indices
499 and 19499 for 95% limits on I and both savings. Also report the I
range deleting one block at a time and each block's result. One block
gives no interval or deletion range. Give the largest unweighted row help
and harm by lag loss minus current loss (break ties by ascending recorder,
file, m, integer B).

Only P against P_prev votes. Apply the parent's 5% hurdle to the new
comparator. With fewer than two scored blocks or undefined I the result
is INCONCLUSIVE. FAIL if I < 5%, even if positive. PASS if I >= 5%,
its lower endpoint is positive and every deletion gives positive I.
Otherwise INCONCLUSIVE. This is a forecast hurdle. Distinguish a point
miss from an upper endpoint below 5%. The original H comparison stands.
Cross is a descriptive control, especially fragile with few blocks.

## Secondary only

Report matched point scores for both arms separately by focal recorder,
on common support of both arms, with B loud >=20 dB at m, and for each
of these one-at-a-time variants. Do not use these to pick the decision.

- Repeat for start ages [10,30], (30,60] and (60,180] minutes. Also
  measure [10,60] minutes from donor end to focal start instead. Try
  cross matching with unadjusted stamps as a clock check.
- [Known faults](../../tools/known-faults.csv) include lander-hum.
  Drop any 384 file (donor or focal) whose half-open recorded span
  intersects UTC minute [52,53) of any hour on its own clock, then
  rematch. This deliberately discards whole files containing that minute.
- For lander-blake-two keep the printed 868 m baseline. Apply uniform
  depth shifts of -1 and +32 m separately to every 705 depth used
  (y, A, D), representing 867 and 900 m with vertical displacement
  held fixed. These are offset stresses only. The nearby 867 m report
  is for another position. Reconstructing echoes needs unavailable
  inputs. Use the table's corrected 501 orientation and changing 384
  tilt. No old ranges, speed errors, north or cross-run IDs. Track
  gates, day labels and array fits can use later sound. This is a
  retrospective table test, with detection and echo selection.
- Separately free only the raw D slope on matched measured development
  cases. Write P_prev = C + beta_P (D - mean_train_A), using the
  original file-weighted A mean, C = P - beta_P (A - mean_train_A).
  Fit through the origin to y-C versus D-mean_train_A with matched
  file weights, no penalty. Apply unchanged to evaluation matches,
  keeping C fixed. No tuning on later outcomes.

## Inputs and replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences with ADEON via NOAA
NCEI [2020](https://doi.org/10.25921/0ysj-0c90), archive terms apply.
[T-2986](../../tools/whale-minutes.md) by @lemonleks, tracking by @abarsegov.
Only track-derived day kind, no use of Martin and Miksis-Olds'
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
presence columns. No new audio. Both standard-library Python 3.11+
programs must verify this plan and these SHA-256 inputs at 0bb174534b,
then reproduce summary.txt byte for byte. From the root run
`python3 -I -B experiments/lagged-depth-layer/analyze.py` and repeat
with `recount.py`, independently reconstructing decisions and fits.

```text
9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308  experiments/whale-minutes/days.csv
5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e  experiments/whale-minutes/recorders.csv
e271a7b91bf7e43178fac221d545b9ebdf3e299eb40af7ef279419cce8c5d562  experiments/whale-minutes/minutes/BLE2017-501.csv.gz
26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377  experiments/whale-minutes/minutes/BLE2018-384.csv.gz
db63030e7626142b7cd56991885730403dd3489f09484ec1b463cae8ec1e37af  experiments/whale-minutes/minutes/BLE2018-508.csv.gz
339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367  experiments/whale-minutes/minutes/BLE2019-705.csv.gz
ca37da8e927a8fcaaabf2381826ab88ba423f7a8734eb6bc395ab9d1727870ba  experiments/whale-minutes/whales/BLE2017-501.csv.gz
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4  experiments/whale-minutes/whales/BLE2018-384.csv.gz
90c10e015e89ea0cf9e75825a10dff870635429542181ca4a3a0d66c3230f2b4  experiments/whale-minutes/whales/BLE2018-508.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e  experiments/whale-minutes/whales/BLE2019-705.csv.gz
e31a3860b1fd020433289dcb82b773e83ca926cd85b7fec1ecc375a425f49949  experiments/whale-minutes/recordings/BLE2017-501.csv.gz
ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  experiments/whale-minutes/recordings/BLE2018-384.csv.gz
74ac7bf7e8d43611ffc377dd409e904f3d1c1fd254fa5f58598e7584d653b518  experiments/whale-minutes/recordings/BLE2018-508.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  experiments/whale-minutes/recordings/BLE2019-705.csv.gz
c494063eb9c8f662b83f1d1d8aa1eec547777f323138bba6d0d05ea2b2b0adac  experiments/depth-from-clicks/inputs.sha256
fe63f39e6390fbee450f3bb1fc9084d532a8332904515a0ca7b8ee1db6b8b2e6  experiments/depth-from-clicks/score.py
```
