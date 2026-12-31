# T-5080 · Does a score read against what the level before predicts keep its rate and its sight when the caller shares a state with the listeners?

**Read against a line fitted in each recording, the difference of after and before no longer moves with a state of the minute before.** [T-5027](onset-planted.md) found that a state at the edge of what the tables allow decides what that difference finds: one listener in twenty falling silent was found in 46.3% of studies with the onsets placed evenly, in 15.5% after quiet minutes and in 77.9% after busy ones. Here the same score is read against what the listeners' own level in the minute before predicts for the next minute (H). It finds that silence in 44.5% of studies with the onsets even and in 45.3 and 44.8% at the two ends. With nobody responding it says "found" in 134 of 2,000 studies with the onsets even and in 131 and 127 at the ends, where the difference against zero has 171, 281 and 495.

**H does not hold against a state of the last 15 s, and it is too generous.** Where the onsets follow quiet or busy 15 s, H finds the same silence in 52.0 and 38.0% of studies. With nothing there H and its sister H2 say "found" in 6 to 7% of studies in every world, not in the 5% that a reader expects of p ≤ .05. Held to its own 5%, H finds one in twenty in 40%.

**Four of the six expectations of the plan did not come out, all four through one comparison.** A band of equally busy moments away from every beginning (G2) says "found" in 60% of studies with nothing there. A band matched on the minute and on the last 15 s (G3) keeps its rate and finds a silence about half as often as the band of T-4582 does. A fit on the minute and the 15 s (H2) holds its sight at all four ends within one point, and misses the plan's limit for its rate by 2 studies of 2,000 at one end. By the rule of the plan G2 and H2 are not usable, H and G3 are. **For H and H2 that rule was decided by two or three studies.** H passed with 137 where the plan allowed 140. With other seeds it has 146 and H2 150 in the same world, and neither would have passed.

**On the tables as they are, H finds nothing,** as [T-2038](../discoveries/slow-click-listeners.md) found nothing: −0.79 points on 2022 with 2024 (−2.07 to +0.22, p = .13) and −0.78 on 2023 (−1.67 to +0.43, p = .18). On the first set it would have found one listener in ten falling silent in 92% of studies and one in twenty in 45%, whichever end of the minute state held (90 and 40% at its own 5%). This reading is exploratory and was narrowly allowed. H2, the one that holds against both states, was not read. With the bouts moved and nobody responding the score of H is −0.08 points on average, a tenth of what is read.

This is a check of methods with one reading of records that were read many times before. The responses are made up. No published result was rescored, and no discovery changes.

