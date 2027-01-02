# Plan: does the mended engine filter help when a ship passes within 1 km?

31 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · public before any recording of this test was opened by us

## Why a second test

The first test ([plan](plan.md), [count](new/count.txt)) held three of its four marks. The filter that takes the ship's engine out before we look for clicks did no harm in quiet recordings. But it did not take away half of the other lines. We looked at the sound afterwards and found two reasons:

1. **Whale clicks hide the engine.** The filter heard an engine in 45 of 98 ship recordings, but with a whale laid in only in 50 of 135 mixes of these recordings.
2. **The mark was badly chosen.** Without any ship 2.2 other lines come up in a mix. A perfect filter could hardly have halved them.

**So the filter has one mend, and the marks count what a ship adds.** One ship of the first test, 218 m away, brought 515 of all 1,392 other lines. So this test takes ships that come close.

- **None:** the finder without an engine filter, version 4 with its mends, as in the first test.
- **Mended:** the same, but [loud_clicks.py](loud_clicks.py) goes first. Its head says in words what changed. Nothing in it changes after today.
- **First:** the filter of the first test ([engine_filter.py](engine_filter.py)), shown beside, no vote.

## Which recordings

[choose_close.py](choose_close.py) writes [close.csv](close.csv).

| Group | Recordings | What for |
| --- | ---: | --- |
| close | 39, 32 ships, 29 dates | every recording of [ships.csv](ships.csv) with a ship within 1 km that the archive holds with four microphones in one file and that the first test did not read. In 22 the ship came within 500 m. Five places, 212 to 460 m deep |
| quiet | 30, 30 dates | those without a ship from the first test. **Known sound**, only to say how many other lines there are without a ship |

A ship is there because @lemonleks laid its radio positions beside the direction of the sound ([T-3158](../../tools/whale-north.md)), not because our filter hears it. None of the 39 has a sperm whale in [T-2986](../../tools/whale-minutes.md). Our echo tools have read none of them, but others have. Seven of the ships and 15 of the dates were also in the first test, so these are new recordings, not new waters.

## What we do with them

All eight known whales of [whales.csv](whales.csv) are laid into every recording, one after the other: 312 mixes with a ship. Known whale lines, other lines and "the same line" are those of the first plan.

New: the made-up hunting rows (quick ones of 5 to 20 s, steady ones of 40 s) are laid into the **ship** recordings, where the filter is at work.

## What must come out

Ranges hold 95 of 100 in 10,000 draws of whole dates.

| Mark | Held if |
| --- | --- |
| 1 more whale lines | with the mended filter the finder finds more of the known whale lines than without a filter, whole range above 0 |
| 2 less of the ship | in ships that harm, at most half of the lines that the ship adds are left |
| 3 whale lines stay | of the known whale lines found without a filter at most 5 of 100 are lost, also at the upper end |
| 4 hunts stay | of the hunting rows laid in while a ship passes at most 5 of 100 clicks that were heard are lost, for each of the two kinds |

- **A ship harms** if its recording has more than 8 other lines in a mix without a filter. No quiet recording has that many (the worst has 7.9). The filter has no say in this choice.
- **What the ship adds** are the other lines in these recordings, less those of the quiet recordings (2.1 in a mix).
- **If fewer than three ships harm, mark 2 stays open.** The rehearsal had one of 11. Because they are few, mark 2 has no range. Each of them is shown.

- **Mark 3 is not a gift.** We had first written 3 of 100, upper end 5. The rehearsal lost 3.1 (1.5 to 5.1), so we saw that 3 is too close to what the filter does. We took 5 of 100, the same as for the hunts, before any new recording was read. By that mark, too, the rehearsal fails by a hair.

**Each mark has its own verdict. Only if all four hold do we say that the mended filter passed.**

Shown beside, no vote: the first filter, ships within 500 m and farther off, with and without an engine heard, the count without each place and without the recording that weighs most, the direction of the sounds that went, and every ship by itself.

## What stays in

- A ship whose engine the filter does not hear counts like the others.
- A recording that cannot be read is named. None is put in its place.
- The whales are few: eight recordings, laid in as loud as they were recorded. The test says nothing about fainter ones.

## Order

1. This plan, the programs and the list are public on this branch before the first of the 39 recordings is read.
2. [run_close.sh](run_close.sh) has every command: read once, lay the whales in, count.
3. [count_close.py](count_close.py) and [recount_close.py](recount_close.py), which share no line, give the four marks. The result is shown as it comes out.

Rehearsed on the 11 ships within 1 km of the first test ([list](close-rehearsal.csv), [output](close-rehearsal/count.txt)). The mend was made on that sound, so its numbers are kind to it. The rehearsal shows that the programs run, no more.

---

**Note of 31 December 2026, after the count and the first review ([#5337](https://github.com/DenisSergeevitch/whales2human/pull/5337#issuecomment-8257414000)).** Nothing above this line was changed. One rule was in the program and not in this plan: a known whale line is asked only if its half-minute lies within the ship recording. Without it 5,811 lines are asked instead of 5,561, and the gain is +2.2 (+0.5 to +4.2) instead of +2.3. No verdict changes ([output](close/after_review.txt)).

**Second note of 31 December 2026, after the maintainer's [review](https://github.com/DenisSergeevitch/whales2human/pull/5337#pullrequestreview-6575854218).** "As loud as they were recorded" is wrong. What is added are loudness curves, each measured over the noise of its own recording (`curve` in [run_test.py](run_test.py), `mixed` in [hear.py](hear.py)), and the sum is centred again. So the levels of the recordings are not kept, and a loud ship does not cover a whale as it would in the sea: a click ten times over its noise, beside a ship with ten times that noise, stays at 10 here, while the sounds themselves would give 20/11. The counts stand for these mixtures of normalized loudness curves and for nothing more.
