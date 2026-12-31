# Does the label simply expire?

27 December 2026 after [the first calculation](first.txt), before this check.
The score was 17/18, including a possible level drop in 2x where the A
template also passed. Some paired arrivals have negative fitted delays.
They could precede cutoff at 705. Many others have peaks without the expected
label. Test [the track time limit](../whale-minutes/listen.py) directly.
Also challenge fitting and testing on the same channels.

1. For the original selected beats in deficit tracks, require both arrival
   centres in their own [0,10 s) follow-up. Count retained series (≥3).
   Split the 705 picks at the final permitted sample of B, inclusive
   (last centre plus 30 s at 16 kHz, T-2986 whales/BLE2019-705.csv.gz,
   [pin](../ble-missing-middle/plan.md#sha-256)). Within each part classify
   peaks within ±32 samples by first applicable class, own non-echo,
   other assigned non-echo, unassigned non-echo, echo, none. At the edge
   also count how many lie more than 32 samples beyond it. Count series
   of ≥3 outside the edge plus 32. The end of support can explain missing
   assignments even where no raw level change is required. Check whether
   tracks with room for the whole interval also go missing.
2. Repeat original real and ±120 ms searches requiring full follow-up
   membership of both picks before clustering. Keep the 384 search.
   On 705 let channels 1 and 2 choose the maximum over shifts and templates.
   Apply the same 0.50 and 0.10 margin on those channels and again on 3
   and 4 at that exact sample with the winning B template and strongest A
   rival. Keep the original clipping rule across all channels. Repeat the
   channel split with A as target at 705 only. Compare the original series,
   split series and the subset clearing all original and split rivals.
   No threshold changes to the first result.
3. Independently recompute timing, scores, clusters and levels on the
   original windows. Report individual failures. Keep the case 7 comparison
   separate. A surviving series is evidence of acoustic continuity only.

## File boundary check · 27 December after guard.txt

Sixteen of 18 deficit tracks ran out of assignment time within one
second of issue, 118/141 beats past the limit. Check whether this applies
to **every** track in a file, irrespective of how a path ended. Contrast
all 11 one-sided pairs to all 12 two-sided and one neither from the same
published #3725 table (all outcomes visible, exploratory, including
uncertain November 11 for this table only). Map each corrected minute
to its unique containing file per device from the T-3326 pinned recordings
tables, same offsets, require 70 s covered. For each device compare the
largest last centre of any T-2986 whale in that file plus 30 s to the
end of follow-up. Count pairs with less than ten seconds left at cutoff.
This is the maximum observed label support, not a sensor coverage test.

On the ten raw file pairs also count constant one-second channel blocks
over the ten seconds after cutoff, on the grid starting at each local
cutoff. Report all four flat together and any proper subset separately.
This only tests sustained digital dropouts. Report the range of changes
in background (median norm of consecutive, non-overlapping differenced
48-sample cuts in the ten seconds after versus before cutoff, start
at the left end of each ten seconds and drop the remainder, pool all
four channels, 20 log10). Retain brief masking as a rival.
