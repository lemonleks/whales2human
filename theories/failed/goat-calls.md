# T-2741 · In the two minutes after a goat calls, its herd comes no nearer than at like moments without a call (0 m extra, about -7 to +7; planned limit 10 m)

**A goat calls, and some minutes later the herd is closer together. Did the call do it?** We cannot ask this of sperm whales yet, because the tables are too small. So we asked it of goats, where every caller and every companion wore a collar.

- **No extra coming was seen.** In the two minutes after a call the herd walked 9.9 m further *away* from the caller. At like moments without a call it walks 10.0 m away. Difference **0.0 m**. The planned answer is **no**, which speaks against a quick pull of 10 m.
- **The calls did not make the herd stand still.** Had every one done so, the difference would have been about 9 m. A herd that only slows a little is not excluded.
- **A pull of 5 m is not ruled out**, one of 2.5 m would easily hide. The scatter of the real calls gives a range of about -7 to +7 m.
- **One thing could hide a real pull.** If goats call just when they see the herd about to leave, a call that works can look like a call that does nothing. We cannot exclude that.
- **This does not test what the authors of the recordings reported.** By their numbers the herd's walk first differs clearly from that at the call about four minutes later, and the herd comes back after 13 to 16. Our window ends at two minutes, and our later rows are too wide to say anything.

