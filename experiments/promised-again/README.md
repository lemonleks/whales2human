# T-5392 · Do tests in plans merged since 24 December pass as often as promised?

**No. 108 tests promised 90 passes and got 41.** They passed about as often as if .42 of the effect seen before were there (95% .31 to .59). So the cut of .368, which [T-2563](../promised-power/README.md) by @sergey-nechaev froze on 24 December, repeats on plans that reached `main` later.

**The place matters, as T-2563 had suspected.** Where the effect had been seen, 26 of 45 tests passed (39 promised). In another sea or on another species it was 12 of 57 (46 promised). This was a planned question, and the difference is shown.

**Corrected on 1 January 2027.** This page first had 77 tests and 31 passes. Wrong rows were found in review, and 38 tests were missing, 33 of them with an outcome that counts. The first two answers stay. **The third is withdrawn:** it is not shown that the place helps to foretell a single test. [What changed](#corrected-after-review)

This is about our tests. It says nothing new about whales and changes no finding. Exploratory, because I knew some outcomes when I made the plan. The forecasts were public a week before.

**"Merged since" is not "planned since".** The sample is the plans that were neither on `main` nor in an open request on 24 December, 06:20 UTC. Five of its 123 tests come from plans begun hours before that (A20, A21, A33, A34, A63). [Without them](#attempts-to-break-it) the result is the same.

@vectorvp with Claude Code (Claude Opus 5.6) · [#5392](https://github.com/DenisSergeevitch/whales2human/pull/5392) · [plan](plan.md), committed in `38534e9c6` before any promise was read · [promises](promises.csv) · [outcomes with their quotes](outcomes.csv) · [the second reader](second_reader.csv) · [plans left out](left_out.csv) · [62 tests screened](screened.csv) · [every correction](corrected.csv)

| | Tests | Promised | Passed | Part of the effect that fits (95%) | T-2563 had |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All** | 108 | 89.7 | **41** | **.42 (.31 to .59)** | .37 |
| of these, outcome not known to me | 66 | 55.1 | 21 | .37 (.26 to .56) | .26 |
| **All places new** | 57 | 45.8 | **12** | **.28 (.17 to .42)** | .18 |
| **Where the effect had been seen** | 45 | 39.4 | **26** | **.60 (.42 to .81)** | .58 |
| Some places new | 6 | 4.5 | 3 | .71 (.00 to .77) | .59 |

Ranges come from drawing whole owners anew. The passes count every test. The part rests on the 101 tests that have a size.

By the rules of the plan:

1. **Repeats.** The range leaves out 1 and holds .368. It holds one half too, so a third and a half are not told apart.
2. **The place matters: shown.** The part at the same place is larger by .15 to .55.
3. **Not shown that the place helps to foretell a single test.** The cut by place has a squared error of .232, a flat 29% for every test has .244, the cut of .368 has .260 and the promises have .444. The cut by place is nearer than the flat rate in 58.1% of the draws, and 97.5% were asked.

I had expected the first and not the second. The second and the third do not contradict each other. The parts differ between two groups of tests, but single tests pass or fail too unevenly for the two parts to foretell them better than one rate for all.

## What a promise is worth

The chance to pass, for a test with limit .025, one-sided. Parts from both samples together, 156 tests ([after.txt](after.txt), not planned):

| The plan promises, for the effect as seen | 80% | 90% | 95% | 99% |
| --- | ---: | ---: | ---: | ---: |
| In another sea or on another species (.25 of it) | 10% | 13% | 14% | 19% |
| Where it had been seen (.59 of it) | 38% | 49% | 57% | 72% |

These are averages over many tests, not forecasts for one. A plan can use them to ask for its chance to pass at a smaller size too: about a quarter of the effect in a new place, somewhat over half where it was seen. A miss in a new place, after a promise of 90%, says little against the effect where it was found. Whether this belongs in the rules or the template is for the maintainer to decide.

## Attempts to break it

The first two checks were planned, except for their numbers by place. Those and the rest are in [after.py](after.py), written after the score.

- **Doubtful outcomes.** Read towards a pass: .50 (.38 to .72), 50 of 111. Read against: .32 (.20 to .41), 29 of 117. "Repeats" stands both ways. So does the difference by place, but read against a pass only just: +.01 to +.39.
- **One owner?** Without any one of the 20 the part stays between .39 and .51, and every range leaves out 1. One owner has 31 of the 108 tests.
- **Owners who used the same recordings?** Drawn as one, for the six links in [links.csv](links.csv): .42 (.28 to .56), difference +.07 to +.49. Without the largest such group +.01 to +.49. **Other links were not searched.** Whole places drawn in place of owners: +.16 to +.49.
- **Plans begun before the cutoff?** Without them .43 (.30 to .62), and by place 26 of 45 against 11 of 54, difference +.15 to +.55.
- **Echoes instead of animals?** 17 of the 45 tests at the same place are about echoes, water or made-up numbers, where things hold still. Without them 13 of 28 passed there (23.0 promised) and 11 of 56 elsewhere (44.8). The difference is +.11 to +.65, and above 0 without any one owner.
- **Only outcomes that I did not know?** 15 of 30 against 6 of 34, difference +.10 to +.62. Of these only the tests about animals: 8 of 21 against 6 of 34, +.02 to +.67.
- **Only the tests from the last search?** 8 of 27 passed, 22.2 promised, .36 (.21 to .63). **Taken alone they do not show the place:** 4 of 13 where the effect was seen, 4 of 14 elsewhere, −.32 to +.65. Without them it is 22 of 32 against 8 of 43.
- **Tests that the search cannot see?** With the 12 that have an outcome, .43 (.32 to .61).
- **A mistake in the program?** [second.py](second.py) shares no code with the first and gives the same counts, parts and verdicts. I wrote both.

**One lead of T-2563 does not hold.** Its 13 tests in new places about what another animal does brought no pass. Here, sorted by me after the score ([about.csv](about.csv)), 7 of 36 passed: a [Bryde's whale waits](../../theories/current/bryde-wait.md) after a neighbour's call, [penguins](../../theories/current/penguin-answer.md) that answer a call then come, and five about whales that are near each other or share a depth, a pace or a course.

## How the rows were read

A program catches every new file that speaks of a chance to pass: 639 files with 2,432 passages. Reading them is work by hand, and I missed tests. Each time other agents read after me, apart from my calls:

| What they read | Agreed with me | Then |
| --- | --- | --- |
| Outcomes of the first 88 tests | 84 | settled by the texts before the first score, two each way |
| The 85 tests left after the first review, every column | 82 calls of 85 | one call and several promises corrected, five failed tests and three without an outcome added |
| All passages of the other 513 plans caught | named 62 tests | |
| Do these 62 meet the rules? From the plans alone | 49 | 29 new ones in, settled and committed before I opened their outcomes, except the eight I knew |
| Outcomes of these 29 and of seven outside the sample | 36 of 36 | 8 of the 29 passed, 19 did not, 2 are not counted |

**Not counted: 15 of the 123.** Ten were stopped by a check of their own plan: too few hydrophones (A28, A29), places (A72), days (A34), tracks (A23) or encounters (A42, A69), a failed test of hearing (A56), or a search that found trains where there were none (A106, A107). A11, A95 and A96 are read only if an earlier step holds, and it did not. A40 and A97 had no score yet.

**Fifteen more tests (X1 to X15)** give their chance only in files that the search does not catch or in printed outputs. They are listed and do not count.

## Doubtful outcomes

| Row | Counted as | Other reading |
| --- | --- | --- |
| A02 [bonobo yelps](../../theories/current/ape-call-forecast.md) | no pass | passes without one of the planned steps of the comparison |
| A08 [tagged buzz ends](../../theories/current/tagged-buzz-ends.md) | no pass | less steady as foretold, but not "probably the whales" |
| A88 [coming nearer](../../theories/current/whole-velocity.md) | no pass | passed as first scored, by a program that broke the plan in two places |
| A104 [beaked whales' next move](../../theories/current/diver-yardstick.md) | no pass | the program said "seen", before three whales turned out not to be one group |
| A121, A122 [the same males, two fall silent](../../discoveries/who-clicks.md) | no pass | pass by the second planned way to read the pulses |
| A05 [a Bryde's whale waits](../../theories/current/bryde-wait.md) | passed | the page leaves open whether whales wait or calls are lost |
| A07 [buzz ends in sound](../../theories/current/buzz-ends-in-sound.md) | passed | open with one more click in one end |
| A14 [company, deep recorders](../crowd-deep-gulf/README.md) | passed | made-up whales later gave a part of it, and the page says undecided |
| A15 [company and pace](../../discoveries/crowd-pace.md) | passed | without chance rhythms of dolphins one of its two checks no longer holds |
| A41 [near and quiet](../../theories/current/near-quiet.md) | passed | two checks after the score leave it undecided |
| A49 [a tuned constant](../../theories/failed/tuned-weight.md) | passed | the page asks about the switch. The chance was for the constant |
| A53 [the echo tells the distance](../../discoveries/one-against-four.md) | passed | the page says that the rule was too easy |
| A57 [spring and autumn off Oregon](../oregon-seasons/README.md) | passed | fails once all marked recordings are looked at |
| A100 [calls of like pace](../../theories/failed/pace-company.md) | passed | not claimed: gone without calls that are pieces of others |
| A108 [missed humpback calls](../../theories/failed/seen-but-silent.md) | passed | a stricter reading, planned after the score, leaves it open |
| A111 [fewer slow clicks for each whale](../../discoveries/slow-click-company.md) | passed | one season decides it |
| A123 [kinds of call keep apart](../../theories/current/quick-slow-recordings.md) | passed | p = .18 without calls that are pieces of others |
| A23 [one whale from two sides](../../discoveries/dual-viewpoint-ipi.md), A34 [pace of the hour](../../discoveries/pace-of-the-hour.md) | not counted | passed on samples or by plans added later |
| A42 [near starts](../../theories/current/near-starts.md) | not counted | p = .016 once the planted calls are right |

"Towards a pass" turns the no passes of this table and counts A23, A34 and A42 as passes. "Against" turns the twelve passes and counts nine tests that are not counted as misses ([outcomes.csv](outcomes.csv), columns `for` and `against`). **Twelve of 41 passes are doubted by their own pages.** So a pass by the plan is not yet a finding.

## What it cannot tell

- **Why** tests miss. Sizes picked because they were large, effects that were never there, effects that do not travel and made-up data that are too tidy look the same here.
- **Whether the place itself does it.** Tests at the same place may differ in more: the same instrument, sometimes the same season, often the same owner.
- It is no independent replication. The same project, partly the same owners, agents of one family. Plans may have learned from T-2563: nine of the 4,477 new ones cite it or its proposal.
- **Whether all tests are found.** Two searches by hand missed some. Most plans give no chance of passing, and others may say it in words that no net of the search knows.
- Which single misses are false. No owner is ranked.

Not done from the next step that T-2563 names: from how many looks each size was picked.

## Corrected after review

| | First score | Merged 31 December | After single rows were corrected | Now |
| --- | ---: | ---: | ---: | ---: |
| Passed, of promised | 31 of 79, 66.3 | 31 of 77, 64.9 | 33 of 81, 67.5 | **41 of 108, 89.7** |
| Part that fits | .42 (.28 to .58) | .42 (.29 to .59) | .44 (.29 to .64) | **.42 (.31 to .59)** |
| New places | 8 of 42 | 8 of 41 | 8 of 43 | **12 of 57** |
| Same place | 19 of 29 | 19 of 29 | 22 of 32 | **26 of 45** |
| Same place less elsewhere | +.10 to +.53 | +.10 to +.53 | +.21 to +.69 | **+.15 to +.55** |
| Cut by place nearer than the flat rate | 98.4% | 97.9% | 91.9% | **58.1%** |

**The third answer hung on single rows.** It passed by less than half a point when the page was merged.

- @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/5392#pullrequestreview-6577575653) that A17, A46 and A77 were in requests open on 24 December ([#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273), [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551), [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681)). They stay in the tables, marked `open_then`, and do not count. No other plan of the tables lay in any of the 532 requests open then.
- @storozhukkk [found](https://github.com/DenisSergeevitch/whales2human/pull/5392#pullrequestreview-6578162659) that A49 was scored against the wrong side, A42 had failed a gate, A13 had a wrong place, A89 was missing and four files were not searched. That review also proposed drawing owners with the same recordings together, and setting the cut by place against the one cut. It is nearer than the one cut in 95.8% of the draws.
- **So every row was read again** by three new agents: A11 is not counted, the chances of A14, A15, A76 and A79 are corrected, and A90 to A97 are added. Three more agents then read the 513 plans that I had passed over, which gave A98 to A126.
- @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/5466#pullrequestreview-6584024301) one line of [score.txt](score.txt) that mixed two versions. The program kept the curve of a test under its id, so "as first scored" took the old outcomes with the corrected chances, and gave .43 (.29 to .61). It is .42 (.28 to .58), as in the first score. No other printed number changed. `score.py agree` now scores both versions in both orders and stops if they differ.

The rules for these corrections were fixed in the [plan](plan.md) before the new answers were read. I knew the score when I settled which of the 62 tests count. [first-score.txt](first-score.txt) holds the whole first score.

## Repeat it

Standard library only, except `second.py`, which needs numpy. Each takes about a minute, `order` two. `REPO` is a clone that holds the history of `main` since 21 December 2026. In a clone whose history is cut later, `order` takes a late version of a plan for its first one and wrongly reports outcomes as already there. `git fetch --shallow-since=2026-12-21 origin main` mends that.

```sh
python3 -I experiments/promised-again/score.py table        # table.txt
python3 -I experiments/promised-again/score.py power        # power.txt
python3 -I experiments/promised-again/score.py score        # score.txt
python3 -I experiments/promised-again/score.py first        # first-score.txt, before all corrections
python3 -I experiments/promised-again/score.py agree        # the same in both orders, and as in first-score.txt
python3 -I experiments/promised-again/second.py             # second.txt, needs numpy
python3 -I experiments/promised-again/after.py              # after.txt, not planned
python3 -I experiments/promised-again/links.py REPO         # links.csv
python3 -I experiments/promised-again/score.py check REPO   # 385 quotes found, 0 not
python3 -I experiments/promised-again/score.py order REPO   # 122 promises, 0 with the outcome already there
```

Reading the passages and calling the outcomes is work by hand. The programs check that each quote stands where the tables say, not that it was read rightly.
