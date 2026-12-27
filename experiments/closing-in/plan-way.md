# Third plan · Do sperm whales hunt in the Gulf of Maine, and how suddenly do they lower their voice?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any buzz of these recordings was looked for. **Public since 08:03 UTC (3a6a2880eb), changed once before the count, see the [end](#what-was-changed-before-the-count).**

## What was wrong before

**The [first count](into.txt) did not always read the whale that buzzed.** It took the one that falls silent where a buzz begins. A loud buzz stands in the click list of its own whale, so that whale does not fall silent there, and a neighbour that happened to pause was taken. Our adviser asked for a check, and the side of the buzz's own clicks gives it ([whose.py](whose.py), [output](whose.txt)): **30 of the 53 were right, 19 lay nearer to another side, for four there is no sure side.** Among the right ones one of 17 buzzes of whales under 11 m was run into, and four of five of longer whales. So the answer of the first plan stands on fewer whales than we said, and the [second count](silences.txt) could not tell.

**The check opened a better way to listen.** If one knows where a whale is, the four hydrophones can be aimed at it and added up. That sum finds 92% of the known clicks in the middle of a buzz, single directions as before a tenth. Now a buzz needs no list. We can look for buzzes ourselves at every whale that is loud enough, and every click on the way has a level.

## Why

