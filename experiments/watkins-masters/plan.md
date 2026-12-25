# Plan · Whole Watkins tapes: enough cases to test W01 without annotators?

@ponikarovskii with Claude Code (Claude Opus 5.6) · 24 December 2026 · written before the sound of any scoring tape was opened

## Question

[W01](../../discoveries/closing.md) says that a first long gap from click nine on forecasts the end of a call. Its call ends were marked by people. @egbred's [gate](../w01-watkins-gap/GATE.md) ([#1680](https://github.com/DenisSergeevitch/whales2human/pull/1680)) asked whether the public Watkins cuts can test W01 with no annotator, and found 1 clean opening where 45 were needed.

The public cuts are short pieces of long tapes. The New Bedford Whaling Museum gave us permission to use the whole tapes, 26 to 29 minutes each, with every hydrophone in its own file. **Do the whole tapes hold enough cases?** This plan applies #1680's gate to them. It also counts what [#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415) was short of: a second whale that can be followed while another one calls.

## Tapes

William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. Dates are the museum's. All 22 tapes are in [tapes.csv](tapes.csv), all files with checksums in [inputs.sha256](inputs.sha256).

- **Development:** 5 April 1990 (90018, 90019, 90021) and 14 October 1990 (90036, 90040). They never score. Only 90018 and 90040 have been opened.
- **Scoring:** 17 tapes of ten dates: 12 November 1981, 9 and 11 November 1983, 20 and 21 March 1984, 1 February 1987 (2 tapes), 2 May 1987 (5), 3 April 1990 (2), 6 April 1990, 5 May 1994 (2). Of these, only file headers, sizes and checksums were read.

Tapes that arrive later are not added to this count. They would need their own plan.

**Already seen.** Everything on 90018 and 90040. #1680's openings on public cuts of 20 and 21 March 1984. My own count of clean openings from published click times of public cuts: one on 20 March 1984 (84015), none known for any other scoring tape.

## Which whale made the click

Two hydrophones that share a clock hear a click with a delay that depends on its direction. Channels 1 and 2 share a clock, and so do 3 and 4. The two pairs drift apart by 0.3 to 3 ms a second, so they are never merged. 81019 has three channels and is read as 1-2, 1-3 and 2-3.

[separate.py](separate.py) does this for one pair:

1. **Detect.** Band 2 to 15 kHz (Butterworth, order 4, forwards and backwards). Square root of the Teager energy, averaged over 0.5 ms. Peaks above the median plus 6 median absolute deviations of each 2 s, at least 3 ms apart. The channel whose peaks stand out more is the reference.
2. **Leave out electrical pulses.** A 2 s window is dropped on both channels if, on either one, at least 12 clicks are detected and at least 30% of them have another one a mains period away (one period for the window, 14 to 18 ms, within 0.15 ms).
3. **Delay.** From 1 ms before to 3 ms after a click, whitened cross-correlation (GCC-PHAT) against the other channel, lags up to 60 ms. Up to 12 peaks of height 0.07 or more, 0.5 ms apart. A delay within 0.15 ms of zero is dropped as electrical.
4. **Follow.** The four highest peaks of a click are candidates if 0.12 or higher. A candidate's support is its own height plus the heights of all candidates within 0.3 ms from other clicks up to 1 s away, and it needs two such clicks. In order of height times support (support counts up to 6), the first candidate within 0.4 ms of a source joins it. A source's delay is the median of its last seven, and it stays open for 3 s. If none fits, the best candidate starts a new source.
5. **Second chance.** Sources of fewer than five clicks are dissolved. A click left over joins a source of five or more if that source has a click within 0.6 s, the loudness differs by less than 3.5 times from the median of the eight around it, and one of its peaks (0.07 or higher) or a click detected on the other channel is within 0.3 ms of the source's delay there. The closest source wins. What is left keeps its short source.
6. **Tidy.** Within a source, a weaker click less than 12 ms from a stronger one is dropped. A source is an echo, and dropped, if 60% or more of its clicks follow clicks of one louder source by the same lag (up to 60 ms, within 0.6 ms).

**A train** is a run of clicks from one source. It ends with 0.6 s of silence from that source, as in #1680. The 100 ms gap never ends a train.

## The count

Only clicks one to nine of a train are looked at. Later clicks only decide where the train ends.

