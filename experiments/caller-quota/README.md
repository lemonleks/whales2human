# Which calls count changes the effect of caller labels

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Keep the same 466 completed calls eligible and at least 93.73% of
the gain from opening tempo survives every permitted relabeling.
Keep only the number eligible on each date and a relabeling leaves
17.19%.** This is a sensitivity analysis of the
[repaired Dominica table](../caller-repairs/README.md). In both cases
each caller label keeps its count within each date and coda type.

There is a second question. Would a model without caller labels do
as well? On 283 calls eligible under **every** relabeling, changing
only *other* rows can make that simpler model win. Opening tempo
still helps. Neither result identifies a caller or tests a listener.

## Three choices of test calls

Use the [same screening rules](plan.md) on 13 previously examined
dates. Out of 3,960 rows in each repair, 1,369 pass before removing
51 second views, leaving 1,318. Hold out each date in turn. To score
a call, its label and type must have at least two examples among the
other dates. Predict log final gap from either their mean log final
gap or that mean adjusted for log opening tempo. **Gain** is the
reduction in mean absolute log error. Average within each scored
date, then equally across those dates.

| What can change | Calls | Dates | Listed gain | Guaranteed gain at least |
| --- | ---: | ---: | ---: | ---: |
| Which calls qualify | 466 | 10 | .071020 | .006149078 |
| Keep exactly the listed calls eligible | 466 | 10 | .071020 | .066568972 |
| Score only calls always eligible, allow all other changes | 283 | 6 | .102170 | .054761849 |

The first two rows have the same reference. The last one loses four
dates and reduces 19 March from 65 targets to four. Of its 283 calls, 197
come from 26 March 2015 and only four from 19 March. A count of 283
does not mean 283 independent observations.

