# Cutting the upper edge to 12 kHz cost timing matches on both dates

T-5478 · [#5478](https://github.com/DenisSergeevitch/whales2human/pull/5478) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/dd090a47007905dd79eb1bf8a1f222814dd1712f/experiments/hydro-width/plan.md) · [Minute counts](../../experiments/hydro-width/results.txt)

**The prediction failed.** With the same number of peak picks on each recorder, the 6-12 kHz band trailed 3-20 kHz by **6.68 percentage points in May** and **21.26 in June**. The earlier [advantage over unfiltered loudness](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/theories/current/hydro-peaks.md) reproduced exactly. It gives no reason on its own to prefer this narrow band.

## Same audio, different comparison

[Greta Jankauskaite and colleagues](../../SOURCES.md#s1575h-hydromoth) released 55-second HydroMoth recordings. Each relevant annotation table has one long selection. Individual clicks lack independent marks. We can check how often two recorders pick the same moments. A shared noise source, echo or change in device response could influence that agreement.

We reused **all 27 paired minutes** from #5476. The primary 18 are the [#2154 manifest](../../experiments/id-hydrohold-manifest.csv) rows with selected = 0 paired by time. These are familiar recordings. The other nine share the same three deployments. No pairing of devices adds another encounter.

Each filter starts from the same centered, 48 kHz signal. Each device independently selects 29 short peaks in a 29-second interval. We count a match within 3 ms after the [#2149 clock adjustment](../../experiments/id-externalpanel.md). Each peak can match only one other. Both devices have the same number of unmatched peaks per method.

| Primary date | Paired minutes | 6-12 kHz | 3-20 kHz | Unmatched per device, narrow / wide | Narrow minus wide |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 May 2024 | 12 | 137/348 | 155/348 | 211 / 193 | -6.68 pp |
| 13 June 2024 | 6 | 35/174 | 72/174 | 139 / 102 | -21.26 pp |

The gain weights deployments equally within each date. May had four minutes on devices 09/10 (37 vs 50 hits) and eight on 11/12 (100 vs 105). The narrow band won four May minutes, including **15 to 7** at 10:04 UTC. It lost every June minute. The separate nine minutes also favored 3-20 kHz overall on each date, 51 vs 100 out of 174 in May and 44 vs 55 out of 87 in June.

## Which cutoff matters?

Moving both edges at once leaves their individual effects unclear. The two additional filters change one edge at a time. Values are percentages of peaks with a partner, using the planned deployment weights.

| Date and clock | Unfiltered | 3-20 kHz | 3-12 kHz | 6-20 kHz | 6-12 kHz |
| --- | ---: | ---: | ---: | ---: | ---: |
| May, fixed | 13.15 | 44.18 | 32.76 | 48.28 | 37.50 |
| May, local | 15.30 | 44.18 | 33.19 | 48.28 | 37.93 |
| June, fixed | 0.00 | 41.38 | 20.11 | 44.83 | 20.11 |
| June, local | 0.00 | 41.38 | 20.11 | 44.25 | 20.11 |

- **Lowering the top from 20 to 12 kHz** reduced agreement by 10.34 to 24.71 points in all eight comparisons across dates, clocks and lower edges.
- **Raising the bottom from 3 to 6 kHz** gave six increases and two ties. Both ties occurred in June with the upper edge at 12 kHz. At the fixed clock the two methods each found 35 matches, even though the counts differed in three individual minutes. The strict sign rule failed.

The 6-20 kHz rates are descriptive. The controls share peaks and audio with the main comparison. No winner among four filters was selected in advance. Changing a filter changes which local maximum wins and which neighbors it suppresses. These comparisons cannot tell whether power above 12 kHz came from a whale.

## Timing checks

Local offsets from a disjoint initial block gave narrow minus wide differences of -6.25 and -21.26 points. The calibration itself uses 3-20 kHz, so the earlier fixed offsets remain primary. Omitting each minute in turn gave -12.00 to -4.53 points in May and -24.83 to -17.93 in June. Replacing the second recording by the next minute cyclically within deployment instead gave +0.86 and +0.57 points.

Out of 1,392,000 common shifts per date, 70 and 206 matched or exceeded the narrow rate. For the **narrow minus wide** difference the counts were 1,391,896 and 1,391,857. Both negative gains alone fail the planned prediction. These dependent offsets measure alignment within the recordings. We did not turn the test around after seeing the sign.

This is an exploratory measurement result. There is no independent attribution of calls, no estimate of detection accuracy and no listener forecast. To tell whether the wider band adds matches to the same events or changes which events enter the shortlist, compare the paired timestamps and unmatched picks at a fixed lower edge.

## Replay

Use [Zenodo 17282717 v1.0](https://doi.org/10.5281/zenodo.17282717), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Follow the [#5476 input preparation](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/theories/current/hydro-peaks.md#replay) with its [54 pins](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/experiments/hydro-peaks/inputs.sha256). The source sets are [S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments) for clocks, [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows) for the manifest and [S2151H](../../SOURCES.md#s2151h-hydromoth-next-minute-pairs) for the other three minutes.

The [comparison](../../experiments/hydro-width/compare.py) uses the [reviewable #5476 helper](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/experiments/hydro-peaks/score.py) at a fixed revision. Its code, WAV pins and prior output are hash-checked before import. From the repository root set `D` to the WAV directory and `R` to an empty directory outside git. Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3.

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5476/head
rev=a8a9721fe62336013b89944546af4aee6439b5af
git archive --format=tar --output="$R/pinned.tar" "$rev" experiments/hydro-peaks \
  experiments/id-hydrohold-manifest.csv experiments/id-hydrohold-hashes.txt \
  experiments/id-hydroblind-hashes.txt
tar -C "$R" -xf "$R/pinned.tar"
ref="$R/experiments/hydro-peaks"
python3 -I experiments/hydro-width/test_compare.py "$ref"
python3 -I experiments/hydro-width/compare.py "$D" "$ref"
```

Expect six tests and [output](../../experiments/hydro-width/results.txt) ending in `Narrow prediction failed`. The #5476 replay reproduced all 62 lines. No scoring changes followed the [code commit](https://github.com/ivanbaluta/whales2human/blob/a9f65ec585c993753936e9ae66dbf24e01039c98/experiments/hydro-width/compare.py). A separate calculation shared SciPy filtering and resampling but used direct clock correlations and a moving sum over pairwise time differences. All 7,830 centers, 27 clocks, 405 counts, 54 shift series, 8 ranks, 27 omissions and 32 cutoff contrasts agreed.
