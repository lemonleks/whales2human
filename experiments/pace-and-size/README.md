# Slow clicks tell a male sperm whale. Fast clicks do not tell a family

**A rule in use takes 0.6 s or less from click to click for a social group of females and young, and 0.8 s or more for an adult male. We asked it of 55 whales that wore a recorder, so that one knows who they are.** Slow is right: 38 females are an “adult male” 1% of the time. **Fast is not: 17 large males are a “social group” 29% of the time, and an “adult male” only 24%.**

| Five minutes of clicks | Up to 0.6 s, “social group” | Between, “midsize” | From 0.8 s, “adult male” |
| --- | ---: | ---: | ---: |
| 38 females: Dominica, Gulf of Mexico, Azores | 93% (89 to 96) | 5% (3 to 9) | **1%** (1 to 2) |
| 17 males of 11 m or longer: Norway, Kaikōura, Delaware | **29%** (18 to 41) | 46% (34 to 59) | 24% (16 to 34) |

*Each whale one vote. The [plan](plan-tags.md) was public before the count ([program](tags.py), [output](tags.txt), [each whale](tags.csv)). The clicks are from the tables of Tiago A. Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).*

So if males and females click for as long, every fourth “social group” is a male. These males are fast when they are deep: below 600 m half of their time is “social group”, in dives of up to 250 m only 4%. But that is not so everywhere. **At the entrance of the Gulf of Maine, in 244 m of water, large males click every 0.55 s.** Below are these stations, and a measure that does not change with the pace: the time between the pulses inside a click tells the length. We read it for 792 visits of whales at eleven places from Florida to the Gulf of Maine: [visits.csv](visits.csv).

@lemonleks with Claude Code (Claude Opus 5.6), 27 December 2026. Places and lengths were counted again from the sound by a second agent. Nothing here is checked by another team yet. The way to follow a whale and to read the pulses is the work of @abarsegov ([shared pace](../../discoveries/shared-pace.md), [own pace](../../discoveries/own-pace.md)).

## One male, both classes within nine minutes

![One whale in one recording of nine minutes. It begins with a click every 2 s, then every 1.5 s. Between the second 110 and the second 141 the time falls to 0.6 s, and then it stays between 0.4 and 0.6 s for the other six minutes. On the right the loudest clicks of the slow and of the fast part: the second pulse comes after 7.20 and 7.19 ms.](both-paces-one.png)

*85 km inside the Gulf of Maine, 6 September 2023. All clicks from one side. A second whale gives nine faint ones from another side in the seconds 141 to 144, they are left out. [both-paces.py](both-paces.py) fetches the open recording (55 MB) and draws this ([output](both-paces.txt)).*

It begins to click, and from the second 110 to the second 141 the time between clicks falls from 1.29 to 0.59 s, step by step and with no click missing. The pulses do not change: 7.20 ms in the slow part, 7.19 in the fast one. They are no echo of the sea: the clicks come again off the surface and the floor, some 35 and 90 ms later, and there the pulses are 7.20 ms apart as well. How deep it is we have not shown. In another recording two males of 15 and 16 m do the same at once, each on its own side of the recorder ([picture](both-paces-two.png)).

**The rule looks at five minutes at a time.** By it this whale is a social group both times: most of its gaps are between 0.4 and 0.5 s in the first five minutes and in the rest. The male of 16 m is an adult male in the first five minutes and a social group in the rest.

**It is not rare.** Of the 17 males with a recorder all have windows of an “adult male” and 15 have windows of a “social group”. Of 111 large whales at our stations, drawn by lot, one a day and place, 17 (15%) were at both paces within nine minutes. In twelve days of every recording at this place it was 18 of 78 ([program](within.py), [output](within.txt)). We counted this after we had seen it, not by a plan.

## The pace goes with the place

