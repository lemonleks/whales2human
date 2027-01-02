# Implementation decisions before scoring

1 January 2027 · Retrospective. The closest [T-3605 comparison](../../theories/current/partner-history.md)
used the same archive for counts. Here a lower held-date form loss than
both recency and same-role decoy would distinguish time-specific rarity
from persistent differences between roles.

Require unambiguous local starts for history rows too ("same role and
time validity"). Keep tied ends sorted as specified. Treat 091a at
6432 s as the first instant of a new segment and drop 078c at and
after 16346 s, excluding histories that cross or end at the break.
Use the same guard at B, A and decoy. Decoy must be a completed row
of A's role available when A starts. Read all labels as stripped strings.
Natural logarithms for the two log1p pauses. To measure bidirectionality
of a form transition use the ordered proposals (B usual → A cue)
when B takes A's form. Separately count ordered role transitions A → B
on those departures within a scene (Tag and REC), never matching role
numbers across scenes. For dates, pool form pairs within the date, but
only count a date as reciprocal by role if some local scene qualifies.
Show both labelled disagreements and the scored subset. Dates have equal
weight, pooled within each date. Omit test-block scores without refitting,
and fit two separate sensitivity panels (largest line at 0.205 s and
smallest at 0.605 s). No withheld archive or acoustic stream.
