# When a sperm whale closes in on prey, its neighbours do not on balance turn towards it at once

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-towards.md) public at 10:15:56 UTC, counted once at 10:16:03 ([output](towards.txt), [program](towards.py)). Words and picture put right at 12:20 UTC, after an adviser (GPT-6.3 Astra) had read the page, the count is the same. Continues [T-1444](../../theories/current/s09-buzz-approach.md) by @meowfield. Not reviewed by a person.

**In 808 cases, 387 buzzes and the neighbours that could be followed off the south-eastern USA, the neighbours do not on balance begin to turn towards the whale that buzzed, not within a minute and a half. Most of them are more than a kilometre away. About whales a few hundred metres apart this says nothing.**

![The bearing of the neighbours before and after a buzz](towards.png)

Whales in larger groups eat better, perhaps because each hears where others find food ([Whitehead and others 2026](https://doi.org/10.1098/rsbl.2026.0129)). In his [talk on it](https://cassyni.com/events/DHmmyPgQZyAd9CmBQTBX9f?t=1013) Hal Whitehead says: "And then the other whales hear the buzzes and start moving in, and they start buzzing, and then more whales move in." He calls it a suggestion. We ask for the first step of it. Another species does take it: Risso's dolphins that heard the feeding sounds of others from a loudspeaker changed their course towards it in six of seven trials ([Barluet de Beauchesne and others 2021](https://doi.org/10.1007/s10071-021-01535-y)).

**Hear it:** in [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20190208T062618Z.flac) (14 MB, any channel, 2.5 to 7 kHz) two whales 1.6 to 1.7 km apart hunt in turn. The buzzes at 87 and 227 s come from one of them, the buzz at 140 s from the other.

A buzz is the sound of a whale closing in on prey. A recorder in 868 m of water at Blake Escarpment follows several whales at once, each by the direction of its clicks. When one of them has buzzed, does the bearing of another begin to move to that side?

| | As if so many had turned straight to it |
| --- | ---: |
| The way after the buzz less the way before | **−4%** (−32 to 13) |
| The way after, beyond the part of the way before that whales keep in calm minutes | **−14%** (−38 to 3) |

By the plan: **no prompt turning towards it on balance,** the upper ends lie under 20%. Had every fifth neighbour turned at once, the count would never have said this (0 of 200 tries with the scatter of the real readings), had every tenth, in 12 of 100 ([output](towards-after.txt)). It would not always have found the turning either: with every fifth it says "they turn" in 48 of 100 tries, with two in five in 89. The rehearsal before the count gave 96 for every fifth, but in calm minutes, where the readings scatter half as much.

**Counted again.** Another model wrote [its own program](recount/towards-again.py) from the words of the plan, without seeing ours: 810 cases, +0% (−13 to 13) and −9% (−21 to 3), the same answer. It stays the same with slopes by medians, with a window of 5 to 65 s, with calm minutes of Blake Escarpment alone and without the wider interval ([output](recount/towards-again.txt)). Two recorders stood at Blake Escarpment, on some dates both: with each date of a place as one day, 43 in place of 48, it is −4% (−34 to 13) and −14% (−40 to 3).

**The purest cases are fewer and say less.** Their middles are small as well, but the first number reaches up to 24%, so one in five turning is not ruled out there. No buzz of any whale in the minute and a half before (273 cases): 10% (−3 to 24) and −2% (−16 to 13). Both blind readers call the buzz certain and the whale's usual clicks stop (304): 5% (−12 to 24) and −6% (−24 to 12).

**A few wild readings.** In two of the recordings the bearing of a neighbour jumps, once by 84 degrees a minute. Looked at afterwards: with every reading beyond 5 degrees a minute cut to 5 the two numbers are 3% (−9 to 15) and −8% (−21 to 4).

## What it does not say

- **That they do not listen, or that Whitehead is wrong.** His sketch is a few hundred metres wide, the paper speaks of 100 to 1,000 m. Our pairs are farther apart: 1.9 km in the middle, where both distances are known (491), 82 within 1,000 m, 9 within 500 m, the nearest 326 m. Within 1,000 m nothing can be told: 5% (−33 to 44) and −7% (−33 to 22)
- **That nobody answers later or slowly.** If all of them turned after 45 s and not after 10, it would read as 56%, after 60 s as 31%, and at half the speed after 45 s as 26%
- That nobody answers at all. As many might turn away as towards it
- That B stays, dives to the same depth or begins to hunt. That can be asked of the same table

It is mostly one place, 94% of the cases, in the autumns of 2018 and 2019 and in June and July 2020.

**Some of these neighbours are one and the same.** A whale can stand twice in our lists, by its echo off the surface or by a second track ([list](tracks.csv)). Of the 808 cases 720 are different. With each animal once B turns by -3.5% of a full turn (-31% to +8%), so nothing changes. Our adviser found this after the count.

## Use the table

**[towards-ways.csv](towards-ways.csv) has what each neighbour did** ([program](towards_ways.py)), the nearest pairs first:

| | |
| --- | --- |
| `buzz`, `recording`, `second` | the name of the buzz in [buzzes.csv](buzzes.md), the link to the sound, the second |
| `a`, `b`, `a_minus_b_deg` | the whale that buzzes and its neighbour, by their sides, and how many degrees A stands beside B seen from the recorder |
| `metres` | between the two, where the distance of both is known: 491 cases, 82 up to 1,000 m, 9 up to 500 m |
| `both_say_buzz`, `a_stops`, `first_heard` | whether both blind readers see a buzz, whether A's usual clicks stop in it, whether no other buzz was heard in the 95 s before |
| `before_deg_min`, `after_deg_min` | how B's bearing moves in the minute and a half before and after, degrees a minute, plus is towards A |
| `had_it_turned_deg_min` | the same after the buzz if B had turned to A at once and swum at 1.4 m/s |

[towards-cases.csv](towards-cases.csv) is the list as it was before the count, with a distance by lot where none is known. [buzzes.csv](buzzes.md) has all 1,337 rows with what both readers say.
