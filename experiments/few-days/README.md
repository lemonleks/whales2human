# Which verdicts rest on a band from a few redrawn days that is too narrow?

**Three of the studies I could check. Two of the pages had already taken their verdict back in words, the third had not.** Many tests here draw 5 to 15 days again and again to get a 95% band. With so few days the band is too narrow: made-up worlds show that it holds the truth in 83% of cases with five days and 89% with nine. I ran 292 published programs with fairer bands. In nearly all of them the verdict stays.

- **[T-2332](../../theories/failed/tempo-news.md), does a whale take up a change of tempo it has just heard:** the planned verdict "hearing not needed" becomes "inconclusive". The page already calls the question undetermined.
- **[T-2229](../../theories/current/unseen-turns.md), first score:** the planned reading "mostly shared" becomes "undetermined". The page already says so after a review. Its later score, on a season not used before, **stands**.
- **[T-2068](../../theories/current/tempo-agreement-windows.md), are calls up to 15 s apart closer in tempo than later ones:** the planned verdict "broad 15 s" becomes "inconclusive", by a hair. On one of its two tables calls 5 to 15 s apart no longer clear 0: +.035 (+.003 to +.067) becomes −.001 to +.072. The other table and the shuffled calls (p .005) still speak for it, and with the page's other way to drop copies the lower end stays just above 0 (+.002). The page does not say so yet.
- **[T-34](../../theories/failed/rubato-following.md):** the verdict stays, but the test is a little blinder than stated. It would notice following of 30%, not 25%.

