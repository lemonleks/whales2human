# How many complete windows use distinct seconds of film?

1 January 2027 · [T-5552](https://github.com/DenisSergeevitch/whales2human/pull/5552)
· @eugeneasib with OpenAI Codex · exploratory sensitivity

The [earlier replay](README.md) admitted 13, up to 15 with a shared
offset and 17 with separate file offsets. We know those results. We
reuse the one Dominica birth, the same [S05](../../SOURCES.md#s05-birth-encounter)
and [S3694E](../../SOURCES.md#s3694e-birth-explorer) inputs and the
[original plan](plan.md). The minimum separation of 70/3 seconds
does not ensure that **55 seconds** of footage around each cue are
disjoint. If at least 15 can still fit even after excluding all reused
seconds, this objection alone cannot rule out the proposed count.

Keep exactly the earlier 40 spaced candidates, nine approximate
origins, 17 unjoined clips, both clip clocks, margins of 70/3 before
and 95/3 seconds after and the closed ±60 s offset range. Within any
one schedule, one clip must contain each full window. Prevent reuse
even across separate clips and audio files. Two windows may touch at
one endpoint. Select the largest subset with this property. Disjoint
footage still cannot establish distinct animals or encounters.

1. Audit raw counts, all intersecting window pairs and the largest
   disjoint subset at zero offset. On each clip clock, enumerate the
   endpoints and open gaps where the set of covered cues is constant
   for one shared offset. Report minimum, maximum, and total length
   of offsets reaching 15, with and without the disjointness rule.
   A single exact offset can qualify with zero length. No offset
   probability model is assumed.
2. With separate file offsets, compute an upper bound by summing
   within-file maxima. Try to attain it by taking the earliest
   optimizing offset per file, selecting windows in ascending end
   order, and checking for global conflicts. If they clash, report
   the size of the best disjoint subset at those offsets as a lower
   bound. Do not claim optimality unless both bounds meet. Repeat
   deleting one clip at a time in Explorer order on the filename clock.
3. Independently enumerate feasible offsets by direct containment and
   check the schedule via dynamic programming, including exact endpoint
   tests. Any upper bound below 15 rules out that many disjoint windows
   under the stated assumptions. Otherwise report feasibility or an
   unresolved gap. No behavior, hearing or caller identity scored.
