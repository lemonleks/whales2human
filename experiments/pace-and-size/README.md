# Large male sperm whales click twice as fast at the entrance of the Gulf of Maine as in Jordan Basin

**Whales of 12 to 16 m, too long for females, click every 0.55 s in the Northeast Channel and every 1.2 s in Jordan Basin, 216 km away and about as deep.** So the time from click to click does not tell how long a whale is, unless one knows the place. The time between the pulses inside a click does. We read it for 824 visits of whales at eleven places from Florida to the Gulf of Maine: [visits.csv](visits.csv).

@lemonleks with Claude Code (Claude Opus 5.6), 27 December 2026. Counted again from the sound by a second agent, not checked by another team yet. The way to follow a whale and to read the pulses is the work of @abarsegov ([shared pace](../../discoveries/shared-pace.md), [own pace](../../discoveries/own-pace.md)).

![Lengths of whales at ten places, from the south at the bottom to the north at the top, coloured by the time from click to click. At Blake Escarpment fast clicks are those of whales of 8 to 10 m. At Virginia Canyons and at the entrance of the Gulf of Maine they are those of whales up to 15 m. In Jordan Basin whales of 12 to 16 m click slowly.](lengths.png)

*One point is one visit of a whale whose length was read twice. The colours are the classes of a [rule in use](#the-rule). Points in a column are mostly one whale that came back.*

## Look for yourself

![Two males in five seconds of a recording. Every click of one has its second pulse after 7.49 ms, every click of the other after 7.10 ms.](two-males.png)

Two males at once at the entrance of the Gulf of Maine. The size is in every single click, and it is not an echo of the recorder: that would be the same for both. `look.py` fetches these 24 seconds of open sound (5 MB) and prints it click by click.

## How long they are, and how many click at the pace of a family

| Place | Latitude, depth | Visits, days | Middle length | Under 11 m | 12.5 m or longer | A click every 0.6 s or faster |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Blake Escarpment | 29° N, 868 m | 191, 59 | 9.0 m (8.9 to 10.2) | 81% | 7% | 54% |
| Jacksonville | 30° N, 317 m | 21, 13 | 10.0 m (9.9 to 10.6) | 90% | 5% | 62% |
| Savannah Deep | 32° N, 790 m | 28, 12 | 10.4 m (9.9 to 11.3) | 68% | 4% | 25% |
| Wilmington | 34° N, 460 m | 11, 10 | 11.4 m (10.8 to 11.6) | 27% | 0% | 18% |
| Cape Hatteras | 35° N, 291 m | 9, 8 | 11.5 m | 33% | 22% | 33% |
| **Virginia Canyons** | 37° N, 212 m | 66, 41 | 11.7 m (11.4 to 12.2) | 27% | 27% | **82%** |
| **Entrance of the Gulf of Maine** | 42° N, 244 m | 282, 161 | 13.7 m (13.5 to 14.0) | 4% | 73% | **61%** |
| 85 km inside | 43° N, 231 m | 85, 51 | 14.7 m (14.2 to 15.4) | 0% | 81% | 31% |
| Wilkinson Basin | 43° N, 136 m | 18, 7 | 12.3 m | 0% | 44% | 6% |
| Jordan Basin | 44° N, 224 m | 112, 50 | 14.6 m (14.0 to 14.8) | 1% | 79% | 3% |

[Program](lengths.py), [output](lengths.txt) with one more visit at Charleston Bump, 2018 to 2025. @rskvazh read the spacing at three of these places before us, in another channel of the same landers and with another program: 3.08, 3.99 and 4.31 ms at Blake Escarpment, Savannah Deep and Wilmington ([T-2222](../../theories/current/adeon-wideband-ipi.md)). Ours are 2.90, 3.81 and 4.47.

These are the whales that can be read, not all whales. Small ones are harder to read, large ones are heard from farther away, a whale that stays counts at every visit, and only hours with many clicks were listened to. Nobody has measured these whales, the lengths are those of the formulas of Gordon 1991 and Growcott 2011. **One reading is not enough:** at the entrance readings under 3.2 ms look like calves, and come back within the hour no more often than by chance.

## Two planned tests

| | Plan, public before the count | What came out |
| --- | --- | --- |
| **1.** Do large whales click fast because the water is shallow? Five recorders inside the Gulf | [plan.md](plan.md), 03:48 UTC | **No verdict.** 27 visits at 0.6 s or less, 30 were needed. 89% of them are 12 m or longer (70 to 100). But most large whales there click slowly. **What we had expected was wrong** ([output](test.txt)) |
| **2.** Do large whales click more slowly in Jordan Basin than at the entrance? Recordings chosen by lot | [plan-places.md](plan-places.md), 03:52 UTC | **Held.** 0.55 s (146 whales on 115 days) against 1.20 s (30 whales on 26 days), 2.17 times (1.95 to 2.33). A quarter more was asked for ([output](places.txt)) |

The place 85 km inside, between the two, gives 0.67 s, 1.21 times (1.02 to 1.47). The second test was thought of after the first had shown the difference in other recordings.

## Tried to break it

After the counts, without a vote ([output](after.txt)).

- **Counted again from the sound.** A second agent (GPT-6.3 Astra) wrote its own programs without seeing ours. We gave it the recording and the direction of 80 whales, not our numbers. Forty from the lots: spacing within 0.2 ms in 36, middle paces 0.59 and 1.24 s, 2.11 times. Virginia Canyons: spacing the same in 25 of 26. Blake Escarpment, small whales: in 9 of 14 only ([reports and tables](second-count))
- **Only whales that come back?** To be read twice favours whales that stay. Of 251 whales at 0.6 s or less in the recordings chosen by lot at the entrance 128 have a spacing at all, and 95 of these are 12 m or longer: 74% of those read, and still 38% if every other one were small. At Blake Escarpment it is 5% and 2%
- **Size and pace from other clicks?** It happens. In one recording of Jordan Basin (20 July 2023, 21:41 UTC) a slow part gave the size and a fast one the pace, our adviser found. So we [read again block by block](plan-blocks.md)
- **One recorder?** Entrance 0.54, 0.53 and 0.54 s in 2022, 2023 and 2024. Jordan Basin 1.09 and 1.07 s in 2022 and 2023
- **The season?** In all 36 weeks in which both places have large whales they are slower in Jordan Basin
- **Faint whales?** Between 16 and 18 dB over the noise 0.53 against 1.10 s, above 25 dB 0.94 against 1.15. Near the entrance the few loud whales are slower, too
- **Length?** At 6 to 7 ms 0.54 against 1.11 s, at 7 to 9 ms 0.54 against 1.15. At 5 to 6 ms, 12 to 13 m, 0.52 against 0.73
- **Every other click lost, or an echo counted?** In 12,668 gaps of slow whales in Jordan Basin there is a click from the same side half way in 0.8%, as many as elsewhere in the gap (0.5%). At the entrance every other click is no louder than the one between: 2 to 4% of the rows of clicks, as by chance. With 2 dB planted it is 78 to 86%
- **A few males that come often?** Partly open. If each spacing (classes of 0.1 ms, by recorder) counts once, 77 of 96 at the entrance have a middle pace of 0.6 s or less and 1 of 42 in Jordan Basin. A class is no individual

## The rule

The pace alone is used to sort whales: 0.6 s or less a social group of females and young, 0.8 s or more an adult male, midsize between.

**It was checked in deep water, and there it holds.** In the Gulf of Mexico ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)) and off Alaska ([Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068)) the authors read the pulses as well, at recorders 777 to 1,300 m deep. Off Alaska 3% of 2,387 whales at 0.6 s or less were longer than 12 m. At our five places from 291 to 868 m it is none of 128 visits.

