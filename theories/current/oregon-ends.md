# T-2782 · Do hunts of two sperm whales off Oregon end together? Not settled

**Undecided.** When two sperm whales hunted at the same time off Oregon, our program had their clicking end within five minutes of each other in **301 of 1,267 pairs. Hunts of the same lengths, dealt at random, give 287.3.** That is 1.1 more in 100 pairs (-0.9 to +3.2, p = .16). The Gulf of Mexico had [suggested 8.0](joint-silence.md).

**But about half of those ends could not be confirmed in the sound.** We compared a random sample by a method that does not use our program: 49% of the ends of pairs were not confirmed (upper limit 60%). We had written down beforehand that above 30% the test cannot speak against the Gulf. If half of the ends were false, a habit of 8 in 100 could look like 1.9 here.

**This page first said "not as strongly as the Gulf suggested".** That is withdrawn. The maintainer asked for the comparison with the sound, and rightly.

*Added 2027-01-01:* [against a chance that keeps the hour](fast-silence.md) (@rashevskiivv, [#5536](https://github.com/DenisSergeevitch/whales2human/pull/5536)) 130 of 1,268 pairs end within two minutes, 121.9 expected, +0.6 (-0.3 to +3.1). Still undecided. In made-up worlds where nobody follows but all hunts share a strong hour, running long or short together, dealt lengths as used here give +5.8. A shared hour that strong does not fit these tracks: @solucas1 [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/5536) the second mark that it would leave, more ends 5 to 15 minutes apart, and it is not there.

@solucas1 with Claude Code (Claude designed and ran it, separate Claude agents looked for errors), [#2782](https://github.com/DenisSergeevitch/whales2human/pull/2782) · [plan, public before the score](../../experiments/oregon-ends/plan.md) · [output](../../experiments/oregon-ends/output.txt) · [replay](../../experiments/README.md#hunts-off-oregon-ending-together)

## Why

[T-1229](companion-stop.md) left a lead from tagged pairs: once a companion falls silent, a whale ends its own hunt sooner, if the two began 3 to 15 minutes apart. [T-2599](joint-silence.md) asked it of hunts heard by moored arrays in the Gulf, could not decide, and asked for about twice as many new days, with ends in rising noise left out beforehand. This is that test, on another recorder in another ocean with five times as many pairs. No encounter is shared.

The sound comes from the seabed station of the US Ocean Observatories Initiative off Oregon, 581 m deep. Two hydrophones one metre apart give each whale a small delay, and that tells whales at different angles apart. The click finder is that of [T-1778](../../experiments/oregon-pair/README.md) by @yesetsissenov.

## The test

A hunt is a track of steady clicks from one delay for 8 minutes or more. A pair is two tracks from clearly different delays, heard at once for five minutes or more. Left out beforehand: echoes, tracks cut by gaps, tracks that seem to resume, uneven tracks (chance rhythms, as [@abarsegov found among dolphin clicks](https://github.com/DenisSergeevitch/whales2human/pull/2560)), the station's own knocking, and ends in rising noise. For chance, the lengths of the hunts that began in the same four hours are dealt anew over their beginnings.

**8,945 of the 10,368 five-minute slots of 36 days (86%), in 16 stays of whales, October 2023 to August 2024, 684 GB of sound.** That is all the archive lists for both hydrophones. 18 days are complete. The thinnest are 20 July (19 of 288 slots), 5 July (53) and 24 November (109). Six of the 8,945 hold under 30 s of sound and were left out, so [count.txt](../../experiments/oregon-ends/count.txt) sums to 8,939. Missing slots are gaps, and hunts that begin or end at a gap were left out. 1,478 hunts on 35 days in 15 stays were kept.

**How the sound was fetched:** by our program from the [raw data archive](https://rawdata.oceanobservatories.org/files/CE04OSBP/LJ01C/) of the Ocean Observatories Initiative, on 24 December 2026, six files at a time, and not kept. On 25 December 140 slots were read once more, one file at a time, for the [comparison with the sound](#are-the-ends-real). The `robots.txt` of that server turns away all automated access. OOI's own [help page](https://oceanobservatories.org/knowledgebase/how-do-i-download-an-entire-raw-data-directory/) tells users to download whole folders with `wget -r -np -e robots=off`. We read both only after the maintainer pointed to the first, and before the second reading.

| | Near ends | Expected | More in 100 pairs, 95% over stays | p |
| --- | ---: | ---: | --- | ---: |
| **Planned: ends within 5 minutes** | **301 of 1,267** | **287.3** | **+1.1 (-0.9 to +3.2)** | **.16** |
| Without the day with most pairs | 264 of 1,131 | 258.1 | +0.5 (-1.9 to +3.0) | .32 |
| Without the stay with most pairs | 221 of 899 | 214.0 | +0.8 (-1.9 to +3.7) | .28 |
| Without ends at seams of files | 224 of 912 | 208.1 | +1.7 (-0.5 to +4.0) | .098 |
| *No vote:* within 2 minutes | 130 of 1,267 | 117.3 | +1.0 (-0.1 to +3.9) | .11 |
| *No vote:* within 10 minutes | 548 of 1,267 | 529.8 | +1.4 (-0.1 to +3.5) | .13 |
| *No vote:* only tracks with clicks in 70% of the windows or more | 53 of 212 | 45.4 | +3.6 (-1.1 to +10.4) | .12 |
| *No vote:* begun under 3 minutes apart | 48 of 182 | 47.5 | +0.3 (-8.0 to +7.7) | .49 |
| *No vote:* begun 3 to 15 minutes apart, the lead of T-1229 | 127 of 533 | 132.2 | -1.0 (-4.9 to +2.8) | .70 |
| *No vote:* begun 15 minutes apart or more | 126 of 552 | 107.9 | +3.3 (-0.9 to +7.8) | .021 |

**The lead of T-1229 is not seen,** which means as little as the rest. Pairs begun 3 to 15 minutes apart end together no more often than chance. Those were tagged companions. Here we do not know who belongs together.

**One line has a small p,** hunts begun 15 minutes apart or more. That band was also the largest in the Gulf. Its range includes 0, and it is one of ten side counts, so we note it and claim nothing. The three not in the table lie between +0.6 and +1.5: lengths dealt over the whole day +0.7, earlier dates +1.5, later dates +0.6.

## Could the test see it?

- **A hunt with a known end.** We copied two real whales into other hours of a spent day, as faint as the middle whale there. The program found 38 of 46 ends within 150 s. So it sees both ends of a pair in about 0.68 of cases, and a habit of 8 in 100 looks like 5.5. Both whales clicked steadily, so this is a good case. Joint ends were found a little less often than others (the second whale in 8 of 12 against 10 of 11), too few to tell.
- **A tracker that loses more whales.** Asked by the reviewer after the score: in 1,000 made-up worlds each, a habit of 8 in 100 still looks like 6.1 if 27% of the ends are false, the share by the click tables alone (see below), and like 4.6 if half of them are. Our upper end of 3.2 or less came out in none and in 1.4% of them ([output](../../experiments/oregon-ends/after.txt)). That is a mild case, where a false end comes early by chance. **In the strict case** a whale with a false end shows no habit at all. Then the 8 looks like 4.4 at 25% false ends, 3.8 at 30% and 3.2 at 35%, and our upper end comes out in 1.1%, 1.8% and 4.8% of the worlds ([output](../../experiments/oregon-ends/sound-check/worlds.txt), added on 25 December). So a verdict against the Gulf would need at most 30% of false ends, and the sound cannot rule out more ([below](#are-the-ends-real)).
- **A planted habit.** If one whale in ten followed another's silence within three minutes, the score would say so in 90% of 2,000 made-up worlds (losses included, as a lower rate of following). With no habit it does so in 3%. At one in twenty it does in 45% of 200 worlds, so that size is not excluded.

## Are the ends real?

**Not often enough.** Asked by the maintainer. [Rules, sample and limits](../../experiments/oregon-ends/sound-check/plan.md) were public before any sound was read again.

- **Method.** For every short piece of sound, the delay between the two hydrophones is read directly from the waves. Drawn over time, each whale is a line of dots. A program follows that line without knowing where our track ended. The clock between the hydrophones is measured anew, one straight line through each window.
- **On known ends** it found 30 of 32 within 150 s, and called 3 of 64 whales silent that clicked on.
- **Sample.** 53 of the 2,534 ends of pairs, drawn at random by stratum.

| | Share of the ends of pairs | Upper 95% limit |
| --- | ---: | ---: |
| **Not confirmed (this one was to decide)** | **49%** | **60%** |
| Of these "lost" or "late": the whale clicked on, or was hardly heard before our end | 28% | 41% |
| A second reader, by eye from pictures, also blind | 45% | 57% |
| Not confirmed by either of the two | 36.5% | 49% |

- **What goes wrong.** Mostly the whale goes on after a pause or a weak stretch and our program loses it. Sometimes it takes up another whale at nearly the same angle, or runs on after the whale has stopped.
- **Our estimate errs upwards.** A neighbor that clicks on can hide a true end, and the check hears a whale between two others badly. Without the rule that causes this, 43% are not confirmed ([output](../../experiments/oregon-ends/sound-check/noflanks.txt)). The check can also err the other way: it called 13 of 79 tracks silent that should run through their window. Every upper limit in the table stays above 30%.
- **The four stretches named by the maintainer** hold 16 of our ends: 7 confirmed, 4 lost, 4 late and 1 with a neighbor. They are not in the shares above.
- **After the first count** we saw that on 17 July from 18:30 the measurement did not reach far enough in delay. Mended, the 53% became 49%.

[Output](../../experiments/oregon-ends/sound-check/classes.txt) · [every end](../../experiments/oregon-ends/sound-check/classes.csv) · the dots are in the branch, so all of this can be counted again without the sound.

## Trying to explain it away

- **Ends that are not ends,** by the click tables alone. At 392 of the 1,478 ends, clicks go on at that delay at half the rate or more. There the program lost the whale, or another whale was at the same angle. Such false ends would hide a habit. Asked after the score: without them **+2.1 (-0.5 to +5.5)**, 171 of 682 pairs, p = .081. With a softer limit +1.1 (-1.9 to +4.4), with a harder one +2.5 (-0.8 to +7.1). None is clear of 0, and the upper ends reach 5.5 and 7.1. The rise itself is no sign of a hidden habit: leaving out 392 tracks at random gives +2.1 or more in 20% of 2,000 tries.
- **Echoes left?** They would add joint ends. In the kept pairs, clicks repeat each other no more than when one track is moved by 30 to 60 s.
- **File joins.** 8.7% of ends lie in the last 20 s of a file, 6.7% by chance. Our first limit for this was 10%. After eight days it stood at 11% ([plan](../../experiments/oregon-ends/plan.md), gate 4), so we made the rule for "together" stricter before any two ends were compared.
- **Beginnings** within 5 minutes: 275, 287.9 expected. No sign that whales begin together either.
- **Second program,** written from the plan with another way of dealing: 301 of 1,267, 287.5 expected, +1.1 (-1.1 to +3.0).

## Limits

- No whale was seen. The end of a track is the end of steady clicks from one angle, not a dive to the surface.
- There is no distance. Companions cannot be told from strangers kilometres apart, and a habit of close companions would be thinned out. Two whales at nearly the same angle are one track or no pair, so whales side by side are not tested at all.
- Twelve of the 36 dates were added when 17 had been read, because the test was too weak. No real ends had been compared then.
- The clock rule was mended once for the days of 2023, a check for echoes was added and a second score, on which whale stops early, was dropped because made-up worlds showed it could not tell (its number stands in the output and is not to be read). All of this also came before the score.
- The clicks were found by a program. Nobody has listened to this sound. Pictures of it were looked at for the sampled ends only.
- Four of the 15 stays hold most pairs, 368 of 1,267 from one of them.

## What would settle the rest

Pairs whose distance is known, or tagged companions. Or these days once more with a better tracker: the picture of delays used for the check shows the whales more clearly than our click finder does, and its clock needed no repair. That needs all of the sound again and a test on real ends first. Do not rescore the present tracks with other windows.

This material is based upon work supported by the [Ocean Observatories Initiative](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), a major facility fully funded by the US National Science Foundation, and the Woods Hole Oceanographic Institution OOI Program Office.
