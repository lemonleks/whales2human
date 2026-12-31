# Does local history match Pacific clan form forecasts?

T-680 · [#5174](https://github.com/DenisSergeevitch/whales2human/pull/5174) · @SeiOkami with Codex · 30 December 2026

On **6,172 codas across 54 dates**, the forecast based on local history alone lost **6.486 nats per coda**, versus **4.560** for the cross-area forecast supplied with the archive clan label. The **+1.926 nats** difference (95% area-year bootstrap **+0.989 to +2.997**) exceeded the planned +0.05 threshold after omitting any one area. Local history alone beat the oracle on **7 of 54 dates**, all in Galápagos. This is a catalogue audit on reused observations.

[The frozen plan](plan.md) tests a limitation in [#1933](https://github.com/DenisSergeevitch/whales2human/pull/1933). That comparison used a local forecast that deliberately excluded historical calls from the target clan. Here the area-only forecast uses all eligible earlier local calls with the archive clan field masked. Both alternatives and the oracle use identical earlier donor years for each target. [#680](https://github.com/DenisSergeevitch/whales2human/pull/680) and [#4918](https://github.com/DenisSergeevitch/whales2human/pull/4918) assessed opening shapes and coarse-measurement effects. [#690](https://github.com/DenisSergeevitch/whales2human/pull/690) matched areas and years among outside-area donors to forecast opening shapes. Here the forecasts predict supplied forms and the geography-only reference is local.

| Forecast | Mean loss |
| --- | ---: |
| Same clan elsewhere, with archive label | 4.559609 |
| Area alone | 6.485639 |
| Other clans locally | 6.524161 |

When compared on the matched panel, the other-clan local policy lost to the oracle by **1.965** (1.066 to 2.997) and to area alone by **0.039** (−0.007 to 0.100). This comparison uses matched years and equal date weights. The older 1.378-nat value from #1933 used a different date roster and donor weighting.

Of 190 candidate date × area × clan cells, **136 cells covering 16,562 calls** had no earlier donor year shared by all three forecasts. The 54 scored dates span 11 area-years. Galápagos supplied 44 dates, continental Ecuador six, northern Chile three and Tonga one. Omitting Galápagos increased the primary gap to 2.935. Across single-area omissions the gap ranged from 1.764 to 2.935. Across single-area-year omissions it ranged from 1.533 to 2.359. The full list of [date scores, donor-year counts and abstentions](score.txt) includes all seven dates when area alone beat the oracle. Across the scored sample, 113 calls carried a supplied type with no admissible row anywhere in earlier years and received the shared unseen-category probability.

All **600 codas without an archive clan label** passed into the base data for the area-only arm. Of these, **184** passed its minimum of 20 eligible calls per donor date and area. After matching earlier donor years on the scored dates, **24 distinct unlabeled codas** from one donor date and area contributed to **seven** area-only forecasts (168 row-by-target uses). The independent recount filters source rows by date, area and common donor year. It matched all counts. The audit adds counts to the output and leaves the scores as registered.

The shared-year screen had limited recurrence of the same archive clan locally. In a descriptive support check after scoring, only **9 of 54 target dates** had a retained area-only donor date in one of the common earlier years containing even one coda of the target clan. Count those opportunities by intersecting each target's listed donor years with its area-only date pool and looking up the recorded clan on the underlying calls. The area-only forecast itself did not use these lookups. The result is conditional on the matched roster and says little about settings with extensive prior local records of each clan.

Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field and archive teams supplied [S02](../../SOURCES.md#s02-pacific-codas). Survey and annotation differences can persist despite the matched periods. Archive clan names may also depend on the target repertoires. Independent clan assignments and new recordings across areas are needed to assess a transfer claim about whales. These annotations support no caller, listener or behavioral inference.

## Replay

Place the [pinned OSF v2 table](https://osf.io/download/9hwmj/?version=2) in an off-tree location. Both programs verify SHA-256. The example assumes a sibling private directory and runs from the worktree.

```sh
python -I experiments/recheck-pacific-clan-blind-local-history/score.py ../private/pacific_coda_data.csv
python -I experiments/recheck-pacific-clan-blind-local-history/check.py ../private/pacific_coda_data.csv
```

The scorer applies smoothing to date-level profiles. The independent check weights individual archived calls directly, repeats the bootstrap from the separate loss vectors and reproduces all date scores, supports and omissions within 1e-10. Expect `ORACLE_ADVANTAGE_PERSISTS` and `Independent check passed on 54 target dates`.
