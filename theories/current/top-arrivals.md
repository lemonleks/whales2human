# Can one source account for all four arrival times?

T-5498 · [#5498](https://github.com/DenisSergeevitch/whales2human/pull/5498) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/2f6dd9a9c6cdb08ca3c3d9182fec9bcf6a56b7b9/experiments/top-arrivals/plan.md) · [All counts](../../experiments/top-arrivals/results.txt) · [Shared rhythm guide](shared-rhythm.md)

**Unresolved.** On one Norwegian recording, 89 of 99 linked arrivals admit a source position and emission time within the stated allowances. Nine contradict the direct path model. One remains undecided. The linked events have a small advantage over substituted fourth arrivals, but removing one five-event block leaves the direction open.

## What does the fourth receiver add?

[The peak order comparison in #5493](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md) and [the preceding arrival control in #5494](https://github.com/ivanbaluta/whales2human/blob/fb3db50f5ca96bdc9f67218b24c87fa7e6bddef2/theories/current/prior-arrival.md) depend on repeated broadband delays. A regular train, a reflection or two unrelated peaks can pass that screen. Here we ask a narrower question. Can the four final peak times come from one point at one instant?

Keep B, C and D fixed. Replace A's delay from B with the A-B delay from each other event in the same 29 s block. Evaluate the position of A at the modified time. Keep ties. This preserves local delays, even when many are alike. A substituted time need not fall on a detected peak. These controls test how much information the final timing adds. They cannot estimate how many links are false.

| Cases | Total | Exact solution at 1469.1 m/s | Feasible with allowances | Excluded by pairs | Further exclusions | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Linked | 99 | 46 | 89 | 2 | 7 | 1 |
| Substituted | 2,284 | 483 | 2,112 | 34 | 101 | 37 |
| Disjoint histories | 39 | 15 | 33 | 1 | 4 | 1 |
| Their substitutions | 238 | 29 | 195 | 8 | 22 | 13 |

The exact solutions are included in the feasible column. There were no nominal double roots or singular cases. A missing nominal solution alone would reject 53 linked events, including 43 with an explicit feasible point after allowing error.

## How much can the undecided cases change the comparison?

Each B gets one vote. First average its substitutions, then average across B. The 2,284 substituted times are unevenly distributed, with 1,482 in the largest block alone. Pooling them would give that block far more influence than its 39 of 99 references.

| Selection | Linked, % | Substituted, % | Linked minus substituted, percentage points |
| --- | ---: | ---: | ---: |
| All 99 | 89.90 to 90.91 | 84.62 to 88.87 | +1.03 to +6.29 |
| 39 disjoint | 84.62 to 87.18 | 73.93 to 82.16 | +2.46 to +13.25 |
| Without the first block, 94 | 89.36 to 90.43 | 87.00 to 89.87 | -0.51 to +3.43 |

The lower endpoint counts only verified solutions. The upper endpoint allows every undecided case. For the smallest gain, subtract the **upper** control endpoint from the **lower** linked endpoint. These are deterministic bounds under the model. They give no sampling confidence level.

The plan required a positive lower gain overall, among disjoint histories and after each of seven block deletions. A nonpositive upper gain overall would have defeated the prediction. The first block had five feasible links against 40% to 70% feasible substitutions. Dropping it breaks the support rule. All six other deletions left a positive lower gain. In the largest block the two rates were identical at 38/39, even after replacing A. The 39 disjoint histories remove repeated peaks but still share a recording.

## What rules out a single point?

Allow one speed between 1450 and 1500 m/s, depth 1 to 600 m and horizontal offsets up to 25 km on either axis from the receiver centroid. Allow each receiver 2 m position error, 1 ms peak error and 1 microsecond clock error, combined as a range tolerance. These are scenarios. The [WhaleSonic guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md) reports buoy timing and positioning accuracy. Sensor offset, interpolation and which pulse the detector picked remain uncertain.

- **Positive example.** Use [#4923's two-root solver](../../experiments/s09-tdoa-branches/score.py) on a fixed grid of timing corrections and three speeds. At each proposed point, compute four intervals for the emission time from the **original** times and distances. Keep the point only if the intervals share a time no later than the first arrival. A grid miss leaves the question open.
- **Contradiction.** For receiver i and a weighted average of the other three, the distance to i can exceed their average distance by at most the distance from i to their weighted position. This follows from the triangle inequality and convexity. Subtract both time allowances from the measured delay, multiply by the slowest speed and allow both position errors. A remaining excess rules out every speed in the interval, even outside the search box. The [plan](https://github.com/ivanbaluta/whales2human/blob/2f6dd9a9c6cdb08ca3c3d9182fec9bcf6a56b7b9/experiments/top-arrivals/plan.md) specifies the 66 weight combinations per receiver. Putting all weight on one receiver gives the usual pair check.
- **Counterexample.** Put a receiver midway between two others 200 m apart. A peak there 30 ms later than at both ends can pass every pair check. Yet the midpoint distance cannot exceed the average of the endpoint distances. The [synthetic tests](../../experiments/top-arrivals/test_top_arrivals.py) include this case and a geometry with two valid points.

Nearest-second navigation gave 48 nominal solutions, 89 feasible, nine excluded and one undecided. Doubling both time and position allowances gave 95 feasible, two excluded and two undecided. The pair check alone then excluded none. Neither sensitivity changes the primary decision.

## Recording and limits

This reuses one encounter on 19 December 2023. [#87](close-lead.md#matching-the-recordings) aligned all four WAV channels to the Top hydrophones of the [S09 archive](https://doi.org/10.3929/ethz-b-000722140). We added its common 1325.14030 s offset only for navigation. We checked the 100 kHz audio and 1 Hz track starts and track times around the clip. We interpolated each receiver at its own arrival, retaining the supplied height without a second depth correction. The [#68 local tetrahedron](https://github.com/DenisSergeevitch/whales2human/pull/68) and [#1064 bottom recorder clocks](https://github.com/DenisSergeevitch/whales2human/pull/1064) concern different configurations. [#5274](../../experiments/recheck-s09-fourth-buoy-geometry/plan.md) tested fourth arrivals over moving tracks on other slices.

The [#834 broadband history rule](../../experiments/path-profile-audit.md#a-human-marked-exchange) starts from the same clip. Only task 1 on B supplies labels. The 527 intervals gave 467 distinct B peaks. Matching C and D yielded 121 unique histories and 11 ambiguous endpoints. A supported 112 histories. Ten fell outside the scoring blocks, two reused final peaks and one lacked a control. All 99 remaining histories entered the test. None of 80 wrong-time shifts retained more than 12. No band order entered the selection.

Four arrivals give only three independent time differences for three coordinates at fixed speed. Even an exact solution cannot identify an emitter or distinguish a direct arrival from an echo. The depth box does not enforce local bathymetry. The recording provides no independent encounter, identified caller or listener outcome. A next test could use adjacent hydrophones to check the chosen peaks without selecting alternatives for how well they fit the four Top times.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. Use the [#87 hashes](../../experiments/close-lead.sha256), Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, soundfile 0.13.1 (libsndfile 1.2.2), h5py 3.16.0 and curl. Set `D` to an empty directory outside git. From this checkout run

```sh
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$url/$f/content" -o "$D/$f" || exit 1
done
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5493/head
git archive --format=tar --output="$D/ref.tar" bbf7503e8396326605091be528f01817e91914d0 \
  experiments/receiver-sign experiments/close-lead.sha256 experiments/close_lead.py
tar -C "$D" -xf "$D/ref.tar"
python3 -I experiments/top-arrivals/test_top_arrivals.py
python3 -I experiments/top-arrivals/top_tracks.py "$D/tracks.f64"
python3 -I experiments/top-arrivals/top_arrivals.py "$D" "$D/experiments" "$D/tracks.f64"
```

The [extractor](https://github.com/ivanbaluta/whales2human/blob/87d3e9628e18943feb8bf7c9e4889fbd5c2dc66e/experiments/top-arrivals/top_tracks.py) reads public byte ranges of [this HDF5](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5) with [#87's reader](../../experiments/lead_download.py). Alternatively append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to the extraction command. The output file must be new. The checksum is for the decoded 6,139 by 12 position matrix, little-endian float64 in A,B,C,D xyz order. We verified that matrix and the timing metadata. We did not hash the full archive. Keep navigation and recordings outside git.

Expect six tests, track SHA-256 `6fee112205314e065d5f86b2ff7173e32a69a0b420a255d68660ca7573996d8b` and [these counts](../../experiments/top-arrivals/results.txt) ending in `Linked compatibility advantage unresolved`. The [scorer](https://github.com/ivanbaluta/whales2human/blob/87d3e9628e18943feb8bf7c9e4889fbd5c2dc66e/experiments/top-arrivals/top_arrivals.py) checks the input hashes and the digest of all 99 histories. A separate reconstruction checked every time and receiver position. An integer calculation checked the exclusions. A separate linear solve and direct range checks matched nominal counts and witness decisions on all 2,383 original and control cases plus both 99-case sensitivities. No scoring rule changed.
