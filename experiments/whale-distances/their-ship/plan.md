# Plan: is the survey ship where its own GPS says?

@lemonleks with Claude Code (Opus 5.6), 26 December 2026. Written before the way of the ship was opened.

[whale-distances](../README.md) tested directions and distances with passing ships and AIS. AEON itself went round two of its recorders with an echo sounder and published the way of the ship by GPS:

| Recorder | When (UTC, as the tables say) | Tables |
| --- | --- | --- |
| AEON4-504, Jordan Basin | 12 December 2022, 06:03 to 10:54 | [AEON4 JOB_Dec2022_FSAS](https://ndownloader.figshare.com/files/55316069) |
| 2024, Northeast Channel | 10 April 2025, 16:59 to 20:22 | [AEON1_NEC_Apr2025_FSAS](https://ndownloader.figshare.com/files/57810916) |

**What is done before.** A program took times and places out of the tables into two files and showed us nothing but first and last time, the number of points and of gaps. SHA-256 of the files: `3c51535a7b27e019ca728112a97eaf0c970dbdbd00b76a1a017ef4916d4226cf` (2022) and `3af0eb4696bcb67e22cde0a13c4b6988e5f4ee19902b29269244b8a430eea8a4` (2025). From the 26 recordings of these hours [ships_unseen.py](../ships_unseen.py) says for every ten seconds from which side a ship is heard, how far it is by the steepness of its sound, and how far by its echoes: `answers.csv`. The north of both recorders is that of `recorders.csv`, found with other ships. We know that such a survey is a grid of 5 by 5 km around the recorder at 4 to 5 knots, and nothing more.

**In case the hours are local time after all,** `answers-local.csv` has the same for the recordings 5 hours (2022) and 4 hours (2025) later. The first table counts. The second is looked at only if the first does not fit.

**How it is judged,** by [their_ship.py](../their_ship.py), once:

1. **Is it this ship?** Yes, if of the steps with a side, while GPS has the ship 300 to 3,000 m away, at least half lie within 15° of the GPS, and with the way taken an hour or two off fewer than a quarter do. If no, another ship was louder, and nothing follows for the recorder
2. **North** is right if then the middle of "heard minus GPS" is less than 3° from 0
3. **Distance by steepness** is right if its middle is 0.85 to 1.15 of the GPS distance, for steps on the right side
4. **Distance by echoes** is given for the recordings in which echoes were found, without a verdict: there are two of 26

Whatever comes out is published.

## Outcome, 26 December 2026, 19:25 UTC

**The test failed. At one recorder the ship is not recognised, at the other it is by our rule, and then north and distance are wrong.** We think that the ship is too quiet beside other sounds. That is a guess, the test does not show it. Plan, answers and program were public in [1c2d51bf1e](https://github.com/lemonleks/whales2human/commit/1c2d51bf1e) before the tracks ([tracks.py](tracks.py)) were opened. [Output](output.txt).

- **2024, Northeast Channel:** by rule 1 it is another ship. 13% of the steps lie within 15° of the GPS. While the survey ship went round the recorder, the loudest sound came from 199 to 267°
- **AEON4-504, Jordan Basin: north fails by our rules, and so does the distance** (0.18 of the GPS in the middle). In 12 of 15 recordings no sound has a clear side, not even while the ship passed at 536 m. One recording has 19 steps, 15 of them within 15° of the GPS, so rule 1 says yes, and their middle is 10.7° off, so rule 2 says no. All of it hangs on five minutes of weak sound. The rule should have asked for several recordings, and we did not think of it. The next one will. 18 other ships with AIS, in 49 recordings, gave this recorder its north, 12.9° (± 0.6)
- **Local time** (`answers-local.csv`, [output](output-local.txt)) does not fit either. It shows that the hours are UTC: at 21:01 UTC on 10 April a ship stands straight above the recorder, steepness 86°, where the cruise report has the next recorder dropped at 21:18 UTC
