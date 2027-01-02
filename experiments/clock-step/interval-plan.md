# Exploratory revision after the first 64 edits

1 January 2027 · Retain the frozen grid. The first detector got the
size right but missed the timing tolerance twice across the same
thinly supported region. A reversed control was called constant. One
coarse ±50 ms peak missed both offsets. Test the following changes.

1. Keep the held-out fit tests. Only if the first fit is insufficient
   with no supported model or short overlap, retry once around the
   sharpest ±6 ms training peak, using the same ±2 s search range.
   For constant require the full-range ±6 ms training count at that
   lag to beat the best outside ±100 ms by a factor of 1.5. Otherwise
   call insufficient. Never retry by changing held-out hits.
2. For a step with supported halves and lag advantages, replace the
   two 10 s proximity checks. On odd A peaks strictly use hits that fit
   just their own side's lag. Take the last such left hit with at least
   three such hits ending there within 2 s, and the first such right hit
   starting a group of at least three within 2 s. Withhold if either
   group is missing or the span exceeds 30 s. Report an interval only
   if wider than 6 s, else the midpoint and the interval. These are
   acoustic support markers, not statistical confidence limits.
3. Recount the original grid as development. Before seeing a second
   grid use 25,45,55,75 percent, ±60, ±300 and ±900 ms. Add stress
   cases with a uniform random 20 percent loss of B marks on the same
   edits and on unchanged clips (NumPy default_rng seed 5562 for A15,
   5563 for A16, a fixed loss mask per clip). Also use a 20 s linear
   ramp of ±60 or ±300 ms centred on the halfway point to challenge
   step specificity. The ramp is a timing change without a discontinuity.
   Compare versions on identical edits, require signed error ≤12 ms,
   distinguish detections, strict point localization (5 s), interval
   coverage and abstention. An interval-only answer never counts as a
   strict point hit. Keep all ramp false alarms. No field validation.