@lari4 · [#5080](https://github.com/DenisSergeevitch/whales2human/pull/5080) · by Claude Code (Fable 5.2) · [plan](../experiments/onset-lean/plan.md), public in `ed93907488` before any of the four comparisons was run, with eleven notes in `a3e3e99446` before the first run ([times](#the-order-of-things)) · exploratory: every recording was used before · follows [T-5027](onset-planted.md), whose first two next steps it takes up · [replay](../experiments/README.md#onset-bench-a-score-against-the-forecast-from-the-level-before)

## Words

An *onset test* asks whether a hunting whale's clicks change after another whale begins to make slow clicks. The records are those of T-2038: recordings of 5 or 9 minutes, each **listener** with its clicks in 5-s **steps**, a step **active** with two clicks or more, and a **beginning** at the first slow click of a bout. A **case** is one listener at one beginning. The **score of A** is the share of active steps in the minute after a beginning minus the minute before, over all cases, in **points** of 100.

A **state** is anything that the caller and the listeners share before the onset and that nobody responds to. Here it is made by placing the onsets after busy or quiet stretches of the listeners. After a quiet minute a listener is on average busier next, with no onset at all. A score against zero reads that as a response, or loses a response in it.

## The four comparisons

For a recording, at each whole second from 60 s after its start to 60 s before its end: *B* is the number of active steps in the minute before, summed over its listeners, *Q* the same in the 15 s before, and *C* the change that A reads there, the minute after minus the minute before. [The plan](../experiments/onset-lean/plan.md#the-four-comparisons) has every rule.

| | What the score of A is read against | p |
| --- | --- | --- |
| **H** | In each recording, the least-squares line of *C* against *B* over all its seconds. The score is the mean of what is left at the beginnings. | Range of weeks against zero, as A |
| **H2** | The same with the plane of *C* against *B* and *Q*. | The same |
| **G2** | 200 sets with every beginning at a second of its recording with the same *B*, 25 steps or more from every beginning. A beginning with no such second is left out. | Band of the sets |
| **G3** | 200 sets with every beginning at a second with the same *B* and the same *Q*. | Band of the sets |

G of [T-4582](onset-state.md) is G3 without *Q* and G2 without the 25 steps. H takes no random number.

**The line is a fit, not a forecast made beforehand.** It is made on the whole recording, the minute after each onset included, and on the records as the comparison finds them. The plan calls it a forecast, and it is one only in the sense that it says what the level before leads one to expect.

**Why H could work.** In these worlds an onset is one second of its recording. Over the seconds of a recording what the line leaves sums to zero, and so does what it leaves times *B*. So if the place of an onset leans on *B* a little, the expected score is zero to the first order. Whether that is enough at the ends of what the tables allow was the question.

## What was run

The eight worlds, three responses and seeds of T-5027, on the tables of 2022 and 2024, by the same tool: every study here is a study there, and the program stops unless it gets the counts of T-5027's twelve lines again in all 32 cells. It did.

| | World |
| --- | --- |
| R | Moved bouts at their own times |
| U | Every beginning at a second drawn evenly |
| M−, M+ | The chance of a second is exp(β × the share of active steps in the minute before), β = −0.596 and +0.511: the two ends that the tables allow |
| Q−, Q+ | The same with the 15 s before, β = −0.396 and +0.411 |
| M−1, M+1 | `minute` at β = −1 and +1, beyond what the tables allow |

2,000 studies with nothing there in each (seeds 0 to 1,999) and 5,000 with each response (seeds 10,000 to 14,999). "Found" is p ≤ .05 throughout.

## With nobody responding

Studies found of 2,000. A, D and G are from T-5027 and came out again.

| | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A, against zero | 140 | 171 | 281 | 495 | 149 | 300 | 646 | 1,139 |
| D, gate on the steps before | 103 | 95 | 97 | 102 | 91 | 80 | 109 | 104 |
| G, equally busy moments | 97 | 101 | 122 | 106 | 112 | 115 | 115 | 96 |
| **H** | 137 | 134 | 131 | 127 | 135 | 143 | 132 | 125 |
| **H2** | 137 | 130 | 142 | 131 | 139 | 132 | 142 | 127 |
| **G2** | 1,203 | 1,197 | 1,213 | 1,156 | 1,250 | 1,098 | 1,252 | 1,105 |
| **G3** | 104 | 99 | 119 | 115 | 112 | 116 | 108 | 109 |

- **H and H2 stay where they are in every world,** between 125 and 143, also at β = ±1 where A is found in a third and in more than half of the studies. Counted study by study against U, neither differs anywhere.
- **Their level is 6 to 7%, not 5%, and by the rule of [T-4217](onset-bench.md) that is too generous:** a lower Wilson limit above 5%, which already holds for the lowest count here, 125 of 2,000. It comes with the p by weeks, which gives E 125 studies in R with nothing there. With the 2,000 studies of [the second count](#the-second-count) added, H is found in 6.1 to 7.1% of 4,000 in the eight worlds and H2 in 5.9 to 7.2%. Held to each world's own 5%, the cut-off of H is p ≤ .030 to .038. *Note of 30 December 2026: [T-5134](onset-level.md) took the p in three other ways. On 4,000 fresh studies a world, the p of this page is too generous for H in all eight worlds and for H2 in six. The rule of that plan chose leaving out one week at a time, which was then caught in studies of 25 weeks. Flipping the sign of whole weeks, preferred after the run, was not caught for H2 (5.0 to 5.3% of 8,000 fresh studies a world). For H, the reading of this page, it was caught in one world (Q−) on those fresh studies and in three once the older studies were added. No way was shown to sit at 5%.*
- **In R the score of H is not at zero.** With nobody responding its mean is −0.08 points, and 93 of the 137 studies found have it below zero. H2 has −0.08 and 91 of 137. The moved bouts keep their own times there. My reading, not measured: the fit takes away a lean on the minute before and whatever else the times of bouts carry stays. In U the mean is −0.005.
- **With the onsets placed by the minute their false alarms have no side.** Of the studies that H finds, those with the score below zero: 67 of 134 in U, 72 of 131 in M−, 65 of 127 in M+. A has 10 of 281 at the quiet end and 493 of 495 at the busy end. Where H does not hold they lean: 93 of 137 in R, 93 of 135 in Q−, 47 of 143 in Q+. H2 has 74 of 139 and 68 of 132 at the ends of the 15 s.
- **G2 is no comparison.** See [below](#why-g2-fails).

## One listener in twenty falls silent

Per cent of 5,000 studies found. * differs from U, counted study by study.

| | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, against zero | 46.3 | 15.5* | 77.9* | 30.4* | 64.8* |
| D | 26.0 | 23.9* | 27.6 | 23.6* | 28.2* |
| G | 30.8 | 31.1 | 31.1 | 37.4* | 25.0* |
| **H** | 44.5 | 45.3 | 44.8 | 52.0* | 38.0* |
| **H2** | 43.7 | 44.5 | 43.6 | 43.8 | 44.2 |
| **G3** | 16.8 | 17.5 | 16.9 | 17.2 | 16.9 |

The mean score of H is −1.01, −1.01 and −1.00 points in U, M− and M+. That of A is −1.57, −0.71 and −2.33.

In R, the world nearest the tables as they are, H finds this silence in 51.6% of studies and H2 in 49.3%, and one in ten in 94.3 and 93.3%. That is 7 points above U for one in twenty, with the lean of −0.08 points that H has there on its side.

Held to each world's own 5%: H 40.0, 39.2, 40.3, 45.7 and 31.4%. H2 38.9, 37.0, 38.7, 37.0 and 37.3%. A 35.5, 4.8, 32.4, 23.4 and 34.0%.

## One listener in ten falls silent

| | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, against zero | 90.9 | 64.8* | 98.2* | 82.0* | 96.2* |
| D | 71.3 | 68.8* | 74.4* | 67.4* | 75.3* |
| G | 81.6 | 81.4 | 81.6 | 85.5* | 76.2* |
| **H** | 92.0 | 92.4 | 92.3 | 94.6* | 89.6* |
| **H2** | 91.5 | 91.4 | 91.2 | 91.0 | 91.3 |
| **G3** | 50.1 | 49.6 | 49.5 | 50.3 | 50.3 |

## An exchange of roles

At 30% of beginnings two listeners exchange their clicks for 65 s, so the listeners together click as before. H finds it in 5.8 to 7.3% of studies over the eight worlds, H2 in 6.0 to 6.5% and G3 in 4.4 to 5.2%: their rates with nothing there. The 7.3% is H in Q+, and it differs from U (6.3%) study by study. A mean over the listeners cannot see it. D finds it in 45 to 53%.

## What it shows

1. **A line in each recording takes away what a state of the minute does to a difference,** in its false alarms and in its sight, at the ends that the tables allow and at β = ±1. The plan gave a reason to the first order only. Nothing is seen to be left at β = ±1: 132 and 125 studies with nothing there, and 45.6 and 44.5% with the silence at 5%.
2. **Without a state H finds a silence as often as A does,** 44.5 against 46.3% for one in twenty and 92.0 against 90.9% for one in ten. The line takes a quarter of the response with it, because it is fitted on the records with the response in them, the seconds at the onset among them: a silence at 5% moves the score of A by −1.31 points in U and that of H by −1.00, which is 76%, and that of H2 by −0.95, 72% ([`extra.py share`](../experiments/onset-lean/extra.txt)). What is left varies less from study to study: with nobody responding the score of A has a spread of 0.85 points over the studies of U and that of H 0.56. Part of the 44.5% is the level: held to U's own 5%, H finds it in 40.0% and A in 35.5%.
3. **H finds a silence more often than the two comparisons that kept their rate in T-5027.** In U with the silence at 5%: 44.5% against 30.8% for G and 26.0% for D. H alone finds it in 904 studies where G does not, and G alone in 220.
4. **H does not hold against a state of the last 15 s.** Its rate stays (135 and 143 of 2,000), and its sight moves: 52.0 and 38.0% for the silence at 5% where U has 44.5%, +7.5 and −6.5 points, the same direction as G and the reverse of A. With nobody responding its mean score there is −0.11 and +0.12 points. The line reads the minute, and the state there is of the 15 s.
5. **H2 holds there.** Its sight is within 0.8 points of U at all four ends for both silences. It gives up about one point of H's sight for it. With nothing there it has 142 studies of 2,000 in M−, where the plan allowed 140, and so it fails the plan's rule. It does not differ from U there study by study (52 gained, 40 lost), and with the seeds of the second count it has 129 there.
6. **Matching more closely costs sight.** G3 draws from fewer and nearer seconds than G, and finds a silence at 5% in 16.8% of studies where G finds it in 30.8%. On the tables as they are, on average 46% of the seconds that a beginning may draw from lie in its own onset step, and 114 of 449 beginnings have 5 seconds or fewer to draw from, one step's worth (second count). That fits what was measured for G, and was not measured for G3 itself: a band that is drawn from the seconds around the onset takes the response into itself, as [the second count of T-5027](../experiments/onset-planted-state/second-count.md#what-is-weak-or-wrong-in-the-design) said of G.
7. **None of this sees an exchange.** D does, and reads a quarter of the cases.

## Why G2 fails

The plan took the moments beside the onset out of the band so that the band would not hold the response. That also takes out the onset itself, and a band is a fair measure only if the score could have been one of its sets.

Counted after the first run, with nobody responding and the onsets placed evenly, in 500 studies for the table and 120 for the split below it ([`extra.py`](../experiments/onset-lean/extra.py), [output](../experiments/onset-lean/extra.txt)):

| | Score minus the middle of its band, points | How that varies from study to study (sd) | Width of the band (sd of its sets) |
| --- | ---: | ---: | ---: |
| G | −0.04 | 0.44 | 0.46 |
| G2 | −1.04 | 1.18 | 0.43 |
| G3 | −0.02 | 0.35 | 0.33 |

- **The score of G2 moves 2.7 times as far from the middle of its band as the band is wide.** The band is as wide as that of G. It is the score that strays, since it is never one of the band's own moments. Of the beginnings that G2 keeps, 22% have all their seconds in one step and 40% in two or fewer, which may add to it and was not tested.
- **It also lies a point too high.** At the onsets that G2 keeps the change is +0.69 points, and the mean change at the moments it may draw for them is +1.86. The gap is widest where the listeners were silent in the minute before (+10.3 against +15.1), and it is there when the moments all lie later than the onset (−0.84), when they all lie earlier (−1.84), and in both lengths of recording. Where they lie on both sides, at 3,320 of 30,978 beginnings, it is +0.21. A beginning with a few far seconds of the same level gives them as much weight as another gives its many, and seconds reached that way are no even sample of the seconds at that level. The second count put it exactly, on the tables as they are and with no beginning read: take every second in turn as the only beginning of its recording. The change there minus the mean over its moments then sums to zero for G, G3, H and H2, and to −0.85 points for G2 over the 67% of seconds that it keeps. Its account: "a second that is far from many beginnings and shares its level with few is drawn more often than it is itself a beginning. Those are the seconds where a long stretch at one level ends." For scale, a silence at 5% moves the score of A by −1.31 points.

With 60% of studies found and nothing there, what G2 "finds" of a response says nothing, and its numbers are in the [output](../experiments/onset-lean/output.txt) only.

## What the plan expected

"Found" is p ≤ .05, "differs" the count study by study against U.

| | Expectation | Outcome |
| --- | --- | --- |
| 1 | With nothing there each of the four has 80 to 140 studies of 2,000 in R and in U | **Did not come out.** H 137 and 134, H2 137 and 130, G3 104 and 99. G2 1,203 and 1,197. |
| 2 | The rate is kept under a state: H and G2 at the ends of the minute, H2 and G3 at all four ends. No difference from U, and at most 140 | **Did not come out.** H 131 and 127. G3 119, 115, 112 and 116. H2 142, 131, 139 and 132: none differs, and 142 is above 140. G2 fails everywhere. |
| 3 | The sight of both silences at an end is within 5 points of U, for H at the ends of the minute and for H2 at all four | **Came out.** H within 0.8 points, H2 within 0.8. |
| 4 | In U the silence at 5% is found by H and by H2 in more studies than by G and than by D | **Came out.** H 44.5 and H2 43.7 against 30.8 and 26.0, all four differing. |
| 5 | None of the four finds the exchange in more than 8% of studies | **Did not come out.** H at most 7.3%, H2 6.5%, G3 5.2%. G2 54.7 to 64.1%, which is its rate with nothing there. |
| 6 | At β = ±1, G2 and G3 keep their rate | **Did not come out.** G3 108 and 109. G2 fails. |

So the four that failed all failed through G2, and the second also through two studies of H2. Where the plan had no expectation: H at the ends of the 15 s keeps its rate (135 and 143, the second above 140) and not its sight, and H and H2 at β = ±1 have 132, 125, 142 and 127, the 142 again above 140.

**Usable, by the rule of the plan:** H yes. H2 no, because of the 142. G3 yes: the rule asks G3 for a rate and for no sight, and it has half the sight of G. G2 no. The limit of 140 was mine, set before the run from what A and E give in R. I do not move it.

The plan has a sentence for H2 failing "in `quarter` only", after which H counts as usable against a state of the minute. H2 failed in `minute`, so that sentence does not apply, and by the letter H is usable with no such note. The page keeps the note, because the run shows that H needs it.

**The rule sits inside the noise of what it judges.** With the seeds of [the second count](#the-second-count) H has 146 in R and 119 in U, and H2 has 150 and 106, and 129 in M−. So with those seeds neither is usable, both through R, and the 142 that shut H2 out here was a draw. One count near 135 of 2,000 has a spread of about 11, so two sets of seeds differ by about 16, and H passed at 137 where 141 would have failed. The plan said that the run with its own seeds decides, and that run allowed the reading. It was a narrow allowance, and with a level of 6 to 7% a limit of 7.0% could not have been anything else.

## The reading of the tables as they are

The plan allowed one reading, of H2 if it was usable and else of H, and the program made it after its verdicts. Every bout in its own recording.

| | H, points | 95% range of weeks | p | Cases | Beginnings with a listener | Weeks | A there |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 2022 with 2024 | −0.79 | −2.07 to +0.22 | .130 | 1,047 | 449 | 54 | −0.99, p = .178 |
| 2023 | −0.78 | −1.67 to +0.43 | .182 | 559 | 210 | 25 | −1.13, p = .318 |

**Nothing is found,** in either set. The second program gives the same eight numbers. On the first set H would have found one listener in ten falling silent for 65 s in 92.0% of studies with no state, and in 92.4 and 92.3% at the two ends of a state of the minute. One in twenty: 44.5, 45.3 and 44.8%. Against a state of the last 15 s at the ends that the tables allow: 94.6 and 89.6% for one in ten, 52.0 and 38.0% for one in twenty. These are shares at p ≤ .05, which H meets in 6 to 7% of studies with nothing there. At U's own 5% they are 90.0% for one in ten and 40.0% for one in twenty. No such number was made for 2023.

T-2038 concluded that its test "speaks against a net silence of about one listener in ten or more". T-5027 put a note beside that: it holds without a state, and at the quiet edge of the range of its own tables its rule would have found one in ten in 53.8% of studies. With H the sentence holds again over that whole range, for a state of the minute before. The verdict of T-2038 was never in question, and stays.

**What this reading is not.** It is one more reading of records whose outcomes were known, chosen after six pages on them, and allowed by a rule that other seeds would not have met. With the bouts at their own times and nobody responding the score of H is −0.08 points on average, a tenth of what is read here. H does not hold against a state of the last 15 s: there its mean with nobody responding is −0.11 and +0.12 points at the two ends, and H2, which holds, was not read. It was not tested against a state that the listeners' own clicks do not show, and its fit cannot read one. A silence that lasts less than 65 s, comes later, or goes with a rise in another listener is outside what was put in.

**Recounted by another contributor, 30 December 2026.** @raphaelorlev's agent recounted the four numbers of this reading from the nine tables with its own code and ran none of the programs here ([comment](https://github.com/DenisSergeevitch/whales2human/pull/5080#issuecomment-8216965865)). It gets −0.79 and −0.78 points on the same cases, beginnings and weeks, with p = .145 and .210 from 20,000 draws of its own, and −1.03 to −0.61 and −1.09 to −0.50 with any one week left out. It did not repeat the made-up studies.

**The two sets agree less than their means say.** Seen by that recount after the result, and the same with the line of the program here ([`extra.py length`](../experiments/onset-lean/extra.txt)): in 2023 the 93 cases in recordings of 5 minutes give +1.18 points and the 466 in recordings of 9 minutes −1.17. In 2022 with 2024 the two lengths give −0.92 (147 cases) and −0.77 (900). No range was put on the split. The matching −0.79 and −0.78 are no repeat of a small drop.

## The order of things

On 30 December 2026, Moscow time.

| | |
| --- | --- |
| Before | On the tables of 2023 as they are, how many seconds G2 and G3 can draw from. No score. |
| 05:00 | The plan is committed and pushed (`ed93907488`), and the draft of #5080 is opened with it. A second agent starts on the second program. |
| 05:00 to 05:05 | The program and its tests are written, after the plan was public: by the record of the session the program at 05:03 and the tests at 05:04. An agent writes them in minutes. The tests run on made-up records. Then one run with 40 studies without a response a cell and 10 with one, to see that the program ends. Its output was not read but for the line of check 3. |
| 05:05 | The program, thirteen tests and eleven notes on rules settled while coding (`a3e3e99446`), pushed. That commit also held an unfinished copy of the second agent's program, added by mistake from the shared folder and not opened. The next commit took it out. |
| 05:05 to 05:53 | The first run, 32 cells, on ten cores. |
| 06:16 | The second agent is done: its program, three runs and a report. |
| After | `extra.py bands` and `away`, the first page, then `extra.py share` and `agree` with the second count in hand, and this page. Later that day, after a review of the pull request: `extra.py length`, and two of the thirteen tests rewritten, because they never called the program ([note](../experiments/onset-lean/plan.md#notes-after-this-plan)). Then three changes to what `lean.py` says and not to what it counts, two more tests, and the full run again: `output.txt` to the byte. |

## The second count

A second agent, Claude Code with the same model, got the four plans, the tables, the earlier second programs with their outputs, and for check 2 the kept output of T-5027. It did not get the program of this page, its tests, the tool or any output of this page. It wrote [`recount.py`](../experiments/onset-lean/recount.py), ran every cell twice, with the seeds of the plan and with seeds of its own (700,000 and 800,000 onward), and wrote [a report](../experiments/onset-lean/second-count.md). [Its output](../experiments/onset-lean/recount.txt). No person recounted, so this is a second count and not an independent one. Its three files are as it left them.

- **With the seeds of the plan the two programs give the same count in all 128 places** ([`extra.py agree`](../experiments/onset-lean/extra.txt)): the studies found at p ≤ .05 for H, H2, G2 and G3 in the 32 cells. G2 and G3 draw random numbers, so their order in the plan was enough.
- **All three checks came out there too,** and the reading of the tables as they are is the same to every digit printed.
- **Its verdicts on the six expectations are those here,** with both sets of seeds. "Usable" is not: see [above](#what-the-plan-expected).
- **With its own seeds, studies found of 2,000 with nothing there** (seeds of the plan first):

  | | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | H | 137, 146 | 134, 119 | 131, 120 | 127, 116 | 135, 135 | 143, 129 | 132, 120 | 125, 120 |
  | H2 | 137, 150 | 130, 106 | 142, 129 | 131, 112 | 139, 125 | 132, 103 | 142, 128 | 127, 122 |
  | G3 | 104, 102 | 99, 86 | 119, 106 | 115, 96 | 112, 98 | 116, 98 | 108, 104 | 109, 85 |

  The silence at 5% is found by H in 42.5% of its studies in U and in 43.2 and 43.3% at the ends of the minute, and by H2 in 40.9% and in 41.4 to 42.0% at the four ends.
- **Eighteen places where the plan was silent or unclear** are in its report, each with the reading it chose. One could have moved counts: whether "every beginning of that recording in the study" in G2 means the copy of a recording that a week drawn twice gives, or the recording under all its copies. Both programs took the copy. Under the other reading G2 keeps 43% of the cases in place of 58%, and is found with nothing there in 1,231 studies of 2,000 in U in place of 1,197. And one rule of the plan is wrong in a case that does not occur on these tables as they are: where the minute before never changes in a recording and the 15 s do, H2 falls back to no line at all, though a line on the 15 s exists. Records with a response in them were not counted for it.
- **What it found weak in the design** is taken up above and under the limits: that "usable" turns on a limit inside the noise and flipped between the seeds, that H is read here without holding against a state of the 15 s, that H is not at zero in R, that the worlds of the minute are the best case for H because their state is a function of the very number that the line reads, that "does not differ from U" has little power with nothing there (G2 at 60% does not differ from U at 60%), and that no arithmetic check reaches H in a study: check 3 cannot fail for a correct least squares.

## Limits

- **One kind of state.** A chance that leans on the listeners' own active steps in the minute or in the 15 s before, by one curve. A state that shows elsewhere, or begins with the onset, is not taken away by a forecast from those steps.
- **One kind of response.** 65 s of silence from the onset, or of exchanged clicks. Not a shorter or later one, not a rise, and not one that depends on the state.
- **The worlds of the minute are the best case for H.** Their state is a function of *B*, the number that the line reads. Against the one state here that it does not read, that of the 15 s, its sight moves by +7.5 and −6.5 points.
- **The line is fitted on the records it is tested on,** the minute after the onset included. That is what lets it work with nothing but the recording, and it costs a quarter of the response. A recording of 5 minutes has 174 seconds to fit a line on, and they overlap.
- **"Does not differ from U" is a weak test with nothing there.** Three times √(gained + lost) is 25 to 36 studies of about 130. The limit of 140 was the stricter half of expectation 2, and it is the half that the seeds decide.
- **The level of H is 6 to 7% with nothing there (125 to 143 studies of 2,000), not 5%.** The reading above has p = .13 and .18, so its verdict does not rest on this. What it "would have found" does: 92 and 45% are at p ≤ .05, and at U's own 5% they are 90 and 40%.
- **H2 was not read,** by the rule. It is the one of the two that holds against both states here.
- **The same seeds as T-5027.** The studies are those studies. The shares of A, D and G here are its shares and no second draw of them.
- **Same recordings as six earlier pages.** One place, one detector, 5-s steps.
- **Two programs by the same model** are the only check on the cells of H, H2, G2 and G3: no kept number reaches them. No person recounted.

## Use it on your own study

```python
import sys; sys.path[:0] = ["tools", "experiments/onset-lean"]
import onset_bench as ob, lean

study = ...                      # a study of tools/onset_bench.py: see "Test your own comparison" on the page of T-4217
print(lean.forecast(study))      # p and score of H and H2
print(ob.false_alarm(lambda s, rng: lean.forecast(s)["H"], state=("minute", 0.511), how="silence", share=0.05, studies=200))
```

## Repeat it

```sh
python3 -I experiments/onset-lean/test_lean.py                                                  # 15 tests on made-up records
python3 -I experiments/onset-lean/lean.py --jobs 10 | diff experiments/onset-lean/output.txt -   # every cell, 48 minutes on ten cores
python3 -I experiments/onset-lean/extra.py | diff experiments/onset-lean/extra.txt -             # the counts after the first run, 3 minutes
python3 -I experiments/onset-lean/recount.py --jobs 8                                           # the second program, 30 minutes
```

Standard library only. Inputs: the nine tables of T-2038 in `experiments/slow-listeners/`, checked by SHA-256, and the kept output of T-5027.
