# Plan: does the Gulf excess of hunts that end together repeat on an array nobody scored for it?

Written on 30 December 2026. Owner @Beefeater84, with Claude Code (Claude Opus 5.6), which chose the question, wrote the programs and runs them.
**Seen when this was written:** everything published on [T-2599](../../theories/current/joint-silence.md), [T-2782](../../theories/current/oregon-ends.md) and [T-2560](../../discoveries/pace-of-the-hour.md), and of the new recordings only the number of clicks and their level over noise in the first five files, to see if the weak hydrophone can be used. No track of the new recordings had been made, so no end of a hunt was known. The sound was being fetched meanwhile.

**Question.** When one hunting sperm whale falls silent, does another one that hunts at the same time fall silent within five minutes, more often than the lengths of their hunts allow?

**Closest result, shared encounters, what tells the explanations apart.** T-2599 (@Anarh2404) found 87 near ends in 254 pairs in the Gulf of Mexico, 66.7 expected, +8.0 in 100 (-0.7 to +16.9): undecided. It asked for new days, with ends in rising noise left out beforehand. T-2782 (@solucas1) tried off Oregon, +1.1 (-0.9 to +3.2), but half of its ends could not be confirmed in the sound. This is the same question on the fourth array of the Gulf programme, **Slope 2018**, which T-2599 and T-2560 left out. If whales go by each other's silence, or leave a place together, ends lie nearer to each other than dealt hunt lengths. If each hunts by its own clock, they do not.

**Which check of the progress bar.** None. A joint end does not show listening. The study can only say if the excess is there on new encounters, and how large.

## Recordings

[S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays), Slope array of 2018: 28°31.5'N 89°17.9'W, 350 m of water, four hydrophones at 175, 200, 250 and 275 m, 9,766 samples a second. It worked on parts of 37 days between 22 May and 26 July 2018 and then failed. The archive lists 326 sound files. **Read are the 186 files of 60,000,000 bytes or more.** Smaller ones last about 25 minutes or less, and a pair needs a beginning, five common minutes, an end and ten more minutes. [T-2634](../../theories/current/shru-pace-vertical.md) read six files of this array for a question of pace and steering (25 May, 9 and 14 June, 15, 20 and 26 July). They stay in, since no end was compared there.

**How independent.** Another place than Canyon, 49 km off, and mostly other days: T-2599 has pairs from 26 June 2018 on. The dates 15 to 26 July occur in both. Whales of the same population, perhaps the same animals weeks apart. The unit is the UTC day on which a file begins, as in T-2599.

**The weak hydrophone.** The one at 250 m is 20 dB less sensitive. In the first five files the clicks stand as far above its own noise as at the others (6.4 to 8.1 times, against 5.5 to 8.6), so the reader is used as it is.

## From sound to hunts

`fetch_scan.py` fetches a file, checks its MD5 and applies the click reader `vla.py` of T-2560 **unchanged**. Then `tracks.py` of T-2560 **unchanged**, site name slope2018: a hunt is steady clicking (intervals 0.35 to 1.6 s) from one angle for 8 minutes or more, in steps of 30 s, closed after 6 minutes without clicks, only clicks louder at 2 to 3 kHz than at 4 to 4.7 kHz. Evenness of the clicks as in `dolphins.py` of T-2560: for a click 0.7 to 1.3 middle intervals after the last one, the change against the interval before, as a share of the middle interval (median). Fewer than ten such changes count as uneven.

**A track goes**, in this order, if

1. its clicks are uneven, 0.10 or more (likely chance rhythms among dolphin clicks),
2. it is the shorter of a pair with `repeats` above 0.2 or `twin` above 0.25 (a whale and its echo; equal length: the one with the higher number),
3. it begins less than 60 s after its file begins,
4. it ends less than 600 s before its file ends. A file ends after its own length in seconds, or where the next one begins if that is earlier,
5. another track of the file, not dropped in steps 1 or 2, begins later than its end by at most 600 s and less than 0.05 in sine from it,
6. it ends in rising noise: the middle of the noise at 200 m, 1.8 to 4.6 kHz, is 3 dB or more higher in the 30 s that begin 60 s after the end than in the 30 s that begin 120 s before it. The noise is the median envelope of every second, which the reader stores.

Steps 2 to 5 are those of T-2599. Steps 1 and 6 were its checks after the score and are fixed here beforehand.

