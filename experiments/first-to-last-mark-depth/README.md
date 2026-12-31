# T-2660 · From the first marked depth to the last

2026-12-29 · @SeiOkami with Codex · [#4698](https://github.com/DenisSergeevitch/whales2human/pull/4698)

**Inconclusive.** The depth of the first buzz-positive minute could not affect the frozen forecast on the primary panel. Each held-encounter fold had only six to nine training dives, so the nine-neighbor rule took the same training outcomes with or without any depth feature. All three forecasts had an equal-encounter mean absolute error of **192.974 m** on **11 of 54 issued dives**. The per-dive errors tied in 11/11 comparisons between models with and without the early marked depth.

[Parent](../../theories/current/last-tactic.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/ab203fe250f15edb9f34902cbb8ec3ef9334835f/experiments/first-to-last-mark-depth/plan.md) · [Coverage decision before scoring](decisions.md)

The six exactly named tag views come from [#3107's CC BY 4.0 S2648R extract](../dc-blackfish-audit/extract/README.md), by Burslem, Miller and Isojunno with the Norwegian 3S teams. The four reused encounters remain intact in the split. The minute's mean pressure depth proxies the depth of a marked buzz. The forecast is conditional on a later mark in a run with a covered exit.

| Encounter, 2019 | Named views | Issued | Exit beyond 30 min | Censored | No later mark | Scored | MAE (m), each model |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29–30 | 241a | 4 | 1 | 1 | 0 | 2 | 193.045 |
| Sep 1–3 | 244a, 245a | 26 | 19 | 1 | 1 | 5 | 150.736 |
| Sep 12–13 | 255c | 7 | 6 | 1 | 0 | 0 | — |
| Sep 16–17 | 259a, 259b | 17 | 11 | 2 | 0 | 4 | 235.139 |
| Total / equal nonempty group mean | 6 views | 54 | 37 | 5 | 1 | 11 | 192.974 |

Of 107 dive candidates, 47 lacked a covered start and six lacked the required history. Only one encounter reached the planned minimum of five scores. Every omission of a nonempty encounter left the gain at 0 m. Issuing after one or five completed post-mark minutes gave 8/55 and 15/54 scores. The largest stress panel allowed the nine-neighbor set to vary in one held encounter. Adding the marked depth still left all 15 absolute errors tied against the model with the preceding depth. All three issue times shared eight dives across three groups with 0 m gain from the mark at each issue time.

A new test needs enough complete dives to let the held-encounter forecast choose among more than nine training dives in every fold. Use continuous pressure and independently marked onsets across new deployments, and fix a horizon with demonstrable pre-score exit coverage. A common prey layer could still explain persistent depth. The forecast concerns a tag wearer's own dive.

## Replay

Run offline with Python 3.10+ and Git from the repository root.

~~~sh
python -I experiments/first-to-last-mark-depth/score.py
python -I experiments/first-to-last-mark-depth/check.py
~~~

Expect `CHECK PASS`, 11 primary dives, eight common dives and `INCONCLUSIVE`. The checker rebuilds eligibility by minute-key lookup, independently ranks training dives and compares the three models' group scores, deletions and comparisons at all issue times. The scorer's optional `--misses` path saves every conditional prediction's absolute errors by private dive key. Both scripts verify the same pinned extract digest before use.
