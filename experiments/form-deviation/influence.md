# The sign depends on where a history begins

T-5549 · [#5549](https://github.com/DenisSergeevitch/whales2human/pull/5549)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Exploratory plan](influence-plan.md) · [Original replay](README.md)

**FAIL under either reading.** The
[review by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/5549#issuecomment-8287962177)
identified a reversal. We reproduced its 536 cases and all three
losses. The primary table's negative gain and the loss under every
omission of held scores describe only the published recording boundaries.
They cannot be generalized to conversation histories.

## Which rows change?

On 2 March 2015, 207 of the day's 366 scored starts are in sw061b00.
That one REC contains 838 rows across 37 conversations. A local
number can refer to a different source after a boundary. See
[T-2595](../../theories/current/one-name.md) and
[#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313).
The latest cue itself was in the target conversation in all 207.
The last ten calls of B reached outside it in 142 cases and those of
A before the cue in 159. The overlap was 132, so **169** crossed
at least once. Counting history crossings cannot identify the callers.

Splitting REC by Bout removes 95 cases and adds three. Of 533 shared
starts, ten have different form proposals, eight a different outcome
class and 79 changed predictor values. No shared start changes its
pair of role numbers. The [row audit](borders.txt) and
[independent count](verify.txt) distinguish sample turnover from
changes on retained rows. There are 617 disagreements under the
split and 536 with the earlier-call control. Of the latter, 360
choose B's mode, 66 choose A's proposal and 110 take a third form.

## Held scores and new fits

With histories reset, equal-date loss in bits is **0.894865 baseline,
0.885991 true rarity, 0.894062 earlier call**. True rarity beats the
baseline after all ten held-score omissions and beats both after nine.
Without 12 April 2016, the earlier call scores 0.802880 against
0.804023 for true rarity. Five scenes have reciprocal form transitions.
The [original decision rule](plan.md) still fails. Using the last
line per component or a 0.605 s guard gives 533 scored starts each,
gains over baseline of 0.007002 and 0.010996 bits, and two more failures.

A deletion of held scores leaves the date in other folds' training
sets. **Refitting without 2 March 2015** leaves the same 262 cases
under either reading. Baseline, true and earlier losses become
0.971267, 0.948592 and 0.960693. Keeping that day in training instead
gives baseline minus true of −0.001250 on the original histories and
+0.010861 on split histories for exactly those other cases. Thus a
training change alone can reverse the sign. On the original histories
the other nine refits all lose to baseline. With histories reset,
all ten refits beat baseline but two lose to the earlier call, dropping
19 March 2015 or 12 April 2016. Refit omissions are exploratory.

## Two controls

* In the 20 [relocated border draws](influence.txt) there were 506
  to 565 cases. Gain over baseline ranged from −0.009632 to +0.014118
  bits. Eleven gains were positive and seeds 2 and 18 passed.
  The 34 movable boundaries stay within the same three recordings of
  [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al.
  We keep two cuts at file boundaries. We matched starts on sw061b
  by the [reviewer's rule](https://github.com/sergey-nechaev/whales2human/blob/355a0e3e9e181a0935fbae2f86cefbd915654bf7/experiments/conversation-borders/make.py).
  These are stress tests on reused observations. They supply no
  calibrated null probability.
* With [T-4592](../s19a-rows/README.md) repairs, gain was −0.003195
  on 668 cases or +0.002459 on 578 after splitting. Both failed.
  The 27 appended rows have no new pair links. Split parts inherit
  the decision-tree label, so this sensitivity does not validate
  those labels. No choice here establishes a behavioral response.

## Reproduce

From this directory use the [original environment and DATA](README.md)
and set S01 to the original sperm-whale-dialogues.csv in the
[manifest](../coda-in-progress/inputs.tsv). Keep all tables outside
the repository. [S19A](../../SOURCES.md#s19a-retagged-deployment) is
the DSWP release retagged by Assayag et al. The script checks the split
against the review's SHA-256. No S01 label enters the forecast.

```sh
D=$(mktemp -d)
python -I ../s19a-rows/mend.py "$DATA" "$D/repaired.csv"
set -- "$DATA" ../../tools/coda-pairs.csv ../../tools/encounters.csv
python -I borders.py "$@"
OPENBLAS_NUM_THREADS=1 python -I influence.py "$@" "$D/repaired.csv" "$S01"
OPENBLAS_NUM_THREADS=1 python -I verify.py "$@"
```

[Full scores](influence.txt) give baseline, true and earlier losses,
then baseline minus true, counts of held-score omissions beating baseline
and both, total omissions, reciprocal form scenes and the original
decision. The [checker](verify.py) groups by exact REC and Bout with
rational times and compares each retained line, proposals and outcome
with the primary code. It also checks the two sets of 11 equal-date
loss triplets against the original evaluator to rounding. All fits
check Newton against BFGS. Last digits may vary by numerical library.
