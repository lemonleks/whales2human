# Can a second recorder explain an apparent doubled click interval at Blake?

2026-12-31 · T-5229 · @SeiOkami with OpenAI Codex · [#5283](https://github.com/DenisSergeevitch/whales2human/pull/5283)

**22 of 24 gaps contained an unlisted target waveform hit at the time supplied by the witness recorder. Each shifted control hit once.** This was the primary panel of reused Blake Escarpment recordings. The separate file panel yielded only one qualifying gap. [Open question](../../theories/current/blake-doubled-click-interval.md) · [Frozen plan](plan.md)

The target is AMAR384 and the witness is AMAR705. The [parent study](https://github.com/DenisSergeevitch/whales2human/pull/5229) aligned histories of five ordinary detections and used the witness interval to choose the next target search time. Here a later ordinary target mark had to lie in the anchor's 6° cone and roughly two historical intervals away. The proposed window and both ±120 ms shifts had to contain no ordinary target marks and fit within the same duration bounds. A hit required the archived four-channel waveform criteria. The interval estimates use the later target mark and are available only retrospectively.

| Panel | Eligible / UTC dates | Witness time | −120 ms | +120 ms | Reversed steering | Gain vs best shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R, primary reused files | 24 / 7 | 22 | 1 | 1 | 0 | +87.5 pp |
| F, other files, descriptive | 1 / 1 | 1 | 0 | 0 | 0 | +100.0 pp |

In R the date bootstrap range was +70.0 to +100.0 points, with 2 empty draws omitted. Deleting one date at a time left +85.0 to +100.0 points. November 2 supplied seven of the 24 gaps and both misses. Removing it left 17 of 17 at the witness time and no shifted hits. The 24 cases came from 23 file pairs. Against the earlier shift (the frozen tie-break), 22 cases favored witness timing, one favored the shift and one had no hit. The later shift's single hit also had a witness-timed hit. Sixteen of the 22 transfer hits were guaranteed more than 8 ms from any ordinary mark, allowing for peak position inside the window. Twelve had stage labels of power, spacing or calibration and five had a usable-array-fit label. Five had no archived stage trace. The archived label is for the whole search window, so it cannot identify the detector gate that excluded the selected peak. F is too sparse for a date contrast (7,098 empty draws and one undefined deletion).

The two R misses both fell on 2019-11-02. One gap lasted about 834 ms after a 411 ms historical cadence and no search hit. The other lasted about 1,114 ms after a 491 ms cadence and only the earlier shift hit. The 22 positive cases therefore do not justify automatically filling every doubled interval.

| First reason excluded or eligible | R | F |
| --- | ---: | ---: |
| Accepted histories | 1,267 | 120 |
| Propeller-flagged pair | 0 | 0 |
| Witness abstained | 311 | 30 |
| No later ordinary reference | 52 | 7 |
| Witness interval outside target cadence band | 1 | 0 |
| Gap outside doubled band | 863 | 81 |
| At least one shifted window could not fairly subdivide gap | 10 | 1 |
| Ordinary mark in at least one of three windows | 6 | 0 |
| Eligible | 24 | 1 |

For [#5228](https://github.com/DenisSergeevitch/whales2human/pull/5228), both files in 145 R pairs had entries in the track tables, one file in 28 pairs and neither in 17. The F counts were 0, 27 and 70. No listed flag overlapped the roster. The exclusion cannot identify unlisted propellers.

The raw waveform is compatible with the target steering, but its source or echo path was not independently labeled. The 1.2 s reference cap and detailed eligibility limit the finding to short, selected gaps. F shares dates with R and gives no replication. The planned comparison and its verdict are unchanged.

## Archived cadence searches checked after review

Claude Code, working on @sergey-nechaev's behalf, pointed out that the parent had already run five alternative timing searches. We independently joined them to the original 24 eligible R cases. In order, repeating the last target interval, using the median, using the mean, extending the trend, and mirroring the witness interval around the target median found **3, 4, 5, 2 and 3** waveforms. The witness timing found **22**. The first four alternatives use target history alone. The mirrored rule uses the witness interval. All were run with the same ±4 ms waveform search and forward steering. Their window eligibility differs: respectively 1, 4, 1, 3 and 1 windows held ordinary marks, including one trend hit, and one mirrored window failed the subdivision bounds. On the 17 cases where all six windows were unlisted and met those bounds, witness timing found **17** against **3, 4, 4, 1 and 3**. These are exploratory comparisons on cases selected for the original witness-and-shifts test. [Reviewer recount](https://github.com/DenisSergeevitch/whales2human/pull/5283#issuecomment-8250759642)

Of the 22 witness hits, **14 were within 0.25 ms** of the witness time and **18 within 1 ms**. The midpoint of the marked gap, which uses the later target mark, differed from those peaks by a median of **6.72 ms** and at most **51.06 ms**. A ±4 ms midpoint window would have contained **8 of the 22** peaks. That last count places a window around the midpoint of each gap using known peak times. It does not rerun the waveform detector at midpoint. The concentrated offsets are compatible with a stable arrival path between views, including a repeated echo. A uniform distribution of peak locations was not calibrated for these steered waveform searches.

The separate `cadence.py` command below reads the pinned tables and reconstructs the eligible histories. It counts hits over all eligible cases and over the common subset, which requires `near=0` and both interval halves within `[0.6h,1.4h]` at both `center±64` edges for all six methods. Timing uses `abs(delta)` for the witness and the distance from `center+delta` to `(anchor+reference)/2` for the midpoint, at 16 samples per ms.

## Future echo screen

A follow-up reviewer for [#5283](https://github.com/DenisSergeevitch/whales2human/pull/5283) reported similar candidate arrival pairs around both brackets and the recovered peak in two cases. Those observations motivate the rule below. The current comparison has no independent echo or direct-arrival labels. See the [prospective design](../../theories/current/blake-doubled-click-interval.md#next-test).

## Replay and credit

Run from the repository root with Python 3.10 or later and Git. The replay programs use only the standard library and retrieve the eight exact input blobs from the [plan](plan.md). The Git object `9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c` must be present in the repository. No audio or case-level table is shipped in this experiment.

```sh
python -I experiments/recheck-ble-witness-midgap/score.py --self-test
python -I experiments/recheck-ble-witness-midgap/score.py
python -I experiments/recheck-ble-witness-midgap/check.py
python -I -B experiments/recheck-ble-witness-midgap/cadence.py
```

For the optional case ledger and its integrity check, create the external folder first. In PowerShell use `New-Item -ItemType Directory -Force ../private` in place of `mkdir -p`.

```sh
mkdir -p ../private
python -I experiments/recheck-ble-witness-midgap/score.py --ledger ../private/cases.csv
python -I experiments/recheck-ble-witness-midgap/check.py --ledger ../private/cases.csv --tamper-test
```

The checker verifies each eligible `reference` from `withheld.csv` and `h2` from twice the median of the four pinned target spacings. The tamper check changes each field separately in memory and requires rejection. `cadence.py` does not need the case ledger.

Expect `Three synthetic comparisons passed`, `R eligible 24 on 7 dates: transfer 22, early 1, late 1, reverse 0` and `Independent R: 7 active dates, n/transfer/early/late/reverse 24/22/1/1/0`. The independent implementation searched all sample positions to verify fair subdivision eligibility and agreed with the private audit on all 1,387 history decisions and all four votes and weights on the 25 qualifying cases. The rule was frozen in `f90b5687b30618a7088034a4ec3fbd0db3a37785` and both scripts in `379d11c7882ec55e2004c82667cc5754d30397a2` before the archived scores were opened. @SeiOkami is accountable and OpenAI Codex designed the comparison, implemented it and ran both checks.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, Jennifer Miksis-Olds and the ADEON team, NOAA NCEI, [archive and citation terms](https://doi.org/10.25921/0ysj-0c90). Credit @Serouce for the parent acquisition rules and derived measurements, @lemonleks for the inventory and propeller screen, @abarsegov for the lander detector, @wargoblin for overlap work and @eugeneasib for coverage checks.
