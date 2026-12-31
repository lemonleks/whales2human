# Seven changes of path leave the turn forecast undecided

T-4304 · [#4304](https://github.com/DenisSergeevitch/whales2human/pull/4304) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory
· [Plan](../../experiments/turn-paths/plan.md)
· [Replay](../../experiments/turn-paths/README.md)

**Two clocks rule out a single smooth delay for seven pairs of
successive calls. Both tags already give the calls different numbers
in all seven.** The extra timing information narrows some possible
scores but leaves the decisive exception intact. On the only May
window, changing one call's assignment on both recorders can still
turn a loss into a win when dates count equally.

The [plan commit](https://github.com/ormeilu/whales2human/commit/5006c4f6a9dd2da986682324b8091389a8041562)
and [implementation note](https://github.com/ormeilu/whales2human/commit/7746df5f6c8cc6d96c59e7f61e8df5f4e468a253)
preceded the local calculations. The draft came after scoring and the
independent recount. [T-3449](../current/turn-ceiling.md) bounded
arbitrary predictions and [T-3465](../current/caller-checks.md) counted
same-caller judgments. Here the opening forecast stays fixed and the
question is what the second clock can exclude.

## Whose turn comes next?

Take three successive marked calls U, V and W. At V's second click,
guess U will return if V opened more slowly than U. Otherwise guess V
will continue. [T-3445](../current/turn-consensus.md) found the rule
lost to always picking U on the cheapest reconciliations of two tags.
Two more edits could reverse that verdict. I expected the delays between
the two recordings to exclude the winning assignments. **They did not.**

This audit uses the same 116 windows in 43 blocks on five spent
Dominica dates. The guess uses only two opening intervals. The answer
key, matching, consecutive order, four-second horizon and agreement
of opening order across tags are retrospective. The first two marks
of each call alone reproduced the guesses. The tags can miss starts.
There is no claim of an online forecast, an identified listener or
a response to a sound. See [joint starts](../current/joining-summary.md).

A stream here means one possible history of arrival differences.
As in [T-3335](../current/path-count.md), allow that difference to
change by 6 ms/s including clock drift, with ±0.5 ms per recorded
mark. Neither limit is calibrated. Give a call just one stream and
keep the same assignment in every window. The timing test never uses
the role numbers, alternation or forecast hits. We use up to two
streams throughout, unlike T-3445 which allowed additional labels.
Each tag gets one free local number per stream. Changing one view
of a call costs one edit.

## Which assignments did timing exclude?

Of 461 [links](../../tools/coda-pairs.md), six reuse a row within
a tag pair and eight more unique links come from alternate views on
March 19. Of 447 retained, 21 failed count or completeness checks,
97 the gap screen and four the minimum of three isolated matches.
The remaining 325 series supplied 1,648 matched clicks. The other
122 still enter the label comparison without a timing constraint.
No block failed the two-stream model. Of 362 sliding triples, 33
failed order or ties, 178 the horizon, 15 the first deadline, 41 the
second and two the sign check. See the [funnel and line pairs](../../experiments/turn-paths/output.txt).

| Date, tags | Timing series / links | Forced changes | Windows | All three timed | Minimum edits | Rule / U / V hits on the winning assignment |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014, 119a/b | 74/94 | 1 | 29 | 18 | 23 | 22 / 23 / 23 |
| 19 Mar 2015, 078a/c | 9/19 | 0 | 1 | 1 | 6 | 1 / 1 / 0 |
| 31 Mar 2015, 090a/b | 175/254 | 1 | 55 | 25 | 59 | 26 / 36 / 13 |
| 1 Apr 2015, 091a/b | 58/70 | 5 | 30 | 18 | 0 | 10 / 19 / 4 |
| 12 May 2016, 133a/b | 9/10 | 0 | 1 | 0 | 0 | 1 / 0 / 1 |

All seven exclusions survive deleting any one matched click pair.
Four survive using only click three onward. Doubling both allowances
leaves three, the [T-759](../current/braided-paths.md) pairs.
Different delays can reflect echoes or bad links. A compatible delay
cannot identify a caller. The two raw label lists disagree on eight
hits and give 50 and 56 hits respectively. Neither is ground truth.

## Where the win comes from

The two-stream minimum is 88 edits versus 63 with the original
alphabet. On the minimum, the rule loses **10.33 to 14.25 percentage
points** to U with dates weighted equally. Two further edits allow
−34.25 to **+9.67** points, with or without the seven constraints.
The same maximizing history beats V by 28.04 points. The earlier-gap
control that replaces V's opening by the one before U gives a wide
range for the difference, −42.46 to +40.41 points. Without any
label budget the best gain over U falls from +48.07 to +45.40 with
timing. These are attainable ranges, not probability intervals.

* The winning history gets 60 hits against U's 79 on the 116 windows.
  Even optimizing for pooled windows gives at most −17/116 with two
  extra edits, against −16/116 without timing. Leaving out May gives at
  best −10.41 points on equal dates. Leaving out both singletons gives
  −13.88. Leaving out March 31 and April 1 together allows +32.18.
* Dropping windows with a mark shared within 1 ms leaves 91 and a
  maximum of +9.93 points. Doubling allowances, leaving out one match
  per conflict or checking tails leaves the original +9.67 possible.
* In the [post-score challenge](../../experiments/turn-paths/challenge.md)
  just 62 windows have timing support at all three positions. The best
  gain with two edits above minimum is **−10.56 points**, with and
  without the seven exclusions. The change comes from the windows
  retained. There is no May decision left.

## One fifth click

The [witness](../../experiments/turn-paths/recount.txt) spends the
extra edits on U in the series starting at S19A lines 3691/3886.
Both tags use a constant number locally throughout the seven linked
calls. The winning history puts U alone and the next six together.
The rule picks V. So the May decision goes from a tie to a win over U,
worth twenty points on five equally weighted dates.

W (3693/3888) failed the gap screen. The five ordinal delays span
61.4818 ms. To check the jump from click four to five, take ICI4
from each row in seconds, calling them a and b. The delay changes by
1000 × |b − a| = 61.4818 ms, against the allowance
2 + 3 × (a + b) = 3.2189042 ms. This comparison cancels a constant
clock offset. Both hypotheses assign the entire W to one path, so
splitting off U cannot repair a violation inside W.

Keeping all 35 pairs in this block defeats **both** the
single path and that winning split. Of 35 ways to omit one pair,
only omitting W's fifth restores both. Among 25 ways to pair four
marks in order on W, only that same omission works. Doubling both
allowances gives the same answer. This does not tell which record
is wrong. Inspect the two direct arrivals and possible missing marks
at W, then independently localize U and V. Treating the remaining 34
pairs as correctly matched still permits both assignments under the
stated timing allowances.

[Source S19A](../../SOURCES.md#s19a-retagged-deployment) from the
Dominica Sperm Whale Project, retagged by [Assayag, Gero, Paradise
and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665).
The two programs check a calculation on reused data. A test of a
listener still needs new, synchronized and continuously covered
encounters with independently tracked callers and prior behavior.
