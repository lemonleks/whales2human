# Does the other role have an alternative?

T-5548 · [#5548](https://github.com/DenisSergeevitch/whales2human/pull/5548)
· 1 January 2027 · @eugeneasib with OpenAI Codex

The [original result](README.md) gave opposing signs on 123 paired
starts. It reported 42 and 12 histories with multiple other roles.
Are these the same starts? When there is only one non-B role, doubling
the last other role is exactly doubling all others. Even with several
other roles the resulting count distributions can coincide.

This is exploratory, using the same [S19A](../../SOURCES.md#s19a-retagged-deployment)
rows and [paired links](../../tools/coda-pairs.md). Keep [the original
rules](plan.md) and [implementation choices](method.md), both recorders,
the 0.205 s guard and no additional exclusions. Reproduce the 123
paired starts, two training blocks, known role B and previous ten
completed rows G. Orientation stays local to the recorder. Compare
the two views by paired target only, never by role number across tags.

* For each view count distinct non-B roles and compare the five
  weighted group probabilities before consulting the outcome. Mark
  a structural contrast when some probability differs. Compare
  (i) doubling only the latest non-B role with (ii) doubling every
  non-B row. Retain all other weights at one. Use exact integer
  cross-products, including absent bins. Report each view, the
  paired intersection, union and dates. Distinguish a structural
  contrast from one that happens to affect the realized target.
* Keep the original out-of-block training targets even for subset
  scores. Compare (i) and (ii), both mixed 10% with the same 90%
  own prediction. Include the original unweighted group comparator.
  Average log2 ratios within date and equally across represented
  dates. Score every paired target, then just those with a
  structural contrast on both views. Report per-date effects and
  range on dropping each held date from the mean when possible.
  Give the largest absolute paired spread in role-specific gains.
* Retain the original minimum of three blocks. If either the common
  contrast set is empty or fewer than three are represented, the
  role-specific question remains unresolved. Disagreement in sign
  weakens the specificity reading. Positive signs in these reused
  views do not establish that B heard A. A local role can mix voices.
