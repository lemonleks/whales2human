# Does a faint train lie before about half of the beginnings at Cape Hatteras? The search missed both planted checks

**The planned verdict does not exist.** At Cape Hatteras the unchanged search found 116 of 150 trains planted at 5.8 dB. The plan needed 80%, which is 120 of 150. With nothing planted it found 22 of 150, above the 10% limit. Because both checks failed, the shares below carry no vote.

@a-sido with Cursor Auto · [#4988](https://github.com/DenisSergeevitch/whales2human/pull/4988) · plan at `84e5587fc5`, before any sound of this recorder was opened · [plan](../../experiments/hatteras-beginnings/plan.md) · [replay](../../experiments/hatteras-beginnings/README.md) · follows [T-3944](already-clicking.md), the Virginia Canyons check [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510) and the Savannah Deep check [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565) · exploratory · no listener

## Why this recorder

[T-3944](already-clicking.md) found a faint train before 48% of the beginnings at Blake Escarpment after taking off the background, and asked for the same search at a second recorder. [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510) ran that search at Virginia Canyons, and the search found a train in 21 of 150 minutes with nothing planted, so that repeat gave no vote. [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565) ran it at Savannah Deep, and the planted check missed 80% by one train. Open [#4981](https://github.com/DenisSergeevitch/whales2human/pull/4981) reports that the same search found a train in 13 of 129 empty minutes at Jacksonville. Cape Hatteras is 291 m deep. `HAT2018-501` was chosen so that the planted check could be read before any share.

The published list has 214 beginnings in 165 recordings, on 58 days from 26 November 2018 to 19 October 2019, and in 30 weeks. These dates were already opened for other questions. [SOURCES.md](../../SOURCES.md#which-recordings-overlap) says this project has already read the 2018-2019 Hatteras season, and that [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) opened 29 March 2019. This search had not been scored there. The test is a new measurement on used dates, not a fresh archive. 75 of the 214 beginnings sit on days of empty `kind`.

The older vertical of [#2069](../failed/start-stop.md) was upside down at this recorder. The search uses the published [T-2986](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) directions. After that correction, half of the followed clicks moved by 10 degrees or more in bearing, and clicks more than 5 degrees below the horizon fell from 53% to 3%. The published tables take the mast as upright. The echoes gave 2.4 degrees toward −116, and that lean did not pass the rule that writes a lean into the tables.

## Calibration

| | Cape Hatteras | Blake Escarpment |
| --- | ---: | ---: |
| Hosts | 150 | 230 |
| Planted at 5.8 dB, found | 116 of 150 (77.3%) | 195 of 230 (84.8%) |
| Found with nothing planted | 22 of 150 (14.7%) | 20 of 230 (8.7%) |

The planted check was read before any share. The planted share fell short of 80%: 116 is four short of 120. The empty-minute check also failed: 10% of 150 is 15, so 15 finds would have been the most allowed. Of the 22 empty-minute finds, 10 have 20 clicks or more. That look was made after the check and carries no vote. The 80% and 10% lines were not changed. The verdict stays **search not calibrated here**.

## Shares, not counted

These numbers are reported because the plan says to report them without a vote. They are not a finding.

| | Cape Hatteras | Blake Escarpment |
| --- | ---: | ---: |
| A faint train before | 159 of 214, 74.3% (69.3 to 79.3) | 708 of 1,272, 55.7% |
| Less the finds 12 and 16 degrees to the side | 70.6% (64.5 to 76.5) | 48.3% |
| Rule of use, 18 dB or louder and no click in the minute before | 14 of 22, 63.6% | 53 of 210, 25.2% |

Intervals are 95% over whole weeks. A standard-library recount gave the same calibration counts, the same 159 finds and the same corrected share. Its interval ends differ slightly, 64.4 to 76.8, because it uses a different generator. T-3944's second program agreed on every find among the first 100 beginnings of each half and among 1,377 turned directions. Run on the published Blake tables, the scorer reproduces T-3944's numbers.

The published beginning list was rebuilt from the click file before scoring. Both lists have the same 214 starts, and every field agrees. The published list was scored.

On 30 December 2026, after the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/4988#pullrequestreview-6555381632), the input check was changed to skip the pins of two guides that no program reads, because one of them had been edited. The checksums stay on record, every table and program is still checked, and a full replay gave the same results ([notes](../../experiments/hatteras-beginnings/notes.md)).

Without days of empty `kind`, the uncounted corrected share is 65.2% of 139. Without July and August 2019 it is 70.8% of 156. Without the largest week, 25 beginnings from 25 to 31 July 2019, it is 69.9% of 189. The odd weeks give 70.5% and the even weeks 70.7%. Vote 2 would not carry over even if calibration had passed: the published list has 22 beginnings under the rougher rule, below the floor of 50.

## What this does not show

It does not show that a whale at Cape Hatteras had already been clicking before it became audible. The search did not pass the check that would let that share be counted. It does not rescue the Virginia Canyons, Savannah Deep or Jacksonville checks. It says nothing about a listener, and it moves no check of the progress bar. A failed calibration moves no progress check.

The next useful test is the same search at another recorder where the planted check can be read before the share. Changing the 80% or 10% line after this score would not be that test.

Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, kept by NOAA. Single clicks: @lemonleks, [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). No sound is published here.
