# Independent arithmetic and corrections

The frozen plan is commit `f7a29eec46bf5875a7d3b9bcfe7bfc17b6233562`. A separate agent implemented `check.py` from that plan and the public worksheets/FLACs without reading or importing `score.py`. All 30 worksheets and 18 primary audio files passed the existing SHA-256 manifests. All 847 declared coda sizes matched the reconstructed ToA click counts. Independent arithmetic is not biological replication.

## Final agreement

| Quantity | Primary | Independent |
| --- | ---: | ---: |
| Development sequences / clips | 16 / 6 | 16 / 6 |
| Development raw I, dB | +2.904930077 | +2.904930085 |
| Development Delta, dB | +4.613965889 | +4.613965926 |
| Later sequences / clips | 14 / 4 | 14 / 4 |
| Later raw I, dB | +0.036579414 | +0.036579413 |
| Later Delta, dB | −0.015918009 | −0.015918009 |
| Overall raw I, dB | +1.470754745 | +1.470754749 |
| Overall Delta, dB | +2.299023940 | +2.299023958 |
| Delta positive / ties / negative | 1 / 28 / 1 | 1 / 28 / 1 |
| Dominant-effect clip deletion, equal-date dB | −0.007959005 | −0.007959005 |
| Verdict | INCONCLUSIVE | inconclusive |

The primary's earlier −0.007074671 deletion value used nine equal clip weights, contrary to the plan's equal-date rule. That was an aggregation error, not rounding. After correction both implementations give −0.007959005. Other small numerical differences follow sample-index rounding conventions and do not approach the 1 dB decision margin. Both implementations identify the same outlier locators: `sw140b_Coda_11` rows 29/31/33 at about +27.684 dB and `sw143a_Coda_3` rows 17/18/19 at about −0.318 dB.

## Duplicate checks and withdrawn sensitivity

- The first independent duplicate implementation compared absolute same-column ToA values and found no pairs. Correcting it to successive within-row click gaps found the primary's **9 pairs / 18 rows**: three between `sw140a_Coda_15` and `sw140b_Coda_19`, six between `sw140a_Coda_16` and `sw140b_Coda_21`. None supplied a scored B1/B2, so no primary sequence changes.
- The alternative-detection counts (964/2000 primary and 961/2000 independent) are **withdrawn**. Both added 1 dB to Delta rather than moving B2 1 dB toward A. This was not the planned intervention and cannot estimate sensitivity of the frozen score. No replacement frequency is claimed. The earlier null-count debugging history is retained only as implementation history, not as evidence about level matching.
- The first-peak sensitivity is descriptive and its eligibility convention differs. Primary rebuilds valid-peak sequences (13 development / 3 later, Delta +1.662 / 0). Independent retains primary triples and decoys (9 / 0, Delta +0.894 / undefined). Neither supports level matching and neither enters the verdict.
- `development-initial.json` preserves the initial primary output. A correction changed only negative intervening-row audit values to chronological counts; all scores and verdicts are unchanged.

No threshold, endpoint, decoy rule, clip choice or primary sequence was changed for a preferred result. The independent implementation's only publication adaptation is its DATA-root command-line interface and stdout output; scoring logic is unchanged.
