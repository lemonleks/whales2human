# Fourth plan · What is in the pauses?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any buzz or pause of these recordings was looked for. Same recordings, same beams and same rule for a buzz as in the [third plan](plan-way.md).

## Why

A diving sperm whale clicks once or twice a second and now and then falls silent for some seconds. Is that a hunt whose buzz nobody hears, or a break? For somebody who counts hunting by sound this decides everything. NOAA's Northeast Fisheries Science Center went through 44 dives recorded with towed hydrophones off Georges Bank, took the nine in which one whale could be told from the others, and found 12 buzzes that can be heard, 15 possible ones and **133 pauses** ([AMAPPS report for 2023](https://repository.library.noaa.gov/view/noaa/61801), section 6.2). Off Norway "some pauses between usual clicks simply do not contain creaks" ([Madsen and others 2002](https://doi.org/10.1007/s00265-002-0548-1)). How many is not said there.

**Tags can tell.** On 40 tags off Norway people marked every buzz ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)). Between their usual clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) lie 20,074 pauses of 5 to 40 s. **30% of them hold a buzz,** in half of the tags 21 to 44%. Of those over 20 s it is 56% ([output](pauses-tags.txt)).

**Can the sea floor tell as well?** On the days of T-3287, on which the rules were made, we hear a buzz in 11% of the pauses if the usual clicks of the whale have 25 to 30 dB in the beam, in 19 and 28% up to 33 and 36 dB, and from there on in 32% (25 to 38), no more at louder whales. That is the share of the tags. If it comes again on other days and at other places, a loud whale can be read like one with a tag, and its silent pauses are silent.

## The test ([pauses.py](pauses.py))

**A pause** is 5 to 40 s without a usual click, after eight or more in 20 s and before five or more in 20 s. Usual clicks are those less than 8 dB under the middle one of the 20 s around. **It holds a buzz** if one begins in it, or in the second before. If two beams follow the same whale, the louder one counts.

**The question: do most pauses of loud whales hold a buzz?** 36 dB or more in the beam, all days that T-3287 has not used, all places. Days at a recorder are drawn whole, 95%.

- Lower end over 50%: **most of them do**
- Upper end under 50%: **most of them hold none that is heard**
- Otherwise, or with fewer than ten days, it cannot be told

Without a vote: the share by loudness, by length of the pause and by place, and whether it agrees with the 30% of the tags.

**We expect** 32%.

**It is counted once,** after the third plan's count is done or before it, it makes no difference to either. SHA-256 of pauses.py `843c1722d6d755f4c7e402f9417ba3c9c659393c0f084fd778b9a2e34a644221`, of way.py and hear.py as in the third plan, `8da3ee51c50098bee692dd00897cdfb58be2607849b1884cf4f035bedc79a37e` and `3f1ad06ecd347137a8e9c7e3c2593803016734eccaf2921fe43b1bbcf89ad0a0`.

## What it cannot say

- What a whale does in a silent pause. It can breathe air back into its nose to go on clicking, listen, or swallow
- That nothing was hunted. Buzzes 25 dB and more under the usual clicks are missed even at 40 dB ([plant.txt](plant.txt)), and some prey may need no buzz
- What NOAA's pauses are. Their array, distances and rule for a pause differ

## Added after the count

27 December, 08:34 UTC. 30% is the share in the middle one of the 40 tags. Of all 20,074 pauses together it is 34%, and that is the number to hold against the sea floor, where all pauses are counted together. The 32% of the pilot come from recordings that T-3287 lists because there is a buzz in them.
