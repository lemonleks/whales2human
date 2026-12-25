# W01 · Which Dominica calls count twice?

**Two.** Rows 2206 and 2494 of [S01](../../SOURCES.md#s01-dominica-dialogues) are one call heard on two tags, and so are rows 2208 and 2496. With each call counted once [W01](../../discoveries/closing.md) has 69 of 72 Dominica forecasts right instead of 71 of 74. The finding stands.

W01 takes two rows for one call if two tags of one date hold them, they have the same number of clicks and every gap agrees within 2 ms. If a click was marked at another place on the second tag, both rows stay and the call counts twice.

The clocks of the tags show it. The calls that both tags hold with the same gaps, to 0.5 ms, give the difference between the two clocks. The program takes the nearest such call, because the difference drifts, on sw090a and sw090b by 0.16 s in eight hours. A row of the other tag is a second view if it starts where this difference puts it, to 5 ms. The program reads calls of 4 to 41 clicks and needs three common calls whose differences lie within 0.3 s.

Two pairs pass the opening rule of W01 on both tags. They come from sw090a and sw090b on 31 March 2015.

| Rows of S01, the header is row 1 | Clicks | Start against the clock | Marked at another place |
| --- | ---: | ---: | --- |
| 2206 and 2494 | 20 | 0.5 ms | click 8 by 8.6 ms, click 16 by 4.9 ms |
| 2208 and 2496 | 19 | 0.8 ms | click 4 by 6.5 ms, click 12 by 12.3 ms |

The other 35 clicks agree to 0.2 ms. During both calls another whale makes a call of five clicks, rows 2205 and 2207 on one tag, 2493 and 2495 on the other. At all four places sw090b gives the two whales one and the same mark, a [double mark](../../theories/current/double-marks.md). On sw090a one of the four has it as well.

In both views the forecast comes at the same click, with one click left and the same similar calls. So the counts do not depend on which view stays.

| | Eligible | No forecast | Within two of forecasts | Matched, against expected |
| --- | ---: | ---: | ---: | ---: |
| S01 as published | 115 | 41 | 71 of 74 | 52 of 54, 32.67 |
| **S01, each call once** | **113** | **41** | **69 of 72** | **50 of 52, 31.83** |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) as published | 109 | 39 | 65 of 70 | 49 of 51, 31.17 |
| **S19A, each call once** | **108** | **39** | **64 of 69** | **48 of 50, 30.83** |

S19A holds the second pair as rows 2174 and 2461. Of the first pair one view lists a click twice there and does not pass the opening rule, so that call already counts once. If clicks closer than 1 ms are merged first, as in [#2127](../../discoveries/ending-2005-2012.md), S01 has 75 of 78, and 73 of 76 with each call once.

## Could there be more?

We found no third call. Where this way of comparing clocks does not work:

- **16 April 2014.** sw106a and sw106b share no call. But the tag-on times in S19A set their clocks, to 2 s by cameras ([#2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)). By them the first call on sw106b comes more than two hours after the last on sw106a.
- **24 April 2014.** sw114a and sw114b share no call, and neither holds one that qualifies.
- **19 March 2015.** sw078a and sw078b share no call, and sw078b holds none that qualifies. Between sw078a and sw078c the difference jumps by up to 47 ms, too much for the 5 ms. No qualifying call of one overlaps a call on the other.
- **20 May 2018.** The sheets carry no clock of the recording. [T-749](../../theories/current/two-tag-labels.md#which-recordings-overlap) compared the sound of the two tags. The only two overlaps are with clips that W01 leaves out.

**For other analyses:** by the same rule two tags share 360 calls of four clicks or more on the launch dates, and the 2 ms rule keeps 93 of them twice. Apart from the two above none qualifies for W01, but analyses of shorter calls may count them twice. Pages that reuse the Dominica calls of W01, such as [T-184](../../discoveries/closing-ceiling.md), hold the two calls twice. We have not changed those pages.

## Earlier work

@unomat20b had grouped the second pair by the clock ([#1378](../../theories/current/turns-long.md)). The program of [#303](../../theories/failed/phase-witness.md) by @weals-theater had paired the first, and @aumkara followed up its 8.6 ms ([#1343](../prefix-timing.md)) and found the doubled click in S19A ([#1187](../w01-overlap.md)). @weals-theater had also asked for a pairing that does not rest on the rhythm ([T-833](../../theories/current/blind-view.md)). New here is what the two pairs do to the counts of W01.

## Replay

```sh
python3 -I experiments/second-view/second_view.py experiments/closing.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/second-view/second_view.py experiments/closing.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

Python 3.10 or newer, no packages, a few seconds. Expected output: [S01](results/s01.txt), [S19A](results/s19a.txt). Checksums of both tables are in [inputs.sha256](../inputs.sha256). The scoring is `score_calls` in [closing.py](../closing.py), W01's own. Only the screen for second views differs.
