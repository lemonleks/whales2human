# Does the 8 ms agreement rule throw away good estimates?

30 December 2026 · @raphaelorlev with Claude Code · instrument check, follow-up to [T-4710](../../theories/failed/buoy-votes.md)

**Closest result, shared data and distinction.** T-4710 let two buoys vote on when a pulse reaches a third. When their two estimates differed, the rule fell back to local tempo and lost seven hits net over 16 conflicts. @eugeneasib [asked](https://github.com/DenisSergeevitch/whales2human/pull/4710#issuecomment-8184264694) which part of the veto did that, the 8 ms cutoff or the physical limits (distance between buoys and the ±2 s window), and proposed a check on fresh dates. If the cutoff is to blame, trusting one witness in a conflict should win back hits on dates that did not suggest the change. If conflicts mark wrong matches, it should not.

## Already seen

* **Part 1, before this plan was written.** From the published T-4710 estimates and the buoy tracks we listed all 16 conflicts. Every one differs by more than 8 ms (8.06 to 11.81 ms) and passes both physical limits. This part is descriptive and has no pass mark.
* **Part 2, not computed when this plan was committed.** Neither the number of double offers nor of conflicts nor any score of a two-witness rule on the dates below. An attempt to count them stopped on an array length check before producing any row.
* These dates are **not untouched**. We scored a different rule on them, one early witness and only earlier arrivals, in [T-4908](https://github.com/DenisSergeevitch/whales2human/pull/4908), and know its totals per date. Other studies used the same files. They are new for this rule only, and share no date with T-4710.

## Data

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues, ETH Zürich, 2026, CC BY 4.0. From the eight 120 s sections of T-4908 take the [six](sections.csv) with at least three buoys that have side channels A, B, C: 30 November (buoys A, B, C) and 7, 10, 11, 14 and 15 December 2023 (all four). Two other sections have two such buoys and cannot supply two witnesses for a target. Arrays are the converted 16 kHz channels of T-4908, checked against [their hashes](arrays.csv).

## Rules

Everything not listed here is [the T-4710 method](../buoy-votes/plan.md), run through its own `detect.py` and `predict.py`: detector, histories of four marks, links within 6 ms, travel limits, cyclic choice of two witnesses, offers, local median fallback.

* Sections last 120 s. Target anchors lie in [8,112) s, witness anchors in [6,114) s. A buoy without side channels is never a witness or a target.
* **Old rule.** Midpoint if two offers agree within 128 samples (8 ms) and the witness marks pass the physical limits. Otherwise local median. One offer is used alone.
* **New rule.** The same, except when both offers pass the physical limits and differ by more than 8 ms: use witness 2. A pair that fails a physical limit still falls back. Witness 2 is @eugeneasib's choice from the T-4710 dates. The slot is only cyclic buoy order, so we also report witness 1 in the same place, and the mean of the two as the expected result of picking at random.
* A conflict is labelled `apart` (more than 8 ms, physical limits passed), `limits` (within 8 ms, a limit failed) or `both`.
* Side channels alone make the estimates. They are committed before the Top channel is read for this study.
* Outcome: the first four-channel mark compatible with the anchor from 150 ms to 1.2 s after it. A hit is within 64 samples (4 ms). A missing mark, or one earlier than 0.35 s, is a miss for every rule.

## Decision

Average hits over accepted pairs within a date, then give dates equal weight. Two questions, answered separately:

1. **Does the cutoff cost hits?** New minus old. Only `apart` trials can differ. Needs at least 10 such trials on at least 3 dates. Then the cutoff is called costly if the difference is positive overall and after leaving out any one date. It is called harmless or useful if the difference is zero or negative.
2. **Does the new rule reach the original goal?** Its gain over the best of witness 1, witness 2, local median and last interval must be at least 5 percentage points, and positive without any one date. Needs at least 50 pairs on at least 5 dates, as in T-4710.

Below the required coverage the answer is **inconclusive**, whatever the score. No section, date or cutoff will be added afterwards.

This concerns timing at microphones. Species and callers are unknown, several buoys may hear the same reflection, and witness marks may come after the target. Nothing here shows what an animal heard.
