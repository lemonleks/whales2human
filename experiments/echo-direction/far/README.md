# Direction from an echo's drift on far microphones: rules and tables

Part of [T-2800](../../../theories/current/echo-direction.md#on-far-microphones-not-confirmed). 27 December 2026, @crimeacs with Claude Code. **Exploratory:** the rules were written on 25 December before their scores, but kept locally and not published beforehand.

`python3 -I experiments/echo-direction/far/check.py` recounts every score below from the tables here, standard library only, one second. It cannot repeat the steps from the sound, which are described below. The files we read are in [recordings.sha256](recordings.sha256), the first 17 for the Bahamas and 26 for the landers. Set 1 of the Bahamas is pinned in [bahamas.sha256](../../adeon/bahamas.sha256).

## 1. Bahamas, one whale, 30 March 2002 ([bahamas-direction.csv](bahamas-direction.csv))

[SMONACO](../../../SOURCES.md#smonaco-bahamas-workshop-recordings), set 2. Four microphones near the bottom: G `10M_ch2`, H `10M_ch3`, I `10S_ch1`, J `10S_ch5` (J 10 min, the others 25 min). 2.3395 s are taken off the times of G and H. Speed of sound 1,495 m/s.

- **Echo delay:** at each microphone alone, the loudness after each click, stacked over 20 s, and one smooth path through it (at most 3 ms/s). No place of the whale is used.
- **Truth for a microphone:** the depth fitted to the direct arrivals and to the echoes of the *other* microphones, never its own. So the truth is not free of the echo idea.
- **Pieces:** 2 min, one each minute, so neighbours overlap. Scored where the depth changes by .2 m/s or more. Right: drift of the delay and change of depth have the same sign.
- **Mark:** 90% right, with at least 10 pieces each way.
- **Scored twice.** In the first scoring a cap on the echo strength tied most of the path and let it wander by up to 15 ms. That gave 18 of 21. We took the cap off, checked the path against another finder and not against the directions, and scored again with the same rules. The tables hold the second scoring.

## 2. Atlantic landers ([landers.csv](landers.csv))

[SADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), microphones 1 and 3 of the mast, .5 m apart, which give the angle of a click and of its echo above the horizontal.

- **A track fits the surface route** if the measured angle of the echo is within 3 degrees of the one that the click's angle and the delay predict for a flat surface, and not nearer to the route by the seabed first.
- **Direction:** depth from the two angles, a straight line over time. Tracks that fit the surface, last 60 s or more, and have a slope over twice its error. Right: the drift of the delay has the same sign. **Mark:** 90%, at least 10 tracks.
- **Dates kept closed.** [T-1545](../../adeon-coupling-plan.md) holds some files and recorder days for click timing between whales. We had scored 127 tracks on 25 December before we noticed that 64 of them lie there. We had measured single whales only, no timing between two. They are left out here by the rule of [#3791](https://github.com/DenisSergeevitch/whales2human/pull/3791): out if the file or its recorder day is in the `held` split. The `near` split is distinct and overlaps 26 retained tracks. `check.py` tests this against [the list](../../adeon-coupling-files.csv). No score that includes them is given. **So the lander scores are a second look, not a clean test.**

## 3. Can the upside-down check see a real surface echo? ([bahamas-sign.csv](bahamas-sign.csv))

- **Bahamas, set 1, 25 March 2002, exploratory.** Whales placed from direct arrivals by @abarsegov's [bahamas.py](../../adeon/bahamas.py), with one shift of depth for each whale. 103 pieces of a minute with a clear echo at the delay which that place predicts. Click and echo from 2 to 15 kHz, best likeness within 4 ms of that delay, and its sign. `moved`: the same with the delay moved by 60 to 400 ms. `planted`: an upside-down copy of the click laid into the sound at the level of the echo.
- **Landers:** the same share for the tracks that fit the surface by angle, 2 to 7.4 kHz, averaged by recorder day.
- **Blind** if the interval of the mean share includes one half.
