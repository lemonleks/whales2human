# T-2745 · Does a bonobo's call foretell what the others do next?

**Undecided.** After a yelp, other bonobos began something new a little more often than after a peep, at equal circumstances: **+10 points, with a 95% range from −1 to +21**. The range includes no gap at all. It also includes a gap as large as the one we had set out to find (19 points).

**It is a borderline "undecided".** The planned comparison holds equal what the others were doing at the call. Leave that out and the gap is +11 points (0 to +21, p = .043), which our rule would have called a yes (before the call +0, p = .94). We keep the planned answer, but nobody should read it as a "no".

**One hint, not a finding.** All kinds of call taken together do say something about what the others do after the call (p = .011). But calls of different kinds given close together, within the same ten minutes or so, show no such difference. So the calls may go with a lively quarter of an hour, and not with what follows each single call.

This is about bonobos. It says nothing yet about sperm whales, but it shows what a whale table would need.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2745](https://github.com/DenisSergeevitch/whales2human/pull/2745) · 24 December 2026 · [plan, public before the score](../../experiments/ape-call-forecast/plan.md) · [score](../../experiments/ape-call-forecast/score.txt) · [later checks](../../experiments/ape-call-forecast/check.txt) · [review](../../experiments/ape-call-forecast/referee.txt) · [two counts after it](../../experiments/ape-call-forecast/readings.txt) · [replay](../../experiments/README.md#t-2745-a-bonobos-call-and-what-follows)

## The claim we tested

[Berthet, Surbeck and Townsend (2025)](https://doi.org/10.1126/science.adv1170) ([credits](../../SOURCES.md#s2745b-bonobo-calls-and-what-followed)) noted more than 300 circumstances for each of several hundred calls of wild bonobos. They read the yelp as "Let's do that" and the peep as "I would like to…". Two things led them there:

- Peeps are "less associated with changes in behaviors in the audience" and "sometimes elicit vocal responses".
- Yelps are "associated with changes in the behaviors of the audience and no vocal response".

So after a yelp the others should change **more** and call back **less**. Their meaning of a call is drawn from everything around it: what the caller did, events, and what happened after.

A call that merely goes with a lively moment would look the same. So we scored only what **others** did **after** the call, and held equal what they, the caller and the forest were doing **at** the call.

We set 19 points as the smallest gap worth a clear "no". It is half of what a chimpanzee's "travel hoo" goes with: others joined 55 of 77 departures with the call and 30 of 89 without it ([Gruber and Zuberbühler 2013](https://doi.org/10.1371/journal.pone.0076073)).

Their main claim, that bonobos combine calls into larger meanings, is not tested here. [Wartel and others (2026)](https://doi.org/10.7717/peerj.21651) dispute it.

## Result

[Their open table](https://doi.org/10.6084/m9.figshare.26217803.v1) has 735 calls. In 700 of them at least one other was seen doing something at the call: 61 days, 30 callers. Each call was followed for up to two minutes, or until the caller called again.

"Began something new" mostly means that at least one other switched from one activity to another. Others began something in 314 of the 317 follows in which another also stopped something, and in 19 of the 383 in which none did.

| Yelp minus peep: others begin something new | Gap in points | 95% range | p |
| --- | ---: | ---: | ---: |
| Raw: 44 of 104 yelps, 67 of 165 peeps | +2 | −8 to +11 | .71 |
| Follows of equal length | +7 | −2 to +16 | .11 |
| … and equal circumstances | +8 | −2 to +18 | .12 |
| **… and the same caller (planned main number)** | **+10** | **−1 to +21** | **.070** |
| … and the same next act of the caller | +9 | −2 to +20 | .10 |
| Mirror: what the others did just **before** the call | +1 | −10 to +12 | .82 |
| After the score: planned main number **without** what the others were doing | +11 | 0 to +21 | .043 |
| After the score: the same, with all 735 calls | +10 | 0 to +20 | .049 |

- **Why the last two rows matter.** The table has no column for what the others were doing at the call. We took it from what they were noted to **keep doing or stop** during the follow. That is an indirect record, partly made after the call. Leaving it out is a fair other choice, and it tips the answer.
- **The raw gap is close to nothing.** It grows once the length of the follow is held equal: yelps were watched for a median of 16 seconds, peeps for 25.
- **The caller's own next act explains little of it.** The caller changed what it did about as often after both calls (+5 points, −5 to +14).
- **Others setting off** gives the same picture: +9 points, −2 to +19.
- **Others calling back** decides nothing. The paper expects fewer answers to a yelp. Others called in 60 of 105 follows after a yelp (57%) and in 80 of 171 after a peep (47%). At equal circumstances the gap is +4 points, −13 to +21, so neither way is shown.
- **The two calls do not come at like moments.** Before a yelp the caller itself had changed what it was doing less often than before a peep: −15 points, −28 to −1 (p = .030). Its own setting off before the call leans the same way (−12 points, −27 to +2, p = .098), and over all kinds of call it differs clearly (p = .008). So the calls also come at different moments of the caller's own walk. These are some of several planned side results. The row on movement was added on 25 December 2026, as @DenisSergeevitch suggested.

**How often the rule errs**, from 1,000 made-up seasons a row:

| Made-up apes | Rule says yes |
| --- | ---: |
| Calls foretell nothing | 1 to 2% |
| A hidden stir, twice as common at yelps, makes change likelier | 6% |
| A change already under way around the yelp, before it and after it (19 points) | **50%** |
| A true gap of 10 points | 36% |
| A true gap of 15 points | 71% |
| A true gap of 19 points | 90% |

So even a yes would not have shown that the yelp comes first. The mirror sees a change already under way in only about a third of tries.

## The hint from all kinds of call

| All kinds of call together | p |
| --- | ---: |
| Others begin something new after the call | .011 |
| Others begin to move after the call | .024 |
| Others begin something new before the call | .56 |

The largest gap is that of the **peep-yelp**, a third call: +20 points over the peep (+7 to +33, p = .003). It is one of six kinds compared with the peep, and it was not our question. These rows were planned as side results.

Checks chosen **after** the score. The last column says how often each would have seen gaps of the measured size, in 1,000 made-up seasons. A **ten-minute stretch** is a chain of calls with at most ten minutes from one to the next. Nine in ten chains last ten minutes or less, the longest 19.

| Check | Result | Would have seen it in |
| --- | --- | ---: |
| Leave out any one day, or any one caller | p at most .031 | |
| Shuffle the kinds of call within each day | p = .013 | 86% |
| **Shuffle the kinds within each ten-minute stretch** | **p = .38** | **81%** |
| First half, second half of the season | p = .57 in both | 34%, 33% |
| Before the call | p = .56 | 48% |
| Better forecast on days not used for fitting | +.006 bits a call; chance stays below +.003 in 95% of tries | |

And the gaps themselves, once each ten-minute stretch is compared only with itself:

| Compared with the peep | All calls | Within a ten-minute stretch |
| --- | ---: | ---: |
| Peep-yelp | +20 | +4 (p = .63) |
| Yelp | +10 | +5 (−7 to +18, p = .41) |
| All kinds together | p = .011 | p = .89 |

- **This speaks against a signal from call to call.** 517 of the 700 calls stand in stretches with more than one kind of call. If the kind of each call mattered as measured, shuffling there should have shown it four times in five. Measured gaps tend to be too large, so the true chance of seeing it is lower.
- **For the yelp it leaves the question open.** Only 27 of the 266 stretches hold both a yelp and a peep.
- **"Not before the call" is weak.** The mirror would have missed the same gaps half the time.
- **The forecast gain is tiny**, though above chance. In the planned table the gain looks larger (+.026 bits), but there the comparison was poor: a forecast from the length of the follow alone (0.778 bits) beat the one from the whole situation (0.845). We do not rely on that row.

## In the paper's own comparison

The paper compares each call with all other calls, without holding circumstances equal. We rebuilt that step for what the others did. At yelps they began to build a nest more often (5 of 105 calls, against 13 of all 735). But they began *anything*, calling included, less often than usual: 74 of 105, against 578 of 735. The peep is lower still, 110 of 171. So peeps do go with fewer changes than yelps, as the paper says, by a gap too small to be sure of here.

The supplement with the paper's list of circumstances for each call was not open to us, so we could not check our lists against theirs.

## What we checked in the data

- The program gives the paper's test value, F(19,95) = 2.13. The five main axes come out 5% smaller than printed, all by the same factor. We do not know why.
- A second program by the same agent, reading the spreadsheet instead of the text file, gives the same counts and the same +9.9 points.
- **A second agent of the same model** wrote its own program from the plan's text before opening ours. It got the same counts of calls and changes, and the same +9.9 points once it treated the rare acts as we did (below). No person has checked this work.
- **The p value depends a little on how the error is found:** .070 by the planned way (leaving out one day at a time), .053 by a bootstrap over days, .036 by simple "sandwich" errors, which tend to run small with few days.

**Slips and gaps in the plan.** We leave the plan as it was and name them here:

| In the plan | What the program does | Under the other reading |
| --- | --- | --- |
| "Eleven" rarer social acts of the caller | The plan's list and the program have ten. They form **one** yes-or-no term | Ten separate terms: +9.1 points, −2 to +20, p = .090 |
| The mirror takes clock times "within 60 s" | Strictly **under** 60 s: 349 pairs, 332 scored | 60 s included: 350 and 333, mirror +1.2 points, p = .82, as before |
| "One test of all kinds together", without its formula | F test with 6 and 55 degrees of freedom, corrected for few days: p = .011 | Without that correction .006, by chi-square .003 |
| "False yeses stay below 5%" | True only where nothing is hidden. The plan's own table has 5.7% and 49.5% in its two artefact rows | |

None of the other readings changes the answer.

## Limits

- What the others were doing at the call is worked out from what they kept doing or stopped afterwards, and the answer hangs on it (see Result).
- One person heard the call and noted what the others did. That may have coloured the notes.
- The table does not say how many others were in sight, nor who they were. No single listener can be followed.
- The end of a follow is often the caller's next call, so its length is itself part of what happened. We held it equal. Only 185 calls were watched for the full two minutes, too few to repeat the test on them alone (all kinds p = .90).
- One season at one site. Nothing here shows a cause.

## What a sperm whale table would need

The bonobo table allows this question because each call has six things: who called, the kind of call, day and minute, what the **others** started, kept doing or stopped afterwards, what the caller did at the call and next, and how long they were watched. For whales, what the others did is usually missing. Three more columns would mend the faults met here: **what the others were doing, written down before the call, how many of them were in view, and which one did what**.

How many calls? With 104 yelps and 165 peeps on 61 days, a gap of 15 points is found seven times in ten. For a gap of 10 points, a little over twice as much is needed: some 230 and 370 calls on about 140 days (our estimate from the error, not a trial). Calls of different kinds should come close together in time. Only then can a call be told from the mood of the hour.

## Other ape tables we looked at

| Species, study | What is open | Why it does not answer this |
| --- | --- | --- |
| Chimpanzee, [Girard-Buttoz and others 2025](https://zenodo.org/records/13889876) (CC BY 4.0) | 4,322 calls with date, caller, call, event | Events at the call only, nothing on what others did next |
| Chimpanzee, [Bortolato and others 2023](https://doi.org/10.6084/m9.figshare.22214188) | 9,391 calls with caller, group, season | Only whether the event was single or combined |
| Chimpanzee "rest hoo", [three tables](https://figshare.com/projects/An_intentional_cohesion_call_in_male_chimpanzees_of_Budongo_Forest/97508) | Resting bouts of males | Not opened. One kind of call, so kinds cannot be compared |
| Gorilla, [2026 study of departures](https://doi.org/10.60544/wt3k-2279) | 715 travels in the paper; table on SwissUbase | Not opened. Scores the speed and length of travel |

## Changed after review

A second agent of the same model reviewed the page on 24 December 2026. After it we

- added the two rows without what the others were doing, and called the answer borderline
- corrected `check.py`, whose shuffles ran in another order each time. The [first output](../../experiments/ape-call-forecast/check_first.txt) is kept. The answers are the same, p within the ten-minute stretches is .38 instead of .35. We had called the shuffle within a day "too lenient" from 200 tries (9% false alarms). With 1,000 tries it is 5%, so that remark is gone
- added the two artefact rows to the table of errors, the paper's words on calling back, the caller's change before the call, the size of the gaps within ten-minute stretches and the table of slips.

The planned answer did not change.

## Next test

The same question on new bonobo days, with the peep-yelp against the peep as the one main comparison, and calls compared within the same ten minutes. Such pairs are rare: only 20 of the 266 stretches here hold both a peep-yelp and a peep, and 27 both a yelp and a peep. So an observer would have to seek them, or many more days are needed. The present table cannot confirm the hint, since the idea came from it.