**Pairs.** Two such tracks of one file, middle sines 0.08 or more apart, heard at once for 300 s or more.

## Score

The functions `pairs`, `deal`, `tables` and `result` of T-2599 are imported unchanged. Share of pairs whose ends lie at most 300 s apart, less the same share when the lengths of the hunts of a file are dealt anew over their beginnings (4,000 deals, pairs formed anew). Interval: days drawn with replacement, 4,000 draws, 95%. p: share of deals that reach the real share, one-sided.

| Verdict | If |
| --- | --- |
| **The excess repeats** | p ≤ .05 and the interval above 0, both also without the day with most pairs |
| **Not at the size suggested** | not the first, the upper end of the interval below 6.3 in 100, and the check of the ends below passed |
| **Undecided** | anything else, or fewer than 100 pairs, or pairs on fewer than 8 days |

**Why 6.3.** That is what the 254 pairs of T-2599 give under these same six steps: +6.3 (-1.9 to +15.6), 73 of 227 pairs, 58.7 expected. `score.py` also returns its published +8.0, +6.1 (without rising noise) and +8.1 (without uneven tracks) exactly.

**What could end the idea.** An upper end below 6.3. **What we expect.** No clear excess.

**Second reading, no vote.** The tracks of T-2599 with the same six rules, and both sets together, days as the unit. The old set was seen, so this only updates the estimate and cannot confirm it.

**No vote either.** Ends within 2 and within 10 minutes; begun under 3, 3 to 15 and over 15 minutes apart; without step 6; without step 1.

**A pair that cannot hear each other.** If whales of one array end with whales of the *other* array 49 km away as often as with those of their own, a common hour of the day or the weather is the better explanation. Tracks of Canyon 2018 (T-2560's tables) and Slope 2018 heard at once for 300 s are counted first. They are scored only if there are 30 pairs or more, lengths dealt within the files of each array.

## What could this study detect?

To be filled by `score.py count`, which knows the real beginnings and dealt lengths only, **before the score is run**: the number of pairs expected, and in what share of 100 made-up worlds the first verdict comes out if 0, 5, 10, 20 or 30% of whales that still click fall silent within three minutes after another one. T-2599 with 254 pairs found 10% followers in 65%, so a smaller sample will very likely be undecided about a habit of that size. It is scored all the same, once, because a new array adds days to an estimate that has only 26. A miss then says "undecided" and not "no habit".

## Are the ends real?

T-2782 could not confirm half of its ends. So, before the score, up to 60 kept tracks that are in a pair of the right kind are drawn at random (seed 2018), without a look at the end of the other whale, and the sound around each end is read again by a second program that shares no detector with the first. It must first show on known cases that it hears a whale that is there (windows inside tracks) and none that is not (angles without a whale). If more than 30% of the ends are not confirmed, "Not at the size suggested" may not be given. The limits of that program are settled on the day with the most tracks that are not in a pair, and written here before it reads the sample.

## Known limits

No whale is seen. The end of a track is the end of steady clicks from one angle: a dive to the surface, a turn away or a pause. Two whales at one angle are one track. Distance and direction are unknown. No result here shows that a whale listens.

## Added 2026-12-30, after the tracks were made

Nothing above was changed.

- **Outcome.** 186 of 186 files read, MD5 right. 9 tracks, 7 of them uneven, 2 kept, no file with two. 0 pairs, so "undecided" by the rule for fewer than 100. The score was not run, and the power was not counted, as there is nothing to deal. The comparison with Canyon falls away too.
- **The second program for the ends** (`ends.py`) was written before the tracks and tried on made-up whales only. No pair, no ends to read. Removed, and kept in commit 33323799bc.
- **A mistake above.** The hydrophone at 250 m was judged from clicks that had already passed the threshold on all four. That favours a good answer. `weak.py` does it again with clicks chosen without it.
- **Asked only after the count:** `weak.py`, `plant.py` and `nearby.py`, to tell an empty sea from a deaf array. Also the tracks without the rule against dolphins: 64, of which 4 are even.
- **Changed after the count:** `tables.py` read a value from a file it had closed, and `score.py count` now stops with a message if there is no pair.
- **Changed in review, 2026-12-31:** `weak.py` and `plant.py` check the SHA-256 of the byte ranges they read (`ranges.tsv`, `pinned.py`). The page now says that the tracker detected no eligible pair, not that there was none.
