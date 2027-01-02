# Does a linked Hawaiian sighting cover the call?

2027-01-01 · @Anatolt with OpenAI Codex · [T-1539](../hawaii-codas-card.md) follow-up for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)

[Pacific arrival](../../theories/current/pacific-arrival.md) linked three group
sightings to recordings. On those same three encounters I will check whether
the visual times fall near a buffered coda candidate from the linked detection,
or the link identifies only the wider encounter. Neither that study nor
[the earlier source check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8009803818)
claims to have followed individuals. [CalCOFI](../../theories/failed/calcofi-clock.md)
tested a similar clock question in a different survey.

## Fixed sample

Use every multi-whale group in the original [#55 plan](../pacific-arrival-plan.md#before-hearing-the-clips).
Exclude its two single-sighting controls and four acoustic extensions.
No replacement if a link fails. These are exploratory, already used dates
in [S08](../../SOURCES.md#s08-hawaiian-array). Keep all channels, sightings,
continuations, excerpts and reannotations of a field encounter and date
together, including local days crossing UTC midnight. No training, reserved
dates or independent replication. Prior inspection covered the plans and
published results, the archive descriptions, schemas, example values,
the encounter mapping and code, before computing the time joins.

| UTC date in 2017 | Cruise | Detection | Sighting | T-1539 encounter key | Field group |
| --- | --- | --- | --- | --- | --- |
| Jul 16 | 1706 | 53 | 23 | 2017-07-16 | 1706-41 |
| Sep 18 | 1706 | 291 | 137 | 2017-09-18 | 1706-285 |
| Dec 1 | 1705 | 420 | 160 | 2017-12-01-420 | 1705-420 |

## Before counting

1. In the [NOAA workshop release](https://www.soest.hawaii.edu/ore/dclde/dataset/)
   join by cruise and sighting ID. Require one matching odontocete detection
   with species 46 in any species column, the indicated sighting and one
   matching visual row of that species. Read both detection bounds in UTC
   as printed, including endpoints. Interpret the end column by the archive
   definition of last detection, despite the repeated word "start" in ReadMe.
   Convert visual local date and time to UTC by adding the detection's
   UTC minus ship-local start, rounded to the nearest second. Require
   agreement with both the nearest GPS record at or before and the nearest
   at or after the sighting on that ship's local clock, each within 60 s.
   Report a failed link or clock check as unresolved. Never use beam time,
   ship position or array depth as a whale observation.
2. Count every [candidate](../hawaii-codas.csv) with the exact key. Also
   report the subset with likely ≥0.5 and no endfire flag on **all** dates
   ([card](../hawaii-codas-card.md#where-the-table-may-be-used), conservative
   reading). The score uses later clicks. This is retrospective only.
   Use [minutes](../hawaii-codas-minutes.csv) of that key. The origin is
   midnight UTC of the key's date. [The finder](../hawaii_codas.py) uses
   [whole-second filenames](../array_codas.py). Map each endpoint to the
   latest minute start at or before it, then add its offset to the full
   filename time including milliseconds. Require each endpoint within that
   file's sample span and the entire corrected candidate in the linked
   detection. Report unmapped rows separately. In particular do not inherit
   detection 287 just because it shares a key with 291.
3. For each listed minute read NOAA FLAC STREAMINFO. Require 500 kHz,
   six channels and a positive sample count. Check that the corresponding
   array row lists six hydrophone distances at file start. Stop for missing
   inputs. Join adjacent qualifying half-open file spans only where they
   touch or overlap on filename UTC. Use actual frames divided by rate,
   including short files. Count a buffered row if one continuous span covers
   [first click −60 s, last click +60 s). The minute on each side follows
   the [CalCOFI screen](../calcofi-clock/plan.md). Allow recorded margins
   outside the detection. Count how many also fit entirely in the five
   [#55 files](../pacific-arrival.sha256) for that date. These are nominal
   recording spans. The [July front-phone warning](../../tools/known-faults.csv)
   prevents inferring channel quality from a header.
4. Compare the number of ID-linked encounters with the number having at least
   one buffered candidate whose window contains the visual time (inclusive
   for this point comparison). Expect fewer. Equal counts would overturn
   that expectation. Give counts for all rows first and screened rows second.
   For each group report the closest buffered row by distance to its call
   interval (ties to earlier start), and the smallest symmetric radius about
   the visual timestamp that could contain a whole buffered window. Vary the
   visual point by up to 60 s in either direction and count possible hits,
   a stress test for minute reporting, not a measured error bound. Check
   the result without each date. Independently recount from original rows.

## What could this study detect?

Only a mismatch or opportunity in recorded time. Even one eligible listener
window would require independent caller A and distinct whale B assignments,
bounded clock and travel errors to B, and continuous observations of B's
movement from 60 s before the first arrival through 60 s after the last,
including uneventful follow-up. Check the released fields for those links.
Abstain if any are missing. One group sighting, bearing or second microphone
cannot suffice. No dive prediction, absence test or progress check is at stake.
The [movement question](../../theories/current/listener-summary.md) would
require comparing B's prior behavior and shared conditions with and without
A's cue, checking for a departure already under way.

Replay target from the root with Python and openpyxl, using an external cache:
`python3 -I experiments/hawaii-sighting-clock/audit.py CACHE`.
