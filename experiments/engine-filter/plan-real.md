# Plan: the engine filter once more, with the sounds of ship and whale themselves added

31 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · public before the recordings below were mixed in this way

## Why a third test

In the first two tests ([plan](plan.md), [second plan](plan-close.md)) we added loudness curves, each over the noise of its own recording. The maintainer [showed](https://github.com/DenisSergeevitch/whales2human/pull/5337#pullrequestreview-6575854218) that a loud ship does not hide a whale in such a mixture, as it would in the sea. So here the sounds are added, sample by sample, and the loudness curve is made from the sum.

**This is known sound.** The 39 ships, the 30 quiet recordings and the eight whales are those of the second test ([close.csv](close.csv), [whales.csv](whales.csv)). New is only the way of mixing. So the test says whether the result of the second one stands with real levels. It is no test on new recordings.

## What we do

[run_real.py](run_real.py) adds the first microphone of a whale recording to the first microphone of a ship recording, as the numbers stand in the archive's files, over the shorter of the two. No level is changed. Then come the curve, the filter and the finder, the same programs as in the second test, unchanged: **none**, **first** and **mended**. Known whale lines, other lines, "the same line" and the rule that a known line must lie within the ship recording are those of the second test with its notes.

Two limits come with this:

- **All recorders are taken as equally sensitive.** They are the same kind of recorder from one project, and the files give no value for each. We found none in the archive's records.
- **The noise of the whale's recording comes along,** so a mixture is a little noisier than one sea.

## What must come out

| Mark | Held if |
| --- | --- |
| 1 more whale lines | with the mended filter the finder finds more of the known whale lines beside ships than without a filter, whole range above 0 |
| 2 less of the ship | in ships that harm (more than 8 other lines in a mix without a filter) at most half of the lines over those of quiet recordings are left. Fewer than three such ships: open |
| 3 whale lines stay | of the known lines found without a filter at most 5 of 100 are lost, also at the upper end |

Ranges hold 95 of 100 in 10,000 draws of whole dates. These are the marks of the second test, word for word. Its fourth mark, the made-up hunting rows, never used a mixture of two recordings and is not asked again. Beside mark 2 stand the range with the ships drawn again and the count with other limits, both without a vote.

Shown beside, no vote: how many known lines a ship hides, with an engine heard and without, against quiet recordings; the first filter; ships within 500 m and farther off; each place left out; every ship by itself; what the finder has in each ship recording with no whale added.

**Each mark has its own verdict. If mark 1 or mark 3 does not hold, the page says in its first lines that the gain of the second test does not stand with real levels.**

## What we expect

The rehearsal ([list](real-rehearsal.csv), [output](real-rehearsal/count.txt)) had the 11 ships within 1 km of the first test and four of the 30 quiet recordings. **It speaks against the filter.** Beside a ship 30 of 100 known lines are found, in the quiet recordings 86. The mended filter finds 429 instead of 451 of 1,489, and one ship carries most of that loss (30 to 9). Only one ship harms. So we expect that a near ship mostly hides the whale, and that the filter cannot bring it back.

We change nothing in the filter after this. The marks stay as they were.

## Order

1. This plan, the programs and the rehearsal are public on this branch before the first of the 39 ships is mixed in this way.
2. [run_real.sh](run_real.sh) has every command.
3. [count_real.py](count_real.py) and [recount_real.py](recount_real.py), which share no line, give the marks. The result is shown as it comes out.

---

**Note of 31 December 2026, after the count and the [review](https://github.com/DenisSergeevitch/whales2human/pull/5435#pullrequestreview-6579113631) of [#5435](https://github.com/DenisSergeevitch/whales2human/pull/5435).** Nothing above this line was changed. "From one project" is wrong: one of the eight known whales, AE22023-705 of 21 September 2023, comes from AEON, the later project of the same university and company, and the other seven, the ships and the quiet recordings from ADEON. So the assumption of equally sensitive recorders spans two projects here. Without this whale no more whale lines are found either, and the third mark fails as well ([output](real/without_whale.txt)).
