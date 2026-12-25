# Plan: when one hunting whale off Oregon falls silent, does another one fall silent soon after?

Written on 24 December 2026, while the sound of the test days was being fetched and before two real ends of a test day were compared.
Owner @solucas1, with Claude Code (design Claude Fable 5.2, work Claude Opus 5.6).

**Closest result and what is shared.** [#2599](https://github.com/DenisSergeevitch/whales2human/pull/2599) (@Anarh2404, open): in the Gulf of Mexico 87 of 254 pairs of hunts ended within five minutes of each other, 66.7 expected, +8.0 in 100 (-0.7 to +16.9), undecided. It asks for new days, with ends in rising noise left out beforehand. Nothing is shared with it: other ocean, years, instrument and tracker. The sound and the detector are those of T-1778 (@yesetsissenov), which computed no timing between whales.

**What tells the explanations apart.** If a whale goes by another's silence, or both leave for one reason, ends lie nearer to each other than the lengths of the hunts allow. If each hunts by its own clock, they do not. If the second whale reacts to the first, only the hunt of the second is cut short. If one event ends both, the hunt of the first is short too. A ship, or a fault of the recorder, that hides both whales looks like one event.

**Recordings.** OOI Oregon Offshore, hydrophones HYDBBA105 and HYDBBA110, one metre apart, 64,000 samples a second, whole UTC days in files of five minutes (all the archive lists: 8,945 of the 10,368 slots of the 36 days, count added on 25 December). From `experiments/oregon-pair/dates.csv` the dates on which two or more whales sounded at once in at least 10% of the sampled minutes, at most the two richest of each stay: 24 dates in 16 stays, drawn into a random order before the first was fetched ([dates.txt](dates.txt)). 2024-08-02 and 2024-06-28 were spent on development and are not scored. The dates T-1778 closed stay closed. If not all 24 are read, the ones read in that order count, and at least 20 are needed. A file that fails is tried three times and listed.

**Twelve dates added** ([dates-added.txt](dates-added.txt)), after 17 of the 24 were read and before any two real ends were compared. The power check below, tried with 60 worlds on those 17, found a 10% habit in 67% of worlds, and 24 dates would not reach the 80% asked for. So the limit goes from the two to the four richest dates of a stay, with the same 10% rule. (Of 2024-05-17 and 05-19, equal by that rule, the one with more files.) That gives 36 dates in the same 16 stays, and all of them are scored together, once. The rest of the text says 24 where it was written first.

**Tracks** ([`track.py`](track.py)). Clicks, delays, trains and what is a whale follow `pair.py` of T-1778, with these changes, all found on the two spent days:

- up to 8,000 clicks of a file are kept, not the 2,500 loudest, and only clicks of 15 dB or more over the running middle are used. The old limit made the floor jump from file to file. A file that still reaches the limit above that floor counts as a gap.
- one clock line for the day. Slope: middle of the files. Level: middle of the files within an hour. The line of a single file can sit on a wrong part of the ping (+0.367, +0.55 or 2.76 ms off), which moves all whales at once and ends all tracks together. Only the multiple of 10 ms is taken from the file itself (of 1 ms on days where that fits a tenth of the files more: in 2023 the archive rounded otherwise; added after the first freeze, when 205 of 251 files of 2023-10-07 had no line, before any end was looked at. The seven other days read by then keep every line). A file that fits none of these places within 0.03 ms is a gap. A day with fewer than three files with a line is left out and listed.
- trains within 75 s of a join of two files come from a window of 150 s on either side of it.
- every 30 s, window of 60 s: a beam is a delay with 8 clicks or more (trains closer than 0.03 ms are one). Beams are linked if the delay moved by less than 0.03 ms + 0.0005 ms a second (0.12 at most) from the middle of the last three, the pace by less than 35%, and at most 6 minutes passed. Shortest track 8 minutes. It begins with its first click and ends with its last.

**Which tracks.** A track goes, in this order, if

1. it begins less than 60 s after a gap (more than 1 s without sound or without a clock),
2. its middle delay is outside -0.55 to +0.98 ms (no whale can have it) or within 0.05 ms of 0.31 ms (the knocking of the station),
3. its clicks are uneven: an interval differs from the one before by 10% or more of the middle interval (middle of all). That is the check of #2560 (`dolphins.py`, @abarsegov) for chance rhythms among dolphin clicks,
4. another track, of any kind, begins within 600 s after its end and within 0.06 ms of the delay it ended at. Then the whale may only have turned,
5. it is the shorter of two of which, minute by minute, more than a quarter of the clicks repeat the other at one drifting lag (`twin` of #2560): a whale and its echo,
6. it ends less than 600 s before a gap, or where the noise at 2 to 7.4 kHz rises by 3 dB or more (middle of 30 s from 120 s before the end, against 30 s from 60 s after it).

**Pairs.** Two such tracks of one day, middle delays 0.06 ms or more apart, heard at once for 300 s or more.

**Score 1.** The share of pairs whose ends lie at most 300 s apart, less the same share when nobody minds anybody. For that, lengths are dealt anew over the beginnings, 4,000 times, among tracks that begin in the same four hours of UTC. A block with fewer than four tracks joins the one before it. This keeps when each whale began and how hunt lengths drift over the day. A dealt hunt may not end where a real one could not count (rule 6): such lengths are swapped with others of the block at random, up to 60 times, and what still does not fit forms no pairs. Pairs are formed again in every deal. Sums over all days, expected share is the ratio of the mean sums. 95%: the 16 **stays** drawn with replacement, 4,000 draws, days beside it. p: (1 + deals that reach the real share) / 4,001, one-sided.

| Verdict | If |
| --- | --- |
| They end together | p ≤ .05 and the interval over stays above 0, both also without the day, without the stay with most pairs and without the ends at seams (gate 4) |
| Not as #2599 suggests | not the first, and the upper end below 5.5 in 100, which is what its 8.0 would look like through this tracker |
| Undecided | anything else, or fewer than 150 pairs, 20 days or 8 stays |

**Score 2**, read only after "They end together". Mean log length of the track that ends **first** in near-end pairs, less the same in dealt hunts, 95% over stays. Below 0: one event cuts both, whales or instrument. Otherwise open: a reaction is not shown by it.

**Without a vote.** Ends within 2 and within 10 minutes; begun under 3, 3 to 15 (the lead of T-1229) and over 15 minutes apart; clicks in 70% of the windows or more; lengths dealt over the whole day; earlier and later half of the dates in time order; beginnings in place of ends.

**We expect** no clear habit.

**Known limits.** No whale was seen. A track ends when steady clicks from one angle end, which is not a dive to the surface. Distance is unknown. Two whales at one angle are one track. No outcome shows that a whale listens.

## Checks before the score

**1. Is the end of a track the end of a hunt?** Two real whales of the spent day 2024-08-02, made as faint as the middle track, were copied into other hours of that day, on both hydrophones, at a delay drawn at random but 0.06 ms or more from whales heard at the same time ([`plant.py`](plant.py), [`gate.py`](gate.py), [output](plant.txt)). One clicked for 40 minutes, the other for 30. In 12 blocks of 45 minutes the second ends within three minutes after the first, in 11 it ends 7 to 15 minutes before it. An end is found if a track within 0.07 ms lies over half of the copy or more and ends within 150 s of it. **38 of 46 ends were found (83%). At least 70% was asked for.** Where both copies pass rules 1 to 6, both ends are right in 6 of 8 joint and 7 of 8 other blocks. Both whales click steadily, so this is a good case, not a middle one.
Two earlier tries: 18 of 24 with the first version of the tracker; 29 of 46 with this one, but there copies in neighbouring blocks lay at the same delay and were linked to each other. That was a fault of the copies. They now keep 0.15 ms apart.

So a joint end is seen in about 0.83 x 0.83 = 0.68 of cases (v), and an excess of 8 in 100 would look like 5.5.

**2. Would a habit be seen?** To be run on the tracks of the test days with their lengths dealt anew, before any real end is compared: 2,000 made-up worlds each. A whale that still clicks falls silent within three minutes after another one, in 10% x v of cases, or nobody does. **The score is read only if "p ≤ .05 and the interval above 0" comes out in 80% or more of the first and 5% or less of the second.** If not, the tracks are published without the score.

**3. May score 2 be read?** (It will not be: the first try found 13%.) Only if, in worlds with 20% x v, "below 0" tells one event from a reaction: right in 70% or more of both kinds.

**5. Echoes.** An echo falls silent with its whale. On the first 17 days rule 5 removed 88 tracks. In the 516 pairs left, the share of clicks that repeat is what it is for the same two tracks moved against each other by 30 to 60 s: middle 13% and 14%, 95th percentile 20% and 20% ([`echo.py`](echo.py)). So no sign of echoes is left, at lags up to 4 s that drift slowly.

**4. File joins.** The first freeze asked for no more than 10% of the ends in the last 20 s of a file (6.7% by chance). **This failed: 30 of 270 on the first eight test days, 11%.** It was looked into before any two ends were compared ([`seam.py`](seam.py)). In 21 of the 30 the clicks at that delay do stop. In 9 they go on at half the rate or more, so the track was cut there. The same holds for 53 of the 219 ends elsewhere in a file, so most cuts have other causes: a second whale at that angle, or a whale that clicks unevenly. A few more ends than chance also lie 60 to 80 s before the end of a file, where two windows of trains meet (21, 18 expected). A cut at a seam can only add false joint ends if it hits two whales at once. So "They end together" now also has to hold without all tracks that end in the last 20 s of a file or 65 to 85 s before its end. The other verdicts stay, because such cuts could only raise the score. *Corrected after the score:* 44 of 219, not 53. 53 is the sum with the 9.

**Seen on the two spent days:** 32 of 153 pairs near, 30.1 expected, +1.3 in 100. Ends in the last 20 s of a file: 9 of 130.

**Result of gates 2 to 4 on all 36 dates, before the score** ([count.txt](count.txt), [power.txt](power.txt)): 1,478 tracks on 35 dates in 15 stays (none on 2024-06-02). A 10% habit is found in 89.7% of 2,000 worlds, no habit gives a false find in 3.4%. Both pass. Score 2 may not be read. 128 of 1,478 ends lie in the last 20 s of a file (8.7%, passes on all days). The stricter rule stays.
