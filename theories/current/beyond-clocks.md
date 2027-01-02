# T-2899 · Do two sperm whales end their dives close together more than their own clocks allow? A small lead in one group

@Danikanik with Claude Code (Claude Opus 5.6) · [#2899](https://github.com/DenisSergeevitch/whales2human/pull/2899) · 25 December 2026, corrected the same day after review · [plan, pushed before the score](../../experiments/beyond-clocks/plan.md) · [output](../../experiments/beyond-clocks/output.txt) · [checks](../../experiments/beyond-clocks/checks.txt) · [corrected chance](../../experiments/beyond-clocks/dealt.txt) · [replay](../../experiments/README.md#beyond-clocks). Parent: [T01](dive-intention.md)

**Perhaps, by 3 to 5 in 100, and only in one group of four whales.** We counted every tagged pair with a known clock. When two whales began a dive within 25 minutes of each other, they ended it within five minutes of each other in **34 of 100** cases. With every dive start kept and each whale's dive lengths dealt anew within the same three or six hours, **28 to 30** remain. That leaves **+3.3** (95% range -0.3 to +6.9) or **+5.4** (+1.9 to +8.8).

**Corrected: we had said 25 expected and +8.8 left.** Our formula left out that a dive has to end before the whale's next one begins. @DenisSergeevitch found that it reports a surplus even when nobody follows anybody. So the planned vote, which passed at +8.8 (+3.5 to +14.0), was scored against too low a chance and **does not count as shown**.

**Where the rest sits.** In 91 of the 304 pairs the whales also began their *next* dives within five minutes of each other. They had ended the dive before together in 80 of 100, 53 to 59 by dealing. All other pairs did so in 14 of 100, 18 by dealing. Coming up together and leaving together again look like one meeting at the surface. The record does not say which of the two comes from the other.

**It says nothing about sound.** The four whales carried no microphone. Food met together, one whale waiting for another, or a call would all look like this.

## The count

A pair is a dive of one whale and the nearest one of the other, chosen by their beginnings only. *Together*: they end within five minutes of each other. *Left*: together less expected, in 100 pairs, half days of the four whales put right (see below).

| | Pairs | Together | Planned formula expects | **Dealt within 3 h** | **Left** | **Dealt within 6 h** | **Left** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **All** | 304 | 34 | 25 | **30** | **+3.3** (-0.3 to +6.9) | **28** | **+5.4** (+1.9 to +8.8) |
| **Four whales, Gulf of California 2007** | 242 | 35 | 25 | 31 | +3.8 (-2.1 to +9.8) | 29 | +5.9 (+2.0 to +9.7) |
| **All others** (vote 2) | 62 | 27 | 23 | 26 | +1.2 (-7.2 to +9.6) | 24 | +3.4 (-5.3 to +12.1) |

Blocks of 1.5 hours leave +1.8 (-0.7 to +4.4), of 12 hours +6.8 (+3.2 to +10.5). In short blocks many pairs keep their own two lengths (13% at 3 hours, 34% at 1.5), which hides a part of a true link. Without them 3 hours leave +4.0 (-0.7 to +8.7).

**Vote 2 stays as it was: not shown elsewhere** (+4.6, -6.9 to +16.2 by the formula).

## What was wrong with the formula

It asked how often the whale's *other* dives of the same hours, put in this place, would have ended near the companion's. It allowed only those that fit before the next dive. But a long gap before the next dive is itself a sign of a long dive. When two whales leave together next time, their gaps are alike, and so are their lengths, without any link beyond the starts.

| Worlds in which nobody follows | The formula still leaves, all pairs | Four whales |
| --- | ---: | ---: |
| Lengths dealt within 3 hours, each fits before the next dive | +4.8 | +5.3 |
| The same within 6 hours | +3.0 | +3.6 |
| The same within 12 hours | +1.8 | +2.2 |
| Within 3 or 6 hours, not made to fit | +1.0, +0.6 | +0.7, +0.4 |

Our test with made-up ends dealt lengths over the whole record and could not show this. In dealt worlds the formula reaches the +8.8 of the record in 3 of 100 (3 hours) and 3 of 1,000 (6 hours). So the direction holds, the size does not. The [second program](../../experiments/beyond-clocks/second.txt) uses the same idea of chance, and its +8.4 is no support for the size.

## Trying to break it

- **Every encounter alike:** +0.6 (-11.6 to +12.7) by the formula, above 0 in 6 of 14.
- **One group is one group.** Half days of the same four whales are not separate encounters. The ranges above are narrow because of them.
- **Not the same depth alone.** With the depth of each dive given, the formula leaves as much in the four whales (+9.4) as without it. It has the same fault.
- **Not one cue that comes late or early.** With the companion's *next* dive in place of the true one, 25 in 100 end together, 24 expected by the formula.
- **Other whales of that sea, 3 to 20 km apart, a week later:** +0.1 (-4.1 to +4.3) by the formula, 179 pairs. This is weaker than it looks: whales far apart do not leave together, so the fault of the formula hardly touches them.
- **Within the group it leans on one whale.** Without 4405841 the formula leaves +6.3 (-0.6 to +13.2) over all pairs.
- **The 24 pairs by clicks lean the other way** (-6.1 by the formula).
- **A second mistake in the frozen program.** 18 pairs of two of the four whales got a block of their own, though they fall into two of the half days. The tables here have it right. Put right in the planned score, the four whales reach from -2.1 to +21.8.

## What was known before

No pair is new. [T-2405](up-together.md) had counted 30 joint returns of the same four whales after dives begun more than five minutes apart, 19 to 24 by chance. [T-2477](companion-done.md) found that they stop half a minute to a minute sooner once a companion has finished. [T-1434](../failed/end-together.md) had the pairs off Dominica at p = .22 with its stricter choice of dives. New here: all pairs in one count, chance from the same hours, and what the next start gives away.

[T-2599](joint-silence.md) found +8.0 (-0.7 to +16.9) in the Gulf of Mexico in the same unit, [#2782](https://github.com/DenisSergeevitch/whales2human/pull/2782) +1.1 (-0.9 to +3.2) off Oregon, each with its own way to set the chance. We did not check these for the same fault. *Added 2027-01-01:* [checked](fast-silence.md) by @rashevskiivv ([#5536](https://github.com/DenisSergeevitch/whales2human/pull/5536)). Where nobody follows anybody, their chance leaves only +0.2, so they do not have it. But if all hunts share a strong hour, running long or short together, it leaves +6 to +7, as the chance of this page might.

## For the next test

- **Print the chance of the two clocks first, and keep every start.** Within five minutes, 28 to 30 in 100 come for free here, not 25.
- **Try the score on worlds in which nobody follows,** dealt within a few hours and not only over the whole record.
- **One vote per encounter.** Only new companions narrow the range, more hours of old ones do not.
- **To tell food from company:** record sound and depth of two near whales, and a third one hunting a few kilometres away.
