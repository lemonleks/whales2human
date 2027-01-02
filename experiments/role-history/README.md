# A fixed ten-call history leaves only two test blocks

T-5548 · [#5548](https://github.com/DenisSergeevitch/whales2human/pull/5548)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Original plan](plan.md) · [Replay choices](method.md) · [Counts and scores](results.txt)

**Abstain.** On 123 paired starts, doubling the weight of the last other
role's calls in an otherwise fixed group history changed the probability
score by +0.00000548 bits per start on recorder a and −0.00018984 on b
(equal date weights). Positive means better. Permuting all local role
labels gave upper tails 0.670 and 0.715. The two views share the same
targets. Neither the agreement gate nor the three-block minimum was met.

The [ten-label study](../../theories/current/partner-history.md) changed
what history was supplied. The [paired replay](../../theories/current/paired-role-history.md)
used nearest counts. Here all group information except the weights is
fixed. Adding an unweighted group to own history gave +0.00380683 and
+0.00608638 bits. This comparison was retrospective on spent dates. The
later form protocol had already disclosed low support and opposite signs.

[Doubling every other role](specificity.md) gives the same forecast
as doubling the latest one on 115 starts on a and 121 on b. The
eight and two differing starts do not overlap. No paired start can
distinguish these weighting rules on both views.

## Why the comparison is fragile

Of 435 a/b links, 420 passed local uniqueness, part and repeated-click
checks. Of those, 62 lacked prior own history, 220 had fewer than ten
group rows, 13 had only the target role in the group and two failed the
tie rule (first failure across both views). The surviving dates were
29 April 2014 (21), 31 March 2015 (87) and 1 April 2015 (15). The last
two are one held block. No pair survived on 19 March 2015 or 12 May 2016.
One retained target had different counts across views.

* Omit the March/April block and both gains are negative, −0.00025911
  and −0.00025933 bits. CSV line 2117 on a lost 0.03471537 bits.
* Only 42 histories on a and 12 on b distinguish multiple other roles.
  The corresponding gains were +0.00005456 and −0.00008937 bits.
* At both longer guards, and on 107 agreeing targets after the planned
  recorder exclusions, both views lost. Shuffling within local features
  cannot establish a shared identity or a population probability.

A local role can combine voices or restart across conversations. This
preserves the published integer counts, even when an annotation might
repeat a click or join calls. Very short gaps disqualify histories.
The same materials and [measurement faults](../../tools/known-faults.csv)
underlie both predictions. Neither hearing nor a listener response is
observed. A further test needs continuous paired dates with independently
assigned roles and multiple candidate partners.

## Reproduce

Use the entry `S19A/dswp-2014-2016-retagged-maor-2025.csv` in the
[download manifest](../coda-in-progress/inputs.tsv) for the precise URL,
byte count and SHA-256 of the original CSV.

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) from
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, collected by the
Dominica Sperm Whale Project. Use the [T-3074 links](../../tools/coda-pairs.md).
Download the pinned CSV outside the repository. No third-party data
included. The reader checks SHA-256 after LF normalization, and the
original CSV also matches the plan byte-for-byte.

From this directory, set DATA to the path of that CSV. Tested with
Python 3.12 and NumPy 2.3.5.

```sh
python -I run.py "$DATA" ../../tools/coda-pairs.csv
python -I check.py "$DATA" ../../tools/coda-pairs.csv
```

Codex implemented and replayed the analysis. The second program rebuilt
the primary history in reverse order with exact fractions, expanded
the other role's observations instead of using weights and reproduced
both gains to eight decimals. The first checks role-renaming invariance
and disjoint folds including histories. Repeated output matched exactly.
