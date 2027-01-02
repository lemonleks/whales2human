# Does the order of two frequency peaks agree across receivers?

T-5493 · [#5493](https://github.com/DenisSergeevitch/whales2human/pull/5493) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/271f5fd052ebe0dee243b85e42202abfe83418e5/experiments/receiver-sign/plan.md) · [All counts and controls](../../experiments/receiver-sign/results.txt) · [Shared rhythm guide](shared-rhythm.md)

**Unresolved.** In one Norway recording, the order agreed in 150 of 297 comparisons (50.51%) on linked arrivals. Comparing different events within the same 29 s block gave 45.15%. The gain of **5.36 percentage points** fell short of the planned ten. This leaves room for a smaller difference.

## What did we compare?

[The earlier study on B](https://github.com/ivanbaluta/whales2human/blob/2f6dc0313f88b25566d2f452d20cb537570c6382/theories/failed/norway-offsets.md) found 43 earlier narrow peaks among 139 marks hit by both bands. Here we selected events anew, using the broadband histories from [#834](../../experiments/path-profile-audit.md#a-human-marked-exchange) before reading the two bands. No requirement to make either band's top 29. Only the last arrival of each history enters the primary score.

For each of four receivers we found the strongest local 49-sample energy window in each band within 2 ms of that receiver's own broadband peak. We compared the order of the 6-12 kHz and 3-20 kHz centers on B with the order on C, D and A. An earlier-earlier or later-later pair scores one. Ties contribute zero and stay in the denominator. None of the 792 centers hit a search boundary.

For comparison, keep B fixed and use the C/D/A group of **every other event in its block**, averaging those comparisons for each B before giving each B equal weight. This keeps the tendency for one sign to dominate within a block. A preference for later narrow peaks was common on all four channels.

| Receiver | Narrow earlier | Tied | Later | Agreement with B | Other events | Difference, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 26 | 13 | 60 | Reference | | |
| C | 31 | 9 | 59 | 57/99 (57.58%) | 46.08% | +11.49 |
| D | 38 | 7 | 54 | 45/99 (45.45%) | 40.14% | +5.32 |
| A | 25 | 10 | 64 | 48/99 (48.48%) | 49.23% | -0.74 |

C alone exceeded ten points. A went slightly the other way. We chose the average over all three in advance.

## Could we have linked the wrong events?

We used the [#87 alignment](close-lead.md#matching-the-recordings) of the S87M clip to the four S09 Top receivers on 19 December 2023. No extra offset between channels. We started with the task 1 human intervals on B and used the first 270 s for [#87's broadband peaks](../../experiments/close_lead.py), without its spectral cut. The second annotation task repeats part of the same clip and supplied no additional cases.

- Across 527 intervals, 467 distinct B peaks fell inside the expanded marks. Two intervals had multiple peaks. Of the 467 peaks, 463 mapped one-to-one to an interval.
- Repeated B/C/D delays and regular gaps gave 121 unique four-peak histories, reproducing #834. Eleven further endpoints had competing histories. We used the histories before #834 paired trains to test shape.
- A unique fourth-receiver alignment within the delay bounds remained for 112. Of these, 102 ended in the scoring period on B. All 102 passed the single-mark check. Removing two endpoints with reused peaks and one with no other event in its block left **99 endpoints across seven blocks**.

We shifted the broadband detections before rebuilding the histories. Each row uses all 20 circular shifts from -10 to -1 and +1 to +10 seconds relative to B.

| Shifted receivers | Mean retained | Maximum retained |
| --- | ---: | ---: |
| C | 4.10 | 9 |
| D | 6.05 | 12 |
| A | 3.15 | 9 |
| C, D and A together | 0 | 0 |

The unshifted count passed the planned minimum of 20 in three blocks, beat every shifted count and exceeded five times each mean. Shifts test accidental alignment on the observed trains. They cannot estimate the true fraction of false links. A coherent echo or another source might survive the screen. The linking detector uses the same audio and overlaps the measurement bands. It never uses the order being scored. Pairwise delay bounds cannot prove a common physical click, as [#834's travel-time checks](../../experiments/path-profile-audit.md#can-four-arrival-times-come-from-one-point) illustrate.

## How stable was the comparison?

The final two blocks supplied 63 of 99 endpoints. The block at 208 s gave -1.93 pp on 24 events. The block at 121 s gave +33.33 pp on just six. Dropping one contributing block at a time left gains between +3.55 and +7.69 pp. Counting one tick in either direction as a tie gave +7.46 pp.

Histories can reuse earlier peaks. Greedily retaining disjoint histories in time order excluded 60 events, leaving 39. Agreement rose to 53.85% against 41.99% (+11.85 pp). This subset changes both the events and the comparison pool. It cannot replace the primary result or show that reuse caused the difference.

These are related observations on one recording. There is no population interval, assured direct path, caller identification or listener outcome. A closer control would compare the linked endpoint with the preceding arrival from its own history. A stable path could give similar agreement on both even if individual events carry little timing information.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. Use the [#87 hashes](../../experiments/close-lead.sha256), Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and soundfile 0.13.1 (libsndfile 1.2.2). Set `D` to an empty directory outside git. From this checkout run

```sh
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$url/$f/content" -o "$D/$f" || exit 1
done
python3 -I experiments/receiver-sign/test_receiver_links.py
python3 -I experiments/receiver-sign/test_receiver_sign.py
python3 -I experiments/receiver-sign/receiver_sign.py "$D"
```

Expect six link tests, seven order tests and [these results](../../experiments/receiver-sign/results.txt) ending in `Linked order advantage unresolved`. The [link step](https://github.com/ivanbaluta/whales2human/blob/a624ede4150f7af11d997ca16212eb1c4875da33/experiments/receiver-sign/links.py) runs before the [order step](https://github.com/ivanbaluta/whales2human/blob/956e182542e02b17a4c312e3b242a56d54adecee/experiments/receiver-sign/receiver_sign.py). Given the same broadband detections, a separate implementation recovered the exact 99 histories and all 80 shifted counts. Given those histories, an independent measurement on the WAV agreed on all 792 centers, signs, disjoint selections and 20 sets of scores. No change to the plan after scoring.