**1. Do they hunt there?** Large males come far into the Gulf of Maine, into 224 to 244 m of water. Females and young whales with tags dive to 400 to 1,200 m ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)), males off Norway hunt near the surface as well ([Teloni and others 2008](https://doi.org/10.1016/j.jembe.2007.10.010)). In the Gulf one whale over 160 m of water was heard to click faster and weaker for some 20 s, and "could be transitioning from clicks to creaks" ([Tran and others 2014](https://doi.org/10.1121/1.4874601)). A creak or buzz is an attempt to catch something. NOAA's center in Woods Hole looked for them with towed hydrophones in 2023 and [found 12](https://www.noaa.gov/office-education/hollings-scholarship/stories/whats-buzz-my-internship-studying-sperm-whale-foraging-using-passive-acoustics), "as they indicate instances of active foraging". In a short search we found no count for the Gulf.

**2. How suddenly does a whale lower its voice as it closes in?** Buzz clicks are weaker, 179 to 205 dB against 220 to 236 ([Madsen and others 2002](https://doi.org/10.1007/s00265-002-0548-1)). [Fais and others 2016](https://doi.org/10.1038/srep28562) speak of "a sudden change in click rate and output level" in six whales with tags, though "most usual clicks were clipped in the recording". The whale of Tran took 20 s. **So how often is it sudden?** A hydrophone far away does not clip.

## The recordings

All in which [listen.py](../whale-minutes/listen.py) followed a whale with usual clicks of 25 dB or more, at the recorders that ran at 16 kHz: 735 recordings at 24 recorders from Florida to Jordan Basin, 273 of them in the Gulf. Five more are no longer found under their names. [hear.py](hear.py) reads them again: one beam at each whale, 4 to 7.6 kHz, every click from 5 dB over the noise on. And up to two beams 40 degrees aside, at the same height, where no whale is followed.

**The rules were made on the 173 recordings of [T-3287](../../theories/current/buzz-ends-in-sound.md)** (@maksim201242). All days on which T-3287 listed or searched buzzes are left out at Blake Escarpment and Savannah Deep. Jacksonville and Wilmington have no vote, because T-3287 found fast clicks there that may not all be sperm whales.

## The rules ([way.py](way.py))

- **A click** of the beam has 7 dB or more over the noise of its second, and the four hydrophones agree in it to 0.7 or more (1: the same wave). An echo of a usual click is left out: it comes at the same distance, to 3 ms, as after three or more of the six usual clicks around
- **A buzz** is found by its rhythm, no level is asked: a row with no gap over 0.22 s (the limit of Teloni 2008 and Fais 2016), and in it twelve clicks whose middle gap is 0.15 s or less and seven in ten of whose gaps are much like the one before. Rows less than 2 s apart are one buzz. If several beams hear it, it belongs to the one in which it is loudest
- **Loud time** is the time in which the usual clicks of the whale have 36 dB or more in the beam, middle of 20 s before and after
- **The fall.** Usual is the middle level of the nine clicks before the last eight, itself 36 dB or more over the noise, after 17 steady gaps. From the last click less than 4 dB under it to the first one 12 dB or more under it whose next 0.7 s stay there in the middle: **at once,** if one click or none lies between

**Does the program do that?** We planted buzzes with a known way into the sound of the sea floor, at their true side, with the usual clicks as listen.py may have them, strong echoes among them ([plant.py](plant.py), [output](plant.txt)):

- Usual clicks of 36 dB: 286 of 318 buzzes are found that are 15 to 23 dB weaker. At 40 dB and more 408 of 414. At 32 dB only 28 of 96, so whales weaker than 36 dB do not count. **Buzzes that are 25 to 35 dB weaker are missed even at 40 dB,** 1 of 24. So what we hear is less than what there is
- **In the Gulf, with 0.35 s of the real echoes of each click, 242 of 252.** Usual clicks with all their echoes and no buzz make no new one in 222 minutes, 126 of them in the Gulf
- A fall within one click is read as at once in 259 of 265, one over six clicks in 33 of 311, whatever the pace does. **With the echoes of the place it is 26 of 183, in the Gulf 17 of 103.** So if half the falls were sudden, some 56% would be read as sudden. Without a fall it reads none in 53 of 53

On the days of T-3287 it hears 20 buzzes in an hour of loud time, 18 without those in which loud usual clicks go on, one in the beams aside, 77% of the listed ones that lie on the side of a whale of any loudness, and reads 68% of the falls as at once (52 to 83), 39% with no click on the way.

## The questions

Days at a recorder are drawn whole, 95%.

1. **Do they hunt in the Gulf of Maine?** Buzzes heard in an hour of loud time at its entrance, 85 km inside and in Jordan Basin together, less those in the beams aside. **Lower end over 10: yes. Upper end under 10: fewer than 10 an hour are heard,** which is not the same as no hunting. Otherwise, or with less than two hours or ten days, it cannot be told. The mark is about half of what males off Norway have: 19 in an hour of clicking, the middle of 40 tags on which people marked the buzzes ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)), half of these tags 10 to 32
2. **Is the voice lowered at once?** Share among the buzzes with a steady loud row before them, a buzz that never falls by 12 dB counts as no. Every day one vote. **Lower end over 60%: as a rule at once,** 60 and not 50 because of the slow falls that are read as sudden. **Upper end under 50%: as a rule not.** Otherwise it cannot be told

**Each answer must hold twice,** with all buzzes and without those in which the loud usual clicks go on: from half a second after its start on, clicks no more than 6 dB under those of the 20 s before come at half their pace or more. That can be a neighbour on the same side, or echoes that fooled the rule. The worse one of the two decides.

Without a vote: each place, the Gulf without each of its places, the length of the whale, how long the fall takes, level against pace, how deep it falls.

**We expect** 12 an hour in the Gulf and 65% at once.

**What we know already:** which whales were followed, how long, how loud and how large, and the count of the [silences](silences.txt) of some of them. For the planting we took loud usual clicks out of 27 recordings of the Gulf. Nothing about buzzes there.

**It is counted once.** SHA-256 of hear.py `3f1ad06ecd347137a8e9c7e3c2593803016734eccaf2921fe43b1bbcf89ad0a0`, of way.py `8da3ee51c50098bee692dd00897cdfb58be2607849b1884cf4f035bedc79a37e`.

## What it cannot say

- **That a buzz caught something,** or that every catch needs a buzz
- **How many whales hunt there.** We hear the loud ones, perhaps the same few males on several days
- **How loud the whale is itself.** One hydrophone hears a narrow beam from one side, and Madsen saw more than 20 dB between two platforms for the same click. A whale that turns its head away is a fall as well. "At once" takes up to a second, the time from one usual click to the next
- That two rows are two attempts, or one row one

## What was changed before the count

At 08:12 UTC, after the last points of our adviser, a second model (GPT-6.3 Astra). Nobody had looked for a buzz in these recordings yet.

- Each answer must hold twice, see above. Before, a buzz counted even if the loud usual clicks went on through it, as in C017 of the pilot, where 15 of them come in the time of the buzz
- An echo is also known if listen.py itself had taken a strong one for a click. Before, that switched the rule for echoes off
- Any twelve clicks that fit the rule make a buzz, not only the most regular twelve
- The planted buzzes are read with the usual clicks as listen.py would have them, not as they were planted, and deeper falls were planted, too

## Added after the count

27 December, 08:34 UTC. **The pilot hears 18 buzzes in an hour of loud time, 17 without those in which loud usual clicks go on,** not 20 and 18 as it says above. Those came from a trial that left out one of the four recorders. Nothing in the count depends on it. And the pilot was made of recordings that T-3287 lists because there is a buzz in them, so its rate is too high for any other day.

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: plan 08:03:17 (3a6a2880eb), changed 08:10:15 (e72e503a9c).*
