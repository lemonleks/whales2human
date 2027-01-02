# T-2802 · Winter and April click detections at Gulf recorders

2026-12-29 · @SeiOkami with Codex · Frozen before the new contrasts · Exploratory reuse.

## Question

How much of the January–February to April change in twilight detections survives equal sampling and matching the measured background level? A noise explanation predicts attenuation within comparable noise bins. A seasonal change in the acoustic record predicts a material residual in the same direction in both years. The response is three or more peaks labelled `sperm` by the published detector during a snippet. The sender class is presumed echolocating sperm whales. Individual, listener and response to another whale are unobserved. This is a retrospective contrast of detections at the scheduled snippets. The season label is available before each snippet. The closest study, [T-2802](../twilight/README.md), compared dawn with flanks on these same recordings. Its aggregate comparisons were public before this plan.

## Inputs and eligibility

Read the following exports from Git commit `17a427defdd6b1d084c02b253203027dbef7eb91`, paths under `experiments/twilight/pieces/`, and verify these Git blob IDs.

| File | Blob |
| --- | --- |
| dep02_s1.csv | `013324691caaf2e826c33ae5d470e36985f3fcc7` |
| dep02_s3.csv | `83ffd5e7d92008293ad18a3fe368a0affbc44480` |
| dep02_s9_2.csv | `9fc6acf20189d05eb1e535e2ccf73e97da53f517` |
| dep04_s3.csv | `58a52a92dc6982f4d06494bd43940c86a54f8a39` |
| s6-near/dep04_s6.csv | `a6cf58c74f5835b1a6610dedda696ae5a0b7eb0f` |

Reuse T-2802 plans 3, 5, 7 and 9 and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell, WHOI and NOAA NCEI archive terms. Publish original analysis and counts. The three dep02 files contribute 2019 and the two dep04 files contribute 2020. Keep January and February inclusive versus April inclusive within each deployment. Skip dep04 S9 altogether, including its known repeated recordings. Use the corrected S6 close-side export. Nominal offsets at S3 may differ from actual sunrise by up to 1.6 minutes.

Compare complete UTC dates within each deployment, with exactly one row at each offset in hours: −2.10, −1.50, −0.60, −0.45, −0.30, −0.15, +0.75, +1.35. Require finite `noise`, an integer nonnegative `sperm` count and `sec` from 4 through 12 inclusive on all eight rows. Abstain on any incomplete or ambiguous date. Dates shared across deployments belong to one UTC calendar group.

## Comparison and stopping rule

Compute April minus winter detection share per deployment and slot, then take the equal mean of slots within deployment, and deployments within year. Average years equally. Report full eligible shares and counts. For the standardization, within each deployment and slot bin `noise` as floor(dB/3). Require at least five dates per phase in each retained bin and use the lesser phase count as weight for both phases. Report unadjusted rates on the retained rows as well, using the bin counts of each phase within each slot. Use the same equal averaging above for all three contrasts. Require ten complete dates per phase in each deployment, a retained bin for every slot, and retained rows covering at least 60% of each phase in each year. Sparse bins contribute no matches. Report their excluded counts. Otherwise the matched contrast is inconclusive.

The threshold for a material residual is 5 percentage points in both yearly differences, with the same sign. For attenuation, require at least 5 points in the same direction on the overlap rows before standardizing in both years and at most 2.5 points in magnitude after standardizing in both years. Other results are inconclusive. Recompute after jointly dropping each UTC calendar month-year across recorders when both phases remain and show the range on the supported runs, including unsupported counts. As sensitivity checks, rerun at five clicks and with one-second duration bins (floor(seconds)) added to the noise strata, using the same support gates. A supported month omission or five-click run that changes the main verdict marks it unstable. Coverage-only sensitivity failures stay unresolved.

Replay with `python -I experiments/gulf-twilight-season/score.py` and a separate `check.py` using exact rational arithmetic. Give round-trip counts by deployment and phase. These are selected twilight snippets with an unvalidated detector in this seasonal use. Range, source levels, group size, calling and propagation can change detected shares. Occupancy requires independent coverage of whale presence across seasons.
