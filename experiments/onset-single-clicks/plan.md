# Plan: the onset reading H2 on other recorders, from the single clicks

Written on 1 January 2027, before any program of this page existed and before any clicking after a slow-click beginning was compared with the clicking before it, except where that comparison is already published for `2022`, `2023` and `2024`. Owner @lari4. Pull request #5538, track T-5538. No person has recounted the numbers this plan asks for.

**A count, and a check of whether a test of that size could see anything.** The verdict on the whales is not in this plan. No real beginning outside `2022`, `2023` and `2024` is scored here. Those three deployments are spent: they are used only to check that the pipeline still does what the published pages did.

## Why

[T-2038](../../discoveries/slow-click-listeners.md) asked whether hunting whales change their clicking when a male begins a bout of slow clicks, and found nothing on 1,047 cases at the Northeast Channel. [T-5080](../../tools/onset-lean.md) reads the same tables as H2, a residual against a plane on the minute before and the last 15 s before. [T-5134](../../tools/onset-level.md) and [T-5183](../../tools/onset-flip.md) take the p of that residual by flipping the sign of whole weeks (F). F found nothing: −0.66 points, p = .2029, on 2022 with 2024 (1,047 cases, 449 beginnings, 54 weeks) and −0.85 points, p = .1827, on 2023 (559 cases, 210 beginnings, 25 weeks), both with 19,999 sign sets ([`experiments/onset-flip/output.txt`](../onset-flip/output.txt)).

[T-5184](../onset-elsewhere/README.md) asked whether that reading can be carried to other recorders from the minute tables of [T-2986](../../tools/whale-minutes.md). It cannot. Whole minutes have no five-second step and no last quarter-minute before the onset. T-5184 named the next step: rebuild both from the single-click release of T-2986. It projected about 114 cases on the 25 independent deployments outside Virginia Canyons and about 270 at Virginia Canyons, by multiplying raw minute-level pairs by the Northeast Channel ratio 1,606 / 380. Those are not counts. Nobody has counted.

This plan fixes the count, and the question "could a test of this size see anything?", before any of those cases is scored.

**The comparison.** H2 with p by F, two-sided, on listeners rebuilt by the rules of T-2038. The expected direction is none.

**Closest result.** The closest result is that H2 reading with p by F on the Northeast Channel hunting tables (T-5080, T-5134, T-5183), which shares every encounter of `2022`, `2023` and `2024` with this pipeline and none with the test sets; what would separate a change in the listeners from a state the caller and the listeners share (T-4582) is a residual that still stands after the plane on the minute and the last 15 s is taken out, and what would separate that from a caller that is no sperm whale, at Virginia Canyons, is the double-click screen and the steady-row cut below, which a pass of H2 on the primary set does not speak to.

## What is being compared

Copied from the fields a plan of this project has to name ([AGENTS.md](../../AGENTS.md)).

- **Acoustic distinction.** The first slow click of a bout: a row of five slow clicks or more from one direction, at a steady pace, as `bouts` in [`experiments/slow-listeners/slow.py`](../slow-listeners/slow.py).
- **Prediction time.** That first click. The listener's record is not used to choose it.
- **Caller.** The direction of that row.
- **Recipient.** A listener: another direction in the same recording, with usual clicks, more than 15 degrees from every row of the recording, as `listeners` in the same file.
- **Behaviour.** The share of five-second steps with two clicks or more.
- **Horizon.** The minute after the beginning against the minute before it, read as the residual H2, not as the plain difference.
- **Unit of comparison.** The week, for the p. The case (one listener at one beginning), for the counts.
- **Expected direction.** None. The test is two-sided.
- **Strongest competing explanation.** A state the caller and the listeners already share, of the kind T-4582 measured, which the plain difference absorbs and H2 is built to leave behind. Beside it: a row that is no sperm whale, which at Virginia Canyons is common enough that that set is not pooled with the others.

## The sets

A deployment is one row of [`experiments/whale-minutes/recorders.csv`](../whale-minutes/recorders.csv). The sets are those of [T-5184](../onset-elsewhere/design.py) (`NEC`, `UNCERTAIN`, `VAC_PLACE`, and the 25 left when both are removed). They are never pooled. The primary set decides the page. Virginia Canyons is reported beside it, whatever it gives.

**Primary set (25 deployments).** Independent of T-2038, and not at Virginia Canyons. Thirteen record at 16,000 samples a second and twelve at 8,000. The twelve stay in the set that decides. A line that drops them is reported beside the total and decides nothing. Dropping them to reach a floor of weeks would be a change of the set after the count, which this plan forbids.

| Place | 16 kHz | 8 kHz |
| --- | --- | --- |
| Blake Escarpment | `BLE2018-384`, `BLE2019-705` | `BLE2017-501`, `BLE2018-508` |
| Cape Hatteras | `HAT2018-501`, `HAT2019-378` | `HAT2017-509`, `HAT2018-381` |
| Jacksonville | `JAX2018-511`, `JAX2020-495` | `JAX2017-504`, `JAX2018-494` |
| Savannah Deep | `SAV2018-509`, `SAV2019-679` | `SAV2017-510`, `SAV2018-505` |
| Charleston Bump | `CHB2018-507`, `CHB2019-706` | `CHB2017-507`, `CHB2018-493` |
| Wilmington | `WIL2018-504`, `WIL2019-532`, `WIL2020-371` | `WIL2017-511`, `WIL2018-379` |

**Virginia Canyons (3 deployments), secondary.** `VAC2018-510` and `VAC2019-510` at 16 kHz, `VAC2018-506` at 8 kHz. Never pooled with the primary set. A caller here may be no sperm whale: [T-3654](../../theories/current/virginia-ticks.md) describes a night-time double click on or near the sea floor. The screens against it are fixed in this plan (below) and are not applied to the primary set. The night hours 23:00–11:59 UTC are not a screen. T-5184 counted 773 of 832 slow rows and 48 of 51 minute-level cases in those hours; this page reports the night share of its own rows and cases as a count only.

