# Which edge changes the entry contrast?

1 January 2027 · @eugeneasib with OpenAI Codex · [T-5550](README.md)
· Exploratory after the [two known margins](method.md)

The change of sign could come from ignoring starts next to a coda or
from picking up new starts at the outer edge. These are different changes
to the directional comparison. Use the same previously examined 13 dates
of [S01](../../SOURCES.md#s01-dominica-dialogues) and the same
[T-3074 links](../../tools/coda-pairs.md). The labels use whole codas
and identify only local roles. This test makes no forecast at onset.

Start with the [review by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/5550#issuecomment-8287979416),
whose rounded endpoints on separated conversations are already known.
Test the eligibility used for each original margin both with and without
conversation boundaries. The [T-2595 audit](../../theories/current/one-name.md)
and [#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)
warn that several conversations in one recording can restart the role
numbers. Recreate the [pinned recording split](https://github.com/sergey-nechaev/whales2human/blob/355a0e3e9e181a0935fbae2f86cefbd915654bf7/experiments/conversation-borders/make.py)
from [S19A](../../SOURCES.md#s19a-retagged-deployment). For each S01
row, take Bout of the closest S19A onset on that tag after subtracting
7446.3 s on sw133a only. Sort S19A by seconds, integer Bout and row.
Compare the first at or after and last before the query, resolving an
equal distance by smaller Bout then earlier source row. Use binary64
for this mapping as in the reviewer script. Group by REC and mapped
Bout before the 12 s split. Keep S01 line numbers and T-3074 links.
Also separate only the 2 March 2015 recordings or only the 10 April
2015 recording to determine which change matters. No new sample or
improved identification is implied.

Use separated conversations throughout the edge analysis below.
Keep exactly the eligibility, matching, window reset and panel rules in
the [original plan](plan.md) and [implementation](method.md), including
dropping only the flagged final gap. Fix screening at the wider **outer**
bracket for all four readings. Never replace a control between readings.
For onset s, ending e, inner i and outer o, use the open intervals
(s − 5 − o, s − i) and (e + i, e + 5 + o). Test each combination
of 0 and 0.205 s for i and o. This deliberately varies width to isolate
one edge at a time. Count eligible rows changing either side separately
for flagged and unflagged codas, including rows never matched.

For each panel calculate after minus before on each matched flag, subtract
the mean over its controls and average across matched flags. Hold the
recorder fixed within scene for every comparison. Bound the four means,
the inner-only and outer-only changes relative to zero, the full change
and the interaction (full minus both single-edge scores plus zero).
Decompose the full change into the contribution from matched flags and
the negative contribution from their controls. Use the exact minimum and
maximum over nonempty panels. Report empty panels separately. These
are assignment limits, not sampling intervals.

Call one edge sufficient for reversal only if **all** its single-edge
scores are negative and all zero-margin scores are positive. Report
whether that test survives deleting each date block in turn, joining
090 and 091 as before. If no eligible panels, abstain. A reversal can
reflect the entry algorithm's initial empty history, segmentation or
edge timing. It would not establish a behavioral response.
