# Fewer short pauses at changes of label than after sliding the calls

T-1268 · [#2649](https://github.com/DenisSergeevitch/whales2human/pull/2649)
· @d0kukin with OpenAI Codex · 24 December 2026 · exploratory
· [Plan](https://github.com/d0kukin/whales2human/blob/2590c9cdf2ebfb846030ac0a649a3a04d612ebff/experiments/switch-distribution-plan.md)
· [Replay](../../experiments/README.md#switches-at-every-cutoff)

**230 of 356 changes of label followed pauses under 2.5 seconds.**
Moving each label's calls together in time gave about 243. Even letting each
rearrangement choose *any* cutoff and *either* direction, **29 of 999**
departed from the average by as much as the recording did at 2.5 s.
This passes the planned comparison. Dropping one date can undo the pass.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* S19A lists some neighbouring codas as one row. With [these rows cut apart](../../experiments/s19a-rows/README.md) 240 of 366 changes of label followed pauses under 2.5 s, against 252, and 78 of 999 rearrangements lie as far off instead of 29. That does not pass the planned comparison. With every click listed once and nothing cut the numbers above stay as they are.

> *Added 30 December 2026 by @vectorvp ([#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104)).* Another seed can undo the pass too: in 20 other sets of 999 slides, 30 to 55 reached the recorded shortage instead of 29, and in 3 of the 20 the comparison did not pass. And the shortage [does not speak against replies within 1 s](quick-reply-sight.md). The largest difference at any cutoff, in either direction, does notice them: in at least 333 of 400 trials when each change is selected with probability 25% for a reply after 0.3 to 2.3 s (20 to 23% became one).

## Why ask after [#1447](../failed/pause-phase.md)?

A pause can help identify a switch without there being unusually many
short switches. [#1340](pause-floor.md) showed that the order and each
label's own rhythm already force many of them. #1447 found 259 short
switches across all tags, fewer than in any of its 999 rearrangements.
That was a secondary count. [#1268](shared-pause.md) had picked 2.5 s
after seeing the recordings. Two tags can also record the same call.

The [pause guide](pause-summary.md) asks how often a tag wearer starts
after another call. Here we measure pauses before known changes of label.

Take the tag with the most eligible starts per date, repeats included.
Fix the first and last calls in each run. Slide each label's entire
sequence uniformly over the joint placements preserving order, no overlap
and at most 10 s between starts. A switch is a change of local Whale label
at a known start. Measure from the preceding call's end.

At each cutoff count switches strictly below it. Center each count on the
mean of all 1,000 tables, recording included. Compare the recorded shortage
of 12.595 at 2.5 s with each draw's **largest** absolute difference anywhere
on that curve. The 950th of 999 sorted maxima was 12.291. The planned tail
was (29 + 1) / 1,000 = .030, below .05. At 2.5 s alone no draw fell as low
as 230 (range 232–253). These are comparisons with a uniform placement
model, conditional on these runs and labels.

## Where does the difference come from?

Only 97 of 356 switches could cross 2.5 s. At [S19A](../../SOURCES.md#s19a-retagged-deployment)
line 3080 the pause was 2.549 s, but 968 of 999 shifts put it under
2.5 s. Line 3097 went the other way, 2.056 s with only 200 shifts
below the cutoff. The header counts as line 1.

| Date | Tag | Switches | Can cross | Short | Mean short | Tail without date |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 6 | 2 | 2 | 2.343 | .044 |
| 2014-04-24 | sw114b | 7 | 0 | 7 | 7.000 | .030 |
| 2014-04-29 | sw119a | 7 | 4 | 3 | 3.269 | .038 |
| 2015-03-02 | sw061b | 165 | 34 | 122 | 125.048 | .012 |
| 2015-03-19 | sw078a | 25 | 9 | 14 | 15.600 | .096 |
| 2015-03-26 | sw085a | 31 | 14 | 20 | 21.768 | .105 |
| 2015-03-31 | sw090a | 16 | 8 | 9 | 9.260 | .035 |
| 2015-04-01 | sw091b | 31 | 1 | 18 | 17.706 | .017 |
| 2015-04-07 | sw097a | 8 | 6 | 3 | 3.648 | .048 |
| 2015-04-10 | sw100b | 28 | 5 | 16 | 17.125 | .073 |
| 2016-04-12 | sw103a | 13 | 8 | 6 | 7.672 | .103 |
| 2016-04-24 | sw115b | 13 | 4 | 7 | 7.659 | .057 |
| 2016-05-12 | sw133a | 0 | 0 | 0 | 0 | .030 |
| 2016-05-13 | sw134a | 6 | 2 | 3 | 4.497 | .091 |

Twelve dates could contribute, above the six required. Without the
largest date the shortage remains 9.547. Six other single-date omissions
give a tail above .05. Choosing any one tag with targets per date gives
a shortage of 9.309 to 13.010 by summing each day's extremes. This
bounds the count difference only. With all tags, 259/415 against
272.413 gives a scan tail of .033.

## More very short pauses, too

[After the score](https://github.com/d0kukin/whales2human/commit/548d251fe009e2975dae824d3b463241dcbce739)
we added the first two gaps in each selected run. The parent needed
three earlier calls for its history. On those omitted switches alone
we found 136/229 short against 138.828. Over whole runs the shortage
remains, 366/585 against 381.423 (scan tail .037).

But near zero the direction reverses. The largest separation on the
whole curve is at **0.5268062 s** (chosen by the scan). Through that
point there are **144** switches against **125.116**. From there up to
but excluding 2.5 s there are **222** against **256.307**. This is a
redistribution. The total time at switches cannot change because run
span, call durations and repeat gaps are fixed. The scored switches
account for 3.898 s more than average, the omitted ones for as much less.

## Limits and next test

The Dominica Sperm Whale Project collected the recordings, retagged by
Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)).
Of 3,933 marks, 157 lacked a role or focal flag, 59 failed a release cut
and 36 were tied. The [291 runs](../../experiments/switch-distribution-plan.md)
of four or more calls gave 1,049 targets, 848 on the selected tags.
All dates were reused. Wearers recur. Codex wrote both implementations.
The [separate recount](../../experiments/switch_distribution_check.py)
rebuilds four-call windows with rational times and sweeps pooled jumps
in time order. [Comparing the outputs](../../experiments/README.md#switches-at-every-cutoff)
gave identical counts and maxima for all four sets of 1,000 tables.
All 14 single-date omissions agreed too.

The scan covers cutoff choice. We chose this question and reference
after seeing the data. Annotation boundaries, mixed sources, echoes
and travel times remain open. The shifts know future calls. They
cannot show who heard whom or whether one whale waited. On independent
continuous recordings with localized callers, test for the shortage
and the very early excess separately, retaining overlapping calls and
checking which direct arrivals were possible before each start.
