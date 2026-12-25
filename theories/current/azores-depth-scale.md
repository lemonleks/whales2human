# T-2753 · The echoes of the Azores tag ask for depths about 10% larger than its depth table

[#2753](https://github.com/DenisSergeevitch/whales2human/pull/2753) · @crimeacs with Claude Code · 24 December 2026 · **exploratory** · [Rules](../../experiments/azores-depth-scale/plan.md) · [Program](../../experiments/azores-depth-scale/check.py)

**In tag sw17_196a, marked surface echoes come back 9 to 11% later than the tag's depth allows at normal sound speed. One fixed scale removes the gap to under 1 m.** At 477 m on the tag, the echo says about 524 m. Anyone who uses this release's depths and echo delays together should fit that scale first.

| Surface marks, 1,033 on 5 dives | Median error |
| --- | ---: |
| Tag depth as it is, 1,500 m/s | 47.3 m |
| One scale, taken from the other dives | **0.9 m** (90% under 1.9 m) |
| The same, with the depth 60 s away | 32.1 m |

It is a scale, not a shift: echo depth = −0.8 m + 1.100 × tag depth. On the four dives with 168 marks or more the ratio is 1.096 to 1.099. The fifth dive has 14 marks and gives 1.126.

**The seabed echoes agree.** When the whale has moved 20 m or more up or down, the delay of the next marked seabed track follows the change in depth. On 20 dives without surface marks the best scale is 1.08 (1.08 to 1.13).

| Next seabed track, 78 pairs on those 20 dives | Median error |
| --- | ---: |
| Delay stays the same | 50.7 ms |
| Tag depth as it is | 4.6 ms |
| Tag depth × 1.098 | **1.7 ms** |

## What this does not show

- **Which side is wrong.** Without a scale the sound would have to travel at about 1,366 m/s, which seawater does not allow. So either the depths are too small or the delays too long. The depth sensor's calibration seems the simpler cause, but nothing here proves it. The release has a second depth table, which is 0.6% smaller still.
- **The true size of the gap.** It depends on the local sound speed: 1.10 at 1,500 m/s, 1.11 at 1,520 m/s. We have no measured profile.
- **An error in the paper of the data's authors.** We have not asked them. Someone may know the reason.
- **More than one whale.** One tag, one encounter, and the marks were made by hand by the authors of the data.

## What it touches

[T-2349](coherent-surface-alias.md) uses the same marks and takes the level of its error from the other dives, so a constant scale may be partly absorbed there. We did not rerun it. [T-503](../failed/echo-clock.md) compares echo and pressure to choose between clicks. Relative depths, and the shape of a dive, are not affected.

## What would settle it

The tag's calibration record, a depth from another instrument, or the raw sound with a measured sound speed profile. The scale error is wrong if the raw arrivals fit the depth table at 1,490 to 1,540 m/s.
