# A slower opening lost to choosing the earlier position

T-3445 · [#3445](https://github.com/DenisSergeevitch/whales2human/pull/3445)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**One simple forecast beat the opening rule under every cheapest
way to reconcile the two recorders.** Of two consecutive series
U then V, always choosing U for the next start scored **19 to 32
more hits in 116 windows**. Choosing V every time scored 7 to 23
fewer. Which simple comparison we chose would have changed the answer.

[Plan](../../experiments/turn-consensus/plan.md) ·
[Inputs and reproduction](../../experiments/turn-consensus/README.md)
· [Independent enumeration](../../experiments/turn-consensus/audit.md)

## The comparison

Suppose we know the first two clicks of each series. If V opened
more slowly than U, we chose U for the next marked start W.
Otherwise we chose V. The idea was that a slower opening might
leave more room for a return. A hit requires the chosen position
to have the same local label as W. U and V can themselves carry
the same label. If W has a third label both guesses miss.

The windows are **retrospectively matched** on two tags. On both
views U must have started within seven seconds before V and W
within four seconds after V. Both second clicks must beat the
following onset. We keep the same order, consecutive rows and
the same nonzero direction of the gap difference on both views.
The correspondence, answer keys and short horizon use later
information. This cannot measure online performance.

Of 461 proposed [#3074 links](https://github.com/DenisSergeevitch/whales2human/pull/3074)
from @lemonleks, 447 enter 43 blocks of [S19A](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project and Assayag et al. Align the
two label sets within each block, without joining two different
numbers on the same side. Pay one change for each view disagreeing
with a chosen common label. At least **63 changes** are needed,
including positions outside the windows. This measures inconsistency
under the matching convention. Missing calls and uncertain links
could also produce it.

## Which result survives every cheapest history?

| Date | Windows | Edits | Return after a switch | Three different labels | Gain over better rival, percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 29 | 3 | 5–8 | 0–1 | −13.79 to −3.45 |
| 19 Mar 2015 | 1 | 5 | 0–1 | 0 | −100 to 0 |
| 31 Mar 2015 | 55 | 55 | 24–37 | 0–7 | −34.55 to −16.36 |
| 1 Apr 2015 | 30 | 0 | 17 | 0 | −30.00 |
| 12 May 2016 | 1 | 0 | 0 | 0 | 0 |
| Pooled | 116 | 63 | 46–63 | 0–8 | −27.59 to −16.38 |

A return means U=W and U differs from V. Bounds in different
columns need not be attained together. The main score weights dates
equally and chooses the better rival on the total. The rule lost
**9.96 to 15.67 percentage points**. The planned target was a gain
of five. No single date deletion rescues the rule, even optimistically.
The same holds with an extra 0.2 or 0.5 s delay, either opening
view alone, no overlapping triples, separate wearer labels, either
other March 19 pair, or dropping either disputed March 31 excerpt.
Only 11 of 20 rotations had a strictly lower guaranteed score.
Reversing the rule permits a positive equal-date gain on some
repairs but still loses when pooled.
[All scores](../../experiments/turn-consensus/field.txt).

## Three windows can each show a third number but cannot all do so

On 31 March the [two readings](https://github.com/DenisSergeevitch/whales2human/pull/3264)
of a marked series can disagree. On left lines 2087 through 2091,
under the cheapest map, the five successive choices are A/B,
A/C, A/B, B/C, A/B. Each of the three sliding windows can have
three different labels. Even each pair of windows can. But the
first and the last would require C twice in the middle window.
[The independent check](../../experiments/turn-consensus/audit.md)
reproduces all seven possible combinations. The other disputed
block also loses a window. Counting favorable cases separately
would allow ten three-label windows. A single history permits
**at most eight, possibly none**. This says nothing definitive
about the number of animals making the sounds.

In the first disputed block the four windows give a gain ranging
from −75 to +25 points. In the second, even a favorable repair
leaves a deficit of six hits out of 21. These are local label
comparisons on the paired recordings, without assigning either
role to FORK.

## How two more changes can reverse the date average

[After those results](../../experiments/turn-consensus/extra.md),
we allowed arbitrary changes, including choices from neither
record. We asked how cheaply the opening rule could be made to
look good, holding the same windows and two rivals fixed.

| Weighting | Extra edits to tie or win | To win strictly | To gain five points |
| --- | ---: | ---: | ---: |
| Five dates equally | 2 | 2 | 2 |
| 116 windows equally | 13 | 14 | 19 |
| Three dates with more than one window, equally | 12 | 12 | 17 |
| Their 114 windows equally | 13 | 14 | 19 |

One solution spends two changes in the block starting on line
3691, on 12 May 2016. Moving one decision from a tie with U to
a win changes the date average by twenty points. The best attainable
gain rises from −9.96 to +10.04 points. This is a sensitivity to
the two views sharing an error in a sparse date. The original
evidence does not establish such an error.
[Joint calculation](../../experiments/turn-consensus/budget.txt)
· [Independent threshold proof](../../experiments/turn-consensus/extra_audit.md).

## Would the test detect a real association?

Keep each window and its overlaps. Generate two labels, making W
follow the rule with probability p when U and V differ. Flip each
view's labels independently with probability e. Each cell below
counts complete passes in 2,048 trials, including rotation controls.

| p | e = 0 | e = .05 | e = .15 |
| ---: | ---: | ---: | ---: |
| .50 | 20 | 1 | 0 |
| .65 | 453 | 45 | 0 |
| .80 | 1,418 | 287 | 0 |
| 1 | 2,045 | 1,058 | 3 |

At the planned reference, p=.80 and e=.05, **287/2,048**
passed, 14.0% (95% Wilson interval 12.6–15.6% for simulation
error). This misses the 80% requirement. On those same draws,
1,713 could meet the five-point threshold alone if we let the
most favorable repair decide. See the
[simulation output](../../experiments/turn-consensus/power.txt).
These hypothetical rates do not measure errors in the field.

The opening rule loses here, yet the design has low sensitivity
to a planted effect. All five dates were used before. The next
test needs continuous coverage, independent localization on a new
date and more than one decision per date. Record both contemporaneous
guesses before matching across recorders. The observations cannot
establish that an animal heard, waited or answered.

## Could the second clock rule out the May reversal?

[T-4304](../failed/turn-paths.md) · @ormeilu · [#4304](https://github.com/DenisSergeevitch/whales2human/pull/4304).
With at most two streams, the best equal-date gain over always U
at two extra edits is +9.67 points with or without lag constraints.
Requiring timing support on all three calls drops the only May window
and gives −10.56 points either way. Check the fifth mark on lines
3693/3888 before attributing the difference to caller identity.
