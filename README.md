# Shots and clicks in the long ESRF recordings

Derived from the public recordings of 11 minutes in [NOAA's archive](https://doi.org/10.25921/sbnr-8505) (ESRF 2015 to 2017, JASCO Applied Sciences). No sound is in here. Made by `air_gun_pause.py scan` for the test of air-gun shots and the clicks of hunting sperm whales in [whales2human](https://github.com/DenisSergeevitch/whales2human).

`development/`: all 24,192 long recordings of stations 14 and 16 on days with sperm whales, in 20 parts. They serve only to develop the test. One JSON line for each recording:

| Field | Meaning |
| --- | --- |
| `station`, `day`, `file` | where it was recorded, the day (UTC), its name in the archive |
| `shots`, `numbers` | times of regular pulses between 40 and 160 Hz in s, up to one offset, and their numbers (a missing number is a pulse not found) |
| `like`, `rise`, `loud` | how alike the pulses are, how steeply they rise (dB), how loud they are against the background (dB) |
| `leak` | how far the band of 2 to 3.8 kHz rises with the pulses, in dB |
| `pieces` | for each of eleven pieces of 61.4 s nothing, or the clicks of one sperm whale: `tc` in s, `q` in dB over the background |
| `peaks` | only with pulses and a whale: all peaks of each piece with a whale, times and heights |
| `short` | the recording is shorter than 600 s and was not used |

A recording has shots, no shots or neither by the rules in the plan of the test. Check the files with `shasum -a 256 -c SHA256SUMS`.

`sample/`: 700 of these whales with the **shots of other days** and made-up station names. It only serves to see whether two programs give the same scores. It says nothing about whales and shots.
