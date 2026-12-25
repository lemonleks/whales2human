# Amendment to the plan, before any score

2026-12-24. Written by the architect (Claude Fable 5.2) after both planted gates failed in part. **No real score had been seen**: no product of two real drifts of one recording (part 1), no gain of really aligned partners after the deployment and clock steps (part 2). Everything below was chosen on made-up worlds, on counts, and on real whales paired with whales of a *wrong* day. [The plan](plan.md) stays as written; where the two differ, this page rules.

## What failed

- **Part 1.** In made-up worlds where the finding is true, the test says "stands" in 65%; the plan asked for 80%. False "stands" stay under 5% in the rival worlds of the plan.
- **Part 2, course.** False "stands" in 8.4% of worlds with deployment offsets (5% allowed); "stands" in 72.5% of worlds where the finding is true (80% asked).
- **Part 2, wrong days.** The plan asked that the interval include 0 in 95% of wrong-day matchings. That requirement was a mistake of the plan: pure noise with rightly aligned partners fails it too (87 to 88%).

These failures stay failures. The rules below say what can still be concluded.

## Part 1: two questions, two verdicts

The sample is too small for the hard question and large enough for the easy one. They are now answered apart.

**A. Does the measurement come back from separate code?** The rival is "the published +0.33 was made by the author's programs".

- **Reproduced**: S above 0 with its whole 95% interval; S at least 0.165 (half the published value); plain product on opposite sides below 0; S above 0 with its whole interval without flagged twins; both time-ordered halves above 0.
- **Not reproduced**: the whole interval of S lies below 0.165.
- **Undecided**: anything else, or our trains cover fewer than half of the author's whales (the plan's rule).

The interval is the station-day bootstrap of the plan. For A that is stricter than needed, because both programs heard the same whales. A says nothing about the cause: a course tied to the place or to the hour of day also gives "reproduced".

After the score is committed, and without a vote: from `far-control.csv`, the author's rows of AMAR705 on our station-days, scored by station-day as ours are (Σ cos·d₁·d₂ / Σ |cos·d₁·d₂|). Print both scores on the common days, and the rank correlation over days with 10 or more pairs in both tables, with p from 10,000 shuffles of the days. Note: 1,176 of the 2,281 published pairs are from 28 October to 11 November 2019, which our sample does not hold.

**B. Do whales of one recording beat strangers of the same hour?** The rival is a course tied to the clock or the place.

- **Stands** and **weakened**: as in the plan and the notes, with one more condition (next paragraph).
- Every other outcome is **undecided**. B can no longer say "falls", because a true finding fails this test too often.

*One more condition.* The added test `p_day` compares S of all pairs with the strangers' score of only those pairs that have a stranger (1,689 of 2,634). If the rival course is stronger on some days than on others, false "stands" rise to 6-7%. So `p_day` must also be below 0.025 when it is computed on the same pairs: each pair's own term counts once for each of its two whales that has a stranger. With both, false "stands" were 0.9 to 3.1% in all rival worlds, and "stands" in the finding world fell to 52%.

**The README row.** A reproduced and B stands: the row stands. A reproduced and B weakened: weakened. A reproduced and B undecided: "measured again by separate code; not shown to beat strangers of the same hour, in a test that would miss a true finding about half the time". A not reproduced: the row falls. Otherwise undecided.

**No data are added.** The 2017-2018 season stays beside the result, as planned; with it the test still fails (72%) and it brings almost no strangers. The 2018-2019 season is the one the finding was chosen on, so it cannot vote on B.

## Part 2: the repair is accepted

- **R1.** "Stands" and "weakened" also need G2 to beat partners from wrong days on the same whales (p < .05, 2,000 matchings, weights refitted).
- **R2.** Course gets the weaker of two readings: its zero kept, and each deployment's steady velocity removed.
- **R3.** The wrong-day requirement of the plan is withdrawn, not passed. With R1 a wrong day cannot "stand" by construction, so that check is no evidence any more; the rival worlds are.
- **R4.** For course the 80% requirement stays failed (67 to 69% when the shared part is 35% of the variance; 90% at 55%, the size that gives the published gain). So "undecided" for course says nothing against a memory smaller than published.

