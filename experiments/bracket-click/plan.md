# When should we move a hidden click off the midpoint?

@AlexandrYZ with OpenAI Codex · 2026-12-31 · exploratory annotation test

[**T-654**](../../theories/failed/hidden-time.md) estimated click four
in seven-click calls outside the Mediterranean. We share no recordings
with that test. If smooth changes in pace help only when the two
visible gaps bracket the mean of the two hidden gaps, switching to
midpoint elsewhere should beat both fixed rules on independent sets of
five-click calls in the western and eastern Mediterranean.

A single long pause at one edge can mimic gradual slowing. But even
when the gaps bracket the mean, that pause could be a separate part
of the rhythm. Then following its direction can make the estimate
worse. [T-1008](../../theories/current/hidden-time.md) used this
catalogue for longer sequences and a different hidden position.
[T-780](../../theories/failed/splice-slot.md) asked whether to edit.
Here the missing position is **given**. No edits to the catalogue.

## Recordings

Use only Hersh et al. (2026), [S782M](../../SOURCES.md#s782m-mediterranean-dialects),
[analysed codas](https://osf.io/download/hvj6k/), SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
The Balearic and Hellenic teams recorded different encounters. File
sets are disjoint. Drop **both** dates in both regions that appear in
both full inventories (23 and 24 July 2006). No pooling, training,
reserved batch or other views from S28M or [S19](../table-overlap.md).
Keep every file on a calendar date together. Use years for uncertainty
so neighboring days from one visit stay together. Unknown repeat
animals, common annotation practice and year effects limit transfer.

Before scoring I inspected previous studies, schema, checksum, file
overlap, date and count coverage and zero padding. No hidden times
or model errors inspected. These are previously studied recordings,
including [duplicate checks](../mediterranean-repeats/README.md).
This audit can resolve a timing error tradeoff on these annotations.
It cannot pass a translation check. No independent recipient, identity,
echo, arrival or follow-up information is available here. Neither
silence nor a genuine loss can be inferred.

1. Remove the [33 second copies](../../SOURCES.md#s782m-mediterranean-dialects)
   by codanum (135–148, 278–279, 1029–1030, 1032–1038, 2976,
   3090–3092, 3095–3096, 5917, 6101). Require nclicks = 5,
   a complete valid year/month/day agreeing with date (m/d/y),
   then exclude shared dates. All remaining dates per loc (BAL, HEL)
   enter separately. List dates even if no case survives in the local audit.
2. Require four positive finite gaps in seconds, ICI5–9 zero.
   Ignore type, duration and all later calls. Write the gaps as a,b,c,d
   and hide click three so only a, S = b+c and d are visible after
   click five. As in T-654 require a,d ≥15 ms and S ≥30 ms.
   Count any shorter hidden components after selection. Do not
   select by the answer. In CSV order skip near repeats within
   date if a and d each differ by ≤2 ms and S by ≤4 ms from
   the same previously retained call (visible resolution check adapted
   from T-654). No further abstentions.

## Decision

Estimate b in ms. Midpoint M = S/2. The local rule L from T-654
clips M + (a−d)/6 to [0,S], exact for gaps in arithmetic progression.
Use L when min(a,d) ≤ M ≤ max(a,d), otherwise M. Compare to M and
L on **all** retained calls. Also reverse a,d in the switch as a
direction control. Show both subsets to isolate where each gain arises.
Check with artificial gaps (100,110,120,130), (100,100,100,100)
and (100,150,150,120) ms before scoring. Expected switch errors are zero.

Average absolute errors first within recording date then equally over
dates per basin. Report wins/ties/losses against each fixed rule
and every miss locally by codanum. Gain = rival error minus switch error.
Resample whole calendar years with replacement as many as observed,
retaining date weights within each draw. Use 10,000 draws per basin
(Python Random(654), reset, choice from sorted years), sorted indices
249 and 9749 for paired 95% ranges. Also omit each year in turn.
These are descriptive with few years.

Require ≥10 dates, ≥5 years and ≥10 cases on each side of the switch
in each basin. Otherwise inconclusive. A useful rule must save ≥1 ms
(a full millisecond on average to justify an extra decision) against
**each** fixed rule in **both** basins, with lower bounds above zero,
positive gains after dropping any year and smaller error than reversal.
Retire that prediction if any adequately covered comparison has upper
bound below 1 ms. Otherwise unresolved if it misses a guard. No tuning.
Run `python3 -I experiments/bracket-click/score.py codas.csv --audit`
and independently reconstruct click times and verify all decisions.
