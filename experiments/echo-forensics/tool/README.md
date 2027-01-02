# echo-forensics
Whale echoes from one underwater microphone and horizontal position estimates from three synchronized microphones. Rust. Only two helpers need Python with numpy, and the network: `water.py` asks NOAA for the World Ocean Atlas 2023 (decav91C0, 1 degree), `seabed_map.py` for its map of the seabed (DEM_all).

    cargo build --release --locked
    export PATH="$PWD/target/release:$PATH"
    echo-forensics check < calls.txt                                  START HERE. Which calls of a collection have an echo of their own? Controls and known traps included. Rows: sound file, id, click times in seconds
    echo-forensics mark SOUND.flac < groups.txt                       flag possible echo copies for manual review
    echo-forensics call SOUND.flac upto=1500 steady=1 < calls.txt     the search inside `check` alone, with every setting open
    echo-forensics track depth=880 water=water.txt < track.txt        where the whale can have been
    echo-forensics ear SOUND.wav depth=1650                           minutes of clicking at a deep seabed microphone: estimate distance and depth for usable tracks from two identified echoes
    echo-forensics place MICS seabed=S.txt speed=1472                 THREE microphones over a known seabed: where was each clicking whale? Sorts the clicks itself, always runs the control
    echo-forensics head SOUND < groups.txt                            6 or more hunting clicks per row: a second pulse at one delay
    echo-forensics ship SOUND depth=891 seabed=S.txt water=W.txt < bearings.txt   NOT PROVEN: distance of one loud ship, bearing known
    echo-forensics tag water=water.txt < delays.txt                   depth of a recorder on the CALLING whale; if another whale calls, a least depth for both
    echo-forensics follow < curves.txt                                link the calls of one whale (rows of `call ... curve=1`, time in front)
    echo-forensics verdict < clicks.txt                               each sharp sound: click, echo, machine or undecided
    echo-forensics clicks | count | size | lines | paths | model | locate     `echo-forensics` alone lists them all

## Version 0.6 · review candidate

[Validation tables and limitations](toolkit/validation/RESULT.md)

    echo-forensics calibrate water=water.txt < early.txt > corrected.txt
    echo-forensics calibrate water=corrected.txt predict=1 < later_geometry.txt
    echo-forensics calibrate speed=1500 < early.txt > constant.txt
    echo-forensics ipi SOUND.wav < groups.txt

Use three or more independently timed direct transmissions. Each early row is `seconds source_depth_m target_depth_m horizontal_range_m`. For a round trip append `return_receiver_depth_m return_horizontal_range_m` and use total travel time after removing turnaround latency. Use positive depths downward. Omit seconds for prediction. The output is one time in seconds per geometry row. Compare later errors with the unchanged model before adopting a correction. A change over 5% is rejected. Layered profiles must span both endpoints and support a monotone direct path.

The fit writes depth and speed in m/s to a new file. Keep the original. Use the corrected file with track, ship or tag via `water=corrected.txt`. Their propagation approximations differ from the calibration solver. For place, use only a separately checked constant speed from column two of the single-row constant fit. Calibration improved 49 of 66 campaigns. It stays optional.

For ipi, supply one group per line as `id t1 t2 ...`, with times in seconds from the start of a 48–384 kHz recording. The first channel is used. Give sorted clicks at least 30 ms apart. Exclude other sources near the ±50 ms controls. At least 12 usable clicks are required. Only candidate rows give a provisional gap. The six diagnostic values in ms are the ensemble, envelope, odd and even subsets, and earlier and later controls. No new field block passed. Avoid length inference without independent evidence.

## Give it what you know

A row for `track` is `t line_ms bounce_ms`, `-` for not measured, and then any of `angle=DEG:ERR echo_angle=DEG:ERR range=M:ERR depth=M:ERR`. Angles are above the horizon, at the microphone.
`water=` is rows of depth and speed of sound (`python3 -I water.py LAT LON MONTH` asks the World Ocean Atlas). `seabed=` is rows of distance and depth in evenly spaced directions from north (`python3 -I seabed_map.py LAT LON`).

The `track` answer has two parts. **`limits` is every place that fits; use it.** The 5%, 50% and 95% columns assume that every place was equally likely before, and real whales are not spread like that: they missed the true distance in two moments out of three.

## How it did on real whales

See the [command guide](../how-to.md) and [Norway comparison](../../echo-toolbox/check_place.py). The upstream [original study](https://github.com/DenisSergeevitch/whales2human/pull/3791) and [toolbox](https://github.com/DenisSergeevitch/whales2human/pull/4997) contain the wider project history.

| Command | What stands behind it |
| --- | --- |
| `check` | finds 18 of the 19 calls of T-3791 again, with two new ones |
| `mark` | same rule as T-4250: 71 of 87 marked clicks of known origin are echoes, 118 more unknown |
| `ear` | port of T-3251: 127 of its 128 minutes the same. Not on landers (T-4254): the late copies there do not shift as a seabed copy must. Up or down is not proven |
| `place` | with the click times of T-4611 it gives the same answer as the scored Python in 95 of 96 places, .93 and .98 within 200 m. Arrival times alone give .65 and .80. Python on the same 5 m grid gives .97 and .98 with echoes, .65 and .81 without. Dates in order are 11 January 2024 and 29 December 2023, with equal weight per track. One Norwegian fjord system. Automatic sorting accuracy remains unverified |
| `head` | our own test: .375 of sperm whale groups, .049 of dolphin groups on 8 days. Not in this repository, so take it as our word |
| `ship` | **no verdict**: 2 of 4 fresh ships heard, none passed |

## Limits
- An echo line alone gives neither depth nor distance. Add one more fact.
- `call` trusts your click times. If `click_db` is under 6, they do not belong to this sound.
- `follow` was made after seeing the tagged whale. It has no test of its own yet.
- Up to about 45 ms (a tag at 35 m) the click's own tail looks like an echo.
- Give a bounce only when it is known to be the seabed. A wrong one narrows the answer falsely.
- `check` and `mark` keep only the seconds around each call in memory, so day-long files are fine. The other commands read the whole file.
- `ear` needs the height of the microphone over the seabed to about 1 m. A slope of the seabed acts like a wrong height.
- `place` needs exactly three microphones on one clock, 48,000 samples a second or more, and holds the sound of all three in memory. The answer has no depth, and rows can be the same whale. Use `clicks=FILE` for supplied times (one row per click, group ID followed by three arrival times in seconds in microphone order). Without it, sorting is automatic. A group with fewer than eight usable clicks at any microphone or no valid grid position returns no answer. The Rust area encloses 90% of model mass. The exact-cell coverage figures of 99% and 83% apply only to the Python study.
- A delay that grows means going down or coming nearer. `track` and `follow` cannot tell which without another fact.
- `ship`: use no distance when it says heard = NO. Not tried on whales: one microphone gives no direction.
- `count` and `size`: “at least two” is a clue with a known false-positive rate; "one" proves nothing; `size` favours 7 to 11 ms even in noise: add the word `flat`.