![Three days. On the left the time from click to click through the day, on the right the lengths of the whales by the pulses of their clicks. Blake Escarpment: 0.6 s or faster all day, whales of 8.7 m. Entrance of the Gulf of Maine: 0.6 s or faster all day, whales of 14 m. Jordan Basin: about 1.1 s, a whale of 15.7 m.](days.png)

*Three days. By the [rule](#the-rule) the pace on the left makes A and B social groups of females and young, and C an adult male. The pulses on the right say that B are males of 14 m. White crosses: the usual time between clicks in five minutes ([program](days.py), [output](days.txt)).*

![Three circles, one for each recorder. A point is a large whale, its direction the side it is heard from, its distance from the centre the time between its clicks. At the entrance most points are near 0.5 s, on all sides. 85 km inside they are near 0.5 s in the south and east and beyond 1 s in the north. In Jordan Basin they are beyond 1 s on all sides.](sides.png)

**It is about grounds, not about whole basins.** At the recorder 85 km inside, large whales from the north and northwest click every 1.11 s, from all other sides every 0.61. On the same day that is 1.61 times (1.39 to 1.87), on 13 of 14 days. And it seems to be the same animals: a whale with the same pulses within 0.03 ms and 24 hours is 1.64 times slower there than itself on the other side (1.41 to 1.90, ten days). At the entrance the whales in the line of the channel are slower too, 1.29 times. We chose these sides after looking ([program](sides.py), [output](sides.txt)).

## How the length is read

![Two males in five seconds of a recording. Every click of one has its second pulse after 7.49 ms, every click of the other after 7.10 ms.](two-males.png)

A click of a sperm whale is a row of pulses, because the sound runs to and fro in its head. The longer the head, the longer the time between them. Here two males click at once at the entrance of the Gulf of Maine, from two directions. Sorted by that alone, the pulses are 7.49 ms apart in 31 of 32 clicks of one and 7.10 ms in 9 of 10 of the other. An echo of the recorder would be the same for both. [look.py](look.py) fetches these 24 seconds (5 MB) and prints them click by click ([output](look.txt)).

## How long they are at eleven places

![Lengths of whales at ten places, from the south at the bottom to the north at the top, coloured by the time from click to click. At Blake Escarpment fast clicks are those of whales of 8 to 10 m. At Virginia Canyons and at the entrance of the Gulf of Maine they are those of whales up to 15 m. In Jordan Basin whales of 12 to 16 m click slowly.](lengths.png)

*One point is one visit of a whale whose length was read twice. Points in a column are mostly one whale that came back.*

| Place | Latitude, depth | Visits, days | Middle length | Under 11 m | 12.5 m or longer | A click every 0.6 s or faster |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Blake Escarpment | 29° N, 868 m | 159, 52 | 9.3 m (8.9 to 10.7) | 77% | 9% | 47% |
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

These are the whales that can be read, not all whales. Large ones are heard from farther away, a whale that stays counts at every visit, and only hours with many clicks were listened to. It matters how one counts: a day with a single whale is more often the day of a large one. One whale a day by lot gives 10.7 m at Blake Escarpment, 11.4 at Virginia Canyons, 12.8 at the entrance, 15.0 85 km inside and 14.9 in Jordan Basin. Nobody has measured these whales, the lengths are those of the formulas of Gordon 1991 and Growcott 2011. They may be too short: three males off Norway were 16.3, 16.0 and 14.3 m by video ([Teloni and others 2008](https://doi.org/10.1016/j.jembe.2007.10.010)) and 14.6, 13.2 and 11.1 m by their pulses in the table of Marques. Off Virginia a drone measured whales in 2021 and 2022, 9.8 m in the middle of 13 ([Engelhaupt and others 2024](https://navymarinespeciesmonitoring.us/application/files/4317/3799/2921/Engelhaupt_et_al._2024_-_OCS_VACAPES_2023_FINAL.pdf), table 2), where we have 11.7 at the edge of the shelf. So take the slope from south to north from this table, not the length of a population. **One reading is not enough:** at the entrance readings under 3.2 ms look like calves, and come back within the hour no more often than by chance.

## Six planned tests

| | Plan, public before the count | What came out |
| --- | --- | --- |
| **1.** Do large whales click fast because the water is shallow? Five recorders inside the Gulf | [plan.md](plan.md), 03:48 UTC | **No verdict.** 27 visits at 0.6 s or less, 30 were needed. 89% of them are 12 m or longer (70 to 100). But most large whales there click slowly. **What we had expected was wrong** ([output](test.txt)) |
| **2.** Do large whales click more slowly in Jordan Basin than at the entrance? Recordings chosen by lot | [plan-places.md](plan-places.md), 03:52 UTC | **Held.** 0.55 s (146 whales on 115 days) against 1.20 s (30 whales on 26 days), 2.17 times (1.95 to 2.33). A quarter more was asked for ([output](places.txt)) |
| **3.** The same with size and pace from the same clicks, one whale a day by lot, no need to come back | [plan-blocks.md](plan-blocks.md), 04:31 UTC | **Held.** 0.57 s (22 whales) against 1.10 s (40), 1.95 times (1.68 to 2.27). **Whether most fast whales at the entrance are large cannot be told:** 13 of 22, 59% (38 to 78). We had expected 70 to 90% ([output](blocks.txt)). A rounding fault that our adviser found, put right: 1.97 times (1.72 to 2.32), 14 of 24 ([output](blocks-rounded.txt)). With stricter blocks the lower end falls to 1.5 |
| **4.** Is the spacing there in the next minute of sound, also between 8 and 20 kHz, where we had never looked? | [plan-wide.md](plan-wide.md), 04:43 UTC | **Cannot be told** for the 50 fast large whales that decide: found in 20% (10 to 32), by chance 10. For all 178 whales it is 28% (21 to 35), and 54% (47 to 61) in the band that we use ([output](wide.txt)) |
| **5.** Does one male change his pace? 864 recordings of twelve days, 666 of them never heard | [plan-diary.md](plan-diary.md), 04:55 UTC | **No verdict.** In the new ones he is read 11 times on 4 days, 30 on five were needed ([output](diary.txt)). In all 37 readings, old and new, he is a “social group” 12 times and an “adult male” 19 times ([output](within.txt)) |
| **6.** Does the pace tell a male from a female, when one knows who it is? 55 whales with a recorder | [plan-tags.md](plan-tags.md), 05:33 UTC | **Males are not found:** 24% (16 to 34) of their time, more than half was asked for. **They are taken for a social group:** 29% (18 to 41), more than a tenth was asked for. **Females are not taken for males:** 1%. As we had expected ([output](tags.txt)) |

The place 85 km inside, between the two, gives 0.67 s in test 2 and 0.73 in test 3. Test 2 was thought of after test 1 had shown the difference in other recordings. Tests 2 and 3 ask new recordings, not new whales: some males come for weeks.

## Tried to break it

After the counts, without a vote ([output](after.txt)).

- **Counted again from the sound.** A second agent (GPT-6.3 Astra) wrote its own programs without seeing ours. We gave it the recording and the direction of 80 whales, not our numbers. Forty from the lots: spacing within 0.2 ms in 36, middle paces 0.59 and 1.24 s, 2.11 times. Virginia Canyons: spacing the same in 25 of 26. Blake Escarpment, small whales: in 9 of 14 only ([reports and tables](second-count))
- **A small whale read double?** Then its print would have a peak at half of the spacing. In 2,458 prints of large whales at the entrance there is none: it is more than half as high there in 1.1%, and in 1.1% beside it ([program](double.py), [output](double.txt))
- **Size and pace from other clicks?** It happens. In a recording of Jordan Basin (20 July 2023, 21:41 UTC) a slow part gave the size and a fast one the pace, our adviser found. Test 3 was made for that
- **One recorder?** Entrance 0.54, 0.53 and 0.54 s in 2022, 2023 and 2024. Jordan Basin 1.09 and 1.07 s in 2022 and 2023
- **The season?** In all 36 weeks in which both places have large whales they are slower in Jordan Basin
- **Faint whales?** Between 16 and 18 dB over the noise 0.53 against 1.10 s, above 25 dB 0.94 against 1.15. Near the entrance the few loud whales are slower, too
- **Length?** At 6 to 7 ms 0.54 against 1.11 s, at 7 to 9 ms 0.54 against 1.15. At 5 to 6 ms, 12 to 13 m, 0.52 against 0.73
- **Every other click lost, or an echo counted?** In 12,668 gaps of slow whales in Jordan Basin there is a click from the same side half way in 0.8%, as many as elsewhere in the gap (0.5%). At the entrance every other click is no louder than the one between: 2 to 4% of the rows of clicks, as by chance. With 2 dB planted it is 78 to 86%
- **A few males that come often?** Partly open. If each spacing (classes of 0.1 ms, by recorder) counts once, 77 of 96 at the entrance have a middle pace of 0.6 s or less and 1 of 42 in Jordan Basin. A class is no individual

## The rule

The pace alone is used to sort whales: 0.6 s or less a social group of females and young, 0.8 s or more an adult male, midsize between.

**It was checked in deep water, and there it holds.** In the Gulf of Mexico ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)) and off Alaska ([Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068)) the authors read the pulses as well, at recorders 777 to 1,300 m deep. Off Alaska 3% of 2,387 whales at 0.6 s or less were longer than 12 m. At our five places from 291 to 868 m it is none of 100 visits.

**At the shelf edge it does not hold everywhere.** Whales at 0.6 s or less, and how many of them are 12 m or longer, counted in three ways:

| | One whale a day by lot, size and pace from the same clicks | Every whale whose size could be read | Only whales read twice |
| --- | ---: | ---: | ---: |
| Blake Escarpment, Savannah Deep, Jacksonville, Cape Hatteras, Wilmington | 0 of 18 | 6% of 1,052 | 0% of 100 |
| Virginia Canyons | 11 of 38, 29% (13 to 46) | 30% of 597 | 41% (28 to 53) of 54 |
| **Entrance of the Gulf of Maine** | **14 of 24, 58%** (39 to 76) | **72% of 1,889** | **88%** (81 to 94) of 171 |
| Inside the Gulf of Maine | 6 of 8 | 85% of 248 | 92% (75 to 100) of 25 |

Females reach 12.5 m ([NOAA](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/mfr6117.pdf)). With 13 m as the limit it is 122 of 171 at the entrance, 9 of 54 at Virginia Canyons and none in deep water, read twice. Many whales have no size. At the entrance 251 whales at 0.6 s or less were in the recordings chosen by lot, 128 of them could be read and 95 are large: 38% even if every other one were small.

It is also in use on the shelf off southern New England, 32 to 58 m deep, where wind farms are built ([Westell and others 2024](https://doi.org/10.1093/icesjms/fsae012)). There the pulses were not read: “this analysis uses only ICI”. The authors say themselves that it does not tell the size of a single whale. The only whale over the shelf of this region whose pulses we found in print was small and slow, 3.0 ms and a click every 0.7 s ([Tran and others 2014](https://doi.org/10.1121/1.4874601), 160 m).

**What follows, and what does not.** At 0.6 s or less one cannot tell a family from large males by the pace alone. That does not show that a class in that study is wrong: its places, whales and procedure are others, and where the tagged males were in dives of up to 250 m only 4% of their time was at 0.6 s or less. It looks at all clicks of five minutes, we follow each whale by itself. The question is whether the rule can be carried from deep water to the shelf. It is a reason to look at the pulses there too.

**We tried, their recordings are open.** It is harder than it looks. In the averages of each of five deployments stand steady peaks of its own, at about 6, 7.5 and 11.7 ms or at 6.6 and 11.2, whatever whales there were. Taken for pulses they are males of 13 and 15 m. We made that mistake, on 7 July 2021. We have no size from there yet.

## What we do not know

- **Why the grounds differ. Perhaps the pace tells how sparse the prey is.** In 0.55 s sound runs to something 410 m away and back, in 1.2 s 890 m. The floor is at most 0.32 s there and back, so it does not set this pace. Off Norway it did not either in dives of less than 1,200 m, but there males clicked the more slowly after a catch, the longer it took to the next one ([Fais and others 2015](https://doi.org/10.1007/s00265-015-1877-1), rank correlation 0.58, eight whales). If it is so here, males in Jordan Basin should catch less often than at the entrance. That can be tested
- What it is not, as far as we see. We looked at three things ([program](why.py), [output](why.txt)). The entrance is some 15 dB noisier, and the echo sounder of the lander sees 16 times more there than in Jordan Basin. But at one place the pace follows neither, from day to day or from hour to hour. By day the whales click 9 to 11% faster at both
- Whether two whales of one size are taken for one. Within one recording that would need the same side as well
- Whether it stays so. The sound of April 2025 to April 2026 from both places is not open yet. **We expect it there again:** large whales at the entrance under 0.7 s, in Jordan Basin over 0.9, middle of the days
- Only whales with a clear spacing count, about half of those that we follow

## Count it again

```sh
cd experiments/pace-and-size && gunzip -k seen.csv.gz inside.csv.gz lots.csv.gz blocks.csv.gz diary-blocks.csv.gz
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.0 --with matplotlib==3.11.2 python -B)
"${P[@]}" look.py                                                                # two males, from the sound
uv run --no-project --with numpy==2.5.5 --with scipy==1.18.0 --with soundfile==0.14.0 --with matplotlib==3.11.2 python -B both-paces.py one both-paces-one.png   # and: two
"${P[@]}" lengths.py seen.csv inside.csv visits.csv                              # the table of places
"${P[@]}" count.py seen.csv strict 2022,2023,2024 BLE2018-384,BLE2019-705        # the table of the rule, all places in seen.txt
I=AEON2-507,AEON2ECS-507,AEON4-504,AEON4JOB-929,AEON5WIB-696
"${P[@]}" count.py inside.csv $I && "${P[@]}" count.py inside.csv strict $I      # test 1
"${P[@]}" places.py lots.csv chosen.csv.gz                                       # test 2
"${P[@]}" after.py seen.csv inside.csv lots.csv chosen.csv.gz
"${P[@]}" within.py blocks.csv diary-blocks.csv                                  # both paces within nine minutes, and test 5 with all readings
"${P[@]}" sides.py seen.csv inside.csv lots.csv sides.png
"${P[@]}" tags.py try                                                            # test 6 on made-up whales. With clall.txt of S429C: tags.py count
"${P[@]}" diary.py count diary-blocks.csv diary-used.csv                         # test 5
```

`visits.csv`: one visit in a line, with place, time, pace, spacing, length and the class that the pace gives. Two recorders at Blake Escarpment lay 89 m apart for two weeks: `lengths.py` and `after.py` take one of them, `seen.txt` counts both. `diary-blocks.csv.gz`: every whale in 864 recordings, in blocks of 30 clicks. `seen.csv`: the 15,832 whales of [T-2986](../../tools/whale-minutes.md). `inside.csv`: 2,270 whales of five recorders inside the Gulf. `lots.csv`: 653 whales in recordings chosen by lot or near a known whale. `chosen.csv.gz`: how each of these was chosen. Columns: pace `interval` in s, spacing `pulses` in ms, `loud` in dB over the noise, the rest in [rows.py](rows.py), which makes the tables from what [listen.py](../whale-minutes/listen.py) keeps of a recording.

Sound: AEON and ADEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#s-aeon-aeon-recordings). Stations off New England: NOAA Northeast Fisheries Science Center. Echo sounders: O'Shea, Miksis-Olds, Martin and Warren 2026.
