# Can another control distance restore coverage?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5555](README.md)
· Retrospective design check after the [12 s result](results.txt).

With two shifted controls and a placebo, seven of the 51 triplets survive
at ±12 s. Joining 31 March and 1 April leaves one block. Is that shortage
particular to this offset? Is chronological selection losing feasible
triplets? Test support before considering any new scores. Keep the same
[S19A annotations and S06 tracks](README.md#replay) and the original
[sensor and cue exclusions](method.md).

1. Audit the fixed ±12 s rule by date. Count rejected triplets touching
   any original cue on the left control only, right only or both. Preserve
   all original cue windows as exclusions throughout. Identify any
   additional losses from selecting the earliest disjoint survivors.
2. Use one symmetric distance for the whole data set. Sweep 80 through
   120 samples inclusive at 10 Hz. At the lower limit the shifted
   [−4,0) and [2,4) windows and their unshifted counterparts can meet
   at an endpoint without sharing a sample. At the upper limit every
   window still fits the checked 32 s on each tag. Keep the eligibility
   screen fixed even when using smaller offsets.
3. For each offset connect two eligible triplets if their sets of
   tag-sample pairs overlap anywhere. Find the largest disjoint subset
   on each date by exact search. Report all four date counts, total,
   chronological count, dates represented and blocks represented,
   merging the adjacent dates. Count how many offsets meet the previous
   minimum of three blocks, and how many also leave at least two
   triplets in each block. This second check flags singleton dependence.
4. Verify all date maxima by a separate exhaustive search using interval
   comparisons. As a generous upper bound allowing different distances
   per cue, count the union of eligible cues by date across all offsets
   before checking conflicts between survivors.

A positive support check only identifies feasibility under these rules.
No selecting distances by forecast success, estimating new effects,
claiming reference silence or projecting to new encounters.
