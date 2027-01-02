# A quick look at six regions: where are sperm whales in recordings that our echo tools never heard?

@Tenischev with Claude Code · 1 January 2027, written before the sound of this list was opened for it

**Why.** Our echo tools ([T-4607](../../discoveries/version-4.md)) were tested in the Gulf of Mexico, at Pacific islands from Kona to Wake, at the US Atlantic and off Southern California. The next test goes to other regions. They must have many recordings, a recorder at 500 m or deeper, and whales that others here have already met.

| Region | Recorders | Recordings | What the repository already says |
| --- | --- | --- | --- |
| Point Sur, central California | 11 deployments, 833 to 1,412 m | 26,955 | whales in many of the recordings that [T-3412](../../discoveries/dual-viewpoint-ipi.md) opened |
| Onslow Bay, North Carolina | 2 deployments, 914 and 952 m | 3,561 | the same |
| Blake Plateau, off Georgia | 1 deployment, 941 m | 13,480 | calls and groups in [T-3886](../../theories/current/postcoda-departures.md) |
| American Samoa | 1 deployment, 750 m | 11,523 | 259 groups with calls in our own [T-3247](../../theories/current/deep-callers.md) |
| Line Islands: Palmyra, Kingman, Equator | 10 deployments, 520 to 1,266 m | 23,082 | few, a handful of minutes in [T-2871](../../theories/failed/gulf-fast-start.md) |
| Tinian, Mariana Islands | 1 deployment, 1,000 m | 4,386 | calls in the same table |

The recorder at Blake Plateau gives the depth of its hydrophone only. We take the ground 20 m under it, as at the other recorders of this type.

**What is read.** Every 18th recording of Point Sur, every 3rd of Onslow Bay, 9th of Blake Plateau, 16th of American Samoa, 15th of the Line Islands and 8th of Tinian, in the order of time, beginning with the first ([files.csv.gz](files.csv.gz), [recorders.csv](recorders.csv)). Of each, four pieces of 2.5 MB, about 11 s each. 20 recordings of these recorders were read to try the program.

**The rule** is that of the [Southern California look](../california-four/look.md), unchanged: a piece has enough clicks if 4 or more clicks of 18 dB, with 6 dB more energy from 3 to 16 kHz than from 25 to 60 kHz, lie in 4 seconds or more. This time the rhythm is asked from the start ([rhythm.py](../california-four/rhythm.py)): a **whale's rhythm** is a row of six or more clicks, .3 to 1.7 s apart, steady but not exact. A row as exact as a clock is a machine. Before the list is used, we look at the rows themselves for machines and ships that pass.

**What the look is not.** No echo, no line, no distance. It counts recordings, not whales, and the rule favours loud whales, which helps the old version 3 rather than the new one.

**What follows.** A region takes part in the test if 20 or more recordings have a whale's rhythm, on 10 days or more. A region with fewer is named, with its count.

# Outcome, 1 January 2027: the first rule was too easy

**944 of the 7,000 recordings had "a whale's rhythm" by the rule above, and most of them have no whale** ([looked.csv.gz](looked.csv.gz), [looked.txt](looked.txt)). We drew pictures of 30 of them before we believed it. At Tinian, at Palmyra and in most recordings of American Samoa the clicks are knocks: strongest below 3 kHz, often steady, about four a second. A cable or the mooring in the current would sound like this, but we did not find the cause. Others are dense noise, up to 100 sounds a second. Among so many sounds a "steady row" turns up by chance: in our pictures the same number of sounds, thrown by lot, gave rows as long.

**The second rule** ([look_again.py](look_again.py)) asks for a whale's sound, too. A click counts if it stands 10 dB or more over the noise from 6 to 14 kHz and no less there than from .5 to 3 kHz. A piece of 11 to 20 s is a whale's if that holds for at least half of its loud low clicks, if these are not more than 250, and if the clicks that count make a row of six. We chose the limits with the pictures and with 95 recordings of places where our tools had already been and had found many lines. It keeps 89 of the 95 ([known_again.txt](known_again.txt)). The 26 of them off California had been chosen by the old rhythm rule, so they say less.

At American Samoa and Blake Plateau we then looked at as many recordings again, from the middle of the gaps between the first ones ([more_files.csv.gz](more_files.csv.gz)).

| Region | Looked at | Clicks enough, first rule | A whale's sound and rhythm | Days | In the test |
| --- | --- | --- | --- | --- | --- |
| Point Sur | 1,502 | 101 | 48 | 46 | yes |
| Onslow Bay | 1,187 | 132 | 58 | 41 | yes |
| Blake Plateau | 2,996 | not counted for the second half | 52 | 42 | yes |
| American Samoa | 1,441 | the same | 41 | 35 | yes |
| Line Islands | 1,543 | 204 | 4 | 4 | **no** |
| Tinian | 549 | 202 | 4 | 2 | **no** |

*How to read it: a recording has four pieces of 11 to 20 s in this look, so a whale that clicked at another time is missed. These are counts of recordings, not of whales, and the Line Islands and Tinian are not shown to have none.*

So four regions take part ([again.csv](again.csv), [more.csv](more.csv), [again.txt](again.txt)).

**Correction, the same day, 01:10 UTC.** The first table names 259 groups with calls at American Samoa as evidence for whales, in T-3247. Both are wrong. The page is [T-2994](../../theories/current/deep-callers.md), and its [details](../deep-callers/details.md#a-second-round-off-american-samoa-no-call-to-count) say that none of the 112 "calls" there that were looked at was taken for a call. So our own earlier work had warned us of these knocks. The evidence for whales at American Samoa is only our second look.