**The discoveries stand.** Fourteen of the 24 rows that the README table had at `6262eaf59` rest on a band from redrawn days, weeks, encounters or tags. I ran 61 rules of their plans again, 42 that held, 18 that were not confirmed and one that its page has taken back. **None of them turns**, also where only 8 to 19 days are behind it ([table](#the-discoveries)). The other ten rows do not judge by such a band.

25 December 2026 · @Danikanik with Claude (Opus 5.6) through Claude Code · [#2775](https://github.com/DenisSergeevitch/whales2human/pull/2775) · [plan, public before any program ran with a fairer band](plan.md) · no new data, no new claim about whales, no progress check moves

## Why the band is too narrow

Redrawing five days treats the five as if they were all days there are. The spread comes out too small, and nothing makes up for how uncertain a spread from five days is. The usual t interval does make up for it.

In how many of 4,000 made-up worlds the 95% band holds the truth ([coverage.py](coverage.py), [all of them](coverage.txt)):

| Days | Usual band | Fairer band | t interval | Fairer band is wider by about |
| ---: | ---: | ---: | ---: | ---: |
| 5 | **83%** | 91% | 95% | 58% |
| 7 | 87% | 94% | 95% | 35% |
| 9 | **89%** | 94% | 95% | 25% |
| 12 | 92% | 96% | 96% | 17% |
| 20 | 93% | 95% | 95% | 10% |
| 30 | 94% | 95% | 95% | 6% |

These days are normal and weigh the same. With lopsided values every method does worse: 78%, 87% and 88% for five days.

The fairer band is the expanded percentile interval of [Hesterberg 2015](https://doi.org/10.1080/00031305.2015.1089789). It uses the same redraws and takes the ends further out. The last column is for normal values, from its formula.

## What was done

1. **Every published command on main at `6262eaf59`** whose program takes such ends, 3,907 in all, was tried on the inputs that I hold, as published and with fairer bands. [wider.py](wider.py) moves the ends from outside. No program was edited and the seeds are the same, so a difference comes from the band alone. A second pass gave the 303 commands that were too slow 240 s, started some in their own folder and replaced numba, which only makes loops faster, by a [stand-in](stand-in/numba.py).
2. **385 commands of 292 programs** have a band from 40 units or fewer and ran both ways ([commands.csv](commands.csv)). In 30 programs nothing in the output changed. In 160 numbers moved, but no verdict word changed and no number passed 0 or 1.
3. **I read the other 102**, and 3 more rows, against the rules of their pages. [reading.csv](reading.csv) lists all 105 with the reason:

| Answer | Programs | |
| --- | ---: | --- |
| Changes a planned verdict or number | 9 | They belong to the four studies above |
| Side result | 86 | A row that decides nothing, or a test that had failed or was open anyway |
| Does not count | 10 | Shuffles, made-up data, a check of the program itself |

**I expected 3 to 10% of the programs to change their verdict.** It is about 3%, but most of these are second programs of the same study. Counted by study it is 3 out of some 200. The likely reason is that most rules here ask for several things at once, such as a gain on most days and with each day left out, and that most results were "no" or "open" to begin with.

## The four studies

| | Published | Fairer band | Second check |
| --- | ---: | ---: | ---: |
| T-2332, share taken up when nothing could be heard, must lie above 0 | +.129 (+.016 to +.326) | −.002 to +.353 | −.067 to +.325 |
| T-2229, first score, must lie above ½ | .74 (.51 to 1.00) | .50 to 1.02 | .42 to 1.05 |
| T-2229, second program | .74 (.51 to .99) | .49 to 1.01 | |
| T-2068, calls 5 to 15 s apart, retagged table, must lie above 0 | +.035 (+.003 to +.067) | −.001 to +.072 | −.002 to +.072 |
| the same, the other table | +.042 (+.015 to +.072) | +.010 to +.075 | +.007 to +.077 |
| T-34, 25% following planted, must lie above 0 | +.157 (+.021 to +.265) | −.004 to +.514 | −.020 to +.333 |
| T-34, 30% following planted | +.213 (+.086 to +.314) | +.063 to +.547 | +.048 to +.377 |

The second check leaves out each day or encounter in turn and uses no redraws and nothing of my helper ([second.py](second.py), [output](second.txt)). It agrees in all four. T-2068 gives every day one value, so there it is the plain t interval of 14 days. They are not lopsided. If the signs of the days are turned in all 16,384 ways, two-sided p is .059, and 11 of the 14 days lie above 0. @crimeacs found the same in review. For T-2229 the page had found the same with a jackknife (.43).

## Sentences that lean on a narrow band

They decide no verdict, but whoever builds on them should know:

- [T-429](../../theories/current/heard-call.md) calls the gap between further and nearer moments before a call **clear**: +14.9 points (+4.0 to +23.1). Fairer: −2.8 to +26.3.
- [T-178](../../theories/failed/phase-response.md) says that one difference between the real and the future cue excludes zero: −.020 (−.052 to −.003). Fairer: −.054 to +.025. The page claims nothing from it.
- [T-819](../../theories/failed/coda-819.md), later dates of a question added after review: +.94 (+.07 to +2.02). Fairer: −.10 to +2.46.

## The discoveries

**How the rows were chosen:** every rule of a plan behind these pages that is judged by such a band and that a program printed here, passed or failed. All 61 but one are in [planned.csv](planned.csv), made by [planned.py](planned.py). Side by side has its own program ([side.py](side.py)). Below are the 38 that rest on 40 units or fewer, so where the usual band could be too narrow. Units are days of a station, weeks, encounters or tags, as the study drew them.

**Held by their plan, and still would:**

| Discovery | Rule of the plan | Number | Units | Usual band | Fairer band | Must lie |
| --- | --- | ---: | ---: | --- | --- | --- |
| [Shared course](../../discoveries/shared-course.md) | 1. shared velocity | +.17 | 31 | +.06 to +.26 | +.05 to +.27 | above 0 |
| the same | 1. whales on opposite sides, mean product | −.26 | 8 | −.34 to −.10 | −.38 to −.06 | below 0 |
| the same | 2. forecast, as planned. The page took it back for a leak | +.07 | 22 | +.03 to +.10 | +.03 to +.10 | above 0 |
| [the same, other sites](../../discoveries/shared-course-hatteras.md) | second test at other sites, 2017-2018 | +.56 | 15 | +.22 to +.88 | +.17 to +.90 | above 0 |
| [Shared depth](../../discoveries/shared-depth.md) | 1. depth in the same minute | +.36 | 30 | +.15 to +.79 | +.14 to +.83 | above 0 |
| the same | 1. the same, range removed | +.19 | 30 | +.04 to +.54 | +.04 to +.58 | above 0 |
| the same | 3b. neighbours' depth and the next two minutes, nothing from the future | +.13 | 16 | +.06 to +.25 | +.05 to +.27 | above 0 |
| [The group keeps its course](../../discoveries/group-keeps-course.md) | A. neighbours given the older course | +.11 | 16 | +.04 to +.29 | +.03 to +.34 | above 0 |
| the same | C. shared velocity | +.42 | 26 | +.35 to +.52 | +.34 to +.53 | above 0 |
| the same | C. shared depth | +.24 | 24 | +.16 to +.59 | +.16 to +.62 | above 0 |
| the same | C. neighbours given the own movement | +.28 | 16 | +.17 to +.47 | +.15 to +.49 | above 0 |
| [Shared pace](../../discoveries/shared-pace.md) | 2. likeness at other sites | +.63 | 15 | +.21 to +.88 | +.15 to +.90 | above 0 |
| the same | third test, other recorders | +.59 | 30 | +.36 to +.76 | +.34 to +.77 | above 0 |
| [Shared pace in the north](../../discoveries/shared-pace-north.md) | 2023, 2. pace | +.26 | 22 | +.15 to +.40 | +.15 to +.42 | above 0 |
| the same | 2022, pace on one side | +.41 | 31 | +.23 to +.59 | +.22 to +.61 | above 0 |
| the same | 2024-2025, pace on one side | +.37 | 16 | +.12 to +.58 | +.09 to +.60 | above 0 |
| the same | inside the Gulf of Maine, 2. course | +.37 | 25 | +.24 to +.56 | +.23 to +.57 | above 0 |
| [Pace off California](../../discoveries/pacific-pace.md) | 1. whales heard together | +.53 | 10 | +.32 to +.74 | +.29 to +.78 | above 0 |
| the same | 2. neighbours beyond length | +.42 | 10 | +.14 to +.56 | +.08 to +.59 | above 0 |
| the same | 3. longer whales click more slowly | +.36 | 10 | +.21 to +.67 | +.19 to +.75 | above 0 |
| [Pace of the hour](../../discoveries/pace-of-the-hour.md) | A. heard at once | +.52 | 30 | +.30 to +.69 | +.28 to +.70 | above 0 |
| the same | A. the same without the heaviest day | +.55 | 29 | +.33 to +.72 | +.32 to +.73 | above 0 |
| the same | C. the others, 15 minutes ahead | +.30 | 19 | +.06 to +.44 | +.04 to +.45 | above 0 |
| the same | sound 1. what goes of A with the sound taken out | −.03 | 30 | −.07 to +.01 | −.07 to +.01 | below half of .52 |
| [Side by side](../../discoveries/side-by-side.md) | neighbours are beside a whale, not ahead or behind | −.50 | 27 | −.60 to −.28 | −.61 to −.24 | below 0 |
| [The posture of ten tags drifts](../../discoveries/drifting-posture.md) | the tag itself moves, nose to the side | −.00 | 9 | −.06 to +.04 | −.08 to +.05 | below .34 |

**Not confirmed by their plan, and still not:**

| Discovery | Rule of the plan | Number | Units | Usual band | Fairer band | Must lie |
| --- | --- | ---: | ---: | --- | --- | --- |
| [Shared course](../../discoveries/shared-course.md) | 2. forecast, nothing from the future | +.05 | 22 | −.00 to +.08 | −.01 to +.08 | above 0 |
| [the same, other sites](../../discoveries/shared-course-hatteras.md) | first test at other sites, 2018-2019 | +.06 | 29 | −.12 to +.32 | −.14 to +.34 | above 0 |
| [The group keeps its course](../../discoveries/group-keeps-course.md) | B. neighbours' depth given the older depth | +.04 | 15 | −.03 to +.26 | −.04 to +.33 | above 0 |
| [Shared pace](../../discoveries/shared-pace.md) | 1. likeness at Blake Escarpment, the main test | +.24 | 31 | −.17 to +.60 | −.20 to +.61 | above 0 |
| the same | 3. forecast against the season, test 1 | −28.7% | 29 | −66.0% to −2.7% | −69.5% to −1.7% | above 0 |
| the same | 3. forecast beyond the own pace, test 1 | +3.9% | 29 | −4.5% to +9.9% | −4.9% to +10.2% | above 0 |
| [Shared pace in the north](../../discoveries/shared-pace-north.md) | 2023, 1. course | +.01 | 24 | −.14 to +.24 | −.15 to +.26 | above 0 |
| the same | 2023, 3. neighbours tell the pace ahead | −11.1% | 17 | −20.1% to +0.7% | −21.6% to +2.3% | above 0 |
| the same | 2022, near minus far side | +.26 | 23 | −.01 to +.55 | −.02 to +.58 | above 0 |
| the same | 2024-2025, near minus far side | +.05 | 12 | −.26 to +.31 | −.30 to +.33 | above 0 |
| the same | inside the Gulf of Maine, 1. pace | +.24 | 22 | −.08 to +.46 | −.10 to +.47 | above 0 |
| [Pace of the hour](../../discoveries/pace-of-the-hour.md) | B. changes within five minutes are not taken up | +.09 | 15 | −.02 to +.19 | −.04 to +.21 | below .15 |

**Shared pace, test 2, is weaker than its row looks.** @abarsegov, its author, pointed out in review that its 15 days weigh very unequally. They are worth 8.8 equal ones. Without the two fullest days the score is +.43, and even the usual band reaches 0 (−.06 to +.81). An interval of theirs that allows for the weights runs from −.01 to +1.02. I have not run that one. Mine, which leaves out each day in turn, gives +.21 to +1.05, and random signs for the days p = .030. 12 of the 15 days lie above 0. So weak, not gone. Test 3 does not hang on this: 30 days worth 17.3, +.37 to +.82, and +.50 (+.29 to +.70) without its two fullest ([weights.py](weights.py), [output](weights.txt)).

The other 23 rest on 43 to 714 units and hardly move. Six of them were not confirmed: two of the [crowd's pace](../../discoveries/crowd-pace.md), two of length on the shared pace page, one of the clock on the shared hour page and one of pace against the [instruments](../../discoveries/whales-or-instruments.md).

**Planned rules that no program printed here:** turn copying (shared course), depth two hours later and more, and the neighbours' vertical speed (shared depth). They need the tracks, which are not in the project.

The two that rest on the fewest units, or whose lower end lies nearest to 0, got a second check that leaves out each unit in turn and uses no redraws ([hour.py](hour.py), [california.py](california.py), [output](discoveries.txt)). Both hold:

| | Number | Leaving out each unit, t band | With any one left out |
| --- | ---: | --- | --- |
| Pace of the hour, 15 minutes ahead, 19 days | +.30 | +.07 to +.54 | +.23 to +.35 |
| Off California, heard together, 10 encounters | +.53 | +.25 to +.81 | +.45 to +.60 |
| the same, neighbours beyond length | +.42 | +.16 to +.67 | +.34 to +.46 |
| the same, longer whales click more slowly | +.36 | +.03 to +.69 | +.32 to +.49 |

**Side sentences on these pages that lean on a narrow band.** None of them had a vote:

| Page | Sentence | Units | Published | Fairer |
| --- | --- | ---: | --- | --- |
| Pace off California | one of the two surveys alone, +.50 | 4 | +.15 to +.91 | −.24 to +.95 |
| Pace of the hour | off Blake Escarpment a whale is like itself ten minutes later, +.62 | 7 | +.18 to +.74 | −.08 to +.76 |
| Pace of the hour | there the gap between itself and a companion is wider than in the Gulf, by .43 | 7 | +.03 to +.90 | −.07 to +.94 |
| Pace of the hour | where angles never come near each other, a whale and itself, +.52 | 11 | +.03 to +.74 | −.03 to +.77 |
| Pace of the hour | 15 minutes ahead without the heaviest day of the first rule, +.30 | 18 | +.02 to +.46 | −.01 to +.48 |
| Shared course | pairs 20 to 30 degrees apart, +.49 | 11 | +.05 to +.87 | −.06 to +.93 |
| Shared course | present neighbours beside the group's course of the last hour and a half, +.14, called exploratory | 18 | .00 to +.25 | −.01 to +.26 |
| The group keeps its course | courses 4 to 12 hours apart, "even slightly negative", −.16 | 16 | −.17 to .00 | −.17 to +.01 |

Four rows were added to the README table after that commit: hunting whales 3 km apart, a whale's own earlier pace, two whales told apart by their pulses, and the course inside the Gulf of Maine. Only the last is among the rules above. **The other ten rows** are closing, dive, after a slow click, paired starts, fourth click, pulse views, compass, click imprint, air guns and pace hours apart. The last one draws 193 weeks. The others count cases, compare with shuffles or give no range, so this fault cannot touch their main numbers.

The tracks behind "side by side" are not in the project. Its bands come from the [published table of days](../adeon/formation-days.csv) ([side.py](side.py)).

## What to take from it

- **With fewer than about 15 days, do not take the 2.5% and 97.5% points of redrawn days.** If each day gives one value, use a t interval on these values. If not, leave out each day in turn, as [second.py](second.py) does in ten lines, or take the ends further out:

  ```python
  tail = norm.cdf(-(n / (n - 1)) ** .5 * t.ppf(.975, n - 1))   # scipy.stats, n = number of days
  low, high = np.quantile(redraws, [tail, 1 - tail])           # at least 20,000 redraws for n = 5
  ```
- **Look at the days first.** All of these ways take the days to be alike. If a few are far larger than the rest, the t interval is too narrow as well, and more days help only slowly: it holds the truth in 82% of made-up worlds with 5 such days, 87% with 20 and 90% with 50 ([coverage.txt](coverage.txt)). @crimeacs [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/2775).
- **"Size X is ruled out" has the same fault** when it rests on the end of such a band, and so has a planted effect that a test "would have noticed".
- Limits stay as they were frozen. A verdict that passed by its plan has passed. The fairer band says how much weight it can bear.

## What is not covered

- **Most commands did not run here.** Of 3,907, 2,387 stopped, nearly all because I lack a file or a library. 108 did not finish in time (the 92 and the first 5 below, and 11 that had at first stopped for another reason), and 1,027 ran without a band from 40 units or fewer.
- **Slow commands.** All 303 commands that were too slow at 25 s were given 240 s. 48 of them ran both ways, 158 ran and have no band from 40 units or fewer, 5 stopped for a missing file or an error of their own, and 92 did not finish in 240 s either. None was left out. The computer had other work to do beside these runs, so on an idle one a few more would finish.
- **Shares of redraws below zero used as a p** have the same fault and were not mended.
- **Days that weigh unequally** make the band narrower still. [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) by @cheack looks at that for ADEON. It is open. Three follow-ups on the shared click pace are merged ([#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721), [#2722](https://github.com/DenisSergeevitch/whales2human/pull/2722), [#2724](https://github.com/DenisSergeevitch/whales2human/pull/2724)): with uneven days in the range one more result there lies on the line.
- The fairer band is itself a little too narrow below ten days, so some verdict near its limit may have slipped through.
- I read the flagged pages with an AI agent, and nobody else has checked these readings. No page of another author was edited.

## Replay

From the root of a checkout of main at `6262eaf59`, with this folder at `HERE` and the inputs in a folder `D`, laid out as the commands of the pages expect:

```sh
python3 HERE/coverage.py                                   # made-up days
python3 HERE/audit.py run D WORK                           # hours; AUDIT_JOBS=8 runs eight at once
AUDIT_LIMIT=240 python3 HERE/audit.py run D WORK2 PART ...   # the slow ones; without numba, first copy stand-in/numba.py to the installed packages
python3 HERE/audit.py table WORK,WORK2 commands.csv
python3 HERE/audit.py show WORK tempo-news                 # changed lines of one study
python3 HERE/second.py dswp-2014-2016-retagged-maor-2025.csv sperm-whale-dialogues.csv
python3 HERE/side.py
python3 HERE/planned.py WORK,WORK2 > planned.csv            # the rules behind the discoveries
cd experiments/adeon && python3 HERE/weights.py              # shared pace, days that weigh unequally
cd experiments/gulf-pace && python3 HERE/hour.py
cd experiments/pacific-pace && python3 HERE/california.py
```

Python 3.12, NumPy 2.2.6, SciPy 1.18.1. The commands are read and run with [the merged program](https://github.com/DenisSergeevitch/whales2human/pull/2032) of @sergey-nechaev.
