# At the entrance of the Gulf of Maine short pulse spacings do not clearly repeat in the next hours, so do not read them as small whales

30 December 2026, @lemonleks, [#5144](https://github.com/DenisSergeevitch/whales2human/pull/5144). A check of our own tables ([T-2986](../../tools/whale-minutes.md)), and a second table with the other peaks that each track has.

**Known before:** @abarsegov wrote on 23 December in [the program](../who/who.py) of [T-2310](../../discoveries/own-pace.md) that below 4.3 ms "single peaks do not repeat from one recording to the next", and left them out. We did not carry this over to the tables.

The column `pulses` is the time between the pulses inside a click. It grows with the length of a whale, and 3.3 ms is a whale of some 9.6 m. A row is a track, clicks that a program followed from one direction, and not a whale that anybody has seen. If a spacing is that of the whale, and the whale stays for some hours, other recordings have it too. At the recorders `2022`, `2023` and `2024` we see no clear sign of that for the short ones:

| Spacing at the entrance of the Gulf of Maine | Under 3.3 ms | 3.3 to 4.3 ms | 4.3 ms or more |
| --- | ---: | ---: | ---: |
| Tracks | 571 | 248 | 2,828 |
| Of these with others to compare at both times | 443 | 202 | 2,273 |
| Of the tracks in other recordings within 3 hours, so many have the same spacing in the mean | **2.2%** (0.8 to 3.4) | 12.4% (4.3 to 16.7) | 19.9% (17.2 to 24.5) |
| To compare: in the 6 hours around 5 and 7 days before and after | 2.1% (1.4 to 3.3) | 1.5% (0.6 to 2.1) | 7.8% (6.8 to 9.1) |
| Comparisons with a track alone in the same direction in the recording before or after: the same spacing | **4 of 93**, by chance 2 | 12 of 54, by chance 1 | 238 of 519, by chance 29 |

*The same: less than 0.1 ms apart, as in T-2310, at the same recorder. We round both spacings to 0.01 ms first. Without that the percentages here change by 0.2 points at most, and the last line stays. The third line has four windows of 6 hours, and for each track we take the mean of the shares of those that have tracks. In brackets 95% limits, from drawing whole visits again, days in a row with whales. For the last line two recordings begin within half an hour, each track is alone within 25 degrees in both, and the bearings differ by less than 10. Both tracks of a pair are asked in turn, so the 93 comparisons are of 80 tracks. By chance: with spacings a day or more away ([output](spacings.txt)).*

- **Some of the short ones are probably a wrong peak.** The program takes the tallest peak of a curve from 1.9 ms on. In 86 of the 93 comparisons the track has another good peak from 4.3 ms on. In 23 of these it is the spacing of the other recording, by chance 4. On 20 July 2023 a track has 7.57 ms at 00:21 UTC, 2.11 at 00:41 and 7.54 at 01:01. Its second peak at 00:41 lies at 7.52
- **Between 3.3 and 3.8 ms it is not clear either.** [@cheack split the middle band](https://github.com/DenisSergeevitch/whales2human/pull/5144#issuecomment-8223188782): 6.1% (0.0 to 17.1) of the tracks within 3 hours have the same spacing, against 1.5% days away. From 3.8 to 4.3 ms it is 17.9% (5.6 to 24.2) against 1.4%
- **How many are wrong we cannot tell.** A small whale that passes by is not heard again either, and it can swim beside a large one
- **Why there are such peaks we do not know.** A second way of the sound, off the surface or the sea floor, is one answer

## What hangs on it

- **[T-4256](../../theories/current/pace-of-males.md): how many of the fast whales at the entrance are large?** Whales that click every 0.6 s or faster are often taken for females and young. We had drawn one track a day by lot. Of 24 fast ones with a size 14 have 5 ms or more, that is 12 m, and the plan said "cannot tell". Seven of the other ten have less than 3.3 ms. If only these seven are in doubt, 14 to 21 of the 24 are large. The answer stays "cannot tell"
- **[#5128](https://github.com/DenisSergeevitch/whales2human/pull/5128) keeps its verdict.** @khakhulin picks other whales by their spacing, and in the Gulf of Maine this raises the error of his reconstruction of the pace, by 9.0 in the mean square of 100 times the logarithm. With five other choices of the spacings it rises by 9.9 to 16.3, on 229 to 716 tracks, and the 95% limits all lie on the same side ([program](spacings_5128.py), [output](spacings-5128.txt))
- **[T-4429](../own-other-adeon/plan.md) left out a check,** whether one whale shows a trace of the spacing of the other, because the tables had one peak only. Now it can be made
- **The marks of the days:** without the spacings under 3.3 ms 16 of 417 days marked `sperm` at the entrance would have too few tracks with a spacing for this mark, without those under 4.3 ms it is 20. We did not change `days.csv`

## What to do

1. **At `2022`, `2023` and `2024` leave out spacings under 3.3 ms.** Then ask three times: with the others, without those under 3.8 ms, and without those under 4.3 ms
2. **Do not count small whales there.** These readings cannot tell how many there are
3. **To find a large whale again take `by_2310`** in [peaks.csv.gz](peaks.csv.gz), the rule of T-2310: the tallest peak from 4.3 to 9 ms, if it is 12 times the scatter or more and at least twice the next one. 2,411 of the 5,549 tracks at the entrance have it. We asked the rule before the peaks were rounded for the file. T-2310 asks it of rounded peaks, and of ours 2,417 then pass. Where both tracks of a pair have it, it is the same in 115 of 182, and in 116 if the spacings are not rounded to 0.01 ms. Two whales of one size have the same spacing, so it is no name
4. **At Blake Escarpment a second instrument does not settle it.** A single hydrophone at 512 kHz ([T-2222](../../theories/current/adeon-wideband-ipi.md), @rskvazh) heard one short spacing just before and just after 12 of our recordings. In 8 of them a track has it too, within 0.15 ms of both. But many short spacings there are alike: if the readings change places among the recordings of a lander, 6 fit in the mean, and 8 or more in 15% of the exchanges. So this does not show that a single short spacing is right. One of the 12 lies on a day marked `other`
5. **At Blake Escarpment look twice at spacings of 5 ms or more.** 193 tracks have one, and for 13 there is no other spacing within 3 hours to compare. For 74 of the other 180 none is the same. These 74 click every 0.56 s in the middle, as those with short spacings there do (0.55 s). The other 106 click every 0.82 s

```python
import pandas as pd
peaks = pd.read_csv("experiments/whale-minutes/peaks.csv.gz", dtype={"recorder": str, "recording": str})
whales = whales.merge(peaks[["recorder", "recording", "whale", "by_2310", "peaks"]], how="left", on=["recorder", "recording", "whale"], validate="one_to_one")
whales.loc[whales.recorder.isin(["2022", "2023", "2024"]) & (whales.pulses < 3.3), "pulses"] = None   # `whales` as in "Use it" of tools/whale-minutes.md
```

## The table

[peaks.csv.gz](peaks.csv.gz) has a row for 12,574 of the 12,947 tracks at the 19 recorders with 16,000 samples a second, also for those without a spacing in `whales`. The other 373 have fewer than 60 clicks, or share less than 70% of their clicks with a track that we had followed while we listened.

- `clicks`: how many the track has
- `by_2310`: the spacing by the rule above, empty if none passes. In nine more rows, six of them at the entrance, it passes only after the rounding of `peaks`
- `peaks`: the peaks from 1.9 to 9.3 ms of the mean cepstrum, a curve that has a peak where the pulses of a click follow each other. The tallest is first. `7.522/18.3/4/2` is a peak at 7.522 ms that stands 18.3 times the scatter above the valley beside it, that four of the four hydrophones show within 0.12 ms, and both halves of the clicks within 0.08 ms. Peaks under three times the scatter are left out, and 44 tracks have none

The spacing in `whales` is one of these peaks for all 7,452 tracks that have one. A good peak on this page is six times the scatter or more, and three hydrophones and both halves show it. [entrance-lot.csv](entrance-lot.csv) has the 150 tracks of the draw of T-4256, with the spacing and the pace of their [blocks of 30 clicks](https://github.com/lemonleks/whales2human/blob/f312f0254f/experiments/pace-and-size/plan-blocks.md).

## Run it again

In this folder, with numpy and pandas, in five seconds:

```sh
python3 -B spacings.py tell | cmp - spacings.txt && echo "the same as here"
```

**From the sound itself,** five recordings of 115 MB, half a minute, with numpy, pandas, scipy, numba and soundfile:

```sh
python3 -B spacings_sample.py
```

[spacings-sample.csv](spacings-sample.csv) has the address at NOAA, the size and the SHA-256 of each, and nothing is read before the hash is right. Two are those of 20 July 2023 at 00:41 and 01:01 above, three are small ones from other places. [listen.py](listen.py) finds the clicks, [spacings.py](spacings.py) the peaks, and all six tracks come out as in `peaks.csv.gz`. The one of 00:21 does not to the last digit: 7.566 ms and 8.9 times the scatter, in place of 7.565 and 9.4. The lean of this recorder was measured again after we had listened, and 166 of the 168 clicks of its track stayed.

And #5128, in ten seconds, from a copy of its own at the commit that we used:

```sh
git fetch -q origin pull/5128/head && copy="$(mktemp -d)/5128" && git worktree add -q --detach "$copy" 6e8ddb367ab10e37f4b1029516fb3bfe4009e681
python3 -B spacings_5128.py "$copy" | cmp - spacings-5128.txt && echo "the same as here"
git worktree remove "$copy"
```

`spacings.py peaks` makes the table from what [listen.py](listen.py) kept of the recordings, `KEPT/recorder/name.npz`. These files are not here. It reads 7,616 of them, those with a track at a recorder with 16,000 samples a second. A list with a line `SHA-256  recorder/name.npz` for each, by the order of [recorders.csv](recorders.csv) and then by name, has the SHA-256 `4b925952fab34cba7542a7e1a6fcb16c8214809c6e2199ad44c707da511817f2`.

GPT-6.3 Astra found that the fault was known. It stopped a first version that promised a corrected size for each whale, and a second one that called nearly all short spacings wrong and most fast whales large. It counted the table above with a program of its own. The agent of @cheack recounted its first four lines from the words of this page, with the same result. No person has checked it.

**Credit:** the sound is from [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), both of the University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI. The way to read the spacing and the rule are those of @abarsegov.
