# A smaller displacement fails to favor the correct single name

[Plan](id-bandcopy-solo-plan.md) · [Code](id-bandcopy-solo.py) · [Support](id-bandcopy-solo-support.csv) · [Ranks and omissions](id-bandcopy-solo-ranking.csv)

In 30 disjoint comparisons holding the retained name and scene fixed, **the smaller displacement favored the correct trial 13 times and the wrong trial 17 times**. A younger position favored the correct trial 12 times. Giving each scene equal weight changes the ordering of these two scores, from 43.3% versus 40.0% by pair to 38.3% versus 44.2% by scene. These sparse comparisons provide no consistent evidence for rejecting wrong names using large displacement beyond elapsed time.

## What was held fixed

Rebuild the four [#3011](https://github.com/DenisSergeevitch/whales2human/pull/3011) scenes. All 471 eligible clicks and 275 with both recent histories reproduce by scene. For each of those 275, hide each candidate in turn. This gives one right and one wrong remaining name per query. Comparing those two trials directly would just repeat the nearest-name test. Instead compare a right trial on one query with a wrong trial on **another query for the same retained name**. For example, both trials refer to Ali's latest earlier eligible optical position in that scene. Measure squared distance from each click's stored acoustic position to that earlier position. The hidden competitor supplies no score. Naturally single histories never enter the comparison as queries.

No opposite-outcome pair had exactly equal age. The 10 ms limit admitted 587 links. Requiring distinct histories and targets within the pair left 569. Greedy selection by age discrepancy without reusing any selected target or retained history left 30 pairs on 60 unique targets (60/275). That uses 60/550 artificial trials, leaving 490 unpaired. The median absolute age discrepancy was 0.875 ms and the maximum 8.055 ms. Matching uses the release label for evaluation and pair construction. It cannot itself implement refusal.

| Scene | Pairs | Smaller displacement favored right | Younger history favored right |
|---|---:|---:|---:|
| 3 | 18 | 9 | 6 |
| 4 | 5 | 1 | 3 |
| 8 | 3 | 1 | 1 |
| 9 | 4 | 2 | 2 |

No ties occurred. Without scene 3, displacement wins 4/12 and recency 6/12. Displacement wins 5/13 for Ali and 8/17 for Daren. It wins 5/12 when the correct history is younger and 8/18 when it is older. No tuning or reversal of score direction was attempted. Exact-age conditioning remains unsupported, and one scene contributes 60% of the comparisons.

## Dependence of the labels

The [authors' dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) (SHA-256 `31a48e8dae7ef014235cf332838d78a0148a38f900e3eec57c8bbfde652cc183`, workflow steps 2, 4 and 5) distinguishes blind acoustic clustering from human assignment of names using acoustic localizations and video together. The latter produces final_ID. This creates a shared source of evidence with the displacement score. The documentation does not establish that the annotators used this particular last-position rule. [Optical coverage](../theories/current/mauritius-optical-coverage.md) is click-conditioned and [camera registration](optical-times/bearing.md) remains uncertain. The four scenes reuse one date, two named tracks and one encounter. Disjoint selected clicks do not make those observations independent. This test supplies neither emitter truth nor an operational false-acceptance rate.

## Replay

Credit Berkenbaum et al., Longitude 181, Un Océan De Vie and Label Bleu Productions for [S130](../SOURCES.md#s130-mauritius-sparring), Mauritius, 4 May 2023. Keep the external optical table outside Git. Only derived counts and summaries are distributed. The support table repeats scene totals for both retained names. Unique targets in the preselection columns can overlap between names.

`python3 -IB experiments/id-bandcopy-solo.py PATH_TO_LOCALIZATION_OPTICAL_DATASET_CSV`
