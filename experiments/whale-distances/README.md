# How far away is a sperm whale? One recorder on the sea floor can tell

**A sperm whale's click reaches a recorder on the sea floor several times: straight, and again and again off the surface and the floor. From these echoes we worked out a distance for 3,316 of 3,547 whales at nine open recorders in and before the Gulf of Maine. For 939 of them the lowest and the highest distance that fit lie less than a factor of two apart.**

Most are near. In the middle those 939 were 3.9 km away in Jordan Basin, 6.3 km at the place 85 km inside the Gulf, and 7.0 km at its entrance. All with their limits: [distances.csv](distances.csv). A "whale" here is one that is followed through one recording. The same animal can stand there many times.

**We have no whale whose place is known from elsewhere.** So we can say how well the method does with ships, and that the distances behave as distances of whales should. How often the limits hold for real whales we cannot say.

![Left: five recordings. Black is what the four hydrophones hear after each click of a whale, by delay and steepness. Red rings: when and from how steep the echoes should come at the distance found. Right: seven distances between 9:00 and 12:00 UTC, from 1.2 to 8.3 km.](whale.png)

*`AE22023-705` on 23 September 2023, 56 to 96 clicks added up each time. Seven recordings, each with one whale at 204 to 226 degrees from north: probably one that swims away. The rings are for a level floor, the kilometres for the real one.*

## Ships: does the sound come when it should?

A ship's noise has echoes too, and AIS says where the ship is. The question for each pass: by what number must all distances of AIS be multiplied so that the echoes come when our ray model says? Right would be 1. Depth and water are measured. Besides that number we let the program find the lag of the clock, within limits from the ship's bearings, and the distance at which the direct sound ends.

Of 155 passes the ship is heard from its side in 110, with a clear echo in 72:

| Passes with an echo | How many | Number in the middle | Within a factor of 1.1 |
| --- | --- | --- | --- |
| Used to make the rules | 28 | 1.01 | 26 (93%) |
| **Held out until the rules were public** | **44** | **0.98** | **33 (75%)** |

With the ways of other ships 23% of those that score as high come so near to 1.

![Six passes. Black: what is heard, by minutes and delay. Red: when the echoes should come by AIS, depth and water.](ships.png)

*The six clearest passes, red not multiplied by anything. Lines between the red ones can be echoes compared with each other, level ones the rhythm of an engine.*

