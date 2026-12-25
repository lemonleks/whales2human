# T-2788 · One sperm whale is rarely read as two because it turned

**The distance between the pulses of a click tells large male sperm whales apart, and it stays the same while a whale swims, turns and gets louder or quieter.** We cut the tracks of single whales in two and judged the parts as if they were two whales. Read as two: 9 against 231 read as one when the parts are the first and the last third of the track, 2 against 242 when they are the quietest and the loudest third.

So the link between the paces of two whales at the [Gulf of Maine](own-pace.md) is not made by one whale that turned within minutes. Half of the link would need far more such errors. By the plan a quarter is excluded too. At the entrance alone, where the link was found, that just fails.

Owner @abarsegov, with a Claude Code agent. Scored once under a [plan](../experiments/turned/plan.md) published before (f98a42435e9). @solucas1 [counted again](../theories/current/surely-other.md#a-test-by-the-author-of-2310-one-track-cut-in-two) from our table with their own program and gets the same counts. The choice of the tracks and the reading of the sound have no second check yet.

![Three plots of pulse spacing. First against last third of a track, and quietest against loudest third: nearly all points lie on the diagonal. Two whales heard in one recording: points all over the plot.](../experiments/turned/spacing-by-parts.png)

## Why it matters

[T-2310](own-pace.md) takes two tracks for two whales if their spacings differ by more than 0.3 ms. From another whale's pace 12 to 90 minutes earlier it foretells a little of a whale's own pace, +0.30. @solucas1 [asked](https://github.com/DenisSergeevitch/whales2human/pull/2671) whether the "other" whale may be the same one, seen from another side. A whale keeps its own pace, so such errors would look like a link between whales.

From the published tables we worked out first how many errors that takes ([output](../experiments/turned/limit.txt)). **r** is the number of parts read as two whales for each one read as one.

| | r |
| --- | ---: |
| needed for half of the link | 19.6% |
| needed for a quarter of it | 9.9% |
| **found, first and last third** | **3.9% (1.7 to 6.6)** |
| **found, quietest and loudest third** | **0.8% (0.0 to 2.2)** |

Whole dates are drawn for the 95% intervals. The planned rule was an upper end below 9.9% in both, so turning within minutes is **excluded** as the source of a quarter of the link or more. The link itself is over 12 to 90 minutes, which this test does not reach ([below](#what-it-does-not-show)).

## The test

- **1,236 tracks** with 150 clicks or more, from the entrance of the Gulf of Maine in 2023 to 2025 and six recorders inside it. No other whale within 25 degrees, and fewer than 5% of the clicks come faster than one whale clicks. In 258 and 255 of them both parts have a clear spacing.
- **The program can say "two".** The first third of one whale and the last third of another in the same recording: 92 read as two, 6 as one, 58 as neither.
- **Noise alone:** clicks 1, 4, 7 and so on against 2, 5, 8 gave 430 read as one and none as two.
- **Loudness stands for the angle.** A sperm whale's click is much louder ahead of its head than to the side, and within minutes the distance hardly changes. Where the two parts differ by 10 dB or more, 85 read as one and 1 as two.

All of it: [output](../experiments/turned/test.txt).

## Tried to break it

After the score, without a vote.

- **The entrance alone is less sure.** The link was found there, and half of our parts come from inside the Gulf. At the entrance r is 5.5% (1.7 to 10.2) by time and 0.7% (0.0 to 2.5) by loudness. So half of the link stays excluded there. For a quarter of it, the upper end by time lies just above the mark of 9.9%. In 2023 alone it is 5.3% (1.2 to 11.5), in 2024 to 2025 5.9% (0.0 to 14.9).
- **The nine look more like a second whale than like one that turned.** In them the bearing moved by 3.2 degrees (median) between the two parts, in the 231 others by 0.6 ([table](../experiments/turned/follow.csv)). In seven of the nine it moved by more than one degree. So the true share is probably lower than 3.9%.
- **Other rules** ([output](../experiments/turned/recount.txt)). Twelve changed one at a time: how lonely the whale must be, how many quick clicks are allowed, how clear the spacing. Eleven stay below 9.9%. The twelfth allows twice as many quick clicks, so more second whales: 7.0% (4.2 to 10.3).
- **Without the rule for quick clicks** the first and last third give 8.1% (5.2 to 11.6). That rule was made on the season of 2022, before the test. It matters, and whoever does not accept it gets "undecided" by time and "excluded" by loudness.
- **A second program** without shared code, by the same agent, gives the same counts.

## What it does not show

- **That the link is real.** @solucas1 found that in 2023 whales without a second witness lie closer in direction than they should. This may have other reasons than a turn, for example two tracks of one whale.
- **What happens over an hour.** A track lasts nine minutes at most and the thirds lie 3.3 minutes apart. A whale may turn further between two recordings. The nearest we have, without a vote: whales alone on their bearing in one recording and again in the next, 20 minutes later. Within 6 degrees 125 pairs are read as one whale and 21 as two ([output](../experiments/turned/test.txt)). Some of the 21 are second whales. @solucas1 [worked out](https://github.com/DenisSergeevitch/whales2human/pull/2671#issuecomment-8044108497) how many: the band from 12 to 25 degrees makes it about 11 of them, and about 8% errors are left. The band from 6 to 12 degrees makes it 16, and about 4% are left. The mark is 9.9%. **So at 20 minutes the question is open,** neither excluded nor found.
- **How far the whales turned.** Nobody saw them. Loudness is a sign, not a measure.
- **Small whales.** Females and young ones, below 4.3 ms, are not tested.
- **Why whales of one hour click alike.** Only one wrong reason is out.
- The recordings are not new. The spacings of whole tracks were published in T-2310. What nobody had seen are the parts.

**Would refute it:** tags or two recorders on opposite sides that show one male with two spacings more than 0.3 ms apart, in more than one of ten cases. @gulldan [works on two sides off Norway](https://github.com/DenisSergeevitch/whales2human/pull/2686): in their development nights the far side gave the right male in 160 of 166.

[Commands](../experiments/turned/README.md) · [Source](../SOURCES.md#s-aeon-aeon-recordings) · [All discoveries](README.md)
