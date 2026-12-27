# One hydrophone shows four in ten of the hunts that four show

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-single.md) public before anybody looked at the pictures. No specialist has looked at them yet.

**Most recorders on the sea floor have one hydrophone. We took 180 buzzes, the sound of a whale closing in on prey, that had been found with four hydrophones aimed at a whale that is followed. Each was drawn twice, as the four hear it and as one of them does. Two blind readers saw 128 of them with four. Of these they saw 54 with one: 42% (33 to 51%).** In 60 moments at which our rule finds nothing they saw none, in either way.

![Four moments, each twice. With four hydrophones on the left a buzz stands as a bright patch after a row of single clicks. With one hydrophone on the right the patch is fainter in the first two and gone in the other two.](single.png)

*Left with four hydrophones, right the same seconds with one of them. The upper two were seen both ways, the lower two with four only. They are the first ones of the shuffled list in which the usual clicks of the sperm whale stop as well.*

| | Drawn | Seen with four | Of these with one as well |
| --- | ---: | ---: | ---: |
| **All** | 180 | 128 | **54, 42%** (33 to 51) |
| Gulf of Maine | 47 | 39 | 20, 51% (35 to 66) |
| Off the south-eastern USA | 133 | 89 | 34, 38% (28 to 49) |
| The sperm whale is known and its usual clicks stop | 93 | 63 | 23, 37% (23 to 49) |
| Loud ones, 16 dB or more over the noise in the sum of four | 27 | 20 | 15, 75% (53 to 93) |
| The four are aimed at the whale from whose side the buzz comes | 153 | 107 | 43, 40% |

**By our rule it stays open whether one hydrophone shows less than half of them,** because 51% is still in the range. Seen in both ways 54, with four only 74, with one only 1, in neither 51.

**Not seen for certain is not nothing.** "Seen" means that both readers are sure. Of the 74 that only four hydrophones show, both call 48 at least "perhaps" with one, and only 15 are a "no" for both. If "perhaps" is enough, 3 of the 60 moments without a buzz pass as well.

## What follows for a count with one hydrophone

- **No buzz in the picture is no sign that there was none,** even at the right second
- **Do not hold such a count against one from an array.** And say of either [how near and how deep](far.md) the whales were
- **Draw the mean, not a sample.** In our first pictures each point showed one moment of 8 ms and let the others go. Faint clicks got lost, and few buzzes could be seen at all. Here each point is the mean of 24 ms. `draw` in [hunt.py](hunt.py) does it in three lines

## What it does not say

- **How many hunts one finds in hours of sound.** Here the reader is shown the second
- **How many are made.** These are buzzes that four hydrophones had found
- **How it is with faster recorders.** This sound ends at 8 kHz. The energy of a buzz has its middle near 15 kHz ([Madsen and others 2002](https://doi.org/10.1007/s00265-002-0548-1)), so near the whale 48,000 samples a second may show more
- **That each was made by a sperm whale.** Dolphins buzz as well. The fourth line of the table has those for which most speaks

**How it was done.** One buzz from each of 180 recordings, by lot, so recordings count alike. Which of the four hydrophones, by lot. GPT-6.3 Astra and Claude Fable 5.2 read the pictures by [these words](look-single.txt), and no reader had the same moment twice. A buzz is seen if both are sure. 95% from whole days ([program](single.py), [every answer](single.csv), [output](single.txt)). The buzzes are from [this table](buzzes.md).

Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA.