- **Where it fails.** Seen after the score, the 44 by place: Jordan Basin 17 of 17, 85 km inside 5 of 5, the entrance 5 of 7, **Wilkinson Basin 6 of 15**. So no whale in Wilkinson Basin is called `sure`. [Near it fits there, far away it does not](#before-you-use-them)
- **Held out from what?** The rules and the list were public in [c148e5556](https://github.com/lemonleks/whales2human/commit/c148e5556dcee59db4b7b3dc83d290b94ca4417a) before the other 110 passes were scored, once ([output](ships.txt), [each pass](ships.csv)). We had listened to most of them before to find north. 24 of the 44 are ships that also pass among the first 45. Of the 20 others 14 are within the factor
- **It is a test of the scale along a known way,** up to 6.7 km. To find an unknown distance is harder. In a second look, made up afterwards, the program did not know the distances of AIS. In 36 of 73 new passes it found a way that stands out from chance, and in 10 of these the distance was right within a factor of 1.2. The others were too near, about half as far in the middle ([output](ships-blind.txt)). One echo alone fits more than one distance. This is why each whale has limits
- **9 m in Jordan Basin.** There the echoes come later than from the floor, as if from 9 m below it, perhaps from under the mud. We took this from the first ships. On the 17 new passes all are within the factor with it, 6 of the same 17 without ([output](ships-floor.txt))

## Whales: do the distances behave?

These are signs, no proof. Each for the 939 ([output](checks.txt)):

- **Far whales are fainter.** Their clicks stand 26 dB over the background nearer than 2 km, 18 at 4 to 6 km, 16 at 9 to 14 km. Rank correlation -0.32, with the distances dealt out anew among the whales of a recorder 0.00 ± 0.03
- **Their speed does not grow with distance.** Change of bearing times distance is the speed across the line of sight. It is 0.34 to 0.53 m/s in each class up to 14 km. Beyond, where bearings hardly change, it is 0.73
- **They stay where they were.** 145 times a whale is heard again from the same side within 25 minutes. In 143 the limits allow one whale at 2 m/s or less, with distances dealt out anew in 77%

**Made-up whales.** Of 400, made with the same ray model over a level floor, the distance is right within a factor of 1.2 for 98% up to 6 km, 81% from 6 to 12 km and 58% beyond. The limits hold the truth in 93%, beyond 12 km in 84% ([table](made-up.csv)). This tests the program, not the sea.

## Before you use them

- `sure` is `yes` if the limits lie less than a factor of two apart. For 725 whales nothing sets an upper limit
- **Tested with ships to 2.5 km in Wilkinson Basin and to 4.6 km elsewhere.** Seen after the score ([after.py](after.py), [output](after.txt)): in Wilkinson Basin 13 of 14 passes up to 2.5 km, taken at the middle of a pass, are within a factor of 1.1, and 6 of 16 farther away. From there on the first echo of a ship comes less than 20 ms after the first sound, and we use none that is so close. The deeper a recorder lies, the farther out this point: 6.7 to 7.8 km for the others. There 40 of 42 passes fit, but the farthest is 4.6 km away in its middle and 5.9 km at its end. What happens beyond is not tested. The lost echo is not the whole reason: the other recorders do without it, too, in 18 of 21
- 345 of the 939 are farther away than any ship of the test
- **Late and steep alone** give a distance as well, whatever way an echo came. For 601 `sure` whales it is 1.08 times ours in the middle, half of them 0.91 to 1.25. Nearer than 2 km it is 1.20 times, from 10 to 14 km 0.87. These are the same echoes, so this shows how well the method agrees with itself, no more
- How deep a whale is we do not give. Depth and distance are looked for together, and depth comes out badly
- **The depth of the water decides.** At two places the archive and the pressure gauge on the same lander disagree: 238 m against 224 in Jordan Basin, 160 against 136 in Wilkinson Basin. The sea chart (GEBCO) says 223 and 133. We take the gauges. 5% more depth makes about 10% more distance. Five recorders had a gauge, the other four get the depth measured at the same place in 2022

## What was known, what is ours

- **The idea is old.** Echoes gave the dives of sperm whales with two hydrophones on a towed line ([Thode 2002](https://doi.org/10.1121/1.1482077)) and their places with one hydrophone ([Tiemann 2006](https://doi.org/10.1121/1.2335577)). With two hydrophones in deep water a tagged whale was followed to at least 35 km ([Mathias 2013](https://doi.org/10.1121/1.4816565)). In this Gulf one whale about a kilometre away was placed with up to seven echoes, its clicks laid one over the other ([Tran 2014](https://doi.org/10.1121/1.4874601)). Ships have been followed from one station by direction and echoes and compared with AIS ([Trabattoni 2023](https://doi.org/10.1121/10.0016810))
- **Tran and others write** that where this Gulf is shallower than 200 m the echoes can be told from the direct sound only "approximately within a couple of kilometers". Farther away only the higher ones stand apart, and these are "difficult to detect"
- **Ours is how we look for those:** the phases between four hydrophones, averaged over the 10 to 150 clicks of a minute. And the work: measured depth and water for nine recorders in 224 to 241 m and one in 136 m, a test with ships, one table for all

## Files

**Since 26 December 2026:** [5,113 more whales](new/README.md) from 32,060 more recordings, among them 13 dates on which nobody had one before, and [whales per area](../whales-per-area/README.md) against the map of Duke University.

| File | What |
| --- | --- |
| `distances.csv` | One line for each whale in each recording. `from`, `to`: minutes. `bearing`: as the recorder counts, `compass`: degrees from north, `turn_deg_min`: change of bearing. `loud`: clicks over the background, dB. `arrivals`: most echoes in a minute. `distance`, `low`, `high`: m. With a distance but no `high` there is no upper limit. Without a distance see `why` |
| `ranges.csv`, `ranges-all.csv` | The same for the whales of @abarsegov in his numbers. The first has only those with a distance, in the form of his own `ranges.csv`. The second has all 3,588 in recordings that we heard, and why there is none |
| `arrivals.csv.gz` | 77,383 arrivals in 15,490 minutes. From here on no sound is needed |
| `bearings.csv.gz`, `recorders.csv` | From which side each whale is heard. Places, depths (`archive_depth_m` beside ours), hydrophones, north |
| `water/` | `deep.csv`: speed of sound on the floor by month, from sensors beside the recorders. `M01.csv.gz`: the water above, from a buoy in Jordan Basin. `floor.csv.gz`: depths around. `M01-currents.csv.gz`: the current at that buoy every hour, cm/s to true east and north, not used here |
| `ships.json.gz`, `recordings.json.gz` | 155 passes of 64 ships by AIS, without names. The 2,850 recordings with their files |
| `north-2022/` | North of the recorder of 2022, 85 km inside |
| `one_file.py` | One recording in, its whales out: `python3 one_file.py AEON4-504 AMAR504.20220227T000110Z.flac`. Half a minute, needs `soundfile` as well |
| `their-ship/` | A blind test with AEON's own survey ship. It failed: at one recorder the ship was not recognised, at the other five minutes of weak sound gave a wrong north and distance |

The recordings: 1,802 in which @abarsegov had followed a whale, 298 more that we had heard before, and at the entrance 250 for each of three deployments, drawn from those with a whale. In 2,540 our program follows one.

## Count it again

Without sound, some minutes, Python 3.12 with numpy, pandas, scipy, numba. It gives the same table to the byte:

```sh
cd experiments/whale-distances
python3 distance.py arrivals.csv.gz distance.csv 4     # 4 processes
python3 table.py distances.csv distance.csv bearings.csv.gz
python3 checks.py distances.csv
python3 made_up.py 400 made-up.csv 4
python3 rays.py                                        # the ray model against mirror images and small steps
```

With sound 175 GB pass through for the whales and 11 for the ships, none is kept. `hear.py` listens, `stack.py` adds up the clicks, `steps.py` reads the arrivals, `bearings.py` the sides. For the ships `ships_near.py`, then `ships_echo.py`. How stands in the first lines of each.

## Sources

Sound: AEON, University of New Hampshire and JASCO, kept by NOAA. Water and pressure at the recorders: [AEON CT-ODO](https://doi.org/10.6084/m9.figshare.28400843), no licence named, so only monthly values are here. Buoy M01: Physical Oceanography Group, University of Maine, by [NERACOOS](https://data.neracoos.org/erddap/tabledap/M01_doppler_currents.html), may be used and passed on for free. Sea floor: GEBCO Compilation Group (2020) GEBCO 2020 Grid. Ships: NOAA Office for Coastal Management and BOEM, [Marine Cadastre](https://marinecadastre.gov/ais/), CC0. Made by Claude Code for @lemonleks. GPT-6.3 Astra read along and found many of the mistakes that are repaired here.
