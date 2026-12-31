# Did pulse-spacing differences follow the path or the click sequence?

2026-12-30 · T-3412 · @SeiOkami with Codex · [#5179](https://github.com/DenisSergeevitch/whales2human/pull/5179) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/c85cf24d2e45a361010f4de9cd302426bc4ee966/experiments/recheck-dual-path-ipi-modes/plan.md)

**The published measurements did not distinguish the two explanations.** Of 61 tracks with four clear pulse-spacing readings, 51 agreed throughout at 0.15 ms. The remaining ten fit neither a persistent direct versus surface-reflected difference nor a change shared by both paths. The plan required at least ten tracks to resolve as one of those two patterns. Zero did.

The [parent finding](../../discoveries/dual-viewpoint-ipi.md) reports that the clearer of two disjoint direct–reflection comparisons agreed on 172 of 204 clear tracks. This audit keeps both paths from both the early and late halves of the track. A persistent path difference would produce agreement between each path's early and late readings. A shared time change would produce agreement between the two paths within each half. A third possible pattern agrees only along the crossed comparisons. Every classified pattern requires its two within-pair differences to be at most 0.15 ms and all four other differences to be larger. The earlier [held-half analysis](../failed/dual-viewpoint-path-offset.md), [#4842](https://github.com/DenisSergeevitch/whales2human/pull/4842), used the same 61 four-clear tracks to predict the size of the later offset from the earlier reading. This audit compares which pairs agree within a track.

| Ocean | Four clear / all tracks | All six comparisons agree | Persistent path | Shared time change | Crossed only | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Atlantic | 46 / 401 | 40 | 0 | 0 | 0 | 6 |
| Pacific | 15 / 160 | 11 | 0 | 0 | 0 | 4 |
| Combined | 61 / 561 | 51 | 0 | 0 | 0 | 10 |

Of 561 tracks, 90 had zero clear readings, 139 had one, 159 had two, and 112 had three. The signed path-minus-time contrast was 0 in 19 equally weighted ocean-weeks and after each week or deployment omission. The largest ocean-week contained 13 tracks (Atlantic 2012-W31). The largest deployment held 24 eligible tracks. The omissions describe sensitivity within this archive. The same whale may contribute several tracks.

## Frozen support gates

The result is **inconclusive**. A qualifying track fits either the persistent-path or shared-time pattern. No gate passed.

| Required by the plan | Observed | Outcome |
| --- | --- | --- |
| At least 10 qualifying tracks | 0 | Fail |
| At least 5 ocean-weeks with qualifying tracks | 0 of 19 scored ocean-weeks | Fail |
| At least 3 qualifying Atlantic tracks | 0 of 46 four-clear tracks | Fail |
| At least 3 qualifying Pacific tracks | 0 of 15 four-clear tracks | Fail |
| A common nonzero sign in the two oceans | Atlantic, Pacific and pooled contrasts all 0 | Fail |
| Pooled direction retained after each ocean-week deletion | 0 of 19 retain a nonzero sign. All contrasts 0. | Fail |
| Pooled direction retained after each ocean-deployment deletion | 0 of 8 retain a nonzero sign. All contrasts 0. | Fail |
| Favored count strictly greater than the crossed-diagonal count | Neither pattern favored. Path 0, time 0, crossed 0. | Fail |

## Diagonal and alternate-band checks

Among the 61 four-clear tracks, 57 agreed on the selected diagonal and 55 agreed on both diagonals. Two selected matches had a clear, disagreeing other diagonal. Of all 172 selected matches, 115 had no clear second diagonal. In the alternate band, both assessable unresolved tracks remained unresolved. Of 20 assessable primary concordances, 19 remained concordant and one became unresolved. The remaining eight unresolved and 31 concordant tracks lacked four clear alternate-band readings.

## Unresolved cases

The table gives the line number in the pinned export, counting the header as line 1. The bits mark agreement in this order: D1–E1, D1–D2, D1–E2, E1–D2, E1–E2, D2–E2. For example, lines 422 and 446 agree on the selected comparison while the other early-to-late cross-path comparison fails. Three of the four readings agree pairwise in each case. This gives an isolated reading, which the planned two-pair rules leave unresolved.

| Lines | Agreement bits |
| --- | --- |
| 53, 476 | 011111 |
| 123 | 011011 |
| 273 | 010000 |
| 313 | 011101 |
| 422, 424, 446, 475 | 000111 |
| 539 | 101111 |

## Scope and replay

The measurements come from [S3794T](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements), the pinned [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412) export from @rskvazh and Antigravity, and NOAA NCEI MBARC Onslow Bay, Point Sur and Southern California. Credit the field and archive teams listed in the ledger, including Hildebrand, Wiggins, Read, Baumann-Pickering and Frasier. For the biological context, see Bøttcher et al. on [within-whale variation](../../SOURCES.md#s785p-pulse-intervals-across-receivers) and Rhinelander and Dawson on [size and repeated measurements](../../SOURCES.md#s2547r-steady-pulse-intervals). These recordings and the 561-track export were also studied in [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794).

One hydrophone supplied both paths. Each reading pools clicks, pairing and path labels are inherited, and a single half can have a poor peak or mixed sources. The four-clear screen omits most of the candidate tracks, so the audit leaves open what causes measurements to disagree elsewhere. No tracked individual, length or listener outcome can be inferred. A next test would use synchronized receivers with independently localized whales, match the same emitted clicks across verified paths, and record blinded multipulse picks and unreadable cases.

From the repository root, use Python 3.11+ and Git with the pinned object locally available.

```sh
python -I -B experiments/recheck-dual-path-ipi-modes/score.py
python -I -B experiments/recheck-dual-path-ipi-modes/check.py
```

The first scorer was committed before outcomes. It prints every group deletion and support gate. The second reconstructs the classes with sorted integer lags and checks all 561 track assignments, 27 group deletions and eight gate outcomes. Run the scorer with `--cases` to recover every classification or abstention as JSON lines. After the first run, the report's UTC diagnostic was corrected to read ISO week from `block_utc` instead of the printed week. As in #4842, three rows differ and fall in development weeks. None have four clear readings. Group assignments and the frozen score were untouched by this diagnostic.
