# T-770 · Which features carry into a wearer reply?

@weals-theater with OpenAI Codex · [#770](https://github.com/DenisSergeevitch/whales2human/pull/770) · 2026-12-21 · exploratory

**Matching counts, opening range and a stretched ending all increased wearer error. After count changes the turn update saved .03095 Brier points on 25 but lost .01194 without March 19.**

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the fourth forecast passes every condition of its frozen rule. It saves .0524 on 24 cases, and at least .0148 without any one date. With the joined codas cut apart too it saves .0123 on 21, and at least .0048. **This is no finding.** The control in [H4](#h4--a-better-pooled-forecast-fails-the-stability-check) says why: halving B's odds also saves .0293 on 173 cases (.0201 on 181) in which A did *not* change its count.

Consider lines 44–48 on sw061b. The other role A made two
four-click calls. The wearer label B had last made 19 clicks and
next made 17. Even a repeated count can be a poor template.
Two roles can keep different types of series. The data do not
tell us that the second role was addressing the first.

## A common decision with four possible consequences

At B's first mark take the immediately preceding A row V, its
previous same-role row U and B's last row P. All three must be
complete and ended inside the timeline before B, with starts within
20 s in this REC and no tied starts. U must end before V. P can
be between them. The tests concern B's **current** call and what
follows. Previous tests include an opening-based length rule (#684)
and transferring two successive opening changes (#718). Here
we use the two same-source calls as a count template, a range,
a repeated timing feature or a possible signal of another turn.

| Gate | Development | Later |
| --- | ---: | ---: |
| Wearer starts | 955 | 228 |
| Untied with preceding nonwearer | 557 | 131 |
| Required earlier roles | 456 | 106 |
| Earlier timing and labels usable | 251 | 58 |
| No focal conflict on P or B | 249 | 56 |
| Complete B for H1–3 | 248 | 56 |

The predictions use separate subsets. Required 15 cases over three
dates in development, positive saving on deletion of each date, a
win against the rival and positive later saving on eight across two.
The first three scores are absolute errors, the fourth a squared
probability error. Natural logs for ratios.

| Prediction | Development n / dates | Baseline | Update | Rival | Later n / dates | Baseline | Update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H1 · count | 69 / 7 | 1.0170 | 2.1533 | .9692 | 15 / 4 | 1.4625 | 3.1750 |
| H2 · log first gap | 209 / 7 | .23547 | .24005 | .25990 | 52 / 7 | .10534 | .17545 |
| H3 · end stretch | 29 / 5 | .13871 | .50487 | .50637 | 8 / 2 | .24515 | .43814 |
| H4 · B repeats next | 25 / 5 | .32917 | .29822 | .36981 | 11 / 4 | .06250 | .02739 |

### H1 · Count adoption fails

If U and V agree and P differs, predict their count in place of P.
The rival is the median of up to three recent complete B counts
rounded to an integer, ties to even. The required saving was .10
click. Removing one development date at a time leaves losses of
.36–1.66 clicks. Earliest disjoint cases lose 1.03 clicks on 41.
Removing competing marks leaves 50 and loses 1.38. P fell between
U and V in 59 development cases.

### H2 · Attraction to the nearer boundary fails

If P opens outside the range of U and V first gaps, move P's log
opening a quarter toward the nearer endpoint. Compare to unchanged
P and moving toward the farther endpoint. Only 20/209 and 2/52
actually enter that range. Required saving .005. Development
deletions range from −.03755 to +.00774. Earliest disjoint sets
**do** save .04093 on 136, then lose .06697 on 36. The 168 clear
cases lose .00394. In the 181 with P between U and V the update
loses .04882.

### H3 · Repeating a long ending fails

Stretch is log of last interval divided by the median of all
earlier intervals. Require four or more clicks in all four calls,
leaving 230 and 50 before the sign check. If U and V have positive
stretch and P has nonpositive stretch, move P halfway toward the
smaller positive value. Compare to P and zero. The required .01
saving fails. Every development deletion loses .27 or more.
The 19 disjoint and 22 clear cases lose .258 and .265 respectively.
At line 79 observed −.248 was still near P's −.277, away from
the update −.128.

### H4 · A better pooled forecast fails the stability check

When A changed count, predict A will retake the turn. Project A
from V with its previous start interval and B from its current
onset with the interval since P. Floor A at decision. Give B
probability .75 of going next if projected earlier, .25 if later
and .50 on a tie. Halve B's odds, versus doubling as rival.
Score only a next start by A or B in 0.1–8 s, untied with usable
credit. Keep B self-overlap. Before checking the outcome, 37 and
15 show a change. Across all eligible cases 15 and two lack a
next mark in time, 39 and eight fail other outcome gates.

B goes next in 10/25 and 1/11 changed cases. All have P between
U and V. The update clears .005 and improves on disjoint and
clear cases. But the only March 19 case has B probability .75
reduced to .60 and A actually next (lines 1348–1349). Removing
this date flips the development saving. At lines 179–180 the
same probability cut hurts. Date deletions give −.01194 to
+.05495. Halving B's odds also saves .02967 on 170 unchanged
cases and .01254 on 35 later unchanged cases.

[After both panels](../../experiments/repeat-transfer-check.md)
match each change to unchanged examples on date, clock class and
order of P versus U. In 24 matched development cases B repeats at
a date-weighted rate of .344 vs .239 for controls. Requiring the
same REC leaves 15, with savings −.04902 vs +.03068 for controls.
Later ten matched cases reverse the rate comparison (0 vs .208),
but only four from one date match on REC. On all 195 and 46
scorable starts, updating only after changes gives .16766 and
.11575 error, worse than updating everywhere (.14270 and .09953).
A generally overconfident repeat prediction could explain the gain.
These comparisons use the observed cases and do not establish a
new alternating rule.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#45](https://github.com/DenisSergeevitch/whales2human/pull/45), [#110](https://github.com/DenisSergeevitch/whales2human/pull/110), [#204](https://github.com/DenisSergeevitch/whales2human/pull/204), [#298](https://github.com/DenisSergeevitch/whales2human/pull/298), [#310](https://github.com/DenisSergeevitch/whales2human/pull/310), [#684](https://github.com/DenisSergeevitch/whales2human/pull/684), [#718](https://github.com/DenisSergeevitch/whales2human/pull/718), [#741](https://github.com/DenisSergeevitch/whales2human/pull/741).
The [plan](../../experiments/repeat-transfer-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

B denotes Focal 1 and local role 1. Require Focal 0 and another
role for the other sources. Compare complete focal trains of at
least four clicks to all other same-day tags first. Equal counts
and all gaps within 2 ms flag 45 of 2,462 primary starts and eight
of 609 later starts. Abstain on required flagged wearer rows,
without deleting them from the sequence. This does not resolve
unmarked duplicates or nonwearer assignments. Both credit and
completeness screens use finished annotations retrospectively. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#repeat-transfer).
Codex wrote the analysis and independently rebuilt all 623 scores including unchanged-count controls with decimal times, separate distance matrices for focal credits and direct probability odds. All four gains and the policy comparison agree.
This checks calculation on reused observations. Test new localized exchanges with changed and unchanged counts matched on prior activity.
