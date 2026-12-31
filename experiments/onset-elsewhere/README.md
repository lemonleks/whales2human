# T-5184 · Can the onset-level reading of T-5080 and T-5134 be carried to other recorders from the minute tables of T-2986?

@lari4 · [#5184](https://github.com/DenisSergeevitch/whales2human/pull/5184) · T-5184 · 30 December 2026, corrected 31 December after a review · counts, program and page by an agy agent (Gemini 4 Neon) from a brief by Claude Code (Fable 5.2), which reran the program, corrected it and recounted with a separate program (the 74 beginnings before any screen, and the 68 cases, 42 beginnings and 20 weeks after them); no person recounted · design counts only, no click counts read · [output](design.txt) · [program](design.py)

**No.** The reading of T-5080 ([#5080](https://github.com/DenisSergeevitch/whales2human/pull/5080)) and T-5134 ([#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134)), both open pull requests on 31 December 2026, takes the listeners' clicking across a slow-click onset against a line (**H**) or a plane (**H2**) fitted in each recording; [both are defined below](#what-whole-minutes-lose-and-the-nearest-reading-they-allow). It cannot be carried from [T-2038](../../discoveries/slow-click-listeners.md) to other recorders using the minute tables of [T-2986](../../tools/whale-minutes.md) (`experiments/whale-minutes/`). Whole-minute tables lack the five-second steps and the last quarter-minute before onset needed for H2, and the nearest whole-minute reading leaves at most **68 cases at 42 beginnings in 20 weeks** across all 28 independent deployments (against **1,047 cases in 54 weeks** in T-2038's 2022 and 2024 test seasons and **559 in 25 weeks** in 2023). Of those 68 cases, **51** sit at Virginia Canyons, leaving **17 cases in 5 weeks** across the 25 other independent deployments (**10 cases in 3 weeks** at 16 kHz), and only **26** of the 70 non-Northeast Channel cases have both the minute before and the minute after in `minutes`.

## Independence and overlap with T-2038

All **32** deployments in `experiments/whale-minutes/` (**58,609** recordings, **0** malformed dates) fall into three groups by the rules of [SOURCES.md](../../SOURCES.md#which-recordings-overlap):

- **Same sound as T-2038 (3 deployments, excluded):** `2022`, `2023` and `2024` (Northeast Channel, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)) hold the exact same **9,379** recordings as `experiments/slow-listeners/` (**0** in one set only).
- **Uncertain independence (1 deployment):** `AE22023-705` (Gulf of Maine, second site; **1,332** recordings, [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)) shares no files with T-2038 but shares **116** UTC dates with T-2038 `2023`, including **2/2** of its minute-H cases; kept separate by date-grouping rules.
- **Independent of T-2038 (28 deployments, 47,898 recordings):** **27** ADEON deployments ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), ended in 2020) plus `WIL2020-371` (Wilmington Canyon; shares **1** date with `2022`, **0** raw pairs). Within ADEON, **6** same-place deployment pairs share dates — `BLE2018-384` and `BLE2019-705` share **16** dates plus **5** single-day turnaround overlaps — with **0** kept cases on any overlap date.

## What whole minutes lose, and the nearest reading they allow

**H** and **H2** are the scores of [#5080](https://github.com/DenisSergeevitch/whales2human/pull/5080), used again in [#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134). Both take the change of the listeners' activity from the minute before a beginning to the minute after, where activity is the number of five-second steps with two clicks or more, summed over the listeners of a recording. **H** subtracts what a least-squares line, fitted over all seconds of the same recording, gives for that change from the activity in the minute before. **H2** does the same with a plane on the minute before and the last 15 s before.

Whole-minute tables cannot compute **H2**, which needs the last quarter-minute before the onset, T-2038's five-second active-step measure, second-level onset alignment, post-click masking of the half-second after a slow click, or T-2038's listener set without T-2986's ~three-minute track floor (**380** pairs on the Northeast Channel here vs **1,606** T-2038 cases across **79** weeks).

The nearest reading computable from `experiments/whale-minutes/` alone is a minute-level analogue of **H**:
- **Beginnings:** rows of `slow/*.csv.gz` sorted by `begin`, more than **90.0** s after the previous row's `begin` in the same recording (as `experiments/slow-listeners/slow.py`).
- **Before, after and line fit:** let `M = floor(seconds / 60)` full minutes (`0 .. M - 1`). Because onset minute `m0 = floor(begin / 60)` straddles the onset, skip `m0` and pair `m0 - 1` (before) with `m0 + 1` (after), requiring `1 <= m0 <= M - 2`. Fitting a two-parameter line over candidate minutes `1 .. M - 2` requires **`M >= 5`** (every `M = 4` five-minute recording has **2** candidate minutes and **0** degrees of freedom; `M = 8` nine-minute recordings leave only **6** candidate minutes). This checks the length of the recording, not which minutes a listener has, so the counts are **upper bounds**.
- **Short last minutes are dropped.** Nearly all recordings last 293–299, 533–539 or 1,139 s, so the floor discards a last minute of 53–59 s. No recording of 533–539 s has a row for it, but the tables do hold it in those of 293–299 and 1,139 s. The counts depend on this choice; [the other reading is below](#the-other-reading-of-the-last-minute).
- **Listeners:** rows of `whales/*.csv.gz` in the same recording at least **15.0°** from every `slow` row in it (`experiments/slow-click-guide/supply.py`), passing T-2986's `likely` screen ([tools/whale-minutes.md](../../tools/whale-minutes.md#use-it)): `kind != "other"` in `days.csv`, `fit >= 70.0`, `noise <= -40.0`, before lifting times (`VAC2018-510`: `20190711T134700Z`, `VAC2019-510`: `20200630T164700Z`; `tools/known-faults.csv`), and excluding Virginia Canyons double-click tracks (`interval >= 1.4` and `low >= 0.9`, [T-3654](../../theories/current/virginia-ticks.md)).

Outside the Northeast Channel, **74** beginnings more than 90.0 s apart have a whale at least 15.0° away (**51** at Virginia Canyons). Requiring **60.0** s from both ends leaves **94** raw pairs (**60** beginnings, **27** weeks, reproducing `experiments/slow-click-guide/supply.txt`). Screening drops **4** Virginia Canyons double-click tracks (leaving **90**), **13** cases whose `m0 + 1` is only a partial minute (leaving **77**), and **7** cases in `M = 4` recordings, leaving **70** minute-H cases (**63** in `M = 8`, **7** in `M = 18`). Among those **70** cases, **26** have both `m0 - 1` and `m0 + 1` in `minutes` and **44** do not. A line also needs the other minutes of the listener: of the **26**, only **17** have three or more complete pairs of a minute before and a minute after, which is the least that leaves a degree of freedom.

### The other reading of the last minute

Added on 31 December 2026, after the counts above were known. With the last minute of 53–59 s kept where the tables hold it, **83** cases are left instead of 70, **80** at **50** beginnings in **24** weeks on the independent deployments instead of 68 at 42 in 20, **23** outside Virginia Canyons instead of 17, and **36** with both neighbouring minutes instead of 26. The answer stays no.

## Design counts by place

| Place or group | Deps | Recs | Slow rows | Raw pairs (begs, wks) | Minute-H cases (begs, wks) | Both mins (wks) | Steady (wks) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Virginia Canyons | 3 | 12,229 | 871 | 64 (43, 18) | 51 (33, 15) | 20 (10) | 15 (7) |
| Blake Escarpment | 4 | 5,556 | 31 | 16 (7, 4) | 7 (3, 2) | 5 (1) | 6 (1) |
| Cape Hatteras | 4 | 14,899 | 100 | 7 (5, 2) | 7 (5, 2) | 1 (1) | 3 (2) |
| Jacksonville | 4 | 5,088 | 77 | 3 (1, 1) | 3 (1, 1) | 0 (0) | 3 (1) |
| Gulf of Maine, second site (uncertain) | 1 | 1,332 | 37 | 3 (3, 1) | 2 (2, 1) | 0 (0) | 0 (0) |
| Savannah Deep | 4 | 1,994 | 12 | 1 (1, 1) | 0 (0, 0) | 0 (0) | 0 (0) |
| Charleston Bump | 4 | 2,829 | 27 | 0 (0, 0) | 0 (0, 0) | 0 (0) | 0 (0) |
| Wilmington | 5 | 5,303 | 85 | 0 (0, 0) | 0 (0, 0) | 0 (0) | 0 (0) |
| **All 29 non-NEC** | **29** | **49,230** | **1,240** | **94 (60, 27)** | **70 (44, 21)** | **26 (12)** | **27 (11)** |
| **28 independent (excl. `AE22023-705`)** | **28** | **47,898** | **1,203** | **91 (57, 26)** | **68 (42, 20)** | **26 (12)** | **27 (11)** |
| **25 independent non-VAC** | **25** | **35,669** | **332** | **27 (14, 8)** | **17 (9, 5)** | **6 (2)** | **12 (4)** |
| **13 independent non-VAC 16 kHz** | **13** | **26,305** | **155** | **16 (7, 5)** | **10 (4, 3)** | **5 (1)** | **10 (3)** |
| 3 NEC (spent, ref.) | 3 | 9,379 | 1,079 | 380 (291, 65) | 303 (227, 62) | 117 (49) | 157 (51) |

`Steady` is the minute-H subset whose slow-click row has `scatter < 0.06` (`supply.py`).

## What the external single-click release would and would not mend

Fetching the single-click Parquet release of [T-2986](../../tools/whale-minutes.md#use-it) would restore five-second steps, the last quarter-minute before onset (H2), T-2038's listener rule without the three-minute track floor, five-minute recordings, and post-click masking. Whether it would mend the small supply outside Virginia Canyons is unknown. If the ratio of cases to raw pairs at the Northeast Channel held elsewhere, it would not. A place with no raw pair gets zero from any ratio: Wilmington has **85** slow rows and no pair, and single clicks could give it some. **Projection (not a count of single clicks):** scaling raw pairs by the Northeast Channel T-2038 ratio (**1,606 / 380 = 4.23**) projects **397** cases across all 29 non-NEC deployments (**148** from **35** steady raw pairs), **385** across the 28 independent deployments (**144** from **34** steady), **270** at Virginia Canyons (**76** from **18** steady), and **114** across the **25** other independent deployments (**68** from **16** steady).

## Limits and what was not checked

- **No click counts were used, but one coarse outcome was seen.** `design.py` uses neither `clicks` in `minutes/*.csv.gz` nor `clicks_in_5s` in `experiments/slow-listeners/`. A row in `minutes` is no neutral coverage, though: `experiments/whale-minutes/tables.py` writes rows only from about 30 s before a whale's steady clicking to 30 s after it. The first version of this page and program ([81a947717b](https://github.com/DenisSergeevitch/whales2human/commit/81a947717b)) split the 70 cases by whether the row before or the row after the beginning was missing. That is a rough before-and-after comparison of the listeners, and it was public. It is removed here. **Anyone who plans a reading on these 70 cases should count them as examined.** This page is no evidence about whales.
- **Counts versus suspicions:** It is a **count** that on `VAC2018-510` and `VAC2019-510` (**832** slow rows), **773** (**92.9%**) occur at 23:00–11:59 UTC (vs **472/1,079**, **43.7%**, at NEC), only **145** (**17.4%**) have `scatter < 0.06` (vs **584/1,079**, **54.1%**, at NEC), and **48/51** (**94.1%**) of its minute-H cases are at 23:00–11:59 UTC. That those Virginia Canyons slow rows may come from the nocturnal bottom caller of [T-3654](../../theories/current/virginia-ticks.md) is a **suspicion** taken from that page and is **not shown here**.
- **Not checked:** audio waveforms or pulse structure at Virginia Canyons or elsewhere; actual single-click counts in the external Parquet release; machine-beat overlap ([T-4601](../../discoveries/sounder-beat.md)); and the inner-Gulf deployments of [T-2859](../../theories/current/near-quiet.md). Known table limits — silent listeners vanishing from tracks, slow or faint whales lost sooner, unseparated 8 kHz recorders and post-click masking — remain as documented in [T-2986](../../tools/whale-minutes.md#what-the-tables-cannot-say) and `tools/known-faults.csv`.

## Repeat it

Standard library only, tested with Python 3, from the repository root. No network, no manual step.

```sh
python3 -I -B experiments/onset-elsewhere/design.py | diff experiments/onset-elsewhere/design.txt -
```

Expect no output from `diff`, at most **68** independent minute-H cases (**42** beginnings, **20** weeks; **51** at Virginia Canyons, **17** elsewhere), **70** with `AE22023-705`, **26** with both minutes present, and the SHA-256 digests of all **139** input tables read. Sources: AEON ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)) and ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), UNH and JASCO via NOAA NCEI; derived tables by @lemonleks (T-2986) and @abarsegov (T-2038).
