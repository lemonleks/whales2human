# After the primary count · T01 / #5529 · 1 January 2027

The planned prediction of <154 possible pairs failed (218).
The zero observed pairs, four decisions, sensitivity checks and the
151 limit after deletion are known. Do not change the primary result.

Two post hoc checks on those same records, specified before running
them. No additional biological test or claim of fresh data.

1. Can recovering only A's marks help? Keep **every** listed B prefix
with four gaps of at least 15 ms (any role, even disputed, no other
acoustic filters). Require only the B pressure relaxation from plan.md
at B's listed fifth tick. Count each class separately, also their union,
with 180 s spacing. Cap pairs per B by the smaller class maximum and
half the union maximum rounded down. Also count positive ticks among
these listed prefixes. This generous ceiling permits arbitrary A
attribution and overlooks incompatible matches. It does not cover
changing timestamps or restoring marks on B.
2. The 218 ignores whether A could have been instrumented. For each B
and each other A on its date, form a range of A minus B fifth ticks
from the smallest to largest signed other_tag_later_s in the dialogues
list corrected for 133a, rounding out to 0.1 s, plus 1 s on each end
for rounding and paths. Also widen by a full 60 s instead of 1 s as a
stress test. Allow a B decision if *some* A tick in that range has
continuous valid pressure in the previous 60.4 s through itself.
Pool possible A tags before packing, then apply the same B bounds.
Recount by a second method (reverse packing and intervals rather than
point queries). The range is an assumption, not validated alignment.
A and B can change offset for every call. No claim that all retained
ticks share a consistent clock or that unlinked animals were absent.

As a code check, overwrite each retained B future locally with a
30 s wait then a 1 m/s descent (and separately stay flat). Keep history
and length fixed. Check that the outcome changes without changing
eligibility. Only this one window is changed at a time.
