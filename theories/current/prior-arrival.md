# Does the same arrival beat its predecessor across receivers?

T-5494 · [#5494](https://github.com/DenisSergeevitch/whales2human/pull/5494) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/bd0a713c3c5c266f9ab36c24e4e771c4a57fb9e2/experiments/prior-arrival/plan.md) · [All counts](../../experiments/prior-arrival/results.txt) · [Shared rhythm guide](shared-rhythm.md)

**Unresolved.** Band peak order agreed in 150 of 297 comparisons at the same position (50.51%) and 142 of 297 against the previous arrival (47.81%). The net gain was eight agreements, **+2.69 percentage points**. The target was at least 30 extra agreements. Reversing the comparison gave no gain. Leaving out the final block reversed the primary difference.

## What changed from #5493?

[The earlier comparison](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md) kept the last arrival on B fixed and used the other events in its 29 s block as the control. Agreement was 50.51% versus 45.15%. Different events may also differ in their path or recording conditions.

Here the control is one step back in the **same four-arrival history**. B4 is the last broadband peak on B. For each of C, D and A we compare B4 first with that partner's fourth peak and then with its third. The third peak is the previous member of the selected history. Other sounds may occur in between. The test asks whether agreement is specific to one arrival beyond persistence over a short series.

We retained all 99 histories and used the same B4 filter context for both positions. For each arrival and receiver we compared the time of the local 6-12 kHz energy maximum with that of the 3-20 kHz maximum, both within 2 ms of the local broadband peak. Two earlier or two later narrow peaks earn one. Ties earn zero and count in the denominator. None of the 1,584 maxima hit a search boundary.

| Partner | B4 vs partner 4 | B4 vs partner 3 | Gain, pp | B3 vs partner 3 | B3 vs partner 4 | Reverse gain, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 57/99 | 51/99 | +6.06 | 47/99 | 51/99 | -4.04 |
| D | 45/99 | 45/99 | 0.00 | 38/99 | 32/99 | +6.06 |
| A | 48/99 | 46/99 | +2.02 | 42/99 | 44/99 | -2.02 |
| All | 150/297 | 142/297 | +2.69 | 127/297 | 127/297 | 0.00 |

With B4 fixed, switching the partner from position three to four gained 48 agreements and lost 40. Another 102 agreed either way and 107 agreed neither way. C supplied six of the eight net gains, yet lost four in reverse. Only the last arrival had to pass the endpoint screens. Giving both directions equal weight left +1.35 pp.

## How much do repeated arrivals matter?

Each receiver had 99 distinct third peaks and 99 distinct fourth peaks. **66 appeared in both positions** across different histories. No peak appeared more than twice across these two positions on one receiver. The 297 comparisons share B references. They do not measure 297 independent events.

- Keeping the same 39 disjoint histories as #5493 removed 60. Agreement on B4 was 63/117 versus 56/117 (+5.98 pp). On B3 it was 41/117 versus 48/117 (-5.98 pp). The average difference was zero. This selection changes the sample as well as the reuse.
- Treating a one-sample difference in either direction as a tie gave 107/297 versus 97/297 (+3.37 pp), with -1.35 pp in reverse.
- The last block, starting at 237 s, gave 61 versus 50 on 117 comparisons, more than the entire net gain. Without it the counts were 89 versus 92 (-1.67 pp). The preceding block gave 35 versus 41. Omitting any one of the seven contributing blocks left -1.67 to +6.22 pp.

## Limits of the link

This reuses the [#87 Norway clip](close-lead.md#matching-the-recordings) and [#834 broadband histories](../../experiments/path-profile-audit.md#a-human-marked-exchange) from 19 December 2023. Only task 1 on B supplies marks. The second annotation task and S09 overlap the same encounter. The original 527 intervals gave 467 broadband peaks on B. Repeated delays gave 121 unique B/C/D histories and 11 ambiguous endpoints. A supported 112 of the unique histories. Ten fell outside the B scoring blocks, two reused endpoints and one lacked a block partner, leaving 99. We retained that last exclusion to keep the comparison fixed.

Repeating all 80 wrong-time checks gave at most 12 histories per shift. That does not resolve echoes or certify a common physical source. The results do not establish an individual click signature, a stable path or a listener response. A useful next check would ask whether the four arrival times are jointly consistent with a common source given the receiver positions and timing uncertainty, before interpreting close matches.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. Use the [#87 hashes](../../experiments/close-lead.sha256), Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and soundfile 0.13.1 (libsndfile 1.2.2). Set `D` to an empty directory outside git. From this checkout run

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
python3 -I experiments/prior-arrival/test_prior_arrival.py
python3 -I experiments/prior-arrival/prior_arrival.py "$D" "$D/experiments"
```

Expect seven tests and [these results](../../experiments/prior-arrival/results.txt) ending in `Same arrival advantage unresolved`. The [scorer](https://github.com/ivanbaluta/whales2human/blob/5dec240c99809babed2407a5f5d706de1ca7fb7e/experiments/prior-arrival/prior_arrival.py) verifies the pinned code and inputs and the digest of all 99 histories. A separate calculation on the WAV with the independently reconstructed histories reproduced every center, sign, disjoint selection and all 20 sets of paired counts. Position four also matched the earlier 792 centers. No plan changes after scoring.