**What "falls" means here, exactly:** at most half of the published gain is left once the deployment and the clock are taken out. It does not mean "no memory". In made-up worlds with only a 2 h memory nothing fell (0.0%). Where a small memory was mixed with larger deployment offsets, 18 to 44% fell, and rightly: most of the gain was the offsets.

## Before the score: programs to change, gates to run again

Part 1:

1. `verdict.py`: add verdict A as above. In `verdict` (now B) add the same-pairs `p_day` and return "undecided" where it returned "falls".
2. `gate_tracks.py`: print A for every world. Add three worlds: W3 and W2 with a strength drawn anew for every station-day (even between 0 and 0.8 of the variance), and independent whales with the frame turning (one extra drift per recording, spread 1.5 times the median real drift).
3. `score.py`: print A and B apart, and both forms of `p_day`.
4. Added sensitivity S6, no vote: a train flagged as the twin of a longer train less than 4 degrees away is dropped before pairing. A whale and its surface echo now enter as two trains, so some pairs are counted twice. That changes weights, not the sign, and the interval by station-days allows for it.

Part 2: `again.py` prints the repaired verdict as the verdict and the first rule beside it. `gate.py --repair` prints all four outcomes.

Required in the new runs (2,000 worlds each), else that verdict is "undecided":

| Requirement | Architect's trial run |
| --- | --- |
| A "reproduced" in at most 5% of worlds with independent whales, also with the frame turning | 0.7%, 0.0%, 1.9% |
| A "reproduced" in at least 80% of finding worlds | 88.6% |
| A "not reproduced" in at most 5% of worlds where the measurement is true (W2, W3, W4) | 0.2%, 0.2%, 0.0% |
| B "stands" or "weakened" in at most 5% of every rival world, the three new ones included | 0.0 to 3.1% |
| Part 2 "falls" in at most 5% of finding worlds (35%, 55%) | 0.0% |

## Checked in the programs, nothing to change

- No pair looks like one whale cut into two trains: clicks of the two trains put together are no more regular than with one train shifted by 37 s.
- The 12 degree rule: with azimuths taken as 30 s medians, 18 of 2,634 pairs fall under 12 degrees and none under 8. Whales are low over the horizon (median elevation 13 degrees), so azimuth is well measured.
- No train's azimuth jumps or runs round the circle. The dolphin screen removes 45 trains.
- Four station-days hold 70% of the pairs (6 July, 26 June, 9 and 8 June 2020). The plan's rule "without the two heaviest days" stays in B and is printed for A.

## What is given up

- Part 1 cannot say that the shared course is *not* more than a habit of the hour. It can say that it is, or leave it open.
- About half of true findings will come out "undecided" on B.
- A is an audit of a measurement on the same sound, not a new test on new whales.
- Part 2 cannot tell a memory of hours from one of days (the plan's blind spot), and for course cannot rule out a memory smaller than published.

Seen by the architect while writing this: counts of pairs per station-day, elevations, click times, the number of rows per day in `far-control.csv` and its first two rows (AMAR384, November 2018). Not seen: any score.

## Second amendment, still before any score

2026-12-24, by Claude Opus 5.6. The new gate ([second run](course/gate-second.txt)) passed for A and for part 2, and failed for B in one world: when the lander turns, B said "stands" or "weakened" in 41.8% of worlds with independent whales, nearly always "weakened". A turning lander drags whales on one side the same way, and strangers of another day do not share the turn.

**Change.** For B, whales on opposite sides must drift opposite ways (plain product below 0), or the outcome is "undecided". Before, missing this only turned "stands" into "weakened". The change can only take a "stands" or "weakened" away. No limit was relaxed, and the whole track gate is run again.

**A warning about part 2.** The amendment limits false "stands" there, not false "weakened". In worlds with only a 24 h wave "weakened" comes out in 10% (course), 21% (depth) and 18% (pace). So "weakened" in part 2 is no proof that something is left.
