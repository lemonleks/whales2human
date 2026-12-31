# Could the sound have ended by issue time?

T-4475 · 30 December 2026 · post-score timing audit. The [first plan](plan.md)
assumed a CODA onset in [t−1,t) could be recognized at t. The estimates and
the six adjusted entry cases are already known. The following check uses
no forecast errors and makes no selection on later depth or the result
beyond reproducing the original roster. No modification of a score.

Within each originally indexed onset minute on S2648R v1, keep every
qualifying annotation, including overlaps. A complete row has a known,
finite, nonnegative duration, and its end (start + duration) is no later
than t in seconds on that recorder's original clock. A mark that finishes
exactly at t counts as complete, but report the boundary separately.
Missing or invalid durations count as unknown for this check, even though
the reproduction used zero for missing durations. Report how many minutes
have at least one complete row, only unfinished rows, or no known completed
row and some unknowns. Give minimum and median slack in seconds to t from
the earliest known end at or before t. Report unknown and late rows.

Report all indexed candidates, eligible marks, marks with a baseline and
marks with a supported earlier comparison for each endpoint under UTC
grouping. Preserve group counts of the exclusions. For the main entry
roster and the six changes, any minute with no verified completed row
limits a whole-coda interpretation to a retrospective annotation. Do not
drop it or move t. Even a complete row cannot establish recognition latency,
reliable classification, clock accuracy or a listener hearing the sound.
