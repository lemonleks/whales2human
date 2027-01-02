# Plan: does it help to take the ship's engine out before we look for whale clicks and echoes?

31 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · public before any recording of the test was opened by us

## The question

A ship's engine beats many times a second. Our echo tools can take one beat for a click and the next one for its echo. Off California many false lines stood on such beats ([T-5021](../../discoveries/california-test.md)). **So a filter now listens for the engine first and takes its sounds out. Does the finder then find more of a whale's echoes, and fewer false ones, in ship recordings that the filter has never met?**

- **Old:** version 4 of our finder with all its mends (T-4607, T-5021) and a new mend for wide ticks ([wide_ticks.py](wide_ticks.py)).
- **New:** the same, but [engine_filter.py](engine_filter.py) goes first. Its head says in words what it does. Nothing in it changes after today.

The filter was made on known sound: California, the islands, 205 recordings of the US Atlantic. The rehearsal has seven of these with an engine. There it finds 295 instead of 222 of 364 known whale lines and leaves 66 of 1,415 other lines. These numbers are kind to it: the filter was built on this sound, and these seven were taken because we knew their engines.

## Which recordings, and who says that there is a ship

Not our filter. @lemonleks laid ships' radio positions beside the direction from which four microphones hear the sound ([T-3158](../../tools/whale-north.md)). [choose.py](choose.py) takes the recordings in which at least half of the 5 s blocks sound from within 20 degrees of the ship: 421, listed in [ships.csv](ships.csv). [test.csv](test.csv) holds what we read:

| Group | Recordings | What for |
| --- | ---: | --- |
| deep | 38, 24 ships, 20 dates | all at Blake Escarpment (868 m) and Savannah Deep (790 m) that the archive holds as one file with four microphones |
| shallow | 60, 60 ships, 38 dates | 12 by lot at each of five places, 212 to 460 m, every ship once |
| quiet | 30, 30 dates | by lot: no whale in [T-2986](../../tools/whale-minutes.md), 128 to 1,024 Hz quieter than at that recorder's middle, no listed ship within 6 hours. The archive cannot prove that no ship was near |
| whale | 3 | a listed ship and a sperm whale at once. Shown, no vote |

Our echo tools have read none of them. Others have, and other recordings of these recorders were in our practice. So these are new recordings and new ships, not new places.

## What we do with them

Almost none of these recordings has a known whale. So we lay known whales in. [whales.csv](whales.csv) has one recording from each of eight recorders ([donors.py](donors.py)). Each test recording gets three of them, one after the other, as loud as they were recorded. The two sounds are added as power, over the noise of both ([hear.py](hear.py)).

- **Known whale lines** are those that the finder has in the whale recording alone **and** that four microphones back.
- **Other lines** are all lines that it does not have in the whale recording alone.
- A line is the same if it stands in the same half-minute and within 4 ms.

Into the quiet recordings alone we also lay made-up hunting rows: quick ones of 5 to 20 s that speed up, and steady ones of 40 s with 15 to 60 clicks a second. The filter must not take them for an engine.

## What must come out

Ranges hold 95 of 100 in 10,000 draws of whole dates. The ship groups deep and shallow count together.

| Mark | Held if |
| --- | --- |
| 1 more whale lines | the new version finds more of the known whale lines in ship recordings, whole range above 0 |
| 2 fewer false ones | at most half of the old version's other lines are left in ship recordings, also at the upper end |
| 3 no harm without a ship | in the quiet recordings at most 1 of 100 known whale lines that the old version finds is lost, upper end at most 3 |
| 4 hunts stay | of the made-up rows at most 5 of 100 clicks that were heard are lost, for each of the two kinds |

**Each mark has its own verdict. Only if all four hold do we say that the filter passed.**

Shown beside, no vote: deep and shallow apart, near and far ships apart, with and without an engine found, every ship recording by itself, how many of the lines that went stand on whole beats, and whether the sounds that went come from the ship's direction more often than those that stayed. If under a third of the known lines is found in a ship recording, the finder there "cannot tell".

## What stays in

- A recording in which the filter finds no engine counts like the others. Many ships hiss without a beat, and then the filter can do nothing.
- Engines faster than 70 turns a second count, though the filter lost whale lines there in practice.
- A recording that cannot be read is named. None is put in its place.
- The steady row of 90 s, which the filter often took for an engine in practice (58 of 100 clicks lost), is a known limit and not tested here.

## Order

1. This plan, the programs and all lists are public on this branch before the first recording of [test.csv](test.csv) is read.
2. `run_test.py read` reads each recording once, `truth` and `mix` lay the whales in, `tables` writes the tables.
3. [count.py](count.py) and [recount.py](recount.py), which share no line, give the four marks. The result is shown as it comes out.

Rehearsed on known recordings ([rehearsal.csv](rehearsal.csv), [output](rehearsal/count.txt)). The rehearsal shows that the programs run, no more.

---

**Note of 31 December 2026, after the count and the first review ([#5337](https://github.com/DenisSergeevitch/whales2human/pull/5337#issuecomment-8257414000)).** Nothing above this line was changed. One rule was in the program and not in this plan: a known whale line is asked only if its half-minute lies within the ship recording. Without it 5,467 lines are asked instead of 5,014, and the gain is +1.2 (+0.3 to +2.4) instead of +1.3. No verdict changes ([output](close/after_review.txt)).

**Second note of 31 December 2026, after the maintainer's [review](https://github.com/DenisSergeevitch/whales2human/pull/5337#pullrequestreview-6575854218).** "As loud as they were recorded" is wrong. What is added are loudness curves, each measured over the noise of its own recording (`curve` in [run_test.py](run_test.py), `mixed` in [hear.py](hear.py)), and the sum is centred again. So the levels of the recordings are not kept, and a loud ship does not cover a whale as it would in the sea: a click ten times over its noise, beside a ship with ten times that noise, stays at 10 here, while the sounds themselves would give 20/11. The counts stand for these mixtures of normalized loudness curves and for nothing more.
