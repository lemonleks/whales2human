# One echo in five does not fit

**Our programs place a whale by the echo of its click from the surface, and they never checked that the echo comes from where it should. For one whale in five it does not. Without those whales every planned verdict stays.**

Correction of our own work by @abarsegov, with a Claude Code agent, on 2026-12-23. It was found while [testing the depth against the tide](https://github.com/DenisSergeevitch/whales2human/pull/1977). The numbers here have the [right range](range-fix.md) in both columns.

## The gap

The direct click gives an elevation, the echo a delay. Together they give depth and range. They also foretell the elevation of the echo, and the recorder measures that too. [`echo_check.py`](echo_check.py) compares the two for every track.

- Most echoes fit within 2 degrees. The rest trails off to 20 degrees and more on both sides ([every recorder](corrected/echo-check.txt)).
- Layered water bends sound and can move an echo up by some 1 to 4 degrees ([rays](https://github.com/DenisSergeevitch/whales2human/pull/1977)). So we allow 5 degrees either way, over a running middle of 15 clicks. Tracks with fewer than 15 fitting echoes go.
- **2,748 of 14,002 tracks go, 20%.** At the main site 12 to 15% go in three recorders and 31% in AMAR508. At the small sites up to 42%, and 56% at Charleston Bump, whose vertical [was never trusted](../../discoveries/shared-course.md#weak-points).

**We do not know what the false echoes are.** We first thought of clicks of other whales. Then crowded recordings should have more of them, and at the main site they do not: 14% of tracks heard alone, 17% among seven or more (AMAR384).

## Every main number again

| Page | Measure | Right range | And only echoes that fit |
| --- | --- | --- | --- |
| [Shared course](../../discoveries/shared-course.md) | Common velocity, 2019-2020 | +0.201 (0.076 to 0.308) | **+0.202 (0.060 to 0.309)** |
| | Opposite sides, must be below 0 | -0.284 (-0.392 to -0.104) | -0.291 (-0.392 to -0.115) |
| | Forecast of the next two minutes | +0.056 (-0.009 to 0.102) | +0.055 (-0.005 to 0.103), still not confirmed |
| | Neighbours, given the earlier course | +0.134 (0.003 to 0.215) | +0.140 (0.005 to 0.221) |
| [Side by side](../../discoveries/side-by-side.md) | Everyone in the recording | -0.474 (-0.576 to -0.249) | **-0.474 (-0.582 to -0.234)** |
| [Shared depth](../../discoveries/shared-depth.md) | Same minute | +0.364 (0.165 to 0.796) | **+0.363 (0.170 to 0.771)** |
| | Towards the neighbours' depth | +0.132 (0.066 to 0.248) | +0.132 (0.054 to 0.256), swapped days p .064 |
| | The same, given both ranges | +0.077 (0.004 to 0.203) | **+0.029 (-0.038 to 0.108), no longer detected** |
| | Real pairs less strangers at the same ranges | +0.122 (-0.147 to 0.515) | +0.092 (-0.168 to 0.427) |
| [Group course](../../discoveries/group-keeps-course.md) | Neighbours, given the older course, 2017-2018 | +0.116 (0.057 to 0.255), p .019 | **+0.129 (0.059 to 0.200), p .016** |
| | Second planned test, later whales | +0.044 (-0.039 to 0.242) | +0.022 (-0.051 to 0.225) |
| | Common velocity, 2017-2018 | +0.437 (0.352 to 0.539) | +0.458 (0.353 to 0.545) |
| | Same depth in one minute, 2017-2018 | +0.239 (0.165 to 0.572) | +0.224 (0.148 to 0.595) |
| | All seasons together: common velocity | +0.266 (0.187 to 0.334) | +0.271 (0.187 to 0.345) |
| | All seasons: same depth in one minute | +0.482 (0.308 to 0.631) | +0.490 (0.320 to 0.633) |

One side result is no longer detected: the drift towards the neighbours' depth, once the ranges of both whales are taken out. The interval still allows the +0.077 of before. The page already says that this forecast [is not settled](../../discoveries/shared-depth.md#the-forecast-does-not-settle-it).

**Open pull requests that use depth or range**, run the same way:

| | Before | Only echoes that fit |
| --- | --- | --- |
| [#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097), same course in one recording | +0.535 (0.292 to 0.840) | +0.512 (0.274 to 0.799) |
| same depth in one recording | +0.458 (0.269 to 0.684) | +0.443 (0.238 to 0.678) |
| [#2150](https://github.com/DenisSergeevitch/whales2human/pull/2150), course of whales 3 km apart or more, 97.5% | +0.91 (0.16 to 1.73) | +1.01 (0.27 to 1.79) |
| pace, 97.5% | +0.41 (0.16 to 0.92) | +0.32 (0.13 to 0.64) |
| [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), depth foretold by another whale | +21.1% (7.4 to 34.9) | +20.3% (6.1 to 35.7) |
| sideways speed foretold by another whale | +1.4% (-2.6 to 5.9) | +2.0% (-1.4 to 6.3) |
| Dives in step (`claude/dive-in-step`), extra followers for 100 whales | -2.4 (-6.7 to 2.5) | -3.0 (-7.7 to 2.4) |

## What to use

**For new work with depth or range, pass the tracks through `echo_check.py` first:**

```sh
python3 echo_check.py ble705.pkl "$D/ble705/clicks" ble705-checked.pkl
```

It needs the tracks and the click tables of [`scan.py`](scan.py) and changes nothing else. With `--table` it writes one row for each track. The published tables stay as they are. The limit of 5 degrees was chosen after a look at one of the results, the common depth, and before all others.
[Outputs of every program](corrected/echo-outputs.txt).

**To check it without the tracks:** [`corrected/echo-tracks.csv`](corrected/echo-tracks.csv) has one row for each of the 14,002 tracks: recording, number of the track, middle misfit in degrees, paired echoes and echoes that fit. A track stays with 15 fitting echoes or more. The forecast of the depth with both ranges is scored from the 614 rows of [`corrected/echo-strict.csv`](corrected/echo-strict.csv) with `python3 same_range.py strict corrected/echo-strict.csv`, and before the check from [`corrected/strict.csv`](corrected/strict.csv).
