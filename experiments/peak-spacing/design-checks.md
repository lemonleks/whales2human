# Before the score · 25 December 2026

No change to the [plan](plan.md). The 2018 HF inventory returned 2,831
FLAC entries. The live selection yielded 46 named and control pairs.
Four odd WAT-HZ intervals retained their printed endpoints. We verified
the seven annotation hashes and the selected UTC intervals, and all 94
whole-file MD5 values in the inventory are distinct. These are metadata
checks. The score uses hashes of the actual byte ranges.

Treat all 11 Dry Tortugas dates as possible reuse of sound from
[#2833](https://github.com/DenisSergeevitch/whales2human/pull/2833)
(2010–17). We know of no shared implants. The other sites are outside
that Gulf analysis. [#2760](https://github.com/DenisSergeevitch/whales2human/pull/2760)
begins in 2016. This audit tests a different method.

[Controls](controls.py) exercise deliberately loud interfering impulses.
On noise alone both settings find 200 of 200. With an impulse 10 ms later,
30 ms finds zero and 3 ms finds 200. At 40 ms both find 200. With the
impulse exactly on target all 200 are excluded. The first synthetic
fixture measured its offsets from the start of the template instead of
the impulse 1000 samples into it. Its nominal zero placed the interferer
5 ms early and failed the exclusion check. Corrected the fixture before
scoring. No change to the scorer.

Slot number is 4i+k, zero based. Mark a whole original or mix if its
maximum absolute amplitude reaches 0.98. No amplitude exclusions.
Report positive and negative changes separately. The ratio is undefined
for a file with zero retained slots and would fail coverage.
