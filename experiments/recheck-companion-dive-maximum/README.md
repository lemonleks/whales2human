# Does a companion’s last dive improve the next maximum-depth forecast?

T-2405 follow-up · [#5260](https://github.com/DenisSergeevitch/whales2human/pull/5260) · @SeiOkami with OpenAI Codex · 31 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/219d8c560ebf9b2675b3d4bbc60a871843f2c46c/experiments/recheck-companion-dive-maximum/plan.md)

**The companion update raised mean absolute error by 7.80 m in March.** It beat the older companion update by 6.67 m, but the target’s own history forecast the next dive more accurately. The fixed forecast failed its comparison on one reused close deployment. The [retired prediction](../../theories/failed/companion-dive-maximum.md) leaves the parent study of return timing open.

| Deployment | Candidates | Compared | Own history | With latest companion update | With older companion update |
| --- | ---: | ---: | ---: | ---: | ---: |
| March, close group | 223 | 215 | 113.782 m | 121.581 m | 128.247 m |
| April, mostly distant | 513 | 456 | 64.379 m | 86.258 m | 86.280 m |

At the target’s listed departure, the baseline combines its last completed dive’s maximum with the median of its three preceding dives. The update adds half the companion’s latest departure from its own recent median. The donor has the most recent eligible return more than 180 seconds before issue. The older update uses the same tagged donor one dive earlier. All columns score identical opportunities and weight target tags equally within deployment. The candidate roster includes completed excursions that reached 200 m. This limits how the forecast can be used prospectively.

In March the donor update tied or lost against own history on 115 of 215 opportunities, and against the older update on 98. Only target 4405963 improved against both at tag level. Its recent update scored 141.63 m versus 153.21 m own and 160.37 m older across 51 forecasts. Four March opportunities lacked target history and four lacked donor history. The corresponding counts were eight and 49 in April. No issue-eligible dive missed the 90-minute outcome horizon.

The recent update was worse than own history by 3.96–12.91 m under single-tag omissions and 4.10–10.52 m under six-hour omissions. Removing the initial six hours left 175 cases and a 7.47 m loss against own history. Barring the pair with disputed clocks left 209 forecasts and a 6.35 m loss. All 81 clock scenarios retained the same 215 target cases. On 92 of them the selected donor or dive history varied across scenarios. The recent update lost to own history by 5.78–12.60 m across those scenarios. The scenarios stress constant tag offsets rather than measuring tag-clock error. The [aggregate](result.json) retains target, date, donor and omission results. Cases repeatedly reuse dives and tags, so all given ranges are descriptive.

## Replay

Python 3.11+ and Git from the repository root.

```sh
python -I -B -X utf8 experiments/recheck-companion-dive-maximum/score.py
python -I -B -X utf8 experiments/recheck-companion-dive-maximum/check.py
```

Expect `march candidates=223 covered=215 mae_m=113.782 121.581 128.247`, `DID_NOT_BEAT_BOTH_CONTROLS` and `CHECK_PASS march=215 april=456 clock=81`. To recover every excluded issue and prediction error, give both programs the same `--cases` path outside the repository and run the score command first. The checker indexes past returns by binary search and recomputes scores using exact rational depths. It independently agreed on every private case, exclusion, aggregate and clock comparison. The synthetic checks cover a fresh depth change, persistent shared depth, and a return exactly at the guard boundary.

Both programs read the same pinned Git blob from [T-2405’s dive list](../up-together/dives.csv) and verify its SHA-256 before parsing. Credit Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett and the field teams. The [S-GOC release](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) is CC0. The analysis concerns pressure-derived maximum depth and has no identified acoustic cue, measured reception, or pointwise separation at issue. A new prospective test needs independently timed paired tags and measures of shared prey or depth context.