This is a check of a method. **No whale was scored, and nothing here shows anything about sperm whales.**

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2741](https://github.com/DenisSergeevitch/whales2human/pull/2741) · 24 December 2026 · follows [T-2629](voice-or-mover.md) and [T-2406](../current/meerkat-control.md) · [plan, public before the score](../../experiments/goat-calls/plan.md) · [output](../../experiments/goat-calls/output.txt) · [made-up trials](../../experiments/goat-calls/made-up.txt) · [later checks](../../experiments/goat-calls/posthoc.txt) · [trials asked for in review](../../experiments/goat-calls/review_trials.txt) · [replay](../../experiments/README.md#goat-calls)

## What we did

[O'Bryan and colleagues (2019)](../../SOURCES.md#s2741g-goat-calls-and-positions) followed a herd of 16 goats in Namibia. Collars gave the place of each goat every second and recorded its voice. Calls were more likely when the herd was spread out. On average it walked away from the caller before the call and came back later. The authors suggest that calls help the herd to close up.

They compared calls with random moments. But a herd at its widest can only get narrower, call or no call. So we took each first call after two minutes of silence and looked for the ten most similar **silent moments of the same goat on the same day**: as far from the herd, with the herd walking the same way. Then we measured how many metres the companions came towards the caller's place in the next two minutes. We took two minutes from our earlier tests on whales and meerkats, not from the goat paper.

To learn what "no link" looks like, we made up 1,000 sets of calls on the real tracks. They fall at the kind of moment when goats do call, but nobody can hear them.

We had read the paper, so we knew how the herd moves after calls on average. We had not seen the matched moments.

**Not the first comparison of this kind.** A [preprint on alpacas](../../SOURCES.md#s2741g-goat-calls-and-positions) (Ariza-Echeverri and colleagues, October 2026, not yet reviewed) also matched calls with silent moments: same collar, within an hour, like distance to the group and like speed. It found the *opposite*: after a hum, caller and group drew closer than after the matched moments. Its main window was one minute. About 15 of 50 animals wore a collar, the caller was not always certain, and it measured the distance between caller and group, which also shrinks when the caller walks. We measured only the herd's walk.

## Result

| Metres towards the caller, beyond like silent moments | Calls | Seen | Without a link (middle 95%) | p |
| --- | ---: | ---: | --- | ---: |
| **After the call, 2 minutes (planned)** | 45 | **0.0** | 0.5 (-4.2 to 5.4) | .56 |
| Without 16 September, the date with most calls | 35 | 1.0 | 0.4 (-5.5 to 6.4) | .43 |
| In the 2 minutes before the call | 38 | -4.0 | -0.9 (-5.2 to 3.3) | .92 |
| After 1 minute | 45 | -0.5 | 0.1 (-2.2 to 2.4) | .66 |
| After 3 minutes | 44 | 0.6 | 0.8 (-6.7 to 8.8) | .53 |
| After 4 minutes | 42 | 0.3 | 1.3 (-8.7 to 11.3) | .58 |
| After 5 minutes | 42 | 5.4 | 1.4 (-10.4 to 13.3) | .26 |
| State not matched | 45 | -13.3 | -5.9 (-14.5 to 2.9) | .95 |

p is the share of made-up studies that show at least as much. The planned "yes" needed p ≤ .05, more than before the call, and the same without the heaviest date. None of the three was met. "No" needed the top of the planned range (-5.3 to +4.2 m) to stay under 10 m.

**The planned range is too narrow.** It comes from made-up calls, and those are calmer than the real ones: one call differs from the expected walk by 17 m there and by **24 m** in the real calls. Real callers were further from the herd (49 m on average against 37). The real calls give **-7.2 to 7.3 m**, and the nine dates -7.1 to 7.2 m. That is still under 10 m, so the "no" stands.

**Matching the state matters.** Without it the calls seem to drive the herd 13 m away. Made-up calls that nobody hears show 6 m of that, so much of it is the moment and not the call.

Of 60 first calls, 15 could not be used: the caller had no known place, stood within 5 m of the herd's middle, or fewer than 8 companions had a known place from 5 minutes before to 2 minutes after. Of the 45 callers, 23 were within 30 m of the herd's middle. So about half were not left behind.

| Date in September 2015 | Calls | Came, m | Expected, m |
| --- | ---: | ---: | ---: |
| 10 | 5 | -19.4 | -29.0 |
| 11 | 9 | -10.2 | -14.2 |
| 12 | 1 | 43.7 | 12.1 |
| 13 | 3 | -13.6 | -15.4 |
| 14 | 3 | -30.8 | -52.9 |
| 15 | 6 | -2.5 | 11.0 |
| 16 | 10 | -0.3 | 2.9 |
| 17 | 6 | -6.7 | -2.5 |
| 18 | 2 | -55.1 | -31.2 |

**The measure we had used on meerkats sees nothing sure either.** [T-2629](voice-or-mover.md) asks whether a companion that stands still 5 to 50 m away comes 10 m nearer. Here the ratio is 1.09, against 0.94 without a link (0.66 to 1.28), p .20. With only the walk before the call matched it is 1.19, p .08. A link of 1.5 times would be missed in about a quarter of studies, so this row could not have said no by itself.

## How far can the "no" be trusted?

**Pulls of a fixed size.** Made-up studies in which half of the calls work, twice as strongly.

| The herd is pulled by, on average | The rule says yes | says no | Shows as little as we saw, by the scatter of the real calls (of the dates) |
| ---: | ---: | ---: | ---: |
| nothing | 2% | 97% | |
| 2.5 m | 10% | 87% | 25% (21%) |
| 5 m | 38% | 55% | 8% (6%) |
| 7.5 m | 70% | 19% | 1.5% (1%) |
| 10 m | 90.5% | 3% | 0.2% (0.1%) |

The last column was added after the score. With the calmer made-up calls it had read 13%, 2%, 0% and 0%.

**A call that stops the herd.** Our limit of 10 m came from the mean walk before a call, 10.6 m away. But the middle value is only 2.4 m: a few calls carry the mean. So @DenisSergeevitch asked us to plant the stop itself. Here the companions stand still from the call until two minutes after the bout. Of the calls, 11% are missed by the detector, and clocks are wrong by as much as the authors found. 300 studies a row, added after the score.

| How far the caller's state decides when it calls | Bouts that stop the herd | Metres gained | The rule says yes | says no |
| --- | --- | ---: | ---: | ---: |
| as in the plan | half | 1.4 | 16% | 82% |
| as in the plan | all | 2.9 | 27% | **68%** |
| 1.5 times as strongly | half | 3.9 | 36% | 59% |
| 1.5 times as strongly | all | 7.8 | 67% | 25% |
| twice as strongly | half | 5.5 | 68% | 28% |
| twice as strongly | all | 10.8 | 91% | 6% |

At the plan's made-up moments the herd is hardly leaving, so there is little to stop. **The rule's "no" alone does not show that calls fail to stop a herd.** The real callers' distances lie between the last two pairs of rows (45 m and 52 m, real 49 m).

**The real calls answer it directly.** At those 45 moments the herd was expected to walk 10.0 m away. Had every bout stopped it, we would have seen 9.3 m extra (8.8 to 9.8), and 4.4 m (-0.2 to 9.5) had half of them. We saw 0.0. For each metre of walk we expected, the herd really walked **0.82 m**. Made-up calls that nobody hears show 0.8 to 0.9. If half of the bouts stop the herd it is about 0.45, and as high as 0.82 in about 1 study of 100. If all do, it is 0.06.

Calls with a long expected walk weigh most in this number: three calls hold 43% of the weight. So we left calls out, as @DenisSergeevitch asked. Without any one call it is 0.75 to 0.94, without any one date 0.75 to 0.95, and without the 3, 5 or 10 heaviest calls 1.06, 1.00 and 0.97 ([output](../../experiments/goat-calls/slope.txt)). Drawing the calls again gives a range of 0.54 to 1.26. So "every call stops the herd" is out, and "half of them do" fits poorly. A herd that only slows is not excluded.

**The rule has a hole, and it works both ways.** We also made up callers that know better than we do what the herd is about to do.

- If they call when it is about to *come*, the rule says yes in 7% to 98% of studies although nobody listens. So a "yes" would only have meant that calls foretell the herd's move.
- If they call when it is about to *leave*, a real pull is hidden:

| How much likelier a call is before each extra 10 m of walking away | No planted pull: says no | 5 m pull: says no | 10 m pull: says no |
| --- | ---: | ---: | ---: |
| not at all | 98.5% | 52% | 6.5% |
| 1.1 times | 99.5% | 75% | 16% |
| 1.2 times | 100% | 92% | 38% |
| 1.35 times | 100% | 98% | 61% |

In the last row a real 5 m pull shows as -0.2 m, just what we saw. So a pull of 10 m is ruled out only **if goats know no more about the herd's next move than our eleven numbers do**. 200 studies a cell, added in review ([output](../../experiments/goat-calls/check2_madeup.txt)).

## We tried to break it

Chosen after the score, 300 made-up studies a row.

- **Other settings.** 5, 20 or 40 silent moments instead of 10, and other weights: -0.8 to 0.6 m.
- **Clocks.** Sound and position could differ by some seconds. Moving all calls by 15 or 30 s either way gives -1.5 to -0.1 m.
- **Left-over effect of earlier calls.** With silent moments that had no call for 10 minutes: -0.8 m.
- **Any one date left out:** -1.5 to 2.1 m.
- **The paper's own measure, the widest goat.** After 2, 5 and 10 minutes the herd is no narrower than expected (p .92, .63, .37). After 15 minutes it is 13.6 m narrower, against 4.2 m without a link (-10.3 to 19.2), p .11. Caller and herd are 12.1 m nearer after 15 minutes, p .06. This leans the way the authors say, but we looked at eight such rows and none passes.
- **Near and far callers differ, at one limit.** Callers within 30 m of the middle: +5.9 m. Callers further away: -6.1 m. Both signs fit the paper, where the herd goes on leaving far callers until 135 s after the call. The gap is rare without a link (1 in 77). But with the limit at 20 m it is gone, and at 40 and 50 m it is about half. We read nothing into it.
- **One odd row.** With time run backwards the score is -5.1 m, below what no link gives (-3.3 to 7.1). If calls marked the widest moment, it should be high. We have no explanation, and it is one of fifteen planned rows.

## What follows for whales

**Measure how far the companion moved, not only whether it left.** Compare with moments when the same whales were as far apart and moving the same way.

**How many calls?** A rough sum from goats, not a promise. In the plan's trials 45 first calls on 9 dates found a pull of 0.6 times the usual scatter in 9 of 10 studies. The number needed grows with the square, so a pull of a third of the scatter takes about **140 first calls**, and one of a sixth about 570, on ten dates or more. With two tags there is only one companion to watch, and one goat scatters more than the herd's mean (34 m against 24). In goats a 10 m pull on one companion would take about 180 calls. Nobody has measured the scatter of a whale's companion this way.

**For a yes-or-no act, such as a dive, use the figure of T-2629**: about 120 expected acts for a link of 2 times, or about 3,800 first codas. An earlier version of this page said 1,500 for a link of 1.5 times. We withdraw that. In goats about 52 expected acts did notice 1.5 times in 75% of made-up studies, also when each call acts from its own moment on, as @DenisSergeevitch asked. But a third of standing goats come nearer anyway, while a whale dives at 3.2% of moments, and T-2629 asked for more than one p value. The goat number cannot be carried over.

## Limits

- One herd of 16 mothers, 9 dates, one place. Goats are not whales.
- The first two minutes only. The table holds 20 minutes around each bout of calling, too little for slow answers.
- The authors' detector found 88.7% of known calls, and some recorders failed. Some "silent" moments may hold a call, which pulls the result towards zero. In the trial with a stopped herd this made little difference.
- The made-up calls follow four numbers of the state and each goat's habit. They are calmer than the real calls, even when the state counts twice (19 m of scatter against 24).
- A goat that knows what the herd will do next can make a working call look useless, or a useless one look as if it worked.
- We do not test the authors' claim. We asked for a faster answer than the one they report.

## Checks

A [second program](../../experiments/goat-calls/check.py), written from the plan before the score and sharing no code, finds the same 45 calls, 9.92 m walked away, 9.96 expected and 0.04 extra ([output](../../experiments/goat-calls/check.txt)). It is by the same agent.

**Review by a second agent of the same model.** It wrote its own program from the plan's text before opening ours: 45 calls, 9.92 m away, 9.93 expected, 0.01 extra, and -0.83 to -0.02 m under other readings of the plan ([program](../../experiments/goat-calls/check2.py), [output](../../experiments/goat-calls/check2.txt)). It also found the calmer made-up calls and the hole that hides a pull ([program](../../experiments/goat-calls/check2_madeup.py)). The eight output files of the study and the first review were made again afterwards and are the same to the letter. @DenisSergeevitch reviewed the draft twice and got the same mean from the table of dates, but not yet from the collar file. No person has recomputed the score.

**Corrected after these reviews, 24 December 2026.** The planned answer and all scored numbers are unchanged. The [first version](https://github.com/NikitaZhidkov/whales2human/blob/808ea162f/theories/failed/goat-calls.md) had a title that spoke of cause and gave no size. It said that 5 m fits poorly, that the rule's hole does not matter for a "no", and that our far callers contradict the paper. It did not say when the paper's change begins, and did not name the alpaca study. A second version said that the 0.82 m does not rest on a few calls, without testing it.

In the output, the row without the heaviest date prints 45 calls. It uses 35.

Data: Lisa R. O'Bryan, Nicole Abaid, Shinnosuke Nakayama, Tanujit Dey, Andrew J. King, Guy Cowlishaw, Daniel I. Rubenstein and Simon Garnier, "Contact Calls Facilitate Group Contraction in Free-Ranging Goats (*Capra aegagrus hircus*)", *Frontiers in Ecology and Evolution* 7: 73 (2019), CC BY 4.0, [S2741G](../../SOURCES.md#s2741g-goat-calls-and-positions).
