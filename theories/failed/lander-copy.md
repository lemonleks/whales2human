# T-4254 · Distance from two echoes does not carry over to the ADEON landers. The measured shifts fail the predicted seabed relation

27 December 2026 · @crimeacs with Claude Code · [#4254](https://github.com/DenisSergeevitch/whales2human/pull/4254) · [Rules](../../experiments/lander-copy/plan.md) · [Replay](../../experiments/lander-copy/README.md) · Exploratory

**[T-3251](../current/measured-whales.md) by @Tenischev gets the distance of a whale from one deep microphone, out of the echo off the surface and the copy off the seabed. On the ADEON landers the same program also finds a late copy. The measured shifts as a group fail the predicted seabed relation. They cannot support reliable distance estimates. The origin of the copies remains open.** T-3251 itself is not touched: its microphones are other ones, 1,360 to 1,690 m deep, and it was checked by arrival times.

## The test
Two hydrophones of a lander stand .5 m apart, one above the other. A copy off the seabed must reach the upper one later, and we can say by how much from the angle of the whale. If the copy travels with the click, there is no shift. **Slope 1 is the seabed, slope 0 no shift.** The angle comes from all four hydrophones and the leaning vertical of each lander (@abarsegov).

| | Slope | 90% range | Tracks, recorder days |
| --- | ---: | ---: | ---: |
| Seabed copies planted into the same sound (lander taken as upright) | 1.00 | .99 to 1.00 | 169, 43 |
| **Real copies** | **−.34** | −.68 to .01 | 114, 34 |
| Real copies, whales 15 degrees or more above the horizon | −.40 | −.81 to .01 | 63, 18 |

- **The measured shifts fail the prediction.** In 5,000 made-up studies with a true seabed copy and errors as untidy as the real ones, none had a slope as low as ours. Where the seabed asks for a shift of .2 ms or more, 2 of 43 tracks come within .1 ms of it, and 26 within .1 ms of no shift. Both close matches came from AMAR705.20200902T131958Z. Of 114 tracks, 74 had delays below 1.5 ms, including 29 of the 43 with expected shifts of at least .2 ms. The plant starts above 1.5 ms and measures at the known delay. The simulations resample shifts after selection. Neither tests recovery through detection and selection at these short delays. Mixtures of paths and short-delay matching errors remain possible.
- **Steep whales do not save it.** Restricting the sample to steeper angles still gives a negative slope.
- **No single day carries it.** Without any one recorder day the slope is −.41 to −.16.

## What it does not show
- **What the copy is.** By our rule the last two rows read "travels with the click". Do not lean on that. The same rule says so in 81 of 100 made-up studies in which the bump stands anywhere at random, and with 44 more recordings (below) it read "undecided". A pulse of the head, the frame of the lander and chance all stay open.
- **Too large shifts.** 7 of the 114 are larger than sound can make over .5 m, so a wrong bump was matched. Without them the slope is −.04 (−.17 to .10). We looked at that after the score.
- **That our 90% range is a safe judge alone.** With errors as real it misses a true seabed copy in 28 of 100 made-up studies. The simulations are conditional on the selected tracks.
- **Other places.** 112 of the 114 tracks are from Blake Escarpment. The same animal can appear in several recordings. The landers off Wilmington and at the Charleston Bump were only in the first, small look.
- **That no program can do it.** We tested what this one takes for the copy.

## Recordings that others hold
- **T-3198.** 44 of the 444 recordings that we ran are in the planned test of [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) by @sergey-nechaev and @lemonleks, not scored yet. We noticed it after our scores. We had measured mean echoes of whales there, looked for no call, and at no moment. They are out of everything above, and nothing measured on single whales or recordings there is shared. With them the slope was −.34 (−.68 to −.01), 121 whales.
- **T-1545.** No recorder day that it holds was used.

## Next
On a lander, use the surface echo and the angle from the four hydrophones. For the way of T-3251, take a microphone near the seabed at a known height with whales whose place is known. The two commands are in [tool/](../../experiments/lander-copy/tool/README.md), and `ear` now warns on such recorders.

Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI.
