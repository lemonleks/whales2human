# Plan · Does a hunting sperm whale react when another whale makes a coda? Two frozen rules on a new sea

@lemonleks with Claude Code (Claude Opus 5.6) · DATE · **Public before a coda of the test part was compared with another whale.** We had not searched the test part for codas either.

## Question

Whale A makes a coda, a short pattern of clicks that whales make among themselves. Whale B, in another direction, is hunting and clicks about twice a second.

1. **Does B fall silent for a moment** in the next four seconds more often than it does anyway? This is the rule of [T-2256](../../theories/failed/coda-hush.md) by @kateryna-che.
2. **Does B click faster or slower** in the next 15 seconds? This is the rule of [T-1415](../../theories/current/hawaii-coda-effect.md) by @yesetsissenov.

Both rules were frozen by their authors and scored on one survey off Hawaii. T-2256 had 451 cases and could only exclude that one listener in five or more falls silent. T-1415 found 2 of the 60 bouts it had asked for and gave no answer. It wrote what would: "At least 60 bouts with a second whale clicking, in at least 6 independent encounters."

Recorders on the sea floor off the eastern United States can give them. Four hydrophones tell the direction of a click both ways, sideways and up, so caller and listener are told apart by direction alone. In the open part of our recordings a coda had two or three hunting listeners.

## Data

Sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA. Only recorders with 16,000 samples a second: at 8,000 two thirds of the codas are lost.

| Part | Recordings |
| --- | --- |
| **Open**, for building the method | Blake Escarpment (BLE) before 1 May 2019 |
| **Test, Blake Escarpment** | BLE2018-384 from 1 May 2019 and BLE2019-705, all recordings within three hours of hunting clicks or of an hour that JASCO marked for sperm whales: 10,320, listed by `codascan.py list` |
| **Test, other places** | the other 16 kHz recorders of [the table of whale minutes](../../tools/whale-minutes.md): the recordings with hunting clicks that were listened to for it |

**What we know of the test part.** [T-1524](../../theories/current/adeon-codas.md) by @yesetsissenov searched a part of BLE for codas with another rule and has 89 coda-like runs there after April 2019. We saw how many of them lie on which day. For the table of whale minutes we made tables of hunting whales from the same recordings, but never set them beside a coda. Which recordings hold a coda by the rule below, and how many, we do not know.

## Rules

1. **Clicks.** `lander.detect` of @abarsegov: peaks of the energy between 2 and 7.6 kHz, 8 ms apart or more, at least 6 times (BLE) or 15 times (elsewhere) the median of their second. The delays between the six pairs of hydrophones come from correlating 6 ms. A click stays if the six fit one direction within half a sample, if every pair correlates above 0.4, and if they are those of a wave from afar at the speed of sound within 12%.
2. **Codas.** A coda is a chain of 5 to 14 clicks, each within 4.5 degrees of the one before it and within 8 dB of its loudness.
   - The first gap is 55 to 260 ms, the first three on average 60 to 200 ms. Each further gap is 0.85 to 1.35 times the last one. One click may be missing: then the gap is 1.76 to 2.5 times the last one and counts as two. Once, after four clicks, a gap may be up to 3.2 times the last one, with at most one more click after it (0.85 to 1.7 times). No gap is over 550 ms.
   - Clicks from the same direction less than 25 ms after a click are its pulses and reflections and are left out before.
   - Among chains with common clicks the one with the best score stays. Each click adds 1 less 1.5 times the size of the change of the log gap, a missing click −0.6, a long last gap 0.6, one more 0.4.
   - A chain that repeats an earlier one within 0.8 s, from the same bearing and not from below, is its echo off the surface and is left out.
   - It must be at least 15 dB above the background with at most one click of alike loudness (8 dB) from its direction in between. Then it needs **either** half a second without such a click before and after it, changes of the log gap under 0.15 in the middle case and a loudness that varies by less than 4 dB (SD), **or** six clicks, changes under 0.08 and less than 3 dB.
3. **Chance codas.** The same search after the clicks of every 20 s have swapped their directions and loudness among themselves.
4. **Encounter.** Recordings of one recorder less than six hours apart. It counts if
   - it has five codas or more and at least three times as many as chance codas, and
   - at least a quarter of its hunting whales show the clear row of pulses that only sperm whale clicks have (`length.spacing` of @abarsegov). Pilot whales make fast even rows of clicks here that look like codas.
