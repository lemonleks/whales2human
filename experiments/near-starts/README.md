# Near starts: whales side by side at Blake Escarpment

[Result](../../theories/current/near-starts.md) · [Plan](plan.md), public before the score

| File | What |
| --- | --- |
| [voices.py](voices.py) | The finder: rows of clicks of one voice, also where several whales click from nearly one direction |
| [plants.py](plants.py) | Real codas put into the sound at known seconds, single codas, halves of codas |
| [score.py](score.py) | The gates and the score |
| [replay.py](replay.py), [near-replay.txt](near-replay.txt) | In review: the near plants once more, with the whole pair rule and the second as found |
| [plants.txt](plants.txt), [single.txt](single.txt), [blind.txt](blind.txt), [worlds.txt](worlds.txt) | Before the score |
| [score.txt](score.txt), [cases.csv](cases.csv) | The score and all pairs |
| [plants-near.txt](plants-near.txt), [again.txt](again.txt), [after.txt](after.txt) | After the score: plants less than 4 degrees apart, what an independent check asked for, halves of codas |

**Without the sound** (needs numpy, scipy, numba), the tables behind the interval and the recovery:

```sh
python3 plants.py read plants.csv.gz
python3 plants.py read plants-near.csv.gz
python3 replay.py read near-replay.csv.gz
```

**From the sound:** 13,075 recordings, 285 GB, about three hours on four cores and a fast line. No sound is kept, the click tables take about 1.7 GB. Also needs soundfile.

```sh
python3 voices.py scan CLICKS 4
python3 plants.py plant CLICKS SOUND plants.csv.gz 4 7500
python3 plants.py single CLICKS single.txt 4
python3 score.py find CLICKS FOUND.pkl 4
python3 score.py blind CLICKS FOUND.pkl 4
python3 score.py worlds plants.csv.gz
python3 score.py score FOUND.pkl plants.csv.gz cases.csv
python3 plants.py after CLICKS cases.csv
python3 plants.py plant CLICKS SOUND plants-near.csv.gz 4 5000 4
python3 score.py again FOUND.pkl plants-near.csv.gz
python3 replay.py run CLICKS SOUND near-replay.csv.gz 4
python3 replay.py read near-replay.csv.gz FOUND.pkl
```

Our click tables were made by an earlier program with the same steps. `voices.py` gave the same tables on the recordings in [tables.txt](tables.txt).

Sound: ADEON, University of New Hampshire and JASCO Applied Sciences, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), from NOAA's public bucket on Google Cloud.
