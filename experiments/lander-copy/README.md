# Is the late copy at a lander the seabed?

Result: [T-4254](../../theories/failed/lander-copy.md). [Rules](plan.md).

```sh
python3 -I experiments/lander-copy/check.py        # every number, standard library, 5 s. Expect check.txt
cd experiments/lander-copy/tool && cargo test --release && cargo build --release      # Rust 1.80 or later
```

| File | What it is |
| --- | --- |
| [whales.csv](whales.csv) | 296 whales: delay of the copy, shift between hydrophones 3 and 1, likeness, planted shift, angle from four hydrophones (clear whales of the second look only) |
| [recordings.csv](recordings.csv) | the 400 recordings with path in NOAA's public archive, size and MD5. All agree with the archive's own list |
| [measure.py](measure.py) | makes whales.csv from the sound, two passes, numpy, scipy and soundfile |
| [tool/](tool/README.md) | the commands `ear` and `head` |

**From the sound:** put the recordings of `recordings.csv` into one folder (9.5 GB), then

```sh
python3 experiments/lander-copy/measure.py ear SOUND EARS experiments/lander-copy/tool/target/release/two-echoes
python3 experiments/lander-copy/measure.py table SOUND EARS whales.csv
```

We ran both again on the 84 recordings that we still have: all 76 whales came out the same in every column. The other 316 were measured with the earlier form of the same programs and the sound was deleted.
