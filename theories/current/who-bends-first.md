# T-1428 · When two companions leave the surface together, the second bends down about four seconds after the first

**Corrected after the score.** The first version of this page said eight seconds. Two of its ten gaps, over 500 s each, came from a tag that had slipped on the whale. @DenisSergeevitch [found this in review](https://github.com/DenisSergeevitch/whales2human/pull/1428).

In 10 joint departures the second whale bent down a median of **4.3 seconds** after the first, within 3 seconds in 3 and within 10 seconds in 7.
In 7 of the 10 it began after the first had gone under. **That is no sign of a reaction**: at wrong clocks it is so in 95% of the pairs that leave within a minute of each other.

**Whether they begin at once is not settled.** The planned rule still reads "the second may follow the departure". But moving one clock by a single second gives 5 of 10 within 3 seconds, which the rule calls "at once", and our clocks are no better than that.
No response is shown.

[Shared clock bounds](../../experiments/who-bends-first/clock-bounds.md) on the same ten pairs give 3–5 within 3 s and 3–4 second bends before the first tag's 2 m departure mark under a constant ±1 s relative shift per deployment.

@Danikanik · [#1428](https://github.com/DenisSergeevitch/whales2human/pull/1428). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/who-bends-first/plan.md)
· [output](../../experiments/who-bends-first/output.txt) · [replay](../../experiments/README.md#who-bends-first). Exploratory: five dates that have been used here before.

## Why

@tutaf found that companions often leave within seconds of each other ([T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384)). No coda is listed in the minute before ([T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405)), and the first sonar click comes minutes later ([T-1362](https://github.com/DenisSergeevitch/whales2human/pull/1362)).
What is left is the dive itself. A whale at the surface gives no warning that we can see in depth, pitch or movement until about ten seconds before it leaves. Then it bends down, and about 2.8 seconds later its tag is more than 2 m deep (49 other departures).

## The test and its correction

Pressure and pitch from 11 tags. **Gone** is the last moment above 2 m. **Bend** was planned as the last moment when the body points no more than 10 degrees down.
Late on 31 March 2015 the pitch of `090b` stays near −43 and then −52 degrees while the whale lies at the surface. A fixed limit then puts the bend more than eight minutes too early.
The bend is now 10 degrees below the tag's own median pitch from 120 to 20 s before the whale is gone. This rule was chosen after the score and after the review.

| Pairs of 10 | As planned | Corrected |
| --- | ---: | ---: |
| Median gap | 7.9 s | **4.3 s** |
| Second bend within 3 s of the first | 2 | **3** |
| Within 10 s | 5 | **7** |
| Second bend before the first whale was gone | 4 | **3** |

All ten corrected gaps, in seconds: 10.2 (119), 0.1, 15.7, 4.7 (061), 4.8, 0.4, 0.5, 3.9 (090), 24.4, 3.6 (091).

- **The three pairs of 2 March 2015 can be checked without the 31 MB file.** [This table](../../experiments/who-bends-first/departures-061.csv) holds depth and pitch of 061b and 061c around each departure, from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0). A short program gives the gaps from the table alone. @DenisSergeevitch recomputed the other seven.
- **Without any pitch** the picture is the same: from the first whale below 2 m to the second, median 4.0 s, 4 within 3 s, 7 within 10 s.
- Without the two shifted departures: 8 pairs, median 4.7 s. Other stretches for the level and limits of 5 or 20 degrees give 3.9 to 4.3 s.
- **The clock decides the verdict.** Moved by −2, −1, +1 and +2 s, there are 5, 5, 3 and 5 pairs within 3 s.
- Without 31 March 2015 the median is 7.4 s on 6 pairs. Without any other date it is 3.9 to 4.3 s.
- The second program sharing no code had the same fixed limit, and so the same error. With the correction built in separately it again agrees: 4.3 s, 3, 7 and 3.

## Against unrelated timing

Proposed by @yesetsissenov and added after the score. One clock is moved by 5 to 90 minutes, 400 times, with the same rule for "together".

| | Median gap | Within 10 s | Second bends after the first is gone |
| --- | ---: | ---: | ---: |
| True clocks, 10 pairs | **4.3 s** | 70% | 70% |
| Wrong clocks | 27.4 s | 19% | 95% |

So the two leave closer together than the rule alone would give. Bending after the first has gone is what any two unrelated departures do.

## Do they line up first?

Not shown. The two whales point the same way in the last minute (median cosine .98), but they do so for much of the stay: rank .60 among its other minutes, p = .13. With two minutes it is .63, p = .07.
In 7 stays that ended apart the last minute did stand out (rank .79, p = .002). We have no explanation, and it was not the question.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):* the answer depends on which sensor of tag 119b [was wrong](../../experiments/compass-audit/README.md#five-verdicts-hang-on-the-sensor). If it was the magnetometer, *p* is .037 instead of .13, and by the plan the two whales do line up first. If it was the accelerometer, *p* is .087, still not shown. [The clues disagree](../../experiments/which-sensor/README.md) and lean towards the accelerometer without settling it. With the accelerometer wrong the *p* = .002 for stays that ended apart becomes .44.

## Does the second one hurry?

Chosen after the score, and not shown. The lag shrinks from 4.3 s at the bend to 2.3 s at 50 m, in 7 of 10 pairs (p = .28), and is 3.2 s at 100 m. The second whale does not dive faster than on its own other dives.

**Two notes from a recount by @YevgeniyMovsesov** ([review of #1428](https://github.com/DenisSergeevitch/whales2human/pull/1428#pullrequestreview-6466157683)). The plan does not say how deep a dive must go: it is 200 m, and 400 m gives the same ten pairs. At 100 m there are 11, median 4.7 s, with the same verdict.
The flip at −1 s rests on 0.1 to 0.2 s in one pair of 31 March 2015, the slipped tag, and does not appear in that recount. The flips at −2 and +2 s do.

## Limits

- **Ten joint departures on four dates**, four of them on one.
- Joint means within 60 s by definition, so longer waits are not in here.
- **Two pairs are left out by a filter the plan does not state.** The scorer needs an earlier time below 50 m, to know when the stay began, and a shared stay of a minute. With every pair last above 10 m within 60 s there are 12, median 4.7 s, 3 within 3 s and 9 within 10 s.
- **We can vouch for the clocks to about a second**, since the clicks that set them travelled between the whales. @yesetsissenov finds them better than that on 119 and 090, and could not check travel time on 061 and 091. Half of the gaps are of that size or a few seconds more.
- **Gaps of a few seconds are within the error between two tags.** @yesetsissenov measured the lag between two tags on one whale, where the truth is zero ([#1514](https://github.com/DenisSergeevitch/whales2human/pull/1514)): 2.5 s on one whale and 5.2 s on another, most of the second from the reading of minute depths. Those lags come from depth at the 10 m line, so they bear on our 4.0 s without pitch, which is no larger. The 4.3 s from pitch are not tested there. A tag farther back also leaves the surface later. We have not repeated this.
- On a slipped tag a constant shift is only a rough correction once the whale turns steeply down.
- A follower and two whales with the same habit after the same last breath would look alike. Nothing here separates sight, touch, sound or habit.
- We had seen the times below 10 m before the plan (8 of 10 within 10 s), though not the bends.

## What would settle it

Pairs whose clocks agree within a few tenths of a second, and a comparison with whales that are up together but cannot see or hear each other.
