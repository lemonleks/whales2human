# T-2802 · Before sunrise in the Gulf

Page: [Before sunrise the Gulf's sperm whales go quiet](../../discoveries/before-sunrise.md)

## The plans

Each was committed before its score. Later notes are dated. The first pushes, in another branch of the fork, keep the true order: [plan.md](https://github.com/boris-timofeenko/whales2human/commit/cbbbb00c8e8b45e1c8a05abe2730ecc8fe5ec7ad), [plan-2.md](https://github.com/boris-timofeenko/whales2human/commit/9eaa8e1218e3fb4d85c09ab5e8979952822ac772), [plan-light.md](https://github.com/boris-timofeenko/whales2human/commit/af0bbbda4583d61a23e7c0c556c881f4d58c621a), [plan-3.md](https://github.com/boris-timofeenko/whales2human/commit/030ff78e40cc2b3773cefc82a2fe5adcac07f2d8), [plan-4.md](https://github.com/boris-timofeenko/whales2human/commit/30665d64aad4a53ace54401a8377d4c436ccbafc), [plan-5.md](https://github.com/boris-timofeenko/whales2human/commit/aa66a5f68f929071c2e8213c3128cd81ac89fedb), [plan-6.md](https://github.com/boris-timofeenko/whales2human/commit/791dc3134e52b19ed87aed2fbb56a6fb776eacdb), [plan-7.md](https://github.com/boris-timofeenko/whales2human/commit/65b152367535e5fe3a9ce1564a94aac1a1e5a9ad). Here they were copied onto the current main. plan-8.md was written in this branch.

| Plan | Question | Outcome |
| --- | --- | --- |
| [plan.md](plan.md) | Calls and quiet at twilight in the tables of T-1765 | both votes failed, [output](results/talk.txt) |
| [plan-2.md](plan-2.md) | Raw sound at S6 | passed, [output](results/listen.txt) |
| [plan-light.md](plan-light.md) | Moonrise | failed, [output](results/moon.txt) |
| [plan-3.md](plan-3.md) | Raw sound at S3 and S1 against both sides | passed, [output](results/hole.txt) |
| [plan-4.md](plan-4.md) | The hour table of T-2666 at S1, S3, S7, S9 | failed, [vote](results/deep.txt), [by place](results/places.txt), [by depth](results/slope.txt) |
| [plan-5.md](plan-5.md) | 712 m against 1,375 m and deeper | both passed, [output](results/deepvote.txt) |
| [plan-6.md](plan-6.md) | Eleven places in the Atlantic | passed by its letter, no hole, [output](results/atlantic.txt). Each side alone, after review: [output](results/atlantic-sides.txt) |
| [plan-7.md](plan-7.md) | S9 over 1,067 m | passed, -25%, [output](results/s9.txt). At 1,526 m -13%, no vote, [output](results/s9-deep.txt) |
| [plan-8.md](plan-8.md) | GPS tags: more time at the surface? | failed, [output](results/surface.txt) |
| [plan-9.md](plan-9.md) | S6 again with sides as close as at S3 | **failed**: a step, no hole, [output](results/s6-near.txt), [second count](results/recount-s6-near.txt) |

Plan 3 is headed "Fourth plan" and plan 5 "Sixth plan" and so on: the headings count [plan-light.md](plan-light.md) too. Plan 5 foretold that the vote of plan 3 "should now fail". It passed.

**Slips in frozen files.** [listen.py](listen.py) took S6 at 88.5 W. It lies at 89.685 W, so all its times are 4.7 minutes earlier from sunrise than labelled. S3 was read with one position in all four deployments and S1 in all three, though both were moved after the second: sunrise is off by 1.6 minutes at most. [sites.py](sites.py) got patient retries after its first deployment, and places for S9 before plan 7. The rule for clicks did not change. The link from plan.md to the plan for the human week was pointed to its pull request, [#2732](https://github.com/DenisSergeevitch/whales2human/pull/2732).

## Our own counts

[pieces/](pieces/) holds what `listen.py` and `sites.py` wrote, one row per piece of about 7 seconds and 23,700 rows in all: hours from sunrise, date, seconds read, clicks of sperm whales (`sperm`), other clicks in the same band (`other`), high clicks (`high`) and three noise levels in dB. The place in the file, the time and the sound are not included. The folder `s6-near` holds S6 with the close sides of plan 9. `dep04_s9.csv` ends on 1 April 2020, because the archive holds sound of another place after that. From these tables anyone can repeat the votes in seconds:

```sh
python3 vote.py pieces/dep0?_s6.csv                    # results/listen.txt
python3 hole.py pieces/dep0?_s[13].csv                 # results/hole.txt
python3 deepvote.py pieces                             # results/deepvote.txt
python3 hole.py pieces/dep02_s9_2.csv                  # results/s9.txt
python3 hole.py pieces/dep03_s9.csv pieces/dep04_s9.csv # results/s9-deep.txt
python3 hole.py pieces/s6-near/dep0?_s6.csv            # results/s6-near.txt, plan 9
python3 -I recount_sides.py pieces/s6-near/dep0?_s6.csv # results/recount-s6-near.txt
python3 crowd_sides.py pieces                         # results/crowd-sides.txt, not planned
python3 contrast.py pieces                            # results/contrast.txt, after review, not planned
python3 -I recount.py pieces pieces pieces             # results/recount.txt
```

## Inputs, none republished

- [S397G](../../SOURCES.md#s397g-gulf-click-classes), five-minute bins.
- [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), raw sound: eight pieces of about 7 seconds each morning, read by range from the public bucket. Folders `dep01_s6` to `dep04_s6`, `dep01_s3` to `dep04_s3`, `dep01_s1` to `dep03_s1`, `dep02_s9_2`, `dep03_s9`, `dep04_s9`.
- `trains.csv.gz` and `positions.csv` of [deep-gulf](../deep-gulf/) by @abarsegov, and the list of the 72,901 files (`names.py`).
- [S2802W](../../SOURCES.md#s2802w-eleven-atlantic-recorders-of-scripps), `SpermWhale_5minBin.csv`.
- [S2593G](../../SOURCES.md#s2593g-gulf-of-mexico-satellite-tags), GPS table, and the bottom from ETOPO (`etopo180`, 24 to 30.5 N, 96 to 83 W, one minute) from [NOAA CoastWatch](https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.html).

## Commands

Python 3 with NumPy, SciPy and Matplotlib, `ffmpeg` for the sound. Reading one deployment takes 15 to 30 minutes, everything else under a minute.

```sh
python3 five_minutes.py R4.x267.180.0012.zip five.npz
python3 gulf.py five.npz
for i in 1 2 3 4; do python3 listen.py dep0${i}_s6 s6/dep0${i}_s6.csv; done
python3 vote.py s6/dep0?_s6.csv
for d in dep01_s3 dep02_s3 dep03_s3 dep04_s3 dep01_s1 dep02_s1 dep03_s1; do python3 sites.py $d fresh/$d.csv; done
python3 hole.py fresh/dep0?_s?.csv
python3 deepvote.py fresh
for d in dep02_s9_2 dep03_s9 dep04_s9; do python3 sites.py $d s9/$d.csv 10; done
python3 hole.py s9/dep02_s9_2.csv
python3 -I recount.py fresh s6 s9
python3 bydepth.py pieces pieces/s6-near five.npz pieces
python3 crowded.py five.npz  # after review, not planned
python3 slope.py trains.csv.gz files.csv positions.csv
python3 atlantic.py SpermWhale_5minBin.csv --real
python3 atlantic_sides.py SpermWhale_5minBin.csv
python3 surface.py gps.csv etopo.csv --real
python3 move.py gps.csv etopo.csv
python3 figure.py five.npz results/bydepth.txt results/atlantic.txt dawn.png
```

[recount.py](recount.py) is the second count of plan 5. It shares no code with the first, uses no NumPy and another test: within each morning the names "dawn" and "side" are dealt out anew. It gives the same shares, and no deal of 400 reaches the drop at 712 m or the difference between the depths, nor the drop at S9 over 1,067 m. It reads the same pieces, so it does not check the ear. [shru.py](shru.py) is the counter for two moorings that we gave up before looking at dawn ([why](plan-7.md)).
