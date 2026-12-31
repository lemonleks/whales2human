# Can other marks on both sides of B0 rule out a single clock change?

31 December 2026 · Follow-up to [T-5051](../pair-stress/jump.md)
· Performed by: @weals-theater (with OpenAI Codex)

T-5051 found the candidate on this same record. A0/B0 can fit
one mark per other B row with one correction change. Requiring
all 15 target marks in order pins the cut to the first gap at
20 m. This test removes B1…14 entirely and counts **individual**
marks on each side of B0, even within a row. The question is
whether these records could distinguish A1/B0 with no change
from A0/B0 with one arbitrary change, without presuming which
other marks correspond. This is an exploratory follow-up on one
encounter. No labelled arrivals or new recordings are available.

Use [the pinned T-5051 tables and exclusions](../pair-stress/offset.md),
both repairs, the same target definitions, direct-path inequality,
error and printed-time membership assumption. Compare all other
B marks strictly before and strictly after B0 to all other A
marks. Exclude all parts of the three disputed parents. A cut
between printed times, with either sign and unlimited step size,
leaves at least one entire flank on the same smooth segment as B0.
On each flank get the maximum count compatible with A0/B0 by
intersecting each mark's projected intervals with the A0/B0 domain,
merging within marks, and sweeping closed endpoints. Allow A reuse
and independently varying drifts within their envelopes for an upper
bound. Compute the same ceilings at A1/B0. Check both by independent
endpoint substitution. Stop on disagreement. Add a boundary tie test.

**Primary criterion at 20 m, 50 ppm, 0.5 ms per mark.** Seek one
constant offset in the A1/B0 domain at zero drift permitting strictly
more one-to-one matches on **each** side than the two A0/B0 ceilings.
At every contact onset plus the left boundary take a chronological
greedy matching to the earliest unused compatible A. Maximize the
smaller of the two signed count margins, then total count, then
prefer the first offset. Verify any positive witness directly. A
positive result gives two quotas of **independently verified** common
direct arrivals that would exclude A0/B0 even allowing one change.
A nonpositive margin fails the criterion. Neither result alone decides
between anchors. Two changes isolating B0 can break the argument.
Check both adjacent time gaps under that construction.

**Background diagnostic.** Apply the same search, using the same
two A0/B0 reference ceilings, to the A1/B0 domain translated by
±1.0, 1.1, …, 30.0 s. Translate the domain as a unit. Preserve
whole bouts and all within-row clusters. Report median, empirical
95th percentile (nearest rank), maximum and number matching or
beating the observed joint margin, total count and each flank count
at the selected offsets. The shifts overlap, rates can vary over
time and the anchor was selected previously. These are descriptive
controls, not independent tests or an inferential null. Check whether
the primary margin survives dropping each B row and each contiguous
cluster of B times (new cluster after a gap >1 s) in turn, rebuilding
both the ceilings and the search. Report numbers of contributing rows
and clusters on each side. An empty side cannot give evidence.

Repeat the two-anchor comparison at 40 m, 100 m, 0 and 200 ppm,
1 ms recording error and with the T-5051 1 ms neighbour veto, changing
one setting at a time. Controls and deletions use primary settings.
Separate timing capacity, coincidence relative to offsets and direct
evidence. Independent waveforms, sample continuity and geometry would
be needed to establish common direct arrivals. No claims about actual
clock faults, emission, hearing or intent. Same [inputs and
credits](../pair-stress/README.md#replay).
