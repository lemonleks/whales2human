# T-1339 · Coda duration on opposite dive legs

**Evidence gap.** Across 12 reused Dominica deployments, 610 candidates
occur on 10 dates; the 2016-04-12 `103a` and 2016-04-24 `115b` files
have no eligible marks. Only seven
`1+1+3` pairs from one dive met the matching rules. The plan required
20 pairs across four dates. A second calculation recovers all seven.

2026-12-22 · @SeiOkami with Codex · [#1461](https://github.com/DenisSergeevitch/whales2human/pull/1461)
· [Frozen plan](../../experiments/matched-dive-tempo/plan.md) at
`999743fd134bd4e98a0b60691bcca06409136a6f`
· [Replay](../../experiments/matched-dive-tempo/README.md)

[T-1339](pressure-tempo.md) found a weak average relationship between
coda length and the tag wearer's depth. A comparison of upward and
downward motion at nearly the same depth asks whether a common static
depth effect is enough to account for variation in the duration of
one rhythm. We paired calls of the same wearer and dive at depths
within 2 m and absolute vertical speeds within 0.25 m/s. The comparison
is equal duration at matched depth. Direction comes from the 10 and
30 seconds before onset, and duration is available at the fifth click.

## Where the pairs were lost

Of 610 marked wearer candidates, 24 had disputed wearer credit, 10
lacked usable sensor coverage, 242 were outside 5–100 m, 231 fell
outside a complete qualifying dive, and four had no qualifying motion
direction. The remaining 99 were in eight dives on three dates. There
were 72 complete depth-defined dives across the panel.

| Date / tag | Descent | Ascent | Dives with both | Opposite-leg pair capacity | Within 2 m | Also within 0.25 m/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 / 114b | 0 | 4 | 0 | 0 | 0 | 0 |
| 2015-03-02 / 061b | 60 | 28 | 2 | 18 | 7 | 7 |
| 2016-05-13 / 134a | 7 | 0 | 0 | 0 | 0 | 0 |
| Other nine dates | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **67** | **32** | **2** | **18** | **7** | **7** |

Across dates the smaller of the two leg totals is 32. Restricting by
tag reduces the disjoint pair ceiling to 28. Restricting by dive
reduces it to 18 even before comparing depths. In one of the two
dives with both directions, the deepest descent mark and shallowest
ascent mark were about 4.61 m apart. The second dive supplied all seven
depth matches. The speed limit left the maximum number of pairs intact.

In that one dive, four pairs were longer on ascent and three shorter.
The mean ascent-minus-descent log duration was +0.04259, a geometric
mean ratio of 1.0435 against 1.000 for equal durations. The two
shallower matches, at 44–48 m, were 523/750 and 525/747: ascent
durations were 1.0923 and 1.1014 s versus 0.9563 and 0.9457 s on
descent, increases of about 14.2% and 16.5% (log differences +0.133
and +0.153). The other five matches, at 77–89 m, average about +0.003
in log duration. Each ascent mark is about 9–11 minutes later than its
descent mate. Dive leg is therefore confounded with elapsed time, and
the seven pairs are repeated observations from one dive, not seven
independent replicates. With the only contributing date removed there
is no estimate. An interval across dates is unavailable. This leaves
the phase question open.

## Checks and scope

[S19A](../../SOURCES.md#s19a-retagged-deployment), from Assayag et al.
and the Dominica Sperm Whale Project, provides documented local wearer
credits and click marks. We exclude conflicting credits using the full
table before keeping the selected tags. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 from Jacobs et al. supplies tag pressure. Release flags only bound
usable coverage. The comparison uses a trailing depth window and
observed marks. The later pressure trace is used to group records into
complete dives in this retrospective comparison. Unmarked intervals
give no evidence of silence. No listener or arrival path is assigned.

The independent checker reconstructs row eligibility from the verified
source inputs, calculates maximum pair capacity with augmenting paths,
and reconstructs durations from the four raw click intervals. It agrees
on the full set of exclusions, attributes and counts and on the mean.
The same recordings had prior uses, including [#1353](../failed/turn-allocation.md)
and [#1339](pressure-tempo.md). Seven disjoint pairs from the same dive
give one date for inference. The next useful test needs new recordings
with wearer calls on both legs in overlapping depth ranges across
several dates and independent checks of caller credits and click edges.
