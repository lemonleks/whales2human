# Raw sound check, 1 January 2027

Exploratory follow-up fixed after the table run and before reading waveforms.
[T-749](../../theories/current/two-tag-labels.md) and T-202 already locate
a15/b19 and a16/b21, with B minus A approximately +1.19 and −18.28 s.
Here use A minus B. Check whether a detector without worksheets or time
priors retrieves both within 0.1 s without accepting any other pairing.
These are clips on one reused day, 20 May 2018. Use the 20 sw140 FLACs
with matching checksums and download addresses in the two manifests
(may-audio and sensor-shape, excluding b26 without a listed address).
This gives 4 × 16 searches. Also reverse B peak times within each file.
A missed reference or any extra acceptance fails this screen. Other
pairings are comparisons, not independently verified negatives.

Read signed PCM16 mono at 60 kHz as floats. Take first differences
(first sample relative to zero), mean square per complete 1 ms bin.
Keep bins above 16 times the median energy of their own non-overlapping
1 s block, including a partial final block. In descending energy order
(ties earlier), suppress other peaks within 15 ms inclusive.
Use alternating 5 s blocks of A, even for search, odd for confirmation.
Histogram all A−B peak differences in ms. Maximize counts in a closed
±5 ms window over integer centers, ties earliest. Require 15 hits,
at least twice the best peak more than 100 ms away, and support in at
least two even blocks. Freeze that lag. Require 10 hits in at least
two odd blocks within ±5 ms, and at least twice the best odd count
at offsets shifted ±100 through ±2000 ms by 100. No shifting after
inspection. The 15 ms exclusion prevents reuse in one window.
Report median and largest absolute odd residual within the window,
and all failures. Test with both unmodified and reversed B.
Only local acoustic alignment can be assessed. Movement, paths,
pulse copies, clipping, drift and common noise can all affect timing.

Post hoc stress test, before rerunning · The second clip pair cleared
the fitting ratio by only 179 versus 2 × 86. Swap the alternating fit
and test blocks for all 128 comparisons with the same thresholds and
keep the first pass authoritative. Independently recount the original
two passes using direct nearest-peak distances and a sorted lag scan.
