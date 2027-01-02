# Implementation decisions before scoring

1 January 2027 · Retrospective. [T02 #1052](../ornament-time.md) used the
same annotations with row-based contrasts. Here an excess after the coda
must survive simultaneous, whole-scene selection of recorders and comparison
to unflagged controls, at both timing margins.

Drop only the last interval of the ornamented row. Compare its remaining
rhythm to each full unflagged rhythm in that block. Also report the alternate
reading dropping the last gap in both. Fractions use exact decimal gap values.
For each guard require the same eligibility rules, applied to that guard's
outer limits. As a sensitivity keep the intersection of eligible rows under
both guards. A start exactly at either outer limit can bracket it. Check the
closed span for ties, invalid roles and skips. The four entry-window boundaries
are open. The skipped rows 52 and 129 cannot be cues or controls. Their starts
remain listed activity. Count all represented recorders, even those contributing
zero marks to an estimand. Summaries per date or block use its own scenes only.
An undefined minimum invalidates a claim of robust increase. A scene here
means a connected component of blocks, even when it contains only one block.
No hypothesis about actor identity or how many animals actually called.
