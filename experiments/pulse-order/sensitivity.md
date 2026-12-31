# Which spacings matter inside one coda?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc sensitivities, no vote.** I know the main nonfocal scores,
.551 and .572, both below the .60 target, and the earlier-window and
donor results. I also know the short lag beat its double less often in
the click windows than in earlier sound. Keep the decision and sample
definition from [the initial plan](plan.md). Use the same groups,
hierarchical weighting, ties within 1e−10 and current/earlier windows.
Report both channels and both Focal strata.

1. For each eligible pair of windows compare its listed order score to
   the mean order score using the lags of *every other eligible adjacent
   pair in the same line* that shares neither mark. Keep the two donor
   lags in their original order. The windows never move. Require a donor
   and take the same subset for both scores. Report current sound and
   windows 30 ms earlier. Repeat using only donors whose lag change has
   the same strictly positive or strictly negative sign as the target's.
   This excludes equal lags. Differences of lag magnitudes can remain.
2. For completeness count how many primary pairs could take lags at
   the identical positions from another line in the *same overlap
   group*, still matching REC, nClicks and Focal. Overlap can include
   shared samples. Do not treat such a donor as an independent control.
3. At each original single low IPI, compare k and 2k again. In the
   original R only 1920−2k terms contribute at the longer lag and
   1920−k at the shorter one. To equalize the term count, take the
   first 1920−2k samples of the already demeaned window. Compare its
   absolute cosine similarity to equally long segments starting at
   k and at 2k. Use separate norms of both vectors and no additional
   centering. Abstain on this mark if any vector has zero norm. Report
   the measured score for k and the earlier-window score. Also count
   how many low marks have an immediate in-row neighbour in [2,9] ms
   and at least one such neighbour within .10 ms of twice the printed
   low IPI (before sample rounding). No low value is replaced.

Within-line swaps reuse the recording and click positions, with no
new annotation. A spacing that fits better can still be an echo or
a peak chosen by the annotator. Nothing is inferred about a different
recorder or the missing audio on 31 March.