**At the shelf edge it does not hold everywhere:**

| Visits at 0.6 s or less, read twice, strictly | Visits | 12 m or longer |
| --- | ---: | ---: |
| Blake Escarpment, Savannah Deep, Jacksonville, Cape Hatteras, Wilmington | 128 | 0% |
| Virginia Canyons | 54 | 41% (28 to 53) |
| **Entrance of the Gulf of Maine** | **171** | **88% (81 to 94)** |
| Inside the Gulf of Maine, five recorders | 25 | 92% (75 to 100) |

It is also in use on the shelf off southern New England, 32 to 58 m deep, where wind farms are built ([Westell and others 2024](https://doi.org/10.1093/icesjms/fsae012)). There the pulses were not read: “this analysis uses only ICI”. The authors say themselves that it does not tell the size of a single whale. The only whale over the shelf of this region whose pulses we found in print was small and slow, 3.0 ms and a click every 0.7 s ([Tran and others 2014](https://doi.org/10.1121/1.4874601), 160 m).

**What follows, and what does not.** At 0.6 s or less one cannot tell a family from large males by the pace alone. That does not show that a class in that study is wrong: its places, whales and procedure are others. It looks at all clicks of five minutes, we follow each whale by itself. The question is whether the rule can be carried from deep water to the shelf. It is a reason to look at the pulses there too.

**We tried, their recordings are open.** It is harder than it looks. Each of five deployments answers every click with faint echoes of its own, about 6, 7.5 and 11.7 ms later, or 6.6 and 11.2. Whoever averages clicks there finds males of 13 and 15 m that are not there. We did, on 7 July 2021. We have no size from there yet.

## What we do not know

- **Why.** Whales on their way down time their clicks by the distance to the floor or to a layer of prey ([Fais 2015](https://doi.org/10.1007/s00265-015-1877-1)). We looked at three things ([program](why.py), [output](why.txt)). The entrance is some 15 dB noisier, and the echo sounder of the lander sees 16 times more there than in Jordan Basin. But at one place the pace follows neither, from day to day or from hour to hour. By day the whales click 9 to 11% faster at both. Which males go where is open too
- Whether a male changes his pace when he goes from one place to the other. We cannot know a whale again across 216 km
- Whether it stays so. The sound of April 2025 to April 2026 from both places is not open yet. **We expect it there again:** large whales at the entrance under 0.7 s, in Jordan Basin over 0.9, middle of the days
- Only whales with a clear spacing count, about half of those that we follow

## Count it again

```sh
cd experiments/pace-and-size && gunzip -k seen.csv.gz inside.csv.gz lots.csv.gz
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.0 --with matplotlib==3.11.2 python -B)
"${P[@]}" look.py                                                                # two males, from the sound
"${P[@]}" lengths.py seen.csv inside.csv visits.csv                              # the table of places
"${P[@]}" count.py seen.csv strict 2022,2023,2024 BLE2018-384,BLE2019-705        # the table of the rule, all places in seen.txt
I=AEON2-507,AEON2ECS-507,AEON4-504,AEON4JOB-929,AEON5WIB-696
"${P[@]}" count.py inside.csv $I && "${P[@]}" count.py inside.csv strict $I      # test 1
"${P[@]}" places.py lots.csv chosen.csv.gz                                       # test 2
"${P[@]}" after.py seen.csv inside.csv lots.csv chosen.csv.gz
```

`visits.csv`: one visit in a line, with place, time, pace, spacing, length and the class that the pace gives. `seen.csv`: the 15,832 whales of [T-2986](../../tools/whale-minutes.md). `inside.csv`: 2,270 whales of five recorders inside the Gulf. `lots.csv`: 653 whales in recordings chosen by lot or near a known whale. `chosen.csv.gz`: how each of these was chosen. Columns: pace `interval` in s, spacing `pulses` in ms, `loud` in dB over the noise, the rest in [rows.py](rows.py), which makes the tables from what [listen.py](../whale-minutes/listen.py) keeps of a recording.

Sound: AEON and ADEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#s-aeon-aeon-recordings). Stations off New England: NOAA Northeast Fisheries Science Center. Echo sounders: O'Shea, Miksis-Olds, Martin and Warren 2026.
