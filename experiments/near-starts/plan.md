# Plan · Do near neighbours at Blake Escarpment start codas together?

@solucas1 with Claude Code, 29 December 2026. Designed by Claude Fable 5.2, carried out by Claude Opus 5.6. Main `a5a686fc6e`. **Public before the score.** No lag under 10 s between real codas was printed, plotted or binned before.

**One frozen score, after five gates.** A long shot against T-737's 2.54 (found in 43 to 47%), a fair test against 3.58, the tags' number in these same bins (found in 76 to 84%; if nothing is there, the interval ends below 2.98 in 74%).

## 1. Question

After a coda begins, does a **different** whale from nearly the same direction start one in the first second more often than in seconds 1 to 3? Expected: more. This asks about starting together, not answering.

- Closest results: T-737 and T-865 (Dominica tags, 2.54, fragile: 1.56 to 1.09 in the audit #1715); T-1437 (Hawaii, 1.19, 0.63 to 2.25, against 3.58, 1.88 to 6.83, on the tags; 2.98 without pairs sharing a click); T-1090 (#1475, 1.08, and it could not see pairs under 4 degrees).
- New: Hawaii counts whales side by side as one caller. Here every pair is side by side, told apart by pulse spacing.
- Shared encounters: all recordings of T-3198 (#3198), T-3213 and T-1524 lie inside ours, and the finder was tuned on their listed codas. None uses our outcome. Independence is from Dominica and Hawaii only.

## 2. Data

Recorders BLE2018-384 and BLE2019-705, the 13,075 whale-hour recordings ([voices.py](voices.py)). Clicks of 15 dB and more, 14 ms cepstra, rows by `voices.rows`.

**Pair** (`voices.pairs`): two rows of one recording, both clean (peak at least 4 times the median, 60% of clicks within 0.12 ms), mean directions under 4 degrees apart, spacing more than 0.2 ms apart, neither reaching 80% of its own peak at the other's spacing, and not the same rhythm (fewer than max(4, 60% of the shorter row) clicks align within 1.5 ms after a shift). Lag = later start minus earlier start. The rule never uses the lag.

**Encounter:** recordings less than 48 h apart, both recorders together (16 today).

## 3. Statistic, null, interval

- J = later codas with at least one partner starting 0 to 1 s before. W = cells (later coda, second 1 or 2) with at least one partner starting in that second before. One count per cell, so a chorus cannot multiply.
- r = recovery of planted pairs in the first second over seconds 1 to 3, same rules (7,500 plants: .68, .55 to .77).
- **Ratio = (J / (W/2)) / r.**
- **Null, exact:** J given J+W is binomial with share r/(r+2). The p value is one-sided and averaged over 2,000 draws of r (plants resampled by encounter). Second p value: r = 1 (share 1/3), which needs no correction.
- **Interval:** 95%, from 2,000 joint resamples of encounters (real cells and plants).

## 4. Reading (fixed words)

| Outcome | Words |
| --- | --- |
| Both p under .05 | **Found.** Near neighbours at Blake Escarpment start codas together. Holds without the finder correction |
| Only the corrected p under .05 | **Points to joining.** Rests on the finder correction. No claim |
| Neither, upper limit under 2.98 | **Weaker than on the tags.** Joining of Dominica's size is absent among near neighbours here |
| Neither, upper limit 2.98 or more | **Undetermined** |
| Without the largest encounter the ratio falls under 1.5 | Add: **rests on one encounter** |

No outcome moves the progress bar (a timing correlation passes no listener check). "Found" is a first transfer to another ocean and instrument, with an exploratory finder, at one place.

## 5. Power (first estimate, 83 cases under 10 s, 15% of them one whale, spread 0 and 0.5 between encounters)

| True ratio | Corrected p under .05 | Both | Cells in 0 to 3 s |
| ---: | ---: | ---: | ---: |
| 1 | 1 to 2% | 0% | 22 |
| 1.6 | 11 to 12% | 3% | 24 |
| 2.5 | 43 to 47% | 18 to 19% | 27 |
| 3.0 | 62 to 67% | 33 to 36% | 29 |
| 3.58 | 76 to 84% | 49 to 56% | 30 |

If nothing is there: median upper limit 2.2; under 3.58 in 86 to 88%, under 2.98 in 74 to 75%, under 1.88 in 35%.

The scorer itself on made-up cases (400 worlds each, [worlds.txt](worlds.txt)): true ratio 1 reads "found" in 0%, "points" in 1%, "weaker" in 76%; 2.54 reads "found" in 17%, "points" in 32%; 3.58 in 51% and 35%.

**Useful?** Yes, once. "Found" shows the pattern outside Dominica; "weaker" closes Hawaii's main gap (joiners hidden side by side). One empty world in four ends "undetermined", and an effect of 1.6 (what the audits leave of T-737) is missed in 9 of 10. The place is used up either way.

## 6. Rivals and what tells them apart

| Rival | Predicts | Handled by |
| --- | --- | --- |
| Shared busy moment | Ratio 1: pairs per second are flat from 10 to 60 s (9.5, 8.4, 7.5; then 3.8 at 60 to 120 s) | The comparison itself |
| Chorus order | More pairs, same ratio | One count per cell; encounters as units |
| One whale called two | Cannot fall in the first second (median coda 1.07 s); lowers the ratio | Not corrected; said with the result. 12% of same-direction pairs 10 to 60 s apart |
| Echo | Same rhythm, fixed delay | Same-rhythm rule |
| **False second voice on one coda** | Always in the first second: the only error that fakes | Gate 3; controls b, c, f |
| Finder bias by lag | Fewer overlapping pairs found | r from plants; second p value |
| Encounter clustering | Too narrow an interval | Encounters resampled; control d |

**Not separable:** both answering a third whale or an outside event; reply against shared anticipation.

## 7. Measured before the freeze: false second voices

One voice only, moved as a click table (every click of its window, echoes included). Sources: the 493 listed codas with a click table (74 encounters); the lists demand quiet around them.

| Test | Result |
| --- | --- |
| Coda alone | Found 382, clean 259. **False second voice: 0 of 259** (upper limit 1.2%). Found as two rows: 1 of 382. Another row in the window: 48 of 493, none called two |
| Into a coda-free stretch with hunting clicks, same recorder (7,888 plants, median 66 host clicks) | Found 6,098, clean 4,129. **Called two: 0** |
| Same, coda turned towards the host's loudest whale | Found 4,616, clean 2,957. **Called two: 2** (2 sources) |
| 162 isolated clean rows of the finder, 486 plants | As is 0 of 483; turned 1 of 224. Hosts alone: 0 pairs |

- The clean program again on 471 listed codas: alone 261 clean, 0 false second voices, and 0 pairs in 2,678 stretches of other recordings (`plants.py single`).
- Hunting clicks add 0 of 4,612 as recorded and 3 of 3,181 (0.09%) in the worst direction. They fall at any lag and cannot fake.
- Split route: 1 of 382 times 4 of 118 halves called two, about 0.01%.
- **Limit:** with about 1,100 clean rows, 1.2% would be 13 false cases, and chance gives about 6. No more single codas exist, so the bound stays. A "found" that controls b, c or f contradict is reported as doubtful.

## 8. Gates before the score (a failed gate ends the work, unscored)

1. **Scan complete:** at least 12,900 of 13,075 recordings read. At least 75 later codas in at least 15 encounters, none above 30% (today 80 in 16, largest 25%).
2. **Shuffled cepstra:** at most 3 later codas in each of 3 shuffles (today 0 to 1).
3. **False second voice:** rerun section 7 on the final click tables with every listed single coda. Zero alone, at least 259 clean. One or more: stop.
4. **Plants under these exact rules:** at least 6,000, lags even over 0 to 3 s, at least 15 encounters, each encounter's codas planted in its own sound. Upper limit of r at most 1.10, else the finder could fake. **Passed:** .68 (.55 to .77), 20 encounters ([plants.txt](plants.txt)).
5. **Blind size check:** a program prints only "pass" or "stop". Pass if J+W is at least 20 in at least 8 encounters.

**Stated change:** the earlier memo asked for 50% of pairs found, r of at least 0.8 and a false-voice bound of 0.5% on 600 codas. None is met (17 to 24%, .74, 1.2% on 259). The first two cost power, which section 5 counts. The third cannot be met here; section 7 and the controls replace it.

## 9. Controls without a vote (all printed with the score)

- a. Lags 0.15 to 1 s against 1 to 3 s, T-1437's bins, beside 3.58.
- b. Spacing more than 0.4 ms apart.
- c. Split guard: drop pairs whose later row starts within 0.5 s after the earlier row's last click, in data and plants alike.
- d. Each encounter left out; each recorder alone.
- e. Pairs per second in the first second, in seconds 1 to 3 and in seconds 3 to 10.
- f. Is the later voice real? Share of first-second later rows whose spacing (within 0.12 ms) returns in another clean row of any recording within 6 h, at least 10 s away, beside the same share for seconds 1 to 3.
- g. Encounters by a 6 h gap.

## 10. Order of work

1. This plan, the programs and the plants are public on our branch.
2. The scan ends. `score.py find`, then `score.py blind` (gates 1, 2, 5) and `plants.py single` (gate 3). Any "stop" ends the work, unscored.
3. `score.py score`, once. All of it is published, whatever it says.
4. After the score a second program from this text alone, and a separate check by another model.

## 11. Seen

- 80 later codas counted when 4,633 recordings were read. The programs were rewritten after that; on 75 recordings they give the same rows and the same later codas.
- Seen: later codas under 10 s by encounter (80: 20, 11, 10, 9, 5, 4, ...); pairs at 10 to 20, 20 to 40, 40 to 60, 60 to 120 s (95, 167, 149, 225); plant recovery by lag. Thresholds were tuned on listed codas.
- Not seen: any real lag under 10 s, J, W, J+W.
- Assumed: listed codas are single voices; the rate is flat over 0 to 3 s without joining.

## 12. Scored on 29 December 2026, 02:39 UTC, and what we found wrong afterwards

Once, after this plan was public in `179faa92c` and the gates in `a56dba86bd`. Reading: **undetermined** ([output](score.txt), [result](../../theories/current/near-starts.md)). Nothing above was changed. An independent check by Claude Fable 5.2 with a program of its own got the same counts, and found:

- **Gate 4 was not met.** `plants.py` did not hold its plants to the 4 degrees of section 2. With them r is .42 (.29 to .53) in 12 encounters, not .68 in 20. The gate asks for 15.
- **Section 2 does not say which recordings make the chain of an encounter.** We used those with a pair (17). With all recordings there are 13, the largest holds 31 of 81, and gate 1 says stop.
- **Section 2 does not say how the peak "at the other's spacing" is read:** the highest value within 0.07 ms.
- Some rows are rapid trains with gaps under 0.1 s and may be no codas.
- `plants.py` counts a plant by the pulses and the rhythm alone and by its planted second (found by @abarsegov in review). With the whole rule and the second as found r is .44 (.29 to .59) ([replay](near-replay.txt)).

[After the check](again.txt).
