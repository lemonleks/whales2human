# Plan: does one hunting whale's silence foretell another's within minutes, or only within the hour they share?

Written on 1 January 2027 before two real ends were compared by this program. Owner @rashevskiivv, with Claude Code (Claude Opus 5.6), which chose the question, wrote the programs and read the results. Exploratory: every recording was scored before for the same lead. No progress check can pass.

**Closest results, and what is shared.** Three planned tests asked whether two whales that hunt at once stop clicking together, and all three stayed undecided. We use their tables and no new encounter.

| | Near ends | Beyond chance, in 100 pairs | How chance was made |
| --- | ---: | --- | --- |
| [T-2599](../../theories/current/joint-silence.md), Gulf of Mexico, @Anarh2404 | 87 of 254 within 5 min | +8.0 (-0.7 to +16.9) | lengths dealt within a file of 3.8 hours |
| [T-2782](../../theories/current/oregon-ends.md), Oregon, @solucas1 | 301 of 1,267 within 5 min | +1.1 (-0.9 to +3.2) | lengths dealt within four hours |
| [T-2686](../../discoveries/who-clicks.md#does-the-other-male-stop-too-not-decided), Norway, @gulldan | 14 of 84 within 10 min | +6 (p = .13) | visits swap nights |

**Why again.** [T-2899](../../theories/current/beyond-clocks.md) (@Danikanik) lost its result when @DenisSergeevitch found that its chance leaves a surplus even if nobody follows anybody, and wrote of the first two: "We did not check these for the same fault." A second reason: all three chances let something that all whales of a place share for an hour (food, noise, a tracker that hears worse) pass for whales that stop together. Nobody has held them against a chance that keeps the hour.

**What tells the explanations apart.**

| If | then ends of two whales |
| --- | --- |
| each whale hunts by its own clock | are no nearer than lengths allow |
| the hour is shared, and hunts get shorter or longer together over tens of minutes | are nearer than dealt hunts, as much so 5 to 15 minutes apart as 0 to 2, and no nearer than ends drawn anew inside the same quarter of an hour |
| one stops when the other does, or one thing stops both at once | are nearer than that too, within two minutes |
| the tracker loses two whales at once | look like the line above, but the clicks go on in the sound |

No outcome shows that a whale listens. A shared alarm, a ship or a joint ascent would look the same.

## Seen before this was written

All published numbers of the three pages, among them the counts within 2, 5 and 10 minutes (Gulf 43, 87 and 133 with 29.9, 66.7 and 117.9 expected, Oregon 130, 301 and 548 with 117.3, 287.3 and 529.8). Also the Gulf under the six steps that we use, +6.3 (-1.9 to +15.6), 73 of 227 pairs within 5 minutes, 58.7 expected (T-5157). So we knew that near ends lean towards the shortest distance. The windows below were chosen on made-up worlds, but not in ignorance. Of the sound check we saw nine tracks that are in no pair.

## Part 1. The count ([fast.py](fast.py))

**Hunts and pairs** are those of the owners, by their programs.

- *Gulf*: the tracks of T-2599 by the six steps of [T-5157](../slope-silence/plan.md) (uneven tracks, echoes, tracks that begin under 60 s after the file, that end under 600 s before its end, that another track continues at that angle, and ends in noise that rises by 3 dB are out). Pairs: sines .08 or more apart, heard at once for 300 s or more. Group: UTC day.
- *Oregon*: `tracks.csv` of T-2782, delays .06 ms or more apart, heard at once for 300 s or more. Group: one of 15 stays.
- *Norway*: visits by rule 19 and pairs by rule 21 of [T-2686](../who-clicks/plan.md). Group: night.

**Together**: ends at most 120 s apart. Norway 600 s, because a voice is read there in only some of the minutes.

**Local chance.** Cut the clock into cells of 15 minutes (Norway 30). Draw every end anew inside its own cell, each whale by itself, with a weight for each moment: the density of hunt lengths of that collection at the length that it would give (all its hunts, a Gaussian of .25 over the logarithm of the length). Moments every 15 s (Norway 60) counted from the real end. Not allowed: a hunt under 8 minutes (Norway 3), a moment at which the owners' rules would have dropped the end (Gulf: under 600 s before the end of the file; Oregon: `allowed()` of T-2782; Norway: 03:15 UTC or later), and in Norway a moment before both males of a pair were read in the same minute. Pairs are formed anew in every draw, in Norway they stay. 3,000 draws, 500 for each of six positions of the cells (moved by a sixth of a cell). This is the interval jitter of [Amarasingham et al.](../../SOURCES.md#s1028j-timing-resolution), weighted by length. It keeps when a whale began, its hunt length to within a cell, and every change that takes longer than a cell.

**Score.** Share of pairs that end together less the share in the draws, in 100 pairs. Range: groups drawn with replacement, 4,000 times, and its standard deviation is the error. *Pooled*: the three weighted by 1 / error², ± 1.96 errors. Beside it a pooled value that allows a spread between collections (DerSimonian and Laird).

**The sides.** Gulf and Oregon together, pairs beyond *dealt* hunts (the owners' chance) for each minute of distance: 0 to 2 minutes and 5 to 15 minutes.

| Verdict | If |
| --- | --- |
| **Faster than the shared hour** | pooled range above 0, all three collections above 0, the pooled range still above 0 without the heaviest group of each, and the sides at 5 to 15 minutes under half of those at 0 to 2 |
| **No fast habit of 10 in 100** | pooled upper end below 1.5 in 100 |
| **Undecided** | anything else |

## What could it detect?

Made-up worlds, 200 a line, in which no two real ends are compared ([count.txt](count.txt)). Lengths are dealt over the real beginnings as the owners did. *Slow*: all clocks of a block run faster and slower together by exp(size × u), u a random walk that forgets in about that many minutes. At size 1 they run between a third and three times the usual pace most of the time, which is a strong shared hour. *Joint*: a whale still clicking when another stops follows within three minutes in that share of cases. *Half false*: in the Gulf and off Oregon half of the ends are made by the tracker and follow nobody, as T-2782 measured for Oregon (49%).

| World | Faster | No fast habit | Pooled score, middle (95% of worlds) | Owners' chance, 5 min, Gulf: score, first condition met | Oregon |
| --- | ---: | ---: | --- | ---: | ---: |
| nobody follows, own clocks | 0% | 72% | -0.1 (-1.1 to +1.3) | +0.2, 2% | +0.2, 2% |
| slow .5, 60 min | 0% | 71% | +0.0 (-1.1 to +1.2) | +2.1, 12% | +1.7, 34% |
| slow 1, 60 min | 16% | 52% | +0.6 (-0.4 to +1.5) | +6.9, 62% | +5.8, 100% |
| slow 1, 120 min | 2% | 87% | +0.2 (-0.6 to +1.0) | +4.5, 42% | +3.5, 99% |
| slow 1, 30 min | 38% | 14% | +1.2 (+0.3 to +2.3) | +8.8, 82% | +8.4, 100% |
| joint .05 | 56% | 1% | +2.2 (+0.6 to +3.6) | +3.1, 17% | +3.6, 73% |
| joint .1 | 96% | 0% | +4.6 (+3.0 to +6.5) | +7.1, 48% | +7.3, 100% |
| joint .2 | 100% | 0% | +9.5 (+7.4 to +11.9) | +14.0, 96% | +15.5, 100% |
| joint .1, half false | 68% | 0% | +2.3 (+0.8 to +4.1) | +3.4, 18% | +3.4, 72% |
| joint .2, half false | 97% | 0% | +4.6 (+2.6 to +6.8) | +6.0, 44% | +6.4, 99% |

- **A perfect answer passes** (joint .2). **Nothing there passes** in the first line. The smallest habit worth knowing is 10 in 100.
- **The published kind of chance fails where the hour is shared.** See the last two columns. With a strong shared hour the first condition of the two owners, p .05 and a range above 0, is met in 62% and 100% of worlds although nobody follows, and the score it gives, about +7, is the size that the Gulf reported.
- **Our own weak side:** a strong shared change as quick as half an hour can still pass as fast. So the verdict "faster" excludes changes over an hour or so, not a gust of a few minutes.
- We tried six pairs of window and cell on such worlds (60 a line) before fixing this one: 5 minutes in 30, 20, 15 and 2 minutes in 30, 15, 10. Five minutes called a strong shared hour (size 1, 60 minutes) "fast" in 37 to 62% of worlds, two minutes in 15 in 13%, with 98% of habits of 10 in 100 found. The condition on the sides was added after that.

## Part 2. Do the clicks stop? ([sound.py](sound.py))

T-2782 compared its ends with the sound and could not confirm 49%. For the Gulf nobody has. We read 14 minutes of sound around each of the 234 Gulf ends that are in a pair, from NOAA's archive, with the click finder of T-2560. For every minute we count the steady intervals (that page's rule, .35 to 1.6 s) at the sine of the track (middle of its last three readings) ± .03. **An end is confirmed if the middle count of minutes 2 to 6 after it is a third or less of that of minutes 2 to 6 before it.** Under 6 before, or under three minutes to compare, cannot be told. The rule is the same for all ends and the program does not know which are near another.

- *Control*: the same with an angle from which nobody is followed (.07 to .2 beside the track, .06 or more from every track) in place of the track afterwards. If that is not "confirmed" in 80% or more, the rule cannot tell and we say so.
- *Without a vote*: a beam of ± .015.
- We then make the count of part 1 for the Gulf with confirmed ends alone.

**How it bears on part 1.** If the verdict is "faster", we call it a habit of whales only if at least half of the ends with another end within two minutes are confirmed and the Gulf count with confirmed ends alone stays above 0. Otherwise the page says that tracks end together and the whales are open. Whatever comes out, the share of confirmed ends is reported with its range.

## Without a vote

Each collection left out; windows of 1, 2 and 5 minutes in cells of 10, 15 and 30; the distance of two ends in seven classes against both chances; beginnings in place of ends; a third whale, 10 minutes or more into its hunt and clicking when the first of two joint ends comes, and whether it goes on for 5 minutes after the second (a tracker or a noise that loses two would lose the third as well).

## Known limits

No whale was seen. A track is a direction (Gulf, Oregon) or a voice (Norway). Distances are unknown, so close companions cannot be picked out. The same males, and the same groups, may be there on many days. Known faults looked up for S1812G, S-OOI and S09: two, a weak hydrophone at the Slope array of 2018, which is not used here, and swapped coordinates, which we do not use.

## Added after the score

*1 January 2027.* Part 1 is **undecided**: pooled +1.17 (-0.41 to +2.75), Gulf +5.6 (-0.2 to +10.3), Oregon +0.6 (-0.3 to +3.1), Norway +1.3 (-3.2 to +9.1) ([output.txt](output.txt)). That stands, whatever follows.

**Two slips of ours, found by the second count.** The ends of Gulf tracks lie on a grid of 30 s, and we drew on one of 15 s, which makes chance a little too small. And our program leaves out groups without a real pair when it adds up chance, which the text does not say.

**A lead from part 2.** In the Gulf 96 of 174 ends that can be told are confirmed, 55%. With confirmed ends alone 12 of 35 pairs end within two minutes, 4.2 expected, +22.2 (+5.4 to +39.7). We did not expect that, and it rests on 35 pairs. The checks below try to break it. **They were written down before they were run** ([after.py](after.py)), after we had looked at the list of the 12 pairs: their files, seconds, sines and the noise at their ends.

1. **Does Oregon repeat it?** T-2782 published for every end how many clicks come from its delay in the minute before and after ([ends.csv](../oregon-ends/ends.csv)) and left out the tracks whose clicks go on at half the rate or more. We take these 1,086 tracks and make the count of part 1. T-2782 gives +2.1 (-0.5 to +5.5) for them within five minutes against dealt hunts, the value within two minutes we have not seen. *Repeated*: range above 0. *Not repeated*: range includes 0 and the value is under 5. Otherwise open. Beside it the harder limit of 30%.
2. **One whale and its echo?** An echo falls silent with its whale. For each of the 12 pairs the clicks at both angles in the six minutes before the first end: the largest share of the smaller train that follows the other at one slowly drifting lag of up to 4 s (`most()` of T-2560, both directions, minute by minute, middle value), against the same with one train moved by 20, 30, 40 and 50 s. An echo if the share is .15 or more above the moved one.
3. **Does the click finder go deaf?** Our check uses the same click finder for both whales, so a moment at which it hears less would "confirm" both ends. We count the clicks from everywhere else (.05 or more from both tracks) in minutes 2 to 6 before the first and after the second end, and the background. The same at confirmed ends that have no other end within five minutes. Deaf if what is left elsewhere is, in the middle, under half of what is left at single ends, or if the background rises by 1 dB more.
4. **Few moments?** Number of separate moments, more than five minutes apart, and the count with each day left out.
5. **Luck of the labels.** The labels "confirmed" dealt anew among the ends of each day that can be told or not, 2,000 times: how often is the score as high?

If 2 or 3 finds a fault in a pair, the count is made again without it. Nothing here can turn the verdict of part 1.

### Second addition, after checks 1 to 5 were seen

Check 3 found the click finder deaf: at the 12 joint moments the clicks from everywhere else fell to 21% in the middle, at 30 single ends to 88%, and the background rose by 2.9 dB against 0.1. T-2599 had asked for noise, but compared 30 s two minutes before an end with 30 s one minute after it and looked for 3 dB. A slower or smaller rise passed.

6. **The same for every end.** Background and clicks from elsewhere, minutes 2 to 6 after against 2 to 6 before, now for all 234 Gulf ends that are in a pair. Background: the level of the finder at the 200 m hydrophone. We report how many ends with and without another end within two minutes lie in a rise of 1 dB or more, and make the count of part 1 without such ends (1, 2 and 3 dB), drawn on 30 s, for all ends and for confirmed ends alone. Leaving out ends with a near end lowers the score whatever the cause, so as many such ends and as many others are also left out at random, 300 times.
7. **The same off Oregon,** from the noise of 2 to 7.4 kHz that T-2782 published every 10 s: middle of minutes 2 to 6 after against before.

### Third addition, after the maintainer's review of 1 January 2027

@DenisSergeevitch found three faults in checks 2 and 3, and @solucas1 a second mark that a shared hour should leave. All of it is written down here before we ran it ([review.py](review.py)). We had seen the numbers in their two comments.

- **Check 3 used the middle direction of a whole track.** A whale drifts. At its end it may be .05 or more away from there, and then its own clicks counted as "elsewhere".
- **Two whales can be too close at the end.** Their tracks lie .08 apart or more over the hunt. But we confirm an end by the clicks within .03 of the direction *at the end*. If two ends lie under .06 apart, the same clicks confirm both. Such a pair is *ambiguous*.
- **Check 2 read five minutes before the end, and the plan says six.**

8. **Deaf, once more.** The sound of the 12 pairs and the 30 single ends is read again. "Elsewhere" is now .05 or more from both directions at the end, the same numbers as in [ends-sound.csv](ends-sound.csv). Beside it two other ways: .05 or more from the directions at the end and from the middle ones, and .10 or more from those at the end. Same rule: deaf if the middle share left is under half of that at single ends, or if the background rises by 1 dB more. Once for all pairs and once without the ambiguous ones.
9. **Without ambiguous pairs.** They count neither as near nor as heard at once, in the real ends and in chance. Then the count of confirmed ends again, on 30 s, with each day left out and with the labels dealt anew (checks 4 and 5), and without ends in a rise of 1 dB or more (check 6). Also the planned count, without a vote.
10. **Echo, all six minutes,** with the directions at the end, and with the middle ones as before. Each excess is given with three digits. The limit stays .15. A pair that reaches it is taken out of the count in 9.
11. **The second mark of a shared hour** (@solucas1). If all hunts of an hour run long or short together, ends should also lie 5 to 15 minutes apart more often than dealt hunts give. We count both distances in our made-up worlds and in the real ends, for each sea alone, with our own lines of code. If the real surplus at 5 to 15 minutes lies under 95% of the worlds of a strength, that strength is unlikely for these tracks.

What the page says changes with these numbers, whichever way they fall. The verdict of part 1 does not depend on them.
