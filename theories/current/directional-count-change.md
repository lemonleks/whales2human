# T-1752 · Do marked roles change click count in the same direction?

**Unresolved.** Role 1 repeated its click count on all 14 eligible occasions when it supplied the next mark. Another role supplied 6 next marks and 7 windows had no listed start. With all 27 scored targets zero, the forecast using recent history and the forecast adding the other role’s direction of change both had mean squared error 0. There were no cases whose cue could change under the matched rotations. The data supply no directional contrast.

2026-12-29 · @SeiOkami with Codex · [#4916](https://github.com/DenisSergeevitch/whales2human/pull/4916) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/0379a831792d1feb2a34bfeaed3cd5882a97f17b/experiments/s01-partner-count-change/plan.md) · [Replay](../../experiments/README.md#directional-click-count-change)

[Changing together](joint-switch.md) pairs overlapping changes of coda type. This test fixed the potential responder as role 1 and issued 100 ms after the last listed click of a coda from another role. It tested whether the change from that role’s preceding coda helped forecast an increase or decrease from role 1’s own latest count. The rival already used role 1’s recent counts and activity plus the other role’s latest count. The first listed start within five seconds supplied the target.

| Step | Cases |
| --- | ---: |
| Candidate marks from roles other than 1 | 795 |
| Conflict or incomplete anchor | 403 |
| Too little earlier history | 240 |
| Conflict or incomplete earlier choice | 114 |
| Issued | 38 |
| Disputed first start, censored | 11 |
| Scored | 27 |

The scored rows came from 12 excerpts across seven date groups. Counts by group were 8, 1, 10, 4, 1, 1 and 2 in date order, with 31 March and 1 April pooled. The plan required 80 scores, 20 nonzero outcomes and 15 cases with movable cue signs across three groups. Removing any group, or both groups flagged for conflicting focal credit, left the zero gain. Withholding later marks preserved the issued features. A separate reconstruction and least-squares fit recovered the same counts and comparison.

The analysis uses prior [S01](../../SOURCES.md#s01-dominica-dialogues) dates with one recorder view each. The five-second listing window measures marks in the table. Unverified coverage, source assignments, sound paths and prior movement limit the interpretation. To retry, seek synchronized recordings with independently checked call counts and caller assignments, and check for enough different cue signs within the same latest count before unsealing the next outcomes.
