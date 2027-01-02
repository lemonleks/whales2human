# Cue rarity failed the test and its gain changes sign across history boundaries

T-5549 · [#5549](https://github.com/DenisSergeevitch/whales2human/pull/5549)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Original plan](plan.md) · [Reading choices](method.md) · [Results](results.txt)

**The prediction failed under both definitions of history.** After
[separating conversations](influence.md), cue rarity reduced loss
by 0.008874 bits on 536 starts. The earlier call still beat it when
12 April 2016 was omitted. The original recording boundaries gave
the opposite sign. See [the review](https://github.com/DenisSergeevitch/whales2human/pull/5549#issuecomment-8287962177)
and [all sensitivity scores](influence.txt).

On the **published recording boundaries**, at a known start of role B, the last other
role A had used a form different from B's recent mode. Knowing how
unusual this form was for A raised equal-date log loss from 0.884078
to 0.886622 bits. The same information about an earlier call from A
gave 0.884135. Lower loss would have been better.

The [partner-history comparison](../../theories/current/partner-history.md)
studied counts on the same recordings. Here the outcomes are B's usual
form, A's proposal or any other form. The comparison already has
the frequencies of both proposals in recent local and own history,
the last own choice and both pauses. The tested addition is how rarely
A previously used its actual cue. Each estimate uses only earlier
completed annotations at the specified local decision time.

## Observations with the original recording boundaries

* Of 3,933 rows there were 3,477 linked components including singletons.
  Using each first line, 32 targets failed the onset screen, 957 lacked
  own history, 577 had no recent other role and 257 lacked cue history.
  Of the 1,654 supported starts, 937 had agreeing proposals.
* All 717 disagreements had labels. B departed 260 times, 96 to A's
  proposal and 164 to another form. Of these 717 cases, 89 lacked a
  decoy. Among the 628 scored cases, B kept its usual form 405 times,
  took A's form 83 times and used a third form 140 times. Four of 54
  local scenes had reciprocal form transitions, nine had reciprocal
  role directions. The plan's support conditions held.
* Thirteen dates in ten held blocks provided scores. A single day,
  2 March 2015, supplied 366 cases. Omitting its scores still gave
  0.884783 for true rarity versus 0.883533 for baseline. On this table true rarity
  lost to baseline under every omission of held scores, keeping
  training unchanged. It helped on
  31 March but cost 1.84393 bits on CSV line 465. Some dates contain
  only one or two observations. Equal date weighting magnifies them.
* Refit with the largest line per component and true rarity lost
  0.945881 to 0.942221 on 625 cases. With the larger 0.605 s guard
  it lost 0.888050 to 0.882440 on 624. The full breakdown includes
  scene identifiers, dates and block omissions. When checking code we
  expanded the candidate search for the decoy beyond ten earlier
  rows to every eligible earlier row. Counts and scores were unchanged.

This is retrospective. The [linked rows](../../tools/coda-pairs.md)
and supplied form labels can depend on later observations. Local roles
can combine different sources. The archive has repeated marks, possible
merged rows and coverage faults. We screen history gaps but preserve
published labels and cannot certify caller, hearing or real-time
availability. See [known faults](../../tools/known-faults.csv).
A further test needs independent, prospectively assigned forms and
callers, especially scenes that contain both directions of a change.

## Reproduce

Use the entry `S19A/dswp-2014-2016-retagged-maor-2025.csv` in the
[download manifest](../coda-in-progress/inputs.tsv) for the precise URL,
byte count and SHA-256 of the original CSV.

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) from
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, collected by the
Dominica Sperm Whale Project. Retrieve the cited original CSV separately.
No source table included. Set DATA to that file and run here using
Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

```sh
python -I run.py "$DATA" ../../tools/coda-pairs.csv ../../tools/encounters.csv
python -I check.py "$DATA" ../../tools/coda-pairs.csv
```

The first reader checks all three SHA-256 digests after LF normalization.
Codex built and replayed all fits. A second implementation recomputed
components and cases using graph search and rational time arithmetic.
It agreed on the disagreement and scored outcome counts. Masking each
target label left every decision unchanged. Newton and BFGS solutions
agreed to within 0.00001 on held natural log probabilities. Last digits
may vary between numerical libraries.
