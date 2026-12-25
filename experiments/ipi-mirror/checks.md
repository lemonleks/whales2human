# Independent arithmetic and corrections

The frozen plan is commit `a68a77d690ef20046033f3f98e2773d144746381`. A separate agent wrote `check.py` from that plan and the pinned CSV without reading or importing `score.py`. It first saved its implementation and results outside the repository, then supplied the same implementation for this replay. This is independent arithmetic on shared encounters, not biological replication.

## Final agreement

| Quantity | Primary | Independent |
| --- | ---: | ---: |
| Development sequences / dates | 30 / 2 | 30 / 2 |
| Raw I | −0.000341070176395 | −0.000341070176395 |
| Delta | +0.000626491408665 | +0.000626491408665 |
| Delta positive / ties / negative | 5 / 20 / 5 | 5 / 20 / 5 |
| Support tail | 2/4 = .50 | 2/4 = .50 |
| Development funnel: triples, overlap/horizon, dual-credit, decoys, scored | 314, 238, 1, 45, 30 | 314, 238, 1, 45, 30 |
| Later funnel: triples, overlap/horizon, dual-credit, decoys, scored | 70, 36, 2, 32, 0 | 70, 36, 2, 32, 0 |
| ≥6-reading sequences, development / later | 0 / 0 | 0 / 0 |
| Verdict | INCONCLUSIVE_UNDERPOWERED | inconclusive/underpowered |

The largest positive and negative Delta locators also agree after accounting for the checker's zero-based data-row numbering; `score.py` uses CSV line numbers with the header as line 1.

## Corrections preserved

1. Before the first successful score, the primary parser normalized the source's Hebrew month spellings (`מרץ` = March, `מאי` = May) to the same ISO dates as their numeric variants. No outcome was visible when this was added.
2. The initial primary output retained `development-initial.json` and `later-initial.json`. Decimal logarithms left residuals below `1e-50` on mathematical ties. Canonicalizing `abs(Delta) < 1e-40` to zero changed the Delta tally to 5/20/5 and p from `.25` to `.50`; raw I, Delta to displayed precision and the underpowered verdict did not change.
3. The independent check initially compared ICI seconds against `2` instead of `0.002`, over-flagging double credits, and used the opposite one-sided support tail. Correcting these reproduced the primary funnel and p `.50`. Its final per-split screen reports 47/11 matching pairs and 90/19 flagged rows; the primary's 109 is a global count over both splits. Sequence exclusions are identical.
4. The independent checker reports nearest-rank percentiles and the 2% diagnostic as relative IPI ratios; the primary uses log separation. These descriptive conventions do not enter the verdict. The primary reports 9/30 near B1 and B2, the independent relative-ratio diagnostic 10/30.
5. The primary marks power unsupported once the 50-sequence/five-date structural gate fails. The independent checker ran its declared 2,000-replicate simulation: zero detections at null and at the useful effect, 974/2000 unsupported replicates and no numerical failures. Two dates cannot attain p ≤ .05. Neither result licenses a biological conclusion.

No threshold, endpoint, decoy window, tag choice or sequence rule was changed to obtain a preferred result. Later outcomes were opened once after development. The only later edit to the independent program was its command-line interface, accepting the DATA root specified by the frozen plan; scoring logic is unchanged.
