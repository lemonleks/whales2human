# Plan: is one sperm whale ever read as two, because it turned?

Written on 2026-12-24, 17:01 UTC, before any reading by parts outside the season of 2022 was looked at. Owner @abarsegov, with a Claude Code agent.

**Why.** Large males click with a spacing between the pulses that tells them apart. [#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310), [#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311) and what builds on them call two tracks *two whales* if their spacings differ by more than 0.3 ms and neither shows a trace of the other's. **The rival** ([#2671](https://github.com/DenisSergeevitch/whales2human/pull/2671), @solucas1, undecided): a whale may show one spacing from the front and another from the side. Then one whale that turned would count as two, and its own steady pace would make the link between whales: another whale's pace 12 to 90 minutes earlier foretells a whale's pace by +0.30.

**The test.** One whale followed without a break is one whale. We read the spacing in parts of its track, each part by itself, and judge the two parts by the rule of #2310 as if they were two tracks.

- **Whales:** every track with 150 clicks or more and no other track within 25 degrees in the same recording. **Not only those with a clear spacing as a whole:** a whale that turned halfway shows two spacings, reads as unclear and would be missed.
- **One whale on the bearing.** A second whale within 3 degrees goes into the same track. It gives itself away by its clicks: hunting whales click every 0.4 s or more slowly, two of them often within 0.3 s of each other. So fewer than 5% of the gaps between clicks may be below 0.3 s ([`gaps.py`](gaps.py), from the times alone). A turn of the head does not make such gaps.
- **By time:** the first third of the clicks against the last third.
- **By loudness:** the quietest third against the loudest. Within minutes the distance hardly changes, but a sperm whale's click is up to tens of dB louder ahead of the head than to its side. So loud and quiet clicks of one whale mostly differ in the angle of the head.
- **Without a vote, for noise alone:** two thirds dealt in turn, clicks 1, 4, 7 and so on against 2, 5, 8.
- Both parts must have a clear spacing by the rule of #2310, as both tracks must there.
- **r** = parts read as two whales for each one read as one whale. Dates drawn 4,000 times, 95%.

**How much would matter** ([`turned.py limit`](limit.txt), from the published tables only). Of 3,677 pairs of tracks 12 to 90 minutes apart, about 896 are one whale read as one. We put strangers of other days in the place of the "other whales" and let some be the same whale with its usual change of pace. Misreading makes a quarter of the link, +0.075, at **r = 9.9%**, and half of it, +0.15, at **r = 19.6%**. The audit used the same two marks.

| Outcome | Rule, both splits, test recordings | Reading |
| --- | --- | --- |
| Excluded | upper end of r below 9.9% in both | turning, as far as it shows within one track, makes less than a quarter of the link |
| It matters | lower end of r above 19.6% in one | misreading can make half of the link or more |
| Undecided | else | |

The test counts only if the program can say *two whales* at all: parts of different whales of one recording more than 25 degrees apart must be read as two at least twice as often as one.

**Development:** the entrance in 2022 ([output](development.txt)). By time 77 read as one and 1 as two, r = 1.3% (0 to 4.4), by loudness 86 and 2, r = 2.3% (0 to 6.2). Without the rule for gaps 142 and 8 by time, r = 5.6% (1.9 to 10.8). There we looked at the tracks read as two whales one by one. In the five we followed click by click the direction moves by half a degree to three degrees when the spacing changes, and some clicks come within 0.3 s of the last one, so these look like two whales. The rule for gaps was made from this.

**Test:** all other recordings of `who.py`: the entrance in 2023 and in 2024 to 2025, and six recorders inside the Gulf, 2022 to 2024. Nobody has seen their spacings by parts. The recordings are not new: the spacings as a whole are published in #2310.

**Closest work:** @gulldan ([#2686](https://github.com/DenisSergeevitch/whales2human/pull/2686)) reads the same clicks off Norway from two places kilometres apart, so from two sides at once. On their development nights the far spacing belongs to the right male in 160 of 166 cases. #2671 follows whales that fall silent and come back on their bearing within a recording: 55 read as one, 7 as two, about as many as second whales would give.

**Without a vote:** all whales alone on their bearing without the rule for gaps, parts 6 or 10 dB apart, 4 minutes or more apart, tracks unclear as a whole, the entrance and the inside each. And whales alone on their bearing in one recording and again in the next, 20 minutes later: how many are read as two within 6 degrees, against 12 to 25 degrees, where most are other whales.

**What the result cannot show.** A track lasts nine minutes at most, and nobody saw the whale turn: loudness is a sign of it, not a measure. A second whale on the same bearing that clicks only when the first is silent passes the rule for gaps and counts as misreading, so r may be too high. Whales of less than 4.3 ms are not tested. Each part has a third of the clicks, so it is read less surely than a whole track in #2310. And an excluded misreading does not say why whales of one hour click alike.

`pull.py` streams the recordings and scores nothing, `turned.py read` makes `parts.csv.gz`, `gaps.py` makes `gaps.csv`, then `turned.py score 2022` and `turned.py score test`.
