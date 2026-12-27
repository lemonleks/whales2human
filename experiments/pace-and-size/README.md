# Large male sperm whales click twice as fast at the entrance of the Gulf of Maine as in Jordan Basin

**Whales of 12 to 16 m, too long for females, click every 0.55 s in the Northeast Channel and every 1.2 s in Jordan Basin, 216 km away and about as deep.** So the time from click to click does not tell how large a whale is unless one knows the place. A rule in use takes it for the size: at the entrance it would call 66% of the visits of such whales a social group of females and young, in Jordan Basin 3%.

@lemonleks with Claude Code (Claude Opus 5.6), 27 December 2026. Not checked by a second person yet. The way to follow a whale and to read the pulses is the work of @abarsegov ([shared pace](../../discoveries/shared-pace.md), [own pace](../../discoveries/own-pace.md)).

![Three charts of the time between clicks against the time between the pulses of a click, one point for each visit. Blake Escarpment, 868 m deep: small whales at 0.55 s, the few large ones at 0.7 to 1 s. Entrance of the Gulf of Maine, 240 m: most large whales at 0.45 to 0.6 s. Jordan Basin, 224 m: nearly all large whales at 0.8 to 1.5 s.](pace.png)

*A click is a row of pulses. The time between them grows with the head, so it tells the length: 5 ms is a whale of 12 m. The colours are the classes of the rule. Where they come from: [below](#the-rule).*

## Two planned tests

| | Plan, public before the count | What came out |
| --- | --- | --- |
| **1.** Do large whales click fast because the water is shallow? Five recorders inside the Gulf | [plan.md](plan.md), 03:48 UTC | **No verdict.** 27 visits at 0.6 s or less, 30 were needed. 89% of them are 12 m or longer (70 to 100). But most large whales there click slowly. **What we had expected was wrong** ([output](test.txt)) |
| **2.** Do large whales click more slowly in Jordan Basin than at the entrance? Recordings chosen by lot | [plan-places.md](plan-places.md), 03:52 UTC | **Held.** 0.55 s (146 whales on 115 days) against 1.20 s (30 whales on 26 days), 2.17 times (1.95 to 2.33). A quarter more was asked for ([output](places.txt)) |

The place 85 km inside, between the two, gives 0.67 s, 1.21 times (1.02 to 1.47). The second test was thought of after the first had shown the difference in other recordings.

## Tried to break it

After the counts, without a vote ([output](after.txt)).

- **One recorder?** Entrance 0.54, 0.53 and 0.54 s in 2022, 2023 and 2024. Jordan Basin 1.09 and 1.07 s in 2022 and 2023
- **The season?** In all 36 weeks in which both places have large whales they are slower in Jordan Basin
- **Faint whales?** Between 16 and 18 dB over the noise 0.53 against 1.10 s, above 25 dB 0.94 against 1.15. Near the entrance the few loud whales are slower, too
- **Length?** At 6 to 7 ms 0.54 against 1.11 s, at 7 to 9 ms 0.54 against 1.15. At 5 to 6 ms, 12 to 13 m, 0.52 against 0.73
- **Every other click lost, or an echo counted?** In 12,668 gaps of slow whales in Jordan Basin there is a click from the same side half way in 0.8%, as many as elsewhere in the gap (0.5%). At the entrance every other click is no louder than the one between: 2 to 4% of the rows of clicks, as by chance. With 2 dB planted it is 78 to 86%
- **A few males?** Partly open. The spacings in Jordan Basin fall into 18 groups, perhaps as many whales or fewer. None of the 18 clicks at 0.6 s or less in the middle, at the entrance 24 of 39 do

**Is it the whale that we measure?** The spacing comes back from the same side after 10 to 65 minutes in 37 to 48% of pairs and after 3 to 30 days in 9 to 15%, and two whales heard at once have different ones ([plan](plan.md#what-we-have-seen)).

## The rule

In 176 click trains of the Gulf of Mexico larger whales clicked more slowly ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)). At Blake Escarpment, in deep water, we find the same: of 103 visits at 0.6 s or less none is of a large whale. Since then the pace alone is used to tell social groups (0.6 s or less), midsize animals and adult males (0.8 s or more), also on the shelf off southern New England, where wind farms are built ([Westell and others 2024](https://doi.org/10.1093/icesjms/fsae012)).

| Whales that click every 0.6 s or faster, read twice, strictly | Visits | 12 m or longer |
| --- | ---: | ---: |
| Blake Escarpment, Savannah Deep, Jacksonville, Cape Hatteras, Wilmington | 128 | 0% |
| Virginia Canyons | 54 | 41% (28 to 53) |
| **Entrance of the Gulf of Maine** | **171** | **88% (81 to 94)** |
| Inside the Gulf of Maine, five recorders | 25 | 92% (75 to 100) |

**What follows, and what does not.** At 0.6 s or less one cannot tell a family from large males by the pace alone. That does not show that a class in those studies is wrong: their places, whales and procedure are others. They look at all clicks of five minutes, we follow each whale by itself. It is a reason to look at the pulses there too.

**Their own recordings are open, and we tried.** At station COX01 (NOAA, 7 July 2021) a loud whale seemed to show a spacing of 6.57 ms for four hours. It was an echo at the recorder: the same clicks have a second line at 11.20 ms, both constant to 0.005 ms. In 40 m of water the pulses are hard to read. We have no size from there.

## What we do not know

- **Why.** Whales on their way down time their clicks by the distance to the floor or to a layer of prey ([Fais 2015](https://doi.org/10.1007/s00265-015-1877-1)). Prey, depth of the hunt, or which males go where: all open. The recorders do not tell how deep these whales are
- Whether a male changes his pace when he goes from one place to the other. We cannot know a whale again across 216 km
- Whether it stays so. The sound of April 2025 to April 2026 from both places is not open yet. **We expect it there again:** large whales at the entrance under 0.7 s, in Jordan Basin over 0.9, middle of the days
- Only whales with a clear spacing count, about half of those that we follow

## Count it again

```sh
cd experiments/pace-and-size && gunzip -k *.csv.gz
P=(uv run --no-project --with numpy==2.5.5 python -B)
"${P[@]}" count.py seen.csv strict 2022,2023,2024 BLE2018-384,BLE2019-705        # the table above, all places in seen.txt
I=AEON2-507,AEON2ECS-507,AEON4-504,AEON4JOB-929,AEON5WIB-696
"${P[@]}" count.py inside.csv $I && "${P[@]}" count.py inside.csv strict $I      # test 1
"${P[@]}" places.py lots.csv chosen.csv.gz                                       # test 2
"${P[@]}" after.py seen.csv inside.csv lots.csv chosen.csv.gz
```

`seen.csv`: the 15,832 whales of [T-2986](../../tools/whale-minutes.md). `inside.csv`: 2,270 whales of five recorders inside the Gulf. `lots.csv`: 653 whales in recordings chosen by lot or near a known whale. `chosen.csv.gz`: how each of these was chosen. Columns: pace `interval` in s, spacing `pulses` in ms, `loud` in dB over the noise, the rest in [rows.py](rows.py), which makes the tables from what [listen.py](../whale-minutes/listen.py) keeps of a recording.

Sound: AEON and ADEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#s-aeon-aeon-recordings). Station COX01: NOAA Northeast Fisheries Science Center.