**Why the gap?** As [@sergey-nechaev pointed out](https://github.com/DenisSergeevitch/whales2human/pull/4910#pullrequestreview-6545933759),
only 18 of 88 date and type groups have multiple labels, covering 508
calls. In 11 groups, 183 of 430 rows qualify. Any one of those 430
can change status. At most 118 listed targets can disappear together,
leaving at least 348. In a group of size n with k eligible places,
pairing eligible with ineligible labels replaces exactly min(k,n−k)
calls. Add these maxima across the groups.

On this table **at most one label in any date and type qualifies**.
Keeping the original targets therefore fixes every scored label and
all but one target's training means. The overall training slope can
still vary. In the third row the test labels are also fixed, but
226 targets now have potentially variable training means. The two
ways to fix a test set put different restrictions on training.

[Date results and checks](targets.txt) · [How the bounds work](proof.md)

## What happens to the comparison without labels?

Fit one more model pooling all names within type. Keep its training
calls and test places identical to the labeled model's. A larger gain
can reflect a worse starting point. The [absolute errors](errors.txt)
let us compare the models directly.

| Calls | Listed mean only | Listed with tempo | Pooled mean only | Pooled with tempo |
| --- | ---: | ---: | ---: | ---: |
| 466 listed | .140015 | .068995 | .168851 | .080676 |
| 283 always eligible | .187255 | .085084 | .238605 | .099181 |

Keeping all 466 eligible, error with labels and tempo is at most
**.073445626**. This beats pooling by at least .007230034 on average.
It is guaranteed on only five of the ten dates separately.

On the 283 always-eligible calls, a first bound of .110920497
left the ranking open. The assignment chosen to hurt gain on 466
calls still beat pooling by .010845 on these 283. A [separate search](adverse-plan.md)
then found [138 label changes outside the 283](adverse.txt). **None
of the 283 calls or their labels changed.** Absolute error with
labels rose from .085084 to **.099513**, just above .099181 pooled.
The same assignment still saved .097235 against its own mean-only
model.

The reversal is small and sensitive to weights. On 7 April the new
error was .112610 against .054427 pooled. Omitting that day's score
without refitting restores an advantage of .011238 for the labeled
model. Three of six such omissions restore an advantage. Weighting
calls equally also restores it, .086586 against .097691. These are
post hoc checks of one outcome-chosen assignment.

## The earlier five percent question

[T-4910](../caller-repairs/README.md) guaranteed .000506487 when
the calls could change. The [published follow-up plan](https://github.com/weals-theater/whales2human/blob/bcd91528d9690e0206e4d8109f3e65e02e72ca6d/experiments/caller-repairs/quota-plan.md)
asked whether **5%** of .071019697 could be guaranteed. Yes.
Reusing one assignment across dates raises the lower bound to
.004533305. A [further constraint](extra-plan.md) raises it to
.006149078, at least **8.65%**. The true minimum is between
.006149078 and .012208060, both rounded outwards.

The [upper example](exchange.txt) changes 196 labels, replacing 75
test calls with 75 others. Of the total .058812 decrease, .021858
comes from the 391 retained calls and .036954 from the lost and
added calls, [using original date weights](errors.txt). The training
sets change too. This arithmetic cannot isolate a causal effect of
replacing calls. No single permitted swap lowers the gain further
in this example. Global optimality remains open.

## Two exclusions

Refit and rebuild eligibility separately for each exclusion.
The last column is a lower bound on pooled error minus labeled
error with tempo. A negative bound leaves the comparison open.

| Exclusion | Test rule | Calls / dates | Listed gain | Gain at least | Advantage at least |
| --- | --- | ---: | ---: | ---: | ---: |
| 26 March 2015 | Same eligible set | 253 / 9 | .080217 | .074534699 | .012031106 |
| 26 March 2015 | Always eligible | 86 / 5 | .107169 | .034350261 | −.032480870 |
| Shared marks | Same eligible set | 406 / 10 | .053351 | .050173440 | .009296993 |
| Shared marks | Always eligible | 251 / 6 | .056750 | .020792522 | −.006876254 |

Removing the largest date before fitting leaves 1,116 training and
test rows in total. The [T-2524](../../theories/current/second-voice.md)
control excludes both sides of flagged shared clicks, 446 original
lines plus seven appended parts. Then 1,223 qualify and 48 second
views drop out, leaving 1,175. This tests sensitivity to known shared
marks. Unrecognized echoes and incorrect boundaries remain possible.

## Scope, credit and chronology

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), reannotation of Dominica Sperm Whale
  Project recordings. [S01](../../SOURCES.md#s01-dominica-dialogues),
  Sharma et al. (2024) with CETI and DSWP, supplies alternative split
  times. They [overlap](../../SOURCES.md#which-recordings-overlap).
  Table terms are unclear. No source data or names are redistributed.
- [T-4592](../s19a-rows/README.md) by @sergey-nechaev repairs click
  counts and splits joined calls. Rebuilding [T-3074 links](../../tools/coda-pairs.md)
  by @lemonleks gives 462 links under each clock. All 1,318 analysis
  tuples agree in order. S01 timing is a sensitivity check, with no
  new encounters. Type imputation can use the ending. Completed length,
  label and type are side information. Focal may reflect loudness,
  and some [sw106a rows follow possible detachment](../tag-off/late-codas.md).
  The claim is about table scores only.
- The [first commit](https://github.com/weals-theater/whales2human/blob/d5012200503a17315ecd2d11e61802b5267ec770/experiments/caller-quota/plan.md)
  disclosed the earlier calculations and fixed both new target rules
  and exclusions. The [error comparison](comparison-note.md) was
  written locally before calculating the two absolute errors and
  published afterward. The [absolute error bound](absolute-plan.md)
  was [published before that calculation](https://github.com/weals-theater/whales2human/commit/2430e11cdf246f437979862825dc55b6b7812438).
  The final counterexample used a [local plan](adverse-plan.md)
  after the bound left that comparison open. All results are exploratory.
- The [next test](../../theories/current/caller-quota.md) needs
  independent constraints on possible callers. See also the
  [ending guide](../../theories/current/ending-guide.md) on the
  separate problem of forecasting before the end of a call.

## Replay

Use CPython 3.12.14, from this directory with assertions enabled.
Set S19A and DIALOGUES to the two [pinned original files](../caller-repairs/README.md#replay).
Use an empty private OUT directory outside the repository. The original
file hashes start with `17b37605` and `1856c8bf`. Check the full
hashes and [repair script](../s19a-rows/mend.py) as in T-4910.
The code checks both derived tables, the link program and, for the
exclusion, the repair and shared-click lists.

~~~sh
python -BI -S -X utf8 ../s19a-rows/mend.py "$S19A" "$OUT/split.csv"
python -BI -S -X utf8 ../s19a-rows/mend.py "$S19A" "$OUT/s01.csv" --s01 "$DIALOGUES"
python -BI -S -X utf8 targets.py "$OUT/split.csv" "$OUT/s01.csv"
python -BI -S -X utf8 errors.py "$OUT/split.csv" "$OUT/s01.csv"
python -BI -S -X utf8 adverse.py "$OUT/split.csv" "$OUT/s01.csv"
python -BI -S -X utf8 linked.py "$OUT/split.csv" "$OUT/s01.csv"
python -BI -S -X utf8 exchange.py "$OUT/split.csv" "$OUT/s01.csv"
python -BI -S -X utf8 test_linked.py
~~~

Compare [targets](targets.txt), [errors](errors.txt), [reversal](adverse.txt),
[lower bounds](linked.txt) and [upper example](exchange.txt).
The final test reports 120 two-date problems, 160 three-date corners
and 1,536 allocations across 96 multiplier checks. Optional proposal
searches are in the [method](proof.md#searches).