- **Opening:** W01's rule. Gaps one to eight at least 15 ms, gaps one and two at most 230 ms, and a pace of 30 to 60 ms: the median of gaps one to six, or of the six after the larger of the first two if that one is 100 ms or more.
- **Clean:** no click of another source within 5 ms of the span of clicks one to nine. The other source needs at least five clicks, as chance pairs are not whales.
- **One pair a tape:** the one in which the larger share of clicks was given to a source. Never chosen by openings.
- **Copies:** an opening whose eight gaps all agree within 1 ms with one on another tape of that date counts once.
- **Chance:** the second channel is shifted by 20, 47 and 133 s and all steps run again. If the mean of the three has more than a tenth of the real openings, the tape does not count.
- **Two time bases**, as in #1680: tape time, and time multiplied by hum / 60 Hz. The hum comes from #1680's [hum.py](../w01-watkins-gap/hum.py), blocks of 20 s. One rule differs, because one bad block in 84 upsets a standard deviation: a channel counts if at least half of its blocks lie within 0.5% of their median. The tape takes the median over its channels. Without one it stays on tape time.

**GO** needs at least 45 clean openings on scoring dates, with at least five on each of at least four dates, at both time bases. Otherwise it is **NO-GO**: the counts are published and W01 is not scored on these tapes.

#1680 also asked for 25% clean among openings on development dates. Here it is 11 of 39 on 90040 and none of none on 90018. That share describes how crowded a tape is. The count above already requires clean openings, so I report the share and do not decide by it.

## After a GO

Scored once, on clean openings of scoring dates, with #1680's rule:

- **Forecast:** at the click that ends the first gap of 100 ms or more, from the gap ending at click nine on. Only forecasts at click 12 or later count. It is right if the train has at most two more clicks.
- **Peers:** other clean trains of the same date that reach that click with no gap of 100 ms from click nine on, elapsed time within 100 ms and pace within 10 ms. The three nearest by elapsed difference plus four times pace difference. Their share that ends within two clicks is the expectation E, and O is what happened.
- **It holds if** there are at least 20 forecasts with peers on at least four dates, O − E is at least 3 and at least 0.15 per forecast, it stays above zero without the best date, and more dates have O above E than below. At both time bases.
- **One rule added: a missed click.** A whale that fades loses clicks, and one lost click makes a long gap just before the train "ends". That would look like W01. So O − E must also stay above zero without the forecasts whose long gap is 1.6 times the gap before or more. This cut removes 264 of 266 planted losses in [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941).
- With fewer than 20 forecasts it is too few cases. Anything else is a failed prediction on these tapes.

[gate.py](gate.py) refuses to score without a GO. On W01's own published table its scorer gives #1680's numbers: 71 forecasts, 51 with peers, 49 right against 30.00. The added rule leaves 43 of the 51, 17.33 above expectation. On 400 made-up sets in which a long gap falls at any click with the same chance, #1680's rule held in 25.

## A second whale to follow

`gate.py listener` runs the program of #1415 unchanged on the sources of all tapes and prints its own gate: the bouts to expect with codas moved by minutes. It needs 60 bouts on six dates. **I will not score that question here.** The count goes to @yesetsissenov, whose test it is.

## What the development tapes show

| | 90018 | 90040 |
| --- | ---: | ---: |
| Pair used, clicks, given to a source | 3-4, 43,435, 36% | 3-4, 14,942, 59% |
| Openings, clean | 0, 0 | 39, 11 |
| Openings with the second channel shifted | 0, 0, 0 | 0, 0, 0 |
| Mains hum | 61.7 Hz | 66.1 Hz |

- **Planted trains** ([inject.py](inject.py): real loud clicks of the tape in trains of 12, at a new delay, seeds 1 to 3). Found whole, with no click missing or added: 105 to 179 of 420 loud ones and 52 to 112 of 417 quiet ones, by tape and pair. So the count is too low rather than too high.
- **Asked of the other pair.** `gate.py confirm` looks for the nine clicks on the pair that was not used, at any one offset up to 6 s, and asks whether seven of them come from one direction there too (within 0.3 ms). On 90040 it says yes for 4 of 11 clean openings, 17 of 28 others and 2 of 40 runs of nine random clicks. It is strict: several of the seven refused ones have one steady direction but fewer than seven strong peaks. It is reported for the scoring tapes and decides nothing.
- **Second whale:** about four bouts to expect on the two tapes together.

## What this cannot show

- Two whales in the same direction look like one. The other pair can catch that only in part.
- The museum's date is the only sign of independence. Tapes of one date count as one date.
- Hum gives the speed of the tape against the machine that added the hum, not the speed at sea.
- A NO-GO says nothing about W01. A GO says only that the test can be run.

## Commands

```sh
python3 -I gate.py OUT separate MASTERS 81019 83022 ...   # MASTERS/<tape>/*CH1.wav ...
python3 -I gate.py OUT count tapes.csv
python3 -I gate.py OUT confirm tapes.csv MASTERS
python3 -I gate.py OUT listener tapes.csv
python3 -I gate.py OUT score tapes.csv                    # only after a GO
python3 -I inject.py CH3.wav CH4.wav 1 2 3
```

Python 3.10 or newer with NumPy, SciPy and SoundFile. No sound is published. The sources, delays and click times will be, after the reading of W01 is settled.
