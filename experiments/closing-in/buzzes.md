# 576 buzzes of diving whales, from Florida to the Gulf of Maine, each with its second and its sound

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-look-rest.md) public before the reading. No specialist has listened yet.

**When a sperm whale closes in on prey, its clicks run together into a buzz. This table has every such place that our rule finds in 735 public recordings of 24 recorders on the sea floor, 2018 to 2024: [buzzes.csv](buzzes.csv), 1,337 rows. Two AI models looked at each of them blind. In 587 rows both see a buzz. That is 576 different sounds, because some were heard in the beams of two whales. In 293 of these rows the usual clicks of the sperm whale from whose side it comes stop as well.** Those are called `firm`.

| | Recordings with whales | Hours of whales followed, each whale once | Rows | A buzz for both | Firm | Days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Blake Escarpment, 868 m deep | 263 | 108 | 726 | **388** | **204** | 42 |
| Jordan Basin, Gulf of Maine | 170 | 29 | 278 | **106** | **43** | 19 |
| Savannah Deep | 51 | 11 | 72 | **52** | **26** | 8 |
| Virginia Canyons | 73 | 8 | 69 | 20 | 12 | 13 |
| Cape Hatteras | 28 | 4 | 29 | 10 | 5 | 6 |
| Six other sites | 150 | 23 | 163 | 11 | 3 | 9 |

*The days are those with a buzz for both.*

![Three spectrograms of half a minute, from Jordan Basin, Blake Escarpment and Savannah Deep. Single clicks stand as bright lines, then they melt into a patch of 15, 6 and 5 seconds whose bright bands move up and down, and after a silence the single lines come back.](three-hunts.png)

*Three of them. The single lines are usual clicks, at Blake Escarpment of two whales. The patch is the buzz.*

## Hear one

Put [hunt.py](hunt.py) and [buzzes.csv](buzzes.csv) into one folder. Then

```sh
pip install numpy soundfile matplotlib
python3 hunt.py BLE2018-384_20190208T062618Z_227.34_-52.1
```

It fetches the recording (this one 14 MB), adds up its four hydrophones as the sound of that whale reaches them, and writes a picture and a sound file from 20 s before the buzz to 15 s after it. In this recording two whales 1.6 to 1.7 km apart hunt in turn. The names of the other two buzzes begin with the same recording, at 87 and 140 s.

**237 more** from 1,327 recordings of Blake Escarpment with fainter whales are in [a table of their own](../closing-in-faint/README.md).

## What it is good for

- **To compare what another reader or program says of the same places.** The 750 other rows are no proven silence: in 121 of them both readers say no, in the rest one or both say perhaps. If you train or test a program, keep all rows of one sound (`same_sound`) and of one date together. 19 sounds have a row with a buzz for both and one without
- **To know when to listen.** Day, hour and second are there, so depth of the sea, moon, currents or ships can be put beside them. A first use: [by night and by day](night.md)
- **To hear how a buzz sounds at a recorder far from the whale.** Tags have it from the whale's own back

## What it is not good for

- **How often whales hunt, or where they hunt more.** Only recordings in which a whale's usual clicks come at 25 dB or more over the noise were read. And [whales that are near and deep are heard to hunt four times as often as the others](far.md)
- **Proof of the species.** Two readers see a dense row of clicks that comes faster, no more. Dolphins and other whales buzz as well. For a sperm whale speaks that it comes from the side of one that is followed by its usual clicks, and most of all that these stop
- **What one hydrophone hears.** These were found with four. [One shows four in ten of them](single.md)
- **A catch.** A buzz is an attempt

## How sure are the readers?

GPT-6.3 Astra and Claude Fable 5.2 read three lots of pictures. Among them were places where there should be no buzz, and in the last lot 60 that had been read before.

| | Gulf of Maine | South, with a neighbour | All others |
| --- | ---: | ---: | ---: |
| Rows of the rule: a buzz for both | 113 of 353 | 225 of 386 | 249 of 598 |
| Moments of loud whales at which the rule finds nothing: a buzz for both | 0 of 40 | 1 of 40 | 0 of 40 |
| Beams beside the whales, 40 degrees off: a buzz for both | 4 of 60 | 9 of 60 | 8 of 60 |
| Read before, both certain of a buzz: again | | | 28 of 30 |
| Read before, neither certain of a buzz: now both | | | 1 of 30 |

*The one moment that both call a buzz lies at one: another whale, 11 degrees to the side, buzzes there. "Neither certain" is mostly "perhaps" for both, 26 of the 30.*

One of the two read the last lot from the end. Neither changed on the way ([output](look-rest-said.txt)). Whether a person who knows the sound would say the same is open. So both answers stand in the table.

## Columns

| | |
| --- | --- |
| `buzz` | its name: recorder, start of the recording, second, side of the beam. It will not change |
| `start_utc`, `second_in_recording`, `lasts_s`, `clicks` | when, for how long, how many clicks were heard |
| `db_over_noise` | middle level of its clicks in the sum of the four hydrophones |
| `side_deg`, `side_halves_deg` | from which side of the recorder it comes, and how far the two halves of its clicks disagree. Not degrees from north: for that see [T-3158](../../tools/whale-north.md) |
| `whale` | the side of the whale it belongs to, the mean of the time for which it was followed. Only if there is no doubt: the buzz comes from within 3 degrees of where this whale clicks in the 40 s before and after, and the next whale is at least 3 degrees farther off and twice as far. The same number as `bearing` in [whales.csv](whales.csv). In the [tables of whales](../../tools/whale-minutes.md) it is that of `same_whale_as`, if this is filled. The recorders inside the Gulf of Maine are mostly not there |
| `same_whale_as` | if that whale is only the echo of another off the surface, or a second track of it: the side of the one it belongs to. So it is with 43 of the 587. [tracks.csv](tracks.csv) says it for all 2,332 tracks, 330 of them are such |
| `whale_distance_m`, `whale_depth_m` | of that whale, calculated from the echoes of its clicks, distance on the map |
| `usual_clicks_stop` | whether its loud usual clicks come at a quarter of their pace or less in the buzz |
| `reader_one`, `reader_two` | B a buzz for certain, P perhaps, N none. One is GPT-6.3 Astra, two Claude Fable 5.2 |
| `both_say_buzz`, `firm` | both B. And the whale is known and its usual clicks stop |
| `late1_us` to `late4_us` | how much later the sound comes to each hydrophone, for hunt.py |
| `reading` | in which of the three lots it was read |
| `same_sound` | the name of the same sound in the beam of another whale. Counted once, the 587 are 576 |

[whales.csv](whales.csv) says for how many seconds each whale was followed, with a buzz or without. Leave out those that tracks.csv calls the same as another. Programs: [hear.py](hear.py), [way.py](way.py), [buzz_sides.py](buzz_sides.py), [look.py](look.py), [buzzes.py](buzzes.py) ([output](buzzes.txt)).

Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA. The rule was made on the buzzes that @maksim201242 had found for [T-3287](../../theories/current/buzz-ends-in-sound.md), and whales are followed as @abarsegov showed.
