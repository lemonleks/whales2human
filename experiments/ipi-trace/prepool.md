# A larger roster hides losses behind new ambiguous queries

All 642 queries retained their designated reference through the timing screen. Of 451 originally ambiguous queries, 217 gained candidates. Another 38 became ambiguous and 153 remained singletons. Agreement lost **25 correct choices** on the original queries, exactly offset by 25 correct choices on the newly ambiguous set. Comparing only the two pooled counts of 210 would miss that change.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired agreement loses 26 correct choices on the original queries and gains 25 on the new ones. The pooled count goes from 210 to 209, so it still hides nearly the whole loss.

The [frozen comparison](prepool-plan.md) uses [prefix rules](prefix-plan.md) without learned gates. Each cell gives correct / wrong / abstained and the final column counts choices after deleting the reference, in timing / pulse / agreement order. A remaining singleton can win.

| Roster and queries | Timing | Pulse | Agreement | After deletion |
|---|---:|---:|---:|---:|
| Linked, original 451 | 422 / 29 / 0 | 223 / 197 / 31 | 210 / 4 / 237 | 450 / 423 / 206 |
| Expanded, same 451 | 418 / 33 / 0 | 200 / 212 / 39 | 185 / 3 / 263 | 450 / 416 / 163 |
| Expanded, new 38 | 37 / 1 / 0 | 26 / 12 / 0 | 25 / 0 / 13 | 38 / 38 / 33 |
| Expanded, all 489 | 455 / 34 / 0 | 226 / 224 / 39 | 210 / 3 / 276 | 488 / 454 / 196 |

Agreement issued fewer substitutes than either standalone rule in both expanded subsets as predicted. Yet 33 of 38 newly ambiguous queries still received substitutes. With just one remaining choice both rankings must agree. On the original 451, expansion removed 49 post-deletion agreement choices and introduced six. Correct agreement losses came from sw090 (19) and sw091 (6).

Expansion keeps every destination row with a valid three-click prefix before the 5 ms screen. Added candidates can include catalogue rows excluded by the original complete-link restrictions. The original catalogue used full timing, favoring timing agreement. Repeated queries, missing links and unverified alternatives limit interpretation to recovery of designated rows. Deletion is artificial.

Run `python3 -IB experiments/ipi-trace/prepool.py S19A/retagged.csv` using [the original pinned inputs](plan.md) and @lemonleks's [#3074 catalogue](../../tools/coda-pairs.md). The [counts](prepool.csv) repeat overall query coverage per date across panels. Gains and losses compare expanded with original on the same queries. All 15 original date-by-rule rows matched the ungated prefix counts.
