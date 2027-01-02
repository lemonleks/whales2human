# T02 · Predict two movements on a date left out

@eugeneasib with OpenAI Codex. Exploratory extension of #1063 and
#1112. We already know pitch settling and candidate counts, and other
project studies measured depth. No scores yet for this conditional
uncertainty test. Reuse 119a/b, 078b/c, 090a/b, 091a/b on April 29
2014, March 19 and 31 and April 1 2015 (S19A with S06). Never split one
date. No claim that these are new animals or independent replications.

Use the 51 disjoint onsets selected as in #1112, plus simultaneous
reference times at −12 and +12 s, which may contain other calls.
Two-bit state: for each tag in alphabetical order, mean depth in
second two of a 2 s block greater than in second one (ties coded zero).
Use ceiling sample boundaries, local elapsed time, release/file end minus
30 s, no documented break or nonfinite pressure throughout [−16,+16) s.
Require all conditions per candidate. Below three dates is inconclusive.

Given state in [−2,0), predict joint state in [2,4). Also run the
pre-onset placebo [−4,−2) to [−2,0). Identify a cue retrospectively
using whole pattern and alignment, not an online decision. Leave one
date out. Train four-category conditional frequency models pooled over
training rows, adding half a count per category per context. Baseline
knows only preceding state. Augmented model also knows cue vs reference.
Score negative log2 probability, average equally over held dates and
within date weight cues 1/2 and each offset 1/4. Use held cross-entropy
as a predictive proxy, not an unbiased estimate of Shannon entropy.

Require baseline minus augmented loss ≥0.05 bits, positive on at least
three dates, larger than placebo gain, and positive if March 31 is removed
from both training and scoring. Also require lower augmented loss on true
cues than references. Otherwise retire this forecast. Show each date,
each refitted omission, unseen contexts and individual misses. Compare
with independent fair bits and a smoothed persistence guess. Shared
swimming, date composition, autocorrelation, overlapping controls and
uncertain sources can all mimic information. No new causal claim.