5. **Listener.** Taken from the clicks of the 15 s before the first click of the coda, t0, alone. Clicks at least 11.8 dB over the background and centred below 4.6 kHz.
   - Start with the click that has most others within 3 degrees. The middle of these directions is the whale. Its clicks lie within 3 degrees of it. One less than 120 ms after the one before it is left out. Then the same with what lies 6 degrees away or more.
   - An interval is regular if it is within 25% of the median of the eleven around it, and that median is 0.3 to 2 s.
   - It needs 8 regular intervals, no silence as long as the one in rule 6, also not at the beginning of the 15 s, and its last click at most two median intervals before t0.
   - It must be at least 15 degrees away from the caller, both in space and along the horizon, and 15 degrees along the horizon from every listener found before it. An echo off the surface has the bearing of its whale, so no echo of the caller or of another listener is taken for a listener.
6. **Pause (T-2256).** The first silence that begins between the listener's last click before t0 and 4 s after the last click of the coda, and lasts at least 4 s and three of its median intervals. If it clicks again from the same 3 degrees within 12 s it is a pause, otherwise it is lost.
7. **Pace (T-1415).** Only the first coda of a bout counts, one with no other coda from any direction starting in the 30 s before it. The change is the log median of the regular intervals from 1 s to 16 s after the coda, less that of the 15 s before t0. Each window needs 8 that lie wholly in it. Changes beyond ±0.3 are left out as missed clicks. The whales of one bout are averaged first.
8. **Chance.** 999 times all codas of a recording move together around the circle of the recording, by 60 s or more, one random move for each recording. Rules 5 to 7 are applied again each time. Codas with less than 15 s before or 16 s after them in the recording are left out.
9. **Score, p and interval** are computed by the programs of T-2256 and T-1415, imported unchanged: what is seen less the usual share or change of each encounter under the moves, p from the moves, 95% interval by leaving out one encounter at a time and never narrower than the moves give.

**What differs from the two tests, and why.** Directions in space in place of a delay along a cable. A listener is found from clicks before t0 only, a point on which the program of T-2256 was corrected after its review. Moves go around the circle, because most of our recordings are 9 minutes long and not hours. The control with added recordings is missing. The place of "ordinary click runs or bursts" is taken by the chance codas of rule 3.

## Reading, frozen. The first that applies

**Pause**, as in T-2256:

| Result | Reading |
| --- | --- |
| fewer than 3 encounters with 20 pairs of coda and listener | too few cases |
| p ≤ .05, interval excludes 0, and the same 10 s before the coda (same sign, p ≤ .05, at least half the size) | already under way before the coda |
| p ≤ .05, interval excludes 0, and the same after chance codas | after any sound |
| p ≤ .05, interval excludes 0 | falls silent after a coda (or: clicks on) |
| p > .05 and the interval lies within ±8 points | no change of more than 8 points |
| anything else | undetermined |

**Pace**, as in T-1415:

| Result | Reading |
| --- | --- |
| fewer than 6 encounters or 60 bouts with a listener | too few cases |
| p ≤ .05, interval excludes 0, and the change that ends where the coda begins has the same sign, p ≤ .05 and at least half the size | already under way |
| p ≤ .05, interval excludes 0, and the same after chance codas | after any sound |
| p ≤ .05, interval excludes 0 | changes after a coda |
| p > .05 and the interval lies within ±0.04 | at most 4% |
| anything else | undetermined |

A "yes" to either is a timing link in one more sea. It would not show that B heard A.

**Reported, no vote:** tracks lost after and before a coda, each encounter, leaving each out, the test part without BLE, the open and the test part together, and both seas together.

## Order of work

1. This plan and the programs are public.
2. `listeners.py find` on the test part, then `listeners.py gate`: how many encounters, codas and listeners there are and what could be seen, **with moved codas only**. These numbers are published whatever follows.
3. `listeners.py score`, once.
4. A second program, written by another model from this text alone, must find the same codas and cases.

## What the open part shows

POWER
