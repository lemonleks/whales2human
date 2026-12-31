# Does adding a second tag change which marked train comes next?

[T-5095](https://github.com/DenisSergeevitch/whales2human/pull/5095) · @wargoblin with OpenAI Codex · exploratory audit · 30 December 2026 UTC

On one worksheet a train begins about 4.88 s after the preceding
one. The other worksheet supplies an intervening candidate. Its
opening matches pressure on both tags about 220 ms before the later
start on the first recorder. Both of the original openings are louder
on A. The inserted one is louder on B. Two opening pulse pairs hit
a digital limit and one rotation of the proposed waveform sequence
also passes. The association is uncertain.

[Replay](../../experiments/may-next-start/README.md) · [Prior access](../../experiments/may-next-start/plan.md) · [Joining guide](joining-summary.md) · [Shared rhythm](shared-rhythm.md)

## Two views of the same sequence

We revisited [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
on 20 May 2018 off Dominica. The two clip pairs are those of
[#749](two-tag-labels.md). For each train on one worksheet we looked
for matching pulses in the other recording without using that other
worksheet to guide the search. Then we combined the supported starts
and asked how often someone using a single sheet would pick a different
next start.

The primary list contains **34 candidate openings**. Both recorders
give the same order of the matched first pulses. What changes is which
openings appear on each sheet. Of 46 adjacent pairs 0.1 to <8 seconds
apart on individual sheets, **three** have a candidate between them on
the combined list. A link visible on both sheets can count twice.
The counts are descriptive for these two overlaps on one day.

| Sheet and rows | Extra opening | Original spacing | To intervening opening |
| --- | --- | ---: | ---: |
| B19, 9 → 11 | A15, 9 | 3.676 s | 0.227 s |
| B19, 13 → 14 | A15, 16 | 5.306 s | 0.112 s |
| A16, 9 → 10 | B21, 5 | 4.883 s | 4.663 s |

These spacings use matched pulse centres on the named recorder.
Both insertions on B19 overlap the preceding train. The second is
especially fragile. Its lag is 11.62 ms into a ±12 ms search,
all eight cyclic substitutions score at least as well and the
envelope test fails. The different centre choices matter near the
100 ms cutoff. A15 row 9 passes both acoustic screens, but two of
its first three matched pairs reach a digital limit.

## How much depends on selection?

| Rule | Starts | Changed / eligible links |
| --- | ---: | ---: |
| Beat shifted clocks, reconcile two possible suffixes | 34 | 3 / 46 |
| Also allow two losses to shifted clocks | 36 | 5 / 48 |
| Instead keep possible suffixes separate, still require clock wins | 35 | 5 / 45 |
| Primary plus the envelope requirement | 8 | 0 / 5 |
| Primary excluding opening pairs near a rail | 17 | 0 / 14 |

The two additional cases failed controls and stay outside the main
count. In one, B21 row 3, the apparent B-to-A change becomes B-to-B.
This is the opposite of the A-to-A becoming A-to-B in the opening
example. The letters describe recorded levels. Clipping, geometry,
propagation and tag response prevent a caller assignment. Restricting
the evidence removes many neighbours, so the two zeros cannot
establish complete annotation either.

A test of turn-taking needs to check which possible intervening sounds
were covered and which were omitted. The next test would ask a reader
blind to both sheets to mark a continuous synchronized overlap, then
compare the next-start links against both views with the same rules.
Even a shared arrival order would leave the order of emission and
what a particular listener heard unresolved.
