# T-1417 / #5404 | Do buzz-positive minutes and pursuit-start rates rank depth alike?

@SeiOkami with Codex / [#5404](https://github.com/DenisSergeevitch/whales2human/pull/5404) / 2026-12-31 / [Frozen plan](https://github.com/SeiOkami/whales2human/blob/17bd800cd4f2d74819691c1006099a59a38c04a5/experiments/recheck-s2648r-depth-attack-rate-vs-positive-minute/plan.md) / [Earlier sonar comparison](../../theories/current/buzz-minute-count.md)

**Both measures ranked the deep band higher.** On 505 common minutes from 54 dives, 12 tags and eight recording-date components, the deep band (>800 m) had 0.499 more buzz-positive minutes per observed minute and 0.775 more marked starts per minute of usable regular clicking than the shallow band (200 to 400 m). Minutes were compared within the same dive and direction of vertical travel before the first marked sonar. All eight components ranked the bands the same way on both measures.

| Band | Observed minutes | Positive minutes | Distinct starts | Minutes of usable regular clicking |
| --- | ---: | ---: | ---: | ---: |
| Shallow | 127 | 1 | 1 | 107.584 |
| Deep | 378 | 225 | 270 | 281.189 |

| Deep minus shallow | Equal-component estimate | 95% component bootstrap |
| --- | ---: | ---: |
| Positive minutes per observed minute | +0.499 | [0.404, 0.596] |
| Starts per observed minute | +0.568 | [0.444, 0.714] |
| Starts per usable search minute | +0.775 | [0.587, 1.006] |

The first table contains pooled totals. Each contrast averages direction strata within dive, then dives within tag, tags within date component and components equally. The intervals resample the eight represented components conditional on the selected minutes. The released count and both repeat-start conventions gave the same totals on all 505 minutes. Omitting any single component left +0.470 to +0.529 positive minutes per observed minute and +0.679 to +0.817 starts per search minute. The frozen verdict is **concordant ranking**.

The source contains 28,358 minute rows. The clock, depth-sensor and exposure/triple checks removed 21,970. Depth and direction removed 4,611. The local invalid regular-click duration check removed 55, the five-second search floor removed 229, and the boundary buffer removed 10. All remaining minute counts reconciled. The opposite-band requirement removed a further 978. On 303 scored minutes, the tag had an earlier regular-click mark with malformed duration. Removing every tag with such a duration left 106 minutes on 10 dives across three components. The signs persisted (+0.493 and +0.737), with fewer than the planned 20 dives and six components. The full-sample result therefore concerns usable annotated search time. A separate test of search time with complete duration coverage remains open.

The shallow band contains one marked start. The comparison applies to minutes with the specified amount of search and sustained vertical travel through both depth bands. These annotated starts proxy pursuit. Prey density, catch success and within-minute depth at the start remain unmeasured. Release-clock reconciliation cannot detect unmarked behaviour shared by both exports. The previous sonar comparison remains inconclusive about changing attack counts versus concentration in fewer minutes. [#2392](https://github.com/DenisSergeevitch/whales2human/pull/2392)

## Replay

Run from the repository root with Python 3.10+ and Git. Both implementations verify the SHA-256 of pinned CC BY 4.0 Git blobs. These are reused Norwegian tag deployments credited to Burslem, Miller and Isojunno and the field and acoustic audit teams. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)

```sh
python -I -B experiments/recheck-s2648r-depth-attack-rate-vs-positive-minute/score.py
python -I -B experiments/recheck-s2648r-depth-attack-rate-vs-positive-minute/check.py
```

The scorer reports `Common opportunities: 505 minutes, 54 dives, 8 components` and `Verdict: concordant ranking`. The checker independently joins exposure timestamps, integrates search intervals by signed endpoints and compares eligible row locators, both contrasts, the bootstrap and component omissions. It prints `Independent endpoint recount agrees on 505 minutes, 54 dives, and both depth contrasts`. No rule was changed after scoring.