**`AE22023-705`, in no test set.** Gulf of Maine, second site, 16 kHz. It shares dates with `2023` ([SOURCES.md](../../SOURCES.md#which-recordings-overlap)). Its recordings, rows, beginnings, listeners, cases and weeks are counted and printed on their own lines. They enter no level run, no sight run and no verdict.

**`2022`, `2023`, `2024`, spent.** Northeast Channel, 16 kHz, the recordings of [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Every outcome on them is already published. The pipeline check scores them. Nothing else does.

### Dates shared by two deployments

[SOURCES.md](../../SOURCES.md#which-recordings-overlap) groups by one lander and one calendar date. [T-5184](../onset-elsewhere/design.txt) found six same-place pairs that share dates, and no kept minute-level case on any of those dates:

- Blake Escarpment: `BLE2018-384` and `BLE2019-705`, 16 dates, 28 October through 12 November 2019, plus single-day turnarounds.
- Blake Escarpment: `BLE2017-501` and `BLE2018-508`, 10 June 2018.
- Jacksonville: `JAX2017-504` and `JAX2018-494`, 12 June 2018.
- Savannah Deep: `SAV2017-510` and `SAV2018-505`, 14 June 2018.
- Virginia Canyons: `VAC2018-506` and `VAC2018-510`, 12 November 2018.
- Wilmington: `WIL2017-511` and `WIL2018-379`, 15 June 2018.

The program recomputes shared dates from the recording stamps (the first eight characters) of every pair of deployments in one place, and prints each pair with its dates. It does not drop a case because two deployments of one place share a date. The week key below puts a calendar date in exactly one week, so cases on a shared date add in that week and are not split. That is the grouping.

**One departure from T-5184's membership, fixed here before the count.** T-5184 kept `WIL2020-371` in the 25. It shares one calendar date with `2022` and had no raw minute-level pair on that date, so the overlap did not move a case. A case on a date that `2022`, `2023` or `2024` also recorded would be a spent date inside the primary verdict. The deciding primary reading therefore drops every `WIL2020-371` case whose calendar date is also a recording date of `2022`, `2023` or `2024` in [`experiments/whale-minutes/recordings/`](../whale-minutes/recordings/). Those cases are printed on their own line. The reading that still contains them is printed beside the deciding one. If that date has no case, the two lines are equal.

## Data already examined

- Every outcome of `2022`, `2023` and `2024` in T-2038 and in the H2 pages T-5080, T-5134 and T-5183, including the two scores quoted above.
- The coarse before-and-after split of the 70 minute-level cases outside the Northeast Channel. The first version of T-5184 published which of the minute before and the minute after was missing, then removed that split. T-5184 says anyone who plans a reading on those 70 cases should count them as examined. The other reading of the last minute, 83 cases, is a count of the same encounters with one window changed. Both readings are treated as examined. The rule that leaves their beginnings out is below.
- The listener rebuild in [`experiments/slow-silence-selection/marks.md`](../slow-silence-selection/marks.md): 1,018 of the 1,047 published cases of 2022 with 2024 were found again from the single clicks of those two deployments. That page also deleted clicks after a beginning and looked at what remained. It is spent data. This plan does not repeat that deletion.

Single clicks and beginnings on these deployments have been read for other questions (the tables of T-2986 themselves, and later beginning pages). Those questions are not this comparison. They are not scored here, and their results are not used to choose a threshold.

## The release

The single-click release of T-2986, tag `whale-minutes` of `lemonleks/whales2human`, one Parquet file for each deployment, plus `noise.parquet`. The program reads the 32 deployment files only. `noise.parquet` is not read: the noise screen uses the recording-level `noise` already in [`experiments/whale-minutes/recordings/`](../whale-minutes/recordings/). Each file the program reads is checked against the SHA-256 below before any row is used. A mismatch stops the run.

Columns, from `every_click` in [`experiments/whale-minutes/tables.py`](../whale-minutes/tables.py), and confirmed on the files before this plan (names and types only): `recording` (dictionary of string, the stamp `YYYYMMDDTHHMMSSZ`), `second` (float, seconds from the start of that recording), `whale` (int16, −1 if the click is in no track), `echo` (bool), `bearing` (float, degrees), `height`, `loud`, `low`, `khz`, `alike`, `x`, `y`, `up`. Row counts, from the file metadata, not from a query:

| File | Rows | SHA-256 |
| --- | ---: | --- |
| `2022.parquet` | 2,193,708 | `cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc` |
| `2023.parquet` | 2,126,855 | `ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03` |
| `2024.parquet` | 1,639,373 | `24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625` |
| `AE22023-705.parquet` | 1,004,446 | `b7d426e23f93650c8b6489ca2dcdb0fe2c8b9ca464f0c2da061392be5810f36a` |
| `BLE2017-501.parquet` | 1,078,481 | `9c9ae934cddb67b55b17375f2c9d66016f551b557d9e6a6fc192a3ccbe3912da` |
| `BLE2018-384.parquet` | 4,191,580 | `25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4` |
| `BLE2018-508.parquet` | 5,498,454 | `85b678e7cf53485e5ae762612dd8cd792e5ae351fb4079a4af18bf26c3cd1d8b` |
| `BLE2019-705.parquet` | 3,141,298 | `52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8` |
| `CHB2017-507.parquet` | 53,873 | `f5635b1c5897b992d0b9e777d4fbad6b453bbda0c286da555d58597d786d8da8` |
| `CHB2018-493.parquet` | 1,194,650 | `6ff28a4ec50f408876beebf3c449d179570958a28ac5f6d1207d45c2845f91cb` |
| `CHB2018-507.parquet` | 1,110,762 | `4a7040a5cc22d1a3c057dd76556e4b1182e9e6645573729c11c765bfc0aa208d` |
| `CHB2019-706.parquet` | 720,318 | `774d15590519fead0f00dd22c340cac00974a6d9ccf86aae242f61d9229fe44a` |
| `HAT2017-509.parquet` | 550,943 | `d1675d9bac42e29a8d659ab2e1b83526a19fb047d9086998df4c74bb1040d4ea` |
| `HAT2018-381.parquet` | 1,856,439 | `24fb061f40e470d3a1cd1f87b51acc7820340eecd933aab814f5cbab5b865e7b` |
| `HAT2018-501.parquet` | 975,408 | `94e2ec4d2da9ce50be7611539284b78fd38a353d4e57b707bcf1784ba113e957` |
| `HAT2019-378.parquet` | 1,471,653 | `c8c9d4ea9baa00345d434df025b64ae92c1a9352077ed117decb10b22b45f5fa` |
| `JAX2017-504.parquet` | 188,640 | `6ba8d575741e1fcc8fb4f590aa29bde1e2cbabe785a39d72b9ed1138510ea1eb` |
| `JAX2018-494.parquet` | 2,292,566 | `fd45a3bd78b89116d0114836fec2835d26784f34a3b6172c29700db0bdf4f5d7` |
| `JAX2018-511.parquet` | 1,240,354 | `7dabf09553db441217f77bc75e9596d606bb4ced5174a2d991a1c52de2ff75d4` |
| `JAX2020-495.parquet` | 1,242,169 | `cf5834f4254f03efd29b4b3628c8b750ee0977e821d8ff67004a50b25e4c2e45` |
| `SAV2017-510.parquet` | 306,255 | `fdd34007b0a9ffe23751ce76b491299031cb64f511f0bf057b14e3027a35c435` |
| `SAV2018-505.parquet` | 290,687 | `ea1593d1da1df153dfe35f72fca1f501fd02b06d7e194a1304598181943ada8a` |
| `SAV2018-509.parquet` | 658,104 | `a15278bc56f6211e8289d3f8b34ff8fcd5d29a1b0f59abccffc5b4583b8fd194` |
| `SAV2019-679.parquet` | 357,958 | `9bea7fd378bdc0abd2a4009ee56ce4e4c645cae0ffbb66985622b540f1ffde57` |
| `VAC2018-506.parquet` | 1,180,782 | `4b7f4af001daeebb85d6ea6f13fdad9c5f4f447ba8e9eb60da5f4e46d89eb13f` |
| `VAC2018-510.parquet` | 3,779,835 | `ad562749808c57919ee7ab5608580e59b1c028baba2de1efe87fce274153a6e5` |
| `VAC2019-510.parquet` | 2,652,676 | `b799ed42829e0fa875cda7f8359b1ec77ae9bb7186517f04ccf7ace06cd4d077` |
| `WIL2017-511.parquet` | 533,753 | `6b9e8e77c24ff54f09900339f05242030ae708d6077b1163e3117462f698ed1f` |
| `WIL2018-379.parquet` | 2,091,123 | `000e94b0bb036a196fc12857f5295fe071eb3c6978a47002efd6c947f76a64a1` |
| `WIL2018-504.parquet` | 1,278,480 | `c69fcef430eb6be369e5228cf8b1ecf95baf6741c594e280f2b05ee0798d7f68` |
| `WIL2019-532.parquet` | 1,347,379 | `0d567c20d1eaaf285f26c2a8b217b586b9f5e7d778609d3dc32ea123a18be31d` |
| `WIL2020-371.parquet` | 1,322,722 | `863234d656d3ef36436680abbadbb2dac494a3ad9e45b415379b9d9d04cbce9f` |

`noise.parquet` has 421,932 rows and SHA-256 `e2cd92321f5633754c4da7aa4e61204b63ce09cfa85b8d5b1dca6786cd5d293e`. It is not an input.

The nine published tables of T-2038 in [`experiments/slow-listeners/`](../slow-listeners/) are inputs of the pipeline check only. Their SHA-256 values are those listed in [`experiments/onset-flip/plan.md`](../onset-flip/plan.md) and are checked the same way:

| File | SHA-256 |
| --- | --- |
| `2022-bouts.csv` | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| `2022-listeners.csv` | `01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4` |
| `2022-recordings.csv` | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| `2023-bouts.csv` | `173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b` |
| `2023-listeners.csv` | `43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919` |
| `2023-recordings.csv` | `fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d` |
| `2024-bouts.csv` | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| `2024-listeners.csv` | `9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40` |
| `2024-recordings.csv` | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |

Derived tables in the repository are those of T-2986 by @lemonleks (the whale, recording, slow, minute, day and beat tables, and this release) and those of T-2038 by @abarsegov (the nine files above). The sound is ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, the ADEON team, NOAA NCEI) and AEON ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI).

## Screens, in order

A recording that fails a screen contributes nothing after that screen. The count prints the marginal loss: how many recordings, clicks, rows, beginnings, listeners, cases and weeks each screen removes from what the earlier screens had kept. The same funnel is printed again with the examined beginnings left out.

**Recording screens**, from the committed tables, before any click file is used. Stamps compare as strings. Every stamp in these tables has the form `YYYYMMDDTHHMMSSZ`, so string order is time order.

1. **Out of the water.** The stamp lies outside the inclusive interval `[water_from, water_until]` of that recorder in [`experiments/whale-minutes/lays.csv`](../whale-minutes/lays.csv). This ends `2024` at `20250412T042124Z` (known fault `lander-lifted-2025`: the recorder was probably lifted on 12 April 2025 between 04:21 and 04:41 UTC, and `lays.csv` gives the last recording still in the water). It also drops files from the deck on every deployment. `tools/whale_minutes.py` `hours` uses the same interval.
2. **Named lifts that `lays.csv` still includes.** Known fault `lander-lifted`, and the constants `LIFTED` in [`experiments/onset-elsewhere/design.py`](../onset-elsewhere/design.py): `VAC2018-510` at or after `20190711T134700Z`, `VAC2019-510` at or after `20200630T164700Z`. The first recording of the lifting hour can still be on the sea floor; these two stamps are the end T-5184 used, and they fall before `water_until`.
3. **Hydrophone moved.** Known fault `lander-moved-hydrophone`, and `hours` in `tools/whale_minutes.py`: `VAC2019-510` at or after `20200607T124700Z`. Directions by the old arm are wrong in those 810 recordings. They are not hours without whales.
4. **Noise.** `noise` in `recordings/<deployment>.csv.gz` is strictly greater than −40. An empty `noise` is read as 0 and passes, as in `design.py`. This covers the loud stretches of known fault `lander-dead-stretches` (379 recordings, 234 at `WIL2020-371` from 9 January to 21 July 2021 and 143 at `VAC2019-510` from 26 October 2019 to 14 July 2020). They are not hours without whales.
5. **Array fit.** `fit` is empty or strictly below 70. An empty `fit` is read as −1, as in `design.py`. At `VAC2018-506` the delays stop fitting at about 21:30 on 26 June 2018 (known fault `lander-dead-stretches`). `hours` in `tools/whale_minutes.py` rejects a recording at or after `20180626T213000Z` only when `fit` is not at least 70, and keeps a later recording whose `fit` is still at least 70. The global fit screen does the same. Rejected hours are not hours without whales.
6. **Day kind.** `kind` in [`experiments/whale-minutes/days.csv`](../whale-minutes/days.csv) for `(recorder, stamp[:8])` is `other`. A missing row, or a kind that is empty, is kept. The whale-minute page says to keep days we cannot tell. The hours were chosen by listening to the first 45 s of the first recording of the hour, not by a draw.

**Click screens**, on the clicks of recordings that passed. Report clicks lost at each step.

7. **Admission**, the same cut as `lander.directions` in [`experiments/adeon/lander.py`](../adeon/lander.py) at `snr=11.8`, which is what `slow.py` `recording` calls, and what `marks.py` `directions` used on this release. Keep a click only when all of these hold: `loud > 11.8`, `alike > 0.4`, `abs(sqrt(x*x + y*y + up*up) - 1) < 0.12`, and `bearing` is finite. Equality fails. A click with `echo` true is kept. `slow.py` has no echo column, and the rebuild that found 1,018 of 1,047 did not drop echoes. The release flags them; the count prints how many admitted clicks have `echo` true, and that number is not a screen.
8. **Propeller.** Known fault `lander-propellers`, and the rule in [tools/whale-minutes.md](../../tools/whale-minutes.md): a whale row is a propeller when `uneven` is at least 8 and the `power` of that whale in [`experiments/whale-minutes/beats.csv.gz`](../whale-minutes/beats.csv.gz) is at least 6.00. Both are required. An empty `uneven`, or a whale with no beat row, is not a propeller. Drop every click whose `whale` is one of those ids in that recording. Clicks with `whale` −1 stay. A click the tracker did not assign cannot be screened this way; the count says so by printing how many admitted clicks have `whale` −1. The whale tables are the committed ones. They are not rebuilt from the clicks. Power is not in the Parquet.
9. **Virginia double click, Virginia set only.** On `VAC2018-510`, `VAC2019-510` and `VAC2018-506`, drop clicks whose whale id has `interval` at least 1.4 and `low` at least 0.9, the rule of T-2986 and T-3654. An empty interval or an empty low is not a double click. The published counts of that rule are 18 of 764 whales at `VAC2018-510` and 29 of 398 at `VAC2019-510`. The note of 31 December 2026 adds `VAC2018-506`: one of its six whales, on 24 June 2018, and the other five are propellers. The primary set does not use this screen. The identification of the 83 examined cases, further down, follows `design.py` and therefore uses the double-click rule only on `VAC2018-510` and `VAC2019-510`.

Whale ids are only a way to carry screens 8 and 9. Listeners are not the whale rows. Joining listeners by whale id would put back the three-minute track floor of T-2986, which T-5184 said the single clicks should lift.

## Rows, listeners, beginnings, steps

Taken from `slow.py`. Constants: `BIN = 5` seconds, `AWAY = 15` degrees, `WINDOW = 60` seconds, `QUIET = 90` seconds. `turn(x) = (x + 180) % 360 - 180`, the same lambda.

**Bearings.** Use the release column `bearing` for every deployment. Do not recompute a bearing from `x`, `y` and `up`. The release bearing already uses the lean in `cal["up"]` ([tools/whale-minutes.md](../../tools/whale-minutes.md), ten of the 32 masts lean by 3 degrees or more). Height, depth and range are not used. Recorders where up is in doubt, and height would not be trusted, include `HAT2018-381`, `JAX2018-494`, `CHB2018-493`, `CHB2017-507`, `VAC2018-510`, `VAC2019-510`, `HAT2019-378` and `2022`. Known fault `lander-upside-down` (published verticals of `HAT2018-501`, `BLE2017-501`, `VAC2019-510`, `VAC2018-510` and `JAX2017-504`) is already corrected in the release. Known fault `lander-mirrored`: on `2022`, `2023`, `2024` and `AE22023-705` the bearings run anticlockwise, so left and right are exchanged and the angle between two whales is unchanged. Known fault `lander-hat-378`: hydrophones 3 and 4 of `HAT2019-378` are probably swapped, and the tables let the arms meet in hydrophone 4. This reading takes the bearings as the release gives them and does not apply a second rotation, except the single offset of the pipeline check below.

**Rows.** `bouts(t, az, loud, low)` in `slow.py`, on the clicks that passed the screens, with `t` the `second` column and `az` the release `bearing`. In order, inside that function:

- Grid `g` of `numpy.arange(-180, 180, 4.0)`.
- Clicks with `abs(turn(az - g)) < 6`. Skip the grid point if fewer than 5.
- `events`: clicks less than 0.7 s apart are one event; keep the loudest (`loud`). An event has a start, an end, a loudness, a `low` and a bearing.
- Keep an event when its duration `end - start` is under 0.6 s, the gap from the previous event's end to this event's start is over 2.5 s, the gap from this event's end to the next event's start is over 2.5 s, `low > 0.55`, and the event bearing is within 4 degrees of `g`. The 2.5 s gap is this definition of a slow click. It is not a mask on the listeners.
- A piece is a run of those event starts split where successive starts differ by more than 20 s. A piece needs at least 5 clicks. Of the gaps between them, those strictly inside (3.5, 9) must number at least 4 and at least half of all the gaps.
- Scatter is the root-mean-square of the log-gap residuals against a five-wide median, each residual clipped to 0.4 before squaring, as in `bouts`. Keep the piece when scatter is under 0.12 and the usual gap (the exponential of the median log-gap) is strictly inside (4.3, 8).
- Deduplicate: walk pieces that pass the scatter gate first and then have more clicks, and drop a piece within 10 degrees of one already kept whose time ranges overlap with 20 s of slack (`v.begin < y.end + 20` and `y.begin < v.end + 20`).

The function returns, for each kept row, begin, end, number of clicks, usual gap, scatter, bearing, median loudness and median low. The begin is the first event start of the piece. Store those event starts with the row. They are not a second screen.

**Virginia rows, one more cut.** On the Virginia set only, after `bouts` has returned, keep a row only when its scatter is strictly under 0.06 (`STEADY_SCATTER` in `design.py`). A row that fails this cut is not a caller and does not push listeners away. The primary set does not use 0.06. Its rows stop at the 0.12 already inside `bouts`.

**Where the release forces a difference.** At 8,000 samples a second the pulse spacing cannot be read, so `pulses` is empty, and `low` (the share of energy below 4 kHz) does not separate whales the way it does at 16 kHz. The gate `low > 0.55` still runs. A missing `low` fails it (`NaN > 0.55` is false). The gate is not replaced by a constant. Whales at 8 kHz are not separated by pulse structure. The absolute zero of `bearing` is the release zero (the arm of hydrophone 2, except where ships give north), not the axis file of T-2038. The pipeline check is the place that absorbs that difference, and only there.

**Listeners.** `listeners(t, az, callers)` in `slow.py`, on the same admitted clicks (after propeller and, on the Virginia set, after the double-click drop). `callers` are the bearings of the rows kept for that set.

- Drop every click within 15 degrees of any caller (`abs(turn(az - b)) > 15` must hold for every caller). A centre chosen afterwards can sit nearer than 15 degrees to a caller, because the centre is a peak of what remains. Do not add a second 15-degree test. That is the function as written.
- Grid of 1 degree, `numpy.arange(-180, 180, 1.0)`.
- While the busiest centre still has at least 30 clicks within 6 degrees, take that centre, keep it when the sorted click times have at least 20 gaps strictly inside (0.25, 1.6), then zero every grid point within 13 degrees of it and continue.

**The half second.** A loud slow click hides faint clicks for half a second before and after. That is a limit of the detector, stated in [discoveries/slow-click-listeners.md](../../discoveries/slow-click-listeners.md) and measured for this sound in T-2827 (30% of another whale's clicks missing in the first 0.25 s after a slow click arrives, 13% in the next 0.25 s). `slow.py` does not delete a further half second when it builds the histogram, and the published H2 was computed on those histograms. This plan does not add that deletion. Adding it would make the pipeline check compare a different record with the published score. Clicks the detector never wrote are already absent from the release.

**Beginnings.** The rows of one recording sorted by `(begin, end, usual gap)`. Walk them in that order. A row is a beginning when its begin is strictly more than 90 s after the begin of the previous row, counted or not, and `60 <= begin <= length - 60`. The length is `int(float(seconds))` from `recordings/<deployment>.csv.gz`, not the time of the last click. A recording shorter than 120 s has no beginning. Sorting by `(begin, end, usual gap)` agrees with `slow.py`, which sorts by `begin` alone, whenever two begins differ. The extra keys only fix the order when two begins are equal.

**Steps.** For each listener, histogram its click times with edges `numpy.arange(0, length + 5, 5)`. A step is active when its count is at least 2. The same edges and the same rule of two are what `slow.py` `recording` writes into `clicks_in_5s`.

**A case** is one listener at one beginning of its recording. **A week** is below. Only a beginning that has at least one listener is a beginning in the case counts. Rows that are not beginnings are still printed, as rows.

**Centres with no whale row.** After the listeners are chosen, count how many centres have no whale row of that recording within 6 degrees (`abs(turn(centre - whale_bearing)) <= 6`). That count is a property of the tracker, not a screen, and it is not a clicking outcome.

## Beginnings that already count as examined

Recompute the minute-level cases of T-5184's second reading from the committed minute tables, without reading a click count. The rule is `design.py`, the block that fills `kept_last`, not a remembered list of 83 rows.

- Deployments other than `2022`, `2023` and `2024`, including `AE22023-705` and Virginia Canyons.
- Slow rows from `slow/<deployment>.csv.gz`, whales from `whales/<deployment>.csv.gz`, recording metadata as in the recording screens of `design.py` (day kind not `other`, `fit >= 70`, `noise <= -40` with the same empty-as-0 rule, and the two `LIFTED` stamps). This identification does not use the propeller screen, the moved-hydrophone cut, or the out-of-water cut. Those belong to the new reading. The 83 are defined as T-5184 defined them.
- A whale is a double click, for this identification only, on `VAC2018-510` and `VAC2019-510` when `interval >= 1.4` and `low >= 0.9`. Not on `VAC2018-506`. That is `VAC_16K` in `design.py`.
- `full_mins = length // 60`. `mins_kept = full_mins + 1` when `length % 60 >= 53` and `full_mins != 8`, otherwise `full_mins`. `SHORT_LAST_S = 53` and `NO_ROW_FOR_LAST = 8` in `design.py`.
- Walk the slow rows of a recording by increasing `begin`. `spaced` when this begin is strictly more than 90 s after the previous begin. `m0 = int(begin // 60)`.
- A whale of the recording is a candidate listener when it is at least 15 degrees from every slow-row bearing of that recording, the recording passed the `design.py` recording screen, and the whale is not a double click under the rule of this section.
- Each pair of a spaced slow row and a candidate listener, with `mins_kept >= 5` and `1 <= m0 <= mins_kept - 2`, is one examined case. T-5184 printed 83 such cases outside the Northeast Channel, 80 of them on the independent deployments and 23 of those outside Virginia Canyons. The program prints the number it recomputes. If that number is not 83, it does not edit the rule. It uses the recomputed set and says that the printed 83 was not recovered.

A rebuilt beginning is examined when its recording contains an examined case whose slow-row begin is within 2.0 s of the rebuilt begin (`abs(difference) <= 2`). The whole beginning is left out, every listener of it, not only the listener that sat in the minute table.

**Which reading decides.** Three counts are printed.

- **All cases.** Every rebuilt case that passed the screens of its set.
- **Without the examined beginnings.** Those beginnings left out. The `WIL2020-371` overlap cases, if any, still in.
- **Deciding.** The previous reading, and also the `WIL2020-371` cases on a date shared with `2022`, `2023` or `2024` left out.

The deciding reading is the one the level, the sight and, later, the score use. The other two are reported beside it and enter no test. This is the default in the brief (the reading without the examined beginnings decides), plus the overlap departure named above. No threshold is moved to make the deciding count larger.

## The week

The week of a recording is `minute(stamp) // 10080`, with `minute` from `slow.py`:

```text
d, t = the (\d{8})T(\d{6}) in the stamp
minute = int(numpy.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{t[:2]}:{t[2:4]}")
             .astype("datetime64[m]").astype(int))
```

`numpy.datetime64[m]` counts UTC minutes from 1970-01-01, a Thursday, with no leap seconds. Each calendar date falls in one week. The same key in `design.py` is `int((datetime.timestamp() // 60) // 10080)`. A test must show the two equal on `20171126T013956Z`, `20191028T151956Z`, `20220107T024110Z`, `20230601T000000Z` and `20250412T042124Z`. The program uses the `slow.py` key.

A week counts as a week with a case when at least one deciding case falls in it. Weeks are not split by deployment. Two deployments of one place on one date share the week, as above.

## H2 and F

H2 is [`experiments/onset-lean/lean.py`](../onset-lean/lean.py) `Line`, unchanged. F is [`experiments/onset-flip/flip.py`](../onset-flip/flip.py) `masks`, `p_flipped`, `found_flipped`, `wilson995`, `level_flag` and `thresholds`, unchanged. The program imports those functions. It does not reimplement them. The study object of `tools/onset_bench.py` is built from the T-2038 listener strings; a recording from this release is passed to `Line` through an object with the same `onsets`, `busy` and `change` as `Table` in [`tools/onset_bench.py`](../../tools/onset_bench.py). A test on made-up step arrays must show that this object and `Table` agree, and that `Line.residuals` agrees with a hand-worked residual.

The definitions, copied from [`experiments/onset-flip/plan.md`](../onset-flip/plan.md):

- `B(j)` is the number of active steps among steps `j - 12` through `j - 1`, summed over the listeners of the recording.
- `Q(j)` is the same among `j - 3` through `j - 1`.
- `C(j)` is the number of active steps among `j` through `j + 11`, summed over the listeners, minus `B(j)`.
- The seconds of a recording are the whole seconds `u = 60, 61, …` up to `length - 60`, each mapped to step `round(u / 5)` with Python's round-half-to-even. Whole seconds divided by 5 never land on a half. `N` is the count of those seconds.
- The onset step of a beginning is `i = round(begin / 5)`, the same round. The sums `S_BB`, `S_QQ`, `S_BQ`, `S_BC`, `S_QC` and `D` are those of the onset-flip plan. If `D > 0` the forecast is the plane. If `D = 0` and `S_BB > 0` the forecast is the line of H. If both are 0 the forecast is the mean of `C`. The residual is `C(i)` minus the forecast at `i`.
- `Table.change` is filled only for `i` in `range(12, n - 12 + 1)`, where `n` is the number of histogram bins. A beginning whose onset step lies outside that range is dropped and counted. With a 60 s window this drop should be zero. A partial window is not scored. There is no short slice.
- Residuals and cases are summed by week. Only weeks with at least one beginning that has a listener count. With `T` the sum of week residuals and `K` the sum of week cases, the score in points is `100 * T / (12 * K)`.
- F draws 19,999 sign sets from `random.Random(0)`, one bit per week from `getrandbits(1)`, sign +1 when the bit is 1 and −1 when it is 0. The sign table depends only on the number of weeks. `p = (k + 1) / 20000`. Found when `p <= 0.05 + 1e-12`, which is `k <= 999`. Stopping at `k = 1000` is the same for the found indicator. The tie room is `1e-9`, the `ZERO` of `lean.py`.

`count` does not compute `B`, `Q`, `C` or a residual at any beginning. It may store the step histograms, because the made-up studies need them. It does not store a column that is an after-minus-before, a residual, or a share of active steps on one side of a real beginning.

## The pipeline check

`check` hashes the 32 Parquet files and the nine published tables, then runs this pipeline on `2022`, `2023` and `2024` only. The thresholds below are fixed before the check is run. They are not loosened if the check misses. A miss is reported, the counts of the other deployments are still printed and marked as coming from an unchecked pipeline, and rule 1 gives every set no reading.

**Published denominators.** Applying `slow.py` `beginnings` to the nine published tables, and counting listener rows (`who` equal to `listener`) at those beginnings, must give 1,047 cases on 2022 with 2024 and 559 on 2023. Any other number stops the check. The published name `AMAR###.<stamp>` matches the release recording `<stamp>`.

**One offset per deployment, from rows, not from listeners.** Match rebuilt rows to published bout rows in the same recording when `abs(begin_rebuilt - begin_published) <= 2`. Greedy one-to-one: sort candidate pairs by `(abs(dt), stamp, published begin, rebuilt begin)` and take a pair when neither row is already used. Let `δ = turn(published bearing − rebuilt bearing)` in (−180, 180]. Need at least 50 matched rows, or that deployment has no offset and its case recovery fails. Put the δ on a circle of 360 degrees. If the largest gap between consecutive δ, including the wrap from the last back to the first, is strictly under 180 degrees, the offsets do not lie in an open semicircle: that deployment fails, and no reflection is tried. Otherwise cut at the largest gap (the gap that starts at the smaller angle, if two tie), take the ordinary median of the rotated values (the mean of the two central values when the count is even), and rotate that median back into (−180, 180]. That is the offset. Add it to every rebuilt listener bearing of that deployment before the 6-degree match. Do not add it when H2 is computed. H2 does not use a bearing except to choose the listeners.

**Case recovery.** A published case, one published listener at one published beginning, is recovered when some rebuilt beginning in the same recording lies within 2.0 s of the published begin and some rebuilt listener, after the offset, lies within 6 degrees of the published listener bearing (`abs(turn(difference)) <= 6`). Count each published case once.

- 2022 with 2024: at least 943 of 1,047 (90%). The earlier rebuild found 1,018 of 1,047 (97.2%) by holding the published bout bearings fixed and refitting axes. This check does not refit axes and does not hold those bearings fixed, so the floor is lower.
- 2023: at least 476 of 559 (85%). The earlier rebuild published no 2023 match, and the mast of 2023 leans 6.1 degrees.

**H2 and F on the rebuilt cases**, all of them, not only the ones that matched a published case. 2022 and 2024 are one pool of weeks. 2023 is its own pool.

- 2022 with 2024: H2 inside [−1.16, −0.16] points (the published −0.66, within 0.5). F p inside [0.1529, 0.2529] (the published 0.2029 from 19,999 sets, within 0.05).
- 2023: H2 inside [−1.35, −0.35] (the published −0.85, within 0.5). F p inside [0.1327, 0.2327] (the published 0.1827, within 0.05).

The check passes only when both deployments' recovery floors and both score bands and both p bands hold. Printing the rebuilt H2 of these three deployments is allowed, because those scores are already published. Printing an after-minus-before at a real beginning of any other deployment is not.

## What this study could detect

Decided before any real beginning outside the three spent deployments is scored. Made-up studies only, on the deciding listener tables of the primary set and, separately, of Virginia Canyons. `AE22023-705` is not in them. A made-up study never pairs a real beginning with the listeners of its own recording.

Two worlds, the `R` and `U` of T-5183 ([`experiments/onset-flip/plan.md`](../onset-flip/plan.md), built as in `make_study` and `put` of `tools/onset_bench.py`). Not the other six worlds.

- **Rings.** Recordings that passed the screens and still have at least one kept row after the examined beginnings are removed. Group by `(deployment, length >= 400)`. Do not mix deployments. Sort each group by recording stamp, shuffle it into a ring with the study's random generator, and give every recording the rows of the next recording in the ring. A recording in a week drawn for the m-th time gets the rows m places on. When m is a multiple of the ring size, it gets none. A ring of one recording therefore never keeps its own rows (`turn % 1 == 0` in `Rings.get`).
- **Weeks.** The sorted list of weeks that hold a recording with at least one listener. Draw as many weeks with replacement. A week drawn twice is two weeks of the study.
- **U.** After the move, each beginning is given a new whole second, uniform on `60 … length − 60`. That is `("minute", 0.0)` in `put`: the weight is `exp(0 * z) = 1`, the running sum of the onset seconds is walked from 60 upward, and the second is the first whose running sum is strictly above `random()` times the total. The beginning rules are applied again to the new times. Non-beginnings are dropped.
- **R.** The moved rows keep their own times. No new second is drawn.
- **Planted silence**, the two of T-5183, after the times are fixed and before H2 is read. For each listener, in the order of the listeners, one `random()`. If it is under 0.05, or under 0.10 in the other silence, the click counts in steps `floor(begin / 5)` through `min(floor(begin / 5) + 12, n − 1)` are set to 0. That is 13 steps, 65 s, when the recording has room. H2 still reads `round(begin / 5)`. The plant uses the floor and the score uses the round. Copy that difference. A later beginning is planted on top of an earlier one. Two copies of a recording are planted independently.
- **Order of random numbers.** One `random.Random(seed)` per study: shuffle each ring in sorted group order; draw the weeks; in U only, one `random()` per beginning in order of drawn week, recording stamp and `(begin, end, gap)`; if a silence is planted, one `random()` per listener per beginning in that same order.

**Level.** 8,000 studies with nothing planted, in R and in U, on each of the two sets. F is too generous in a world when the lower end of its 99.5% Wilson interval is above 5%, and too strict when the upper end is below 5%. The interval is `flip.wilson995`, `z = 2.8070337683438`. At 8,000 studies those cuts, computed before any of these studies are run, are:

- **Too generous:** k ≥ 455 of 8,000 (5.6875%). The interval at 455 starts at 0.050033. At 454 it starts at 0.049916.
- **Too strict:** k ≤ 345 of 8,000 (4.3125%). The interval at 345 ends at 0.049962. At 346 it ends at 0.050096.

Being too strict does not by itself fail the level check. It is printed. F has been checked at about 25 and about 55 weeks, so each set is checked on its own weeks, however many the count finds. A set with fewer than 8 weeks with a case is not saved by a level check that happens to pass.

**Sight.** 2,000 studies of each silence, in R and in U, on each set. The decision uses the silence of one listener in ten in world U only. The 5% silence and world R are printed and do not decide.

**Seeds.** A fresh block, disjoint from every range listed in the onset-flip plan (those run through 15,704,999, plus the older ranges named there). World stride 100,000. Eight thousand null studies, two thousand sight studies.

| Block | Set | Kind | World | Seeds |
| --- | --- | --- | --- | --- |
| 20,000,000 | primary | nothing | R | 20,000,000–20,007,999 |
| 20,100,000 | primary | nothing | U | 20,100,000–20,107,999 |
| 21,000,000 | Virginia | nothing | R | 21,000,000–21,007,999 |
| 21,100,000 | Virginia | nothing | U | 21,100,000–21,107,999 |
| 22,000,000 | primary | silence 5% | R | 22,000,000–22,001,999 |
| 22,100,000 | primary | silence 5% | U | 22,100,000–22,101,999 |
| 22,200,000 | primary | silence 10% | R | 22,200,000–22,201,999 |
| 22,300,000 | primary | silence 10% | U | 22,300,000–22,301,999 |
| 23,000,000 | Virginia | silence 5% | R | 23,000,000–23,001,999 |
| 23,100,000 | Virginia | silence 5% | U | 23,100,000–23,101,999 |
| 23,200,000 | Virginia | silence 10% | R | 23,200,000–23,201,999 |
| 23,300,000 | Virginia | silence 10% | U | 23,300,000–23,301,999 |

If a set has no recording that can enter a ring, or no week with a listener, the run prints `no study` for that cell and does not draw a seed.

## The decision

Written here as given. Sets are never pooled to reach a floor of weeks or of cases.

1. A set gets **no reading** if the pipeline check failed, if F is too generous in U or in R for that set (k ≥ 455 of 8,000), if the set has fewer than 8 weeks with a deciding case, or if a silence of one listener in ten is found in fewer than 50% of the made-up studies in world U (fewer than 1,000 of 2,000) at p ≤ .05. A set that cannot form a study has fewer than 8 weeks, or no study, and gets no reading.
2. If a reading is made: **found** at p ≤ .05 by F, two-sided. **Nothing found, and the test speaks against a net silence of one listener in ten** only when that silence is found in 80% or more of the made-up studies (at least 1,600 of 2,000 in world U). Otherwise **open**.
3. The primary set decides the page's verdict. Virginia Canyons is reported as secondary whatever it gives, including when it gets no reading.
4. No threshold, window or screen is changed after the count is seen. A rule that turns out to be needed later is added as a dated note at the end of this file, in a new commit, before any scoring, and the count under the earlier rule stays on the page.

`score` is the command that would apply rule 2 to the real deciding cases. It is not run in the work this plan starts. It must refuse to read the click files unless it is given `--plan-commit` of a commit in which this file contains the sentence "No threshold, window or screen is changed after the count", and the exact text `I have read the plan and no outcome was seen before`.

## What would make the prediction fail, and what this cannot exclude

The prediction that is tested, when a reading is made, is that the listeners' H2 residual at these beginnings is not a systematic shift. It fails if F finds the deciding primary score at p ≤ .05.

**Who qualifies.** A listener and a beginning as defined above, on a deployment of the primary set, in a recording that passed every screen of this plan, at a beginning that is not one of the examined beginnings and not a `WIL2020-371` case on a date shared with `2022`, `2023` or `2024`.

**When the study abstains.** Rule 1. Also when the pipeline check fails: the counts are still reported, marked unchecked, and no set is given a verdict.

**What a comparison that passes still cannot exclude.** The distance between caller and listener is unknown, and so is whether the listener heard the slow clicks. Whales that were silent are not in the listener rule. Up to a third of slow-click rows can be chance rows, as T-2038 measured by moving each slow click. One detector wrote every click. The half second of hidden clicks, already in the sound, pulls a change slightly downward. A state that is not in the minute before or the last 15 s is not removed by H2. At 8 kHz two whales in one direction are not separated by their pulses. At Virginia Canyons the caller may be no sperm whale even after the screens of this plan.

## What each command prints

The program is `experiments/onset-single-clicks/single.py`. The click folder is an argument. It is not a path written into this repository.

- `check DATA` verifies the hashes, then the pipeline check. It prints pass or fail against every threshold above, with the rebuilt case count, the H2 points and the F p. It does not read a deployment outside `2022`, `2023` and `2024`.
- `count DATA` prints the funnel, by place and by set, for all cases, for the reading without examined beginnings, and for the deciding reading. It prints weeks, beginnings, listeners, cases, recordings and rows, the loss at each screen, the 8 kHz and 16 kHz lines of the primary set, the night share at Virginia Canyons, the centres with no whale row, the recomputed examined-case count, and the `WIL2020-371` overlap line. It prints no residual and no after-minus-before.
- `sight DATA` prints, for each set and each world, the studies found, the Wilson interval, the generous or strict flag, and the share found under each silence. It then prints rule 1's decision for that set: a reading will be made, or not, and which clause failed. It does not score a real beginning.
- `score DATA` is the real reading. It is written and tested on made-up numbers. It is not run on the release in the work that produces the count and the sight.

At most eight processes.

## Neighbouring work

Pull request #5253, by another contributor, applies the first rule of T-2038, the plain difference of the minute after and the minute before, to 13 AEON recorders inside the Gulf of Maine, read from the sound. It shares no deployment with the sets of this plan. This plan reads the ADEON deployments off the south-eastern United States and `WIL2020-371` at Wilmington Canyon, from the single-click release, and it reads H2 with F rather than the plain difference.

T-5184 is the parent of this count. T-2986 owns the tables and the release. T-2038 owns the original test.

## What this plan does not do

It does not score a real beginning on the primary set, on Virginia Canyons, or on `AE22023-705`. It does not change a screen after the count. It does not pool sets. It does not drop the 8 kHz deployments to reach eight weeks. It does not add a reflection, a fitted axis, or a half-second deletion in order to pass the pipeline check.

## Notes added after the plan commit

**1 January 2027, while writing the program.** `bouts` in `slow.py` does not return the event starts of a kept row. This program does not recompute them. No screen uses them, and the half-second deletion is not applied. A later mask would have to recover those starts from the same gates, and would be a new note before any scoring.

**1 January 2027, while writing the program.** A `WIL2020-371` recording whose calendar date is also a recording date of `2022`, `2023` or `2024` is left out of the deciding primary population entirely (no rows and no listeners), not only its cases. Leaving its other rows in would let the beginning rule, applied again after that removal, turn one of them into a beginning the deciding count does not have.

**1 January 2027, while writing the program.** The made-up studies remove examined beginning rows, and the `WIL2020-371` recordings of the previous note, and then apply the beginning rule again, as the ring paragraph says. The deciding case count removes those beginnings from the list computed on the full row list. It does not add a beginning that appears only after that removal. `count` prints the recomputed number beside the deciding number when they differ.

**1 January 2027, while writing the program.** The night share uses the hour of the recording stamp, `int(stamp[9:11])`, the same clock as `design.py`. It is not the hour of the slow-click beginning.

**1 January 2027, while writing the program.** A recording that fails a recording screen is counted on that screen, and the clicks removed are the Parquet rows of those recordings. Rows, beginnings, listeners, cases and weeks are built only for recordings that passed every recording screen. On those recordings they are built after admission, again after the propeller drop, and again after the Virginia double-click drop. The Virginia scatter cut is applied on each of those three builds. The three readings and the examined-beginning filter use only the last build. Listeners are not rebuilt after an examined row is removed. `turn` is the lambda in `slow.py`, which maps 180 degrees to −180.

**1 January 2027, after the count.** The printed `listeners` of a reading is the sum, over recordings that remain in that reading, of the listener centres on that recording. A recording with centres and no beginning is included, and so is a recording whose beginnings were all dropped. It is not the number of centres that sit on a counted beginning. The case count is the beginnings that have at least one centre, times the centres of that recording. In `cases.csv` the `listeners` column is that per-beginning number, and its sum over the rows of one reading equals that reading's case count.

## Version 2, 1 January 2027, after the pipeline check of version 1 failed and before any real beginning was scored

This section was written after the pipeline check of version 1 had failed and after the counts of version 1 were seen. No real beginning outside the spent deployments `2022`, `2023` and `2024` was scored before it. A reader may therefore weigh the check of version 2 as a second attempt. The text above this section's heading, including the notes that follow the plan commit, is the plan of version 1 and is not rewritten. The outputs of the program at `47f8ca0691` are `first/check.txt`, `first/count.txt`, `first/sight.txt`, `first/cases.csv` and `first/attempts.md`. Version 2 does not hide them.

Nothing in version 1's thresholds moves. The recovery floors, the H2 bands, the F p bands, the level cuts 455 and 345, the sight floors 1,000 and 1,600, and rules 1 and 2 stay as written. What changes is where a caller comes from, the caller screens in C, and how a published listener is matched to a rebuilt one. If the check of version 2 fails, there is no version 3 in this pull request. The page then reports both failures, the counts are marked as coming from an unchecked pipeline, and rule 1 gives no reading.

### Reasons, each found after the outputs of version 1 were seen

**1. Found after the outputs of version 1 were seen.** The rows rebuilt from the release are mostly not the rows of T-2986. Version 1 ran `bouts` on the admitted clicks of the release. T-5184 and T-2986 use the committed tables `experiments/whale-minutes/slow/<deployment>.csv.gz`, and `tools/whale-minutes.md` says that all 1,069 rows of T-2038 are in them with the same beginning and the same number of clicks. In the recordings version 1 kept, on the 25 primary deployments: 284 committed rows, 306 rebuilt rows, and 115 pairs with beginnings within 2 s. At Virginia Canyons: 831 committed rows before any scatter cut, 151 rebuilt rows after the cut, 46 matched. On `AE22023-705`: 29, 32, 23. Examples: `HAT2018-501` 7 committed, 9 rebuilt, 0 matched; `JAX2018-494` 27, 36, 5; `WIL2018-379` 38, 37, 7. On the spent deployments the rebuilt beginnings exist for 485 of 591 published cases of `2022`, 426 of 559 of `2023` and 372 of 456 of `2024`. About a fifth of the published cases were lost before any listener was matched.

**2. Found after the outputs of version 1 were seen.** The clicks of the committed rows are in the release, at the bearing of the row. For each committed row, the clicks of the release in `[begin − 0.3, end + 0.3]` within 6 degrees of the row's `bearing`, divided by the row's `clicks` and capped at 1, have mean 1.00 on `2022`, `2023`, `BLE2019-705` and `JAX2018-494`, and mean 0.99 on the admitted clicks of `HAT2018-501`, `WIL2018-379` and `JAX2020-495`. The first click of the row is an admitted click of the release in 96 to 100% of rows. The committed rows and the release share one frame of bearings, also on `2022` and `2023`. The rows can be taken from the committed tables. Why `bouts` does not find them again was not settled. The release holds 0.3 to 2.4 more admitted clicks from the same direction for each slow click, and the rule of 2.5 s of quiet around a slow click is sensitive to that.

**3. Found after the outputs of version 1 were seen.** The published bearings of T-2038 are mirrored against the release on `2023` and `2024`, and rotated on `2022`. On row pairs matched in time (269, 242 and 378): on `2023` and `2024` the sums of the two bearings lie together (largest circular gap 355.0 and 350.0 degrees, 269 of 269 and 241 of 242 within 6 degrees of the median sum), and on `2022` the differences do (gap 351.5, 377 of 378 within 6 degrees). This is the documented fault `lander-mirrored` of `tools/known-faults.csv` together with the axes of T-2038. Version 1 forbade a reflection, so no listener of `2023` or `2024` could match. Given a found beginning, a published listener has a rebuilt listener within 6 degrees after that fitting transform in 467 of 485 cases on `2022` (rotation), 379 of 426 on `2023` (reflection) and 340 of 372 on `2024` (reflection).

**4. Found after the outputs of version 1 were seen.** Two properties of the callers that version 1 did not screen.

- The echosounder. `discoveries/sounder-beat.md` (T-4601): on ADEON frames at Cape Hatteras, Virginia Canyons and Jacksonville the recorder's own echosounder pings every 3 s in some recordings. Every second ping is a row with a gap of 6.00 s and almost no scatter. In the committed slow tables, rows with `scatter < 0.01` and `|gap − 6.00| <= 0.02`: 0 of 1,079 on `2022`, `2023` and `2024`; 41 of 369 on the other deployments outside Virginia Canyons (`HAT2018-501` 16 of 24, `HAT2019-378` 14 of 32, `JAX2018-511` 7 of 11, `HAT2017-509` 2 of 7, `HAT2018-381` 2 of 37); 16 of 871 at Virginia Canyons. Such a row is a machine, not a caller.
- The gate `low > 0.55` does nothing at 8 kHz. On the admitted clicks of `WIL2018-379`, `HAT2018-381` and `JAX2018-494` the share with `low > 0.55` is 100.0% (median `low` 1.00). At 16 kHz it is 48 to 74% (`WIL2019-532`, `HAT2019-378`, `BLE2019-705`). At 8,000 samples a second all energy lies below 4 kHz. At 8 kHz a row was any isolated click at a steady pace of 4.3 to 8 s, and 360 of version 1's 454 deciding cases came from those twelve deployments.

### A. Callers are the committed rows

Rows, with `begin`, `end`, `clicks`, `gap`, `scatter` and `bearing`, come from `experiments/whale-minutes/slow/<deployment>.csv.gz`, as in T-5184. They are not rebuilt with `bouts`. The program records the SHA-256 of each slow table it reads and checks it against this list before any row is used. A mismatch stops the run. The same check is made for every deployment the command touches, including the three spent ones.

| File | SHA-256 |
| --- | --- |
| `2022.csv.gz` | `b7fcd9d54edc153c152e2c20a80702ca43a23f6040ef965b215573fd75fa4bf7` |
| `2023.csv.gz` | `b8f6e8d79e20839d797ba36c27a8e0dc342124aa1391c2de930de434b53c8a46` |
| `2024.csv.gz` | `39181342d3873659dcbe44e20ec2690b48de3a44f3328665593ab44d67ee5114` |
| `AE22023-705.csv.gz` | `cf077614ccbaad56d2d364c3f70068f0121443ea550265cbc9a4d9bce9ced911` |
| `BLE2017-501.csv.gz` | `857c6dc30571c46299610ecdb29870cceeb2990cb6fb98ede02479314de1e26e` |
| `BLE2018-384.csv.gz` | `41487f63827bbc4092d06928448cc1823d205c597b1c9613fbdf5dee2102a5c0` |
| `BLE2018-508.csv.gz` | `7eaef47e2fd515f3b794acd465e94e3878a5b4f88b2133cde5c724c2f484383d` |
| `BLE2019-705.csv.gz` | `890ff18415bfc69bcf95e30ec61183269e0153ec87763442ecd060267951652a` |
| `CHB2017-507.csv.gz` | `b75abe37d9ce6491dab39ec50daff6b4ba079d0bedb967cd21e5cc5ff7f38d56` |
| `CHB2018-493.csv.gz` | `aed044de9f423136e51c3a9bdd3c2788e52efbec15d7a637b26c482e7cba43f1` |
| `CHB2018-507.csv.gz` | `65cc014e25a1c4a25b696197d486ab7d0fa62858a2255ad784e7c13217d570b5` |
| `CHB2019-706.csv.gz` | `9c56d32e34360976b26faf6d41e87c85e4dd541582eb8501f825d451c69d8a84` |
| `HAT2017-509.csv.gz` | `55b738bd190b2559d9bf4aca2edeaadf2a24dfd5d81cbba6d82b2e6df88c7474` |
| `HAT2018-381.csv.gz` | `53c54b924165d38d9467c5c40b85a74e9b2508037f24b3afd585a69b36d48306` |
| `HAT2018-501.csv.gz` | `626181132f25360074e741e4ec249cb81cec00c7ad98d9a03297e4c60ca604f7` |
| `HAT2019-378.csv.gz` | `d62583859bb50b0e57570a9d1da97e8c4a2b0a6f9fda4b6301fff0ce4a4b0d1e` |
| `JAX2017-504.csv.gz` | `384326edbbb0f8e64316e32b7faa740997aad9589074eb9c4b10d9506eac68a4` |
| `JAX2018-494.csv.gz` | `276b8252d88f52e345e952b292ce00832637ebacaeb403a3781f091360136170` |
| `JAX2018-511.csv.gz` | `67b5c891533330adad62bb58d045adbdc1c31e72cdca7c9d9b73f595370cfb68` |
| `JAX2020-495.csv.gz` | `252ed8912cfada3eaea395c0ab72aa52d9db39599a534ecb543f384e0ded54f7` |
| `SAV2017-510.csv.gz` | `afc5c429c3b4b9dd875850dddb3751249aa866f73357d7861881d40456d41452` |
| `SAV2018-505.csv.gz` | `64ab7bda1816c9f3cf6aca390cdd0a96e7ffe03f73348229c07a285980b5ffb9` |
| `SAV2018-509.csv.gz` | `389e93f606f9c9f316b9c6fd8607bf26978bc3780543496ce5bfc64b72021f22` |
| `SAV2019-679.csv.gz` | `38e9357e4474c10b02ac1da87661ea83d1d438bcb563d613845c4e402959b745` |
| `VAC2018-506.csv.gz` | `5c6dafd84e2e7fc9d87cd2647aaf6414885ec836e43f434f55292820f510e252` |
| `VAC2018-510.csv.gz` | `12888a25e9aa3fa8eff3c5a81c848fd5651f78f5cc56599e18a1a03618fd2044` |
| `VAC2019-510.csv.gz` | `960fb78a5e930635e7588f11a4959b650da24649b2a8928086c37d45d86d19de` |
| `WIL2017-511.csv.gz` | `4e6a92f1e375d3c3d733ab998eb13f2f71ada65c87ae5aff7790d6b4703a3940` |
| `WIL2018-379.csv.gz` | `5d829de759b7860c761fc8da090927c0f57729f888293b3ee33c3cc47fb597bd` |
| `WIL2018-504.csv.gz` | `ba313e6587d4db4ba52d76a24b76560b774cfd3ed0aca61fd34f5ff01c8006aa` |
| `WIL2019-532.csv.gz` | `62e8e522ee7757d15f471cb596f9d70d6cdf6008483bcdc0c9fcfbac30a9899e` |
| `WIL2020-371.csv.gz` | `7eb9ed5a88d16d464769b7b6efd17db52dcb542974a1c057b10cf25cb170bc8e` |

The recording screens 1 to 6 of version 1 are unchanged and act on the recording of a row. A row whose recording fails one of them is not a row of this pipeline. The click screens 7, 8 and 9 are unchanged. Screen 7 is the admission used by the frame check. Screens 8 and 9 still drop clicks before `listeners` is called. They also mark the whale ids used by caller screen 2.

`bouts` is not the pipeline. The program may call it once, inside `callers`, to print the comparison in I. Those rebuilt rows are not stored as callers, are not beginnings, and are not an input of H2, of F, or of a listener.

### B. The frame check, callers only, every deployment

For each committed row in a kept recording, take the admitted release clicks (screen 7) whose `second` lies in the closed interval `[begin − 0.3, end + 0.3]` and whose bearing is within 6 degrees of the row's bearing (`abs(turn(click − row)) <= 6`). Divide that count by the row's `clicks` and cap the quotient at 1. The deployment's frame share is the unweighted mean of those capped quotients. A deployment whose mean is strictly below 0.90 is left out of every reading and named. A deployment with no committed row in a kept recording passes, and its mean is reported as none. A row with no admitted click in the window has share 0. Every committed row in these 32 tables has `clicks` at least 1, which was read off the tables before the program. This check replaces nothing of version 1. It is the licence for A.

The same 0.90, the same 0.3 s and the same 6 degrees apply to the spent deployments. If one of them fails, it is named, it contributes no recovered case, and the pipeline check fails on that fact.

### C. Caller screens

Applied to committed rows in kept recordings, in this order. A row is counted at the first screen that drops it. The rows lost at each screen are printed by set and by deployment.

1. **Sounder.** A row with `scatter < 0.01` and `|gap − 6.00| <= 0.02` is the echosounder and is no caller. Both have to hold. `scatter == 0.01` stays. `|gap − 6.00| == 0.02` goes. T-4601's committed rule, in `experiments/sounder-beat/plan.md` and `experiments/sounder-beat/test.csv`, classifies recordings (`beat` where the beat must be, `short` where it was told and had no vote, `none` where it must not be). It is a rule about a recording and about the sound, not about a slow row, so it is not used as a screen. The 4 s beat at `AE22023-705` in that page is not a slow-row rule either, and it is not added. The default row rule above is the one that is used. The program prints the cross-table of this rule against that file: every committed row of the 32 tables, by whether the rule marks it and by the recording's class (`beat`, `short`, `none`, or `unlisted` when the recording is not in `test.csv`), and the same split for recordings that contain at least one marked row. The rule is not tuned on that table, and not on any listener quantity. The screen applies to every set.
2. **Propeller and Virginia double click.** A row is dropped when more than half of its own admitted release clicks, the clicks of the frame check, carry a whale id that screen 8 marks (propeller, every set) or that screen 9 marks (double click, Virginia set only). A click with `whale` −1 counts as unmarked: it is in the denominator and not in the numerator. Exactly half stays (`marked * 2 > total` is the test). A row with no admitted click in the window is not dropped by this screen. The two marks are one test. A click that carries either mark is marked once.
3. **Virginia steady rows.** At Virginia Canyons only, `scatter < 0.06`, from the committed column, as in version 1. `scatter == 0.06` stays. The primary set, `AE22023-705` and the spent deployments do not use 0.06.

A row that fails screen 1 or screen 2 is not a caller, but its direction still removes clicks within 15 degrees from the listeners of its recording, because what sounds there is not a hunting whale. The removal is the one already inside `listeners`: a click is kept only when `abs(turn(click − bearing)) > 15` for every such bearing. A Virginia row that fails only screen 3 does not remove listeners, as in version 1. A row that passes all three screens is a caller, and its bearing is passed to `listeners` with the others.

### D. Beginnings

The walk of version 1 (`60 <= begin <= length − 60`, strictly more than 90 s after the begin of the previous row, counted or not) runs over all committed rows of the recording, sorted by `(begin, end, gap)`, including rows that C drops. A beginning whose own row C drops is then removed.

The examined-beginning rule of version 1 is then applied to what remains, matched on these committed begins: a beginning is examined when its begin is within 2.0 s of an examined slow-row begin in the same recording. The whole beginning is left out. The deciding count does not add a beginning that appears only after a dropped row, or an examined row, is taken out of the list. The recomputed count, and the made-up studies, do that second walk: they keep only the rows C keeps, remove the examined rows, and apply the walk again. `count` prints both numbers when they differ. This is the note of 1 January 2027 on the recomputed beginnings, applied to the rows C drops as well as to the examined rows.

### E. Listeners and steps

Unchanged from version 1. `listeners` of `slow.py` runs on the admitted clicks after click screens 8 and 9, with the bearings named in C: callers, plus rows that failed screen 1 or screen 2, and not rows that failed only screen 3. The five-second steps are the steps of version 1. No half second is deleted. No bearing is recomputed from `x`, `y` and `up`.

### F. The pipeline check, version 2

Thresholds unchanged. Recovery at least 943 of 1,047 on 2022 with 2024, and at least 476 of 559 on 2023. H2 inside [−1.16, −0.16] and [−1.35, −0.35]. F p inside [0.1529, 0.2529] and [0.1327, 0.2327]. All six have to hold. H2 and F are still computed on every case the pipeline builds on these three deployments, not only on the cases that match a published row. Bearings are still not an input of H2. The score function is still the one version 1 checked against the published strings.

What changes is only how a published listener is matched.

- **Beginnings.** The beginnings made by D from the committed slow tables of `2022`, `2023` and `2024`. Screens C1, C2 and C3 do not apply to the spent deployments, except that C1 and C2 are computed and their loss is printed. If either would remove a published row, the program prints that row and keeps it for the check. A published row, for this sentence, is a committed row in a kept recording that C1 or C2 would drop and whose begin is within 2 s of a published bout begin in the same recording. The program also prints how many published cases have a beginning within 2 s.
- **One transform per deployment, fitted on callers only.** Pair each published bout of T-2038 with a committed row of the same recording whose begin is within 2 s. The pairing is the greedy one-to-one of version 1: candidate pairs sorted by `(abs(dt), stamp, published begin, committed begin)`, and a pair taken when neither row is already used. No listener enters the fit. At least 50 pairs are needed. With fewer, the deployment has no transform and recovers nothing. On the pairs, let the differences be `turn(published − committed)` and the sums be `turn(published + committed)`. If the differences have a largest circular gap of at least 180 degrees, the transform is the rotation by their circular median, the same median as version 1, added to every rebuilt listener bearing. Otherwise, if the sums have a largest circular gap of at least 180 degrees, the transform is the reflection `turn(c − bearing)` with `c` their circular median. Otherwise the deployment has no transform and recovers nothing. The gap test is the one `circular_median` already uses: a largest gap strictly under 180 degrees is no centre. A gap of 180 degrees is a centre. Differences are tried first. A deployment that has both is a rotation.
- **A published case is recovered** when its beginning is found (a beginning from the paragraph above, within 2.0 s, in the same recording) and a rebuilt listener, after the transform, lies within 6 degrees of the published listener bearing (`abs(turn(difference)) <= 6`). Each published case is counted once.

The reflection is the change version 1 refused. It is here because finding 3, read after that refusal, is the fault `lander-mirrored` on `2023` and `2024`, and a rotation on `2022`. It is fitted on caller rows only. It is not applied to a listener bearing when H2 is computed. It is not a new threshold.

**If version 2 fails, there is no version 3 in this pull request.** The page then reports both failures, the counts are marked as from an unchecked pipeline, and rule 1 gives no reading. A miss is written into `attempts.md`. No floor, band, cut or screen is loosened to make the miss go away.

### G. Unchanged from version 1

The sets and their membership. The recording screens and the click screens. The examined beginnings, now matched on committed begins. The three readings and which of them decides. The `WIL2020-371` departure. The week. H2 and F. The worlds `R` and `U`. 8,000 null studies and 2,000 sight studies. The Wilson cuts 455 and 345. The guard of `score`. Rule 1 and rule 2, word for word:

1. A set gets **no reading** if the pipeline check failed, if F is too generous in U or in R for that set (k ≥ 455 of 8,000), if the set has fewer than 8 weeks with a deciding case, or if a silence of one listener in ten is found in fewer than 50% of the made-up studies in world U (fewer than 1,000 of 2,000) at p ≤ .05. A set that cannot form a study has fewer than 8 weeks, or no study, and gets no reading.
2. If a reading is made: **found** at p ≤ .05 by F, two-sided. **Nothing found, and the test speaks against a net silence of one listener in ten** only when that silence is found in 80% or more of the made-up studies (at least 1,600 of 2,000 in world U). Otherwise **open**.

The twelve deployments at 8 kHz stay in the primary set that decides. Dropping them is not a way to reach a floor.

### H. Fresh seeds

New blocks, disjoint from every block of version 1 (20,000,000 through 23,301,999) and from every range of the onset-flip plan (those run through 15,704,999, plus the older ranges named there). World stride 100,000. Eight thousand null studies, two thousand sight studies. The seed is the start of the block plus the study's index, as in version 1.

| Block | Set | Kind | World | Seeds |
| --- | --- | --- | --- | --- |
| 30,000,000 | primary | nothing | R | 30,000,000–30,007,999 |
| 30,100,000 | primary | nothing | U | 30,100,000–30,107,999 |
| 31,000,000 | Virginia | nothing | R | 31,000,000–31,007,999 |
| 31,100,000 | Virginia | nothing | U | 31,100,000–31,107,999 |
| 32,000,000 | primary | silence 5% | R | 32,000,000–32,001,999 |
| 32,100,000 | primary | silence 5% | U | 32,100,000–32,101,999 |
| 32,200,000 | primary | silence 10% | R | 32,200,000–32,201,999 |
| 32,300,000 | primary | silence 10% | U | 32,300,000–32,301,999 |
| 33,000,000 | Virginia | silence 5% | R | 33,000,000–33,001,999 |
| 33,100,000 | Virginia | silence 5% | U | 33,100,000–33,101,999 |
| 33,200,000 | Virginia | silence 10% | R | 33,200,000–33,201,999 |
| 33,300,000 | Virginia | silence 10% | U | 33,300,000–33,301,999 |

Side lines that decide nothing, for the thirteen 16 kHz deployments of the primary set alone. Those deployments are `BLE2018-384`, `BLE2019-705`, `HAT2018-501`, `HAT2019-378`, `JAX2018-511`, `JAX2020-495`, `SAV2018-509`, `SAV2019-679`, `CHB2018-507`, `CHB2019-706`, `WIL2018-504`, `WIL2019-532` and `WIL2020-371`. The program checks that `recorders.csv` gives each of them 16,000 samples a second and gives the other twelve primary deployments 8,000. A disagreement stops the run.

| Block | Set | Kind | World | Seeds |
| --- | --- | --- | --- | --- |
| 34,000,000 | primary, 16 kHz only | nothing | R | 34,000,000–34,007,999 |
| 34,100,000 | primary, 16 kHz only | nothing | U | 34,100,000–34,107,999 |
| 34,300,000 | primary, 16 kHz only | silence 10% | U | 34,300,000–34,301,999 |

No silence of 5%, and no silence of 10% in R, is drawn for this side line. The block 34,200,000 is not used. The side line is not pooled with the primary set, is not an input of rule 1, and is not a reason to drop the 8 kHz deployments. A deployment that fails the frame check is left out of the side line as well.

### I. Printed, and deciding nothing

- The share of admitted clicks with `low > 0.55`, by deployment and by sampling rate, with the sentence that the gate cannot act at 8 kHz: at 8,000 samples a second all energy lies below 4 kHz. Version 2 does not apply `low > 0.55` to a committed row. The share is a property of the column, not a screen.
- The count, the level and the sight of the 16 kHz part of the primary set, from the seeds in H. They decide nothing.
- Rebuilt rows against committed rows, the comparison of finding 1, as a record of why A was needed. For each deployment, in the recordings that pass screens 1 to 6: the committed rows before the caller screens and before the Virginia scatter cut; the rows `bouts` returns on the admitted clicks, and at Virginia Canyons only those of them with `scatter < 0.06`; and the greedy one-to-one pairs whose begins differ by at most 2 s. Totals by set, including the spent deployments. This comparison does not choose a screen.

### What each command prints, version 2

`callers DATA` prints the frame check, the caller-screen losses, the sounder cross-table, the `low` shares and the rebuilt comparison. It prints no residual and no after-minus-before. `check`, `count`, `sight` and `score` print what version 1 named, from the committed rows, and `check` also prints the transform, the published rows that C1 or C2 would have removed, and how many published cases have a beginning within 2 s. `count` prints the 8 kHz and 16 kHz lines of the deciding primary reading. `sight` prints the side line and marks it as deciding nothing. The derived folder is an argument. A derived table written by version 1 is not read: the program writes schema 2 and refuses any other schema. At most eight processes.

`score` keeps the guard of version 1. It is not run on the release in this work.

**1 January 2027, while writing the version 2 program, before any run.** The share of admitted clicks with `low > 0.55` is taken over every click in the Parquet file that passes screen 7, including clicks in recordings that fail screens 1 to 6. It is a property of the column at that sampling rate. `callers` prints `scope=file` on each of those lines. A missing `low` is not counted in the numerator, because `NaN > 0.55` is false, the same reading version 1 used for the gate. The share is not a screen.

**1 January 2027, while writing the version 2 program, before any run.** Section C says `scatter == 0.06` stays. That sentence conflicts with version 1, which keeps a Virginia row only when its scatter is strictly under 0.06. The program follows version 1, as the brief for this section required. A Virginia row with scatter greater than or equal to 0.06, including equality, is screen 3. It is not a caller and it does not remove listeners. A row just under 0.06 is not screen 3. The primary set, `AE22023-705` and the spent deployments still do not use 0.06.

**1 January 2027, while writing the version 2 program, before any run.** A deployment that fails the frame check is stored with its committed rows and its caller screens, and with no listeners. Every case reading of it is empty, including the 16 kHz side line. `score`, which this run does not run, uses the deciding walk of section D: the walk over every committed row, then drop a beginning whose row is not a caller, then drop an examined beginning. It does not add a beginning that appears only after a dropped row is removed. The made-up studies keep doing the second walk, on caller rows with examined rows removed.

**1 January 2027, after both pipeline checks had failed.** Two counts were made that no version of this plan names, by a separate program, [`after.py`](after.py), on committed tables alone: how many published bouts of T-2038 have a committed slow row of T-2986 that begins within 2 s in the same recording (915 of 1,069), and in which minute of the hour the rows of caller screen 1 begin (all 57 between 0.8 and 8.1 minutes after a full hour). They change no rule, no count and no verdict of this plan. They are on the page as counted afterwards.

**1 January 2027, when the pull request had its number.** The placeholders for the owner, the pull request and the track in the first paragraph of this file were replaced by @lari4, #5538 and T-5538. Nothing else of the text above was changed; the plan as first committed is `553f975021`, and version 2 is `6667fd499c`.

**1 January 2027, after the review of the pull request.** Five notes on the text above, which stays as written. They change no rule, no count and no verdict.

- *The gate at 8 kHz (finding 4 and section I of version 2).* The text says that the gate `low > 0.55` does nothing and cannot act at 8 kHz because all energy lies below 4 kHz. What was observed is narrower: all 10,368,142 admitted clicks at 8 kHz pass it. `low` is not constant there. 782,858 of these clicks (7.55%) have another value than 1.00, the lowest 0.56, and 3 of the 6,748,504 clicks that are not admitted do not pass. The sentence planned in section I is no longer printed. `callers` prints these numbers in its place, in the lines `low_values`. @DenisSergeevitch found the fault.
- *The rows of T-2038 (finding 1 of version 2).* The text says that, by `tools/whale-minutes.md`, all 1,069 rows are in the committed slow tables. That page says it of the clicks with the directions used by T-2038. In the committed tables, which have the corrected directions, 915 of the 1,069 have a row that begins within 2 s, and the check of T-2986 finds 957 by overlap in time.
- *`score`.* The text says that `score` would apply rule 2. As written it checks the plan commit, the confirmation and `pipeline pass=yes`, and then prints H2 and p. It does not read `sight.txt`, so it would not hold back a set to which rule 1 gives no reading for its level, its weeks or its sight, and it does not print found, nothing found or open. It was never run. A later plan has to add both before it uses this command.
- *What `count` prints.* Version 1 printed rows, beginnings, listeners, cases and weeks after each click screen. Version 2 prints the loss at the caller screens in rows, and at the click screens in clicks only. What these screens remove in beginnings, listeners, cases and weeks is not shown for version 2.
- *The sight of version 1.* The primary set of version 1 found the silence of one listener in ten in 1,166 of 2,000 studies, above the floor of 1,000, and version 2 in 809. The difference comes with the callers, which were chosen after the counts of version 1 were seen.
