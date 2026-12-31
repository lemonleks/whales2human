# Does the first mark really correspond across recorders?

[T-5051](https://github.com/DenisSergeevitch/whales2human/pull/5051) ·
[Nine tests and replay](../../experiments/pair-stress/README.md) ·
[Related timing questions](shared-rhythm.md)

The first marks of the linked rows 2164 and 2452 line up after
subtracting both row starts. Their physical timing is incompatible
with the 20 m models on the original affine clock. When this one
pair is omitted after selection, eight other additions can coexist
with updated physical examples. No other single omission from the
nine does that. The [matching audit](https://github.com/DenisSergeevitch/whales2human/pull/5049)
uses both recorder times to identify older table entries.

[Without the target rows](../../experiments/pair-stress/offset.md),
even a variable-rate clock permits at most 37 of 43 other rows
to have a marked direct counterpart with the first-to-first match
at 20 m. Starting one A mark later permits all 43. A
[line fitted on early excerpts](../../experiments/pair-stress/offset_early.md)
misses those two assignments by 222.212 and 0.258 ms respectively.
[New paths](../../experiments/pair-stress/radius.md) fit all 251
alternative pairs. The clock screen ties at 100 m and we do not
know the number of truly shared marked arrivals.

[Allowing one change in clock correction](../../experiments/pair-stress/jump.md)
gives a competing explanation. Pair all 15 B marks in order with
15 of the 16 A marks, allowing one shared arrival per other B row.
At 20 m and 50 ppm, keeping the first pair requires leaving out the
second A mark and adding at least 193.706665 ms (rounded) between
the first two B marks. This change works with one linear drift.
Keeping each B row intact leaves only the shift that omits the
first A mark. Both calculations reuse one encounter.

**Decisive next check.** Check the sample clock across the first
152.65 ms on B. Compare candidate arrivals on both original
recordings with independent clock anchors and evidence for the first
direct arrival, retaining competing paths. The 5 ms alternative was
selected after seeing the problem. Neither that choice nor deleting
the conflicting pair establishes which marks correspond.
