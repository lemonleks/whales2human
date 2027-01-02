# T-5520 · Six pairs of opposite predictions from other sciences: none is decided

T-5520 · 2 January 2027 · @gulldan with a Claude Code agent · [#5520](https://github.com/DenisSergeevitch/whales2human/pull/5520) · exploratory, on spent recordings · [Plan](../../experiments/opposites/plan.md) at `26abd59147` · [Output](../../experiments/opposites/results.txt) · [Lines added after the score](../../experiments/opposites/after.txt)

**None of the twelve readings won.** Chemistry, physics, the study of conversation and the study of signs each make a clear prediction for a whale, and for each a second field predicts the opposite. We scored six such pairs once, by rules fixed beforehand. Four are undecided. One has too few cases. One is a lead by the letter of the plan and tells nothing.

**Three of the six measures could not have told their two readings apart.** A reviewer showed it after the score, for pairs 1, 3 and 6. The plan said that one reading of every pair would fall. That was wrong for these three.

**The overlap comparison measures listed returns.** The adjusted difference is +1.8 percentage points. Missing underwater annotations prevent a bound on physical silence. On the Gulf arrays there is no clear deficit of nearly equal interval lengths at the one-minute scale.

**[Corrections after review](../../experiments/opposites/review.md).** The table below preserves the frozen analysis. [Recounting and splitting the annotations](../../experiments/opposites/pressure.md) moves the pressure slope from −0.482 to −0.460. [Removing a copied click list](../../experiments/opposites/runs.md) leaves 138 tags across 100 calendar dates. Neither correction decides a pair. The [support audit](../../experiments/opposites/support.md) gives the exclusions and estimates by date.

Every recording here had been read by earlier pages. Nothing on this page is a discovery, and no check of the progress bar moves.

| Pair | Measure | Result, with its 95% interval | By the plan |
| --- | --- | --- | --- |
| 1. One call brings the next, or a clock runs | rate of the wearer's next listed start at 6 to 10 s over that at 2 to 4 s, logarithm | −0.40 (−0.76 to +0.19), 1,226 calls, 14 days | undecided. [The measure could not decide](#1-the-spans-missed-the-beat) |
| 2. Called over, the whale repeats itself or yields | share with a listed return within 10 s, overlapped less cleanly answered | +1.8 points (−2.0 to +6.7), 404 calls, 14 days | undecided |
| 3. Fewer clicks where the air is squeezed, or more | clicks per doubling of the pressure, within a tag | −0.48 (−0.77 to +0.03), 1,296 annotation rows, 14 days | undecided. [Sensitive to long rows](#3-pressure-and-annotation-boundaries) |
| 4. The last call before a dive is as long as the dive, or the reverse | rank correlation | 4 dives on 2 days, 15 needed | no verdict |
| 5. At nearly the same pace two hunting whales lock, or keep apart | of the moments nearer than 5%, the share nearer than 0.5%, at once less shifted | with the echo screen +0.7 points (−0.2 to +1.5), 2,252 pairs, 33 days. Without it +1.8 (+0.2 to +2.6), 2,534 pairs, 36 days | undecided |
| 6. The pace of hunting clicks wanders, or is held | scaling exponent less 1, mean of 139 tags | +0.04 (+0.01 to +0.07), 102 original groups | a lead for "wanders" by the letter. [The measure could not decide](#6-the-exponent-cannot-tell-held-from-wandering) |

The strict intervals, which share 0.05 among the six pairs, include 0 in every line that votes. Everything below that is marked "after the score" was looked at once the result was known. It describes these days and tests nothing.

## 1. The spans missed the beat

The plan compared the chance of the next call at 2 to 4 s with that at 6 to 10 s. [T-465](../current/own-cycle.md) had already shown that a wearer pauses after its own call. A clock with a beat between the two spans gives a minus, just as "one call brings the next" would. So neither sign could have removed a reading.

**After the score.** Rate per second of the wearer's next listed start, by the time since the start of its last one.

| 1 to 2 s | 2 to 3 s | 3 to 4 s | 4 to 5 s | 5 to 6 s | 6 to 8 s | 8 to 10 s |
| --- | --- | --- | --- | --- | --- | --- |
| 0.006 | 0.026 | 0.263 | 0.774 | 0.415 | 0.104 | 0.089 |

The rate peaks at 4 to 5 s. With the second span moved to 4 to 6 s the same measure reads +1.41, against −0.40 as planned. Both periodic spacing within runs and bursts of entries can contribute. After 15% of the 1,226 entries there is no further listed wearer start within 10 s. Annotation gaps can also produce that pattern.

Seven dates have a finite negative log ratio and four a positive one. The frozen sign count of ten negatives includes three dates with no late start and hence a log ratio of minus infinity.

## 2. Listed returns after overlap

[S19A](../../SOURCES.md#s19a-retagged-deployment) lists another wearer start within 10 s of the end of **256/287** overlapped entries (89%) and **102/117** cleanly answered entries (87%). After sorting by earlier listed wearer activity, the difference is +1.8 percentage points (95% interval −2.0 to +6.7, strict −4.6 to +9.5). For the same listed type the difference is +3.9 points (−5.5 to +11.8), without a vote.

**Correction.** We withdraw the original bound of two extra physical silences per hundred. The depth screen shows that the tag remained submerged. [Whole underwater stretches can be missing from the annotations](../current/deaf-surface.md#what-it-means-for-other-work). No independent coverage check distinguishes a missed return from a whale staying quiet. The interval describes listed returns only. It cannot show a whale yielding or skipping one beat.

The comparison can also miss faint overlaps. Dense exchanges have more overlaps and more calls. The prior 20 s were not screened for depth. [All 404 cases contribute to the pooled contrast](../../experiments/opposites/support.md#where-pair-2-has-both-groups). Within individual dates, seven estimates are negative, two positive and two exactly zero. Three dates have no comparable groups. Removing day 061, which supplies 143 cases, gives +3.6 points.

## 3. Pressure and annotation boundaries

In the frozen run, 1,043 of 1,296 rows had five listed clicks and 46 had at least 13. The count slope was −0.482 per doubling (−0.765 to +0.027). Dropping the largest row gave −0.443. Dropping all 46 long rows gave +0.021. A single row can include repeated clicks and several codas.

[The repair check](../../experiments/opposites/pressure.md) counted 40 distinct clicks in the 54-click row, with candidate parts of 17, 18 and 5. Correcting click counts gives −0.473. Also splitting joined rows gives **−0.460 (−0.738 to +0.048)** across 1,307 entries. Tag sw061b still supplies 34 of 43 long entries. Removing its day gives −0.165. Removing all entries with at least 13 clicks gives +0.012.

The secondary duration slope changes from −0.077 to −0.074 s per doubling. Codas are [short on the way down](../current/exchange-state.md). For one repeated rhythm [no change of length with depth was found](../current/pressure-tempo.md). The slope cannot separate pressure, call composition and dive stage.

## 4. Too few calls before a dive

Only 4 deep dives on 2 days have a listed call of the wearer in the 5 minutes before. At the surface the tables [list about one call in seven](../current/deaf-surface.md). This table cannot answer the question.

## 5. At the same pace, no gap

Of the moments at which two whales click within 5% of each other's pace, 11.1% are within 0.5% at once, against 10.4% with one whale shifted by 5 or 10 minutes. That is with the echo screen. Without it the shares are 12.3% and 10.4%.

By the plan the line with the screen votes for "lock" and the line without it for "avoid". The first is undecided. The second is positive, so it gives "avoid" nothing, and it has no vote for "lock". The pair is undecided.

With the screen the estimated difference is +0.7 points (−0.2 to +1.5, strict −0.5 to +1.8). The daily contrast is positive on 16 dates, negative on 16 and undefined on one of the 33 screened dates. These minute summaries cannot exclude a brief adjustment. The [electric fish](../../SOURCES.md#s5520f-electric-fish) and [bat studies](../../SOURCES.md#s5520g-bat-frequencies) motivated the analogy. The bat studies concern shifts in sound frequency, whereas this measure compares time between clicks.

**What the measure cannot see.**

- A reading is the middle interval over 60 s, taken every 30 s. A dodge of a few clicks is invisible. On eight days with two tags [nobody dodged a near-collision](near-collision.md) either.
- **"Lock" could not win here.** Two whales clicking in step look like one whale and its echo, and the screen removes them. After the score: the 282 pairs that it removes have 16.4% at once against 10.7% shifted. That is an echo or a lock, and these tables cannot tell which. Within 0.2% the screened pairs show no excess at all.
- An echo too weak for the screen adds moments at equal pace. It could hide a small keeping apart.
- A day is a date in UTC, as planned. Midnight UTC is early evening in the Gulf, so one evening of whales can count as two days. The intervals may be a little too narrow.

## 6. The exponent cannot tell held from wandering

The [original run](../../experiments/opposites/results.txt) gave a mean exponent of 1.038 across 139 tags and 102 groups. It included a corrupted list with 90.7% of its times within 2 ms of another list. [Removing sw19_243a before forming runs](../../experiments/opposites/runs.md) gives 1.039 on 138 tags in 101 original groups. Grouping by calendar date joins two groups on day 134 of 2016. Across 100 dates the mean exponent minus one is **+0.039** (95% interval +0.007 to +0.071, strict −0.003 to +0.083). Removing the heaviest date gives +0.041. This remains a lead under the plan and does not distinguish the mechanisms.

**After the score** the same program was given made-up paces.

| Made-up pace | Exponent |
| --- | --- |
| held to a set point, back in 5 clicks | 1.20 |
| held to a set point, back in 50 clicks | 1.46 |
| a random walk whose every interval also jitters | 0.89 |

With windows of 4 to 32 clicks a pace that is held reads as "wanders", and a pace that wanders reads as "held" once single intervals jitter. A value of 1.04 fits both. The plan named no rival for jitter or for missed and extra clicks. It had no comparison that keeps the steady shortening of the interval as a whale closes on prey.

## Faults found after the score

| Fault | Effect |
| --- | --- |
| The first print put a verdict word on lines that have no vote. One read "DECIDED, shorter deeper". The line without the echo screen read "lead, lock", though it votes only for "avoid". | The program now prints a word only on a voting line. All numbers are the same. The first print is kept in commit `66b8a606df`. |
| On a day with three tags the program marked doubly listed calls pair by pair. [The rule it copies](../../experiments/way-down/score.py) marks them after all pairs. | Corrected. The output is the same to the last digit. |
| The plan does not say what to do with the last call of a tag. The program kept it as a call with no next one. | 21 calls. Without them pair 1 reads −0.33 in place of −0.40. |
| A depth reading of 0 m or less was counted as 0 m. | 1 call in pair 3. |
| The plan says nothing of a depth file that lies in both folders. | All 23 such files are the same byte for byte. |
| A "lead" did not ask for the same sign without the heaviest day. | Concerns pair 6 only, where the sign stays. |
| The rule of 15 s in pair 5 decides nothing. | All readings lie on one grid of 30 s. The reviewer recounted pair 5 from the text of the plan and got the same eight numbers. |

The [review audit](../../experiments/opposites/support.md) supplies the previously missing counts. The [original print](../../experiments/opposites/after.txt) grouped exact zeros and undefined values together. Two dates in pair 2 and one in pair 3 were zeros. All wearer labels still depend on the input table and its conflict screen.

## What could reopen a pair

| Pair | One test |
| --- | --- |
| 1 | None. The two readings hold together, on different scales. |
| 2 | Days with two tags, with independent caller assignment and verified annotation coverage throughout follow-up. The measure must be whether the wearer skips its next beat of 4 to 5 s. |
| 3 | Several whales that each make calls of 13 clicks or more at different depths. After both repairs 34 of 43 long entries come from one tag. |
| 4 | A table that lists the calls made at the surface. |
| 5 | A way to tell a whale's echo from a second whale without the timing of the clicks, such as the path of the reflection or a second array. Then the pairs in step can be counted. |
| 6 | The same exponent at windows of hundreds of clicks. There a held pace falls towards 0.5 and a wandering one stays near 1.5. Jitter must be fitted beside it. |

## Credits and commands

Calls: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, recordings of the Dominica Sperm Whale Project ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Depth: Ellen Jacobs and colleagues ([S06](../../SOURCES.md#s06-depth-and-posture)). Click times: supplement of Tiago A. Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Pace tables: @abarsegov's [T-2560](../../discoveries/pace-of-the-hour.md) on the arrays of Ying-Tsong Lin, WHOI, BOEM and NOAA NCEI ([S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays)). The laws and their authors are cited in the [plan](../../experiments/opposites/plan.md). Checksums of the inputs head the [output](../../experiments/opposites/results.txt).

```sh
python3 -I experiments/opposites/score.py test
python3 -I experiments/opposites/score.py score S19A.csv S06_DIR S06_MORE_DIR clall.txt experiments/gulf-pace
python3 -I experiments/opposites/score.py after S19A.csv S06_DIR S06_MORE_DIR clall.txt experiments/gulf-pace
```

Claude Code designed and scored the six pairs. Another agent checked the plan and recounted pair 5. OpenAI Codex replayed the original outputs and added the checks above on the same recordings. The [full replay](../../experiments/opposites/support.md#replay) verifies inputs and all five outputs.
