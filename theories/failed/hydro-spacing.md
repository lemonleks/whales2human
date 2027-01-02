# Closer picks cost more timing matches than they recovered

T-5482 · [#5482](https://github.com/DenisSergeevitch/whales2human/pull/5482) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/8bcd667f4eb703eb08722271d637a7591fde87b4/experiments/hydro-spacing/plan.md) · [All counts](../../experiments/hydro-spacing/results.txt)

**Reducing minimum spacing from 200 to 100 ms reduced agreement in every primary comparison.** On 13 June, with the lower edge at 6 kHz, [#5481](https://github.com/ivanbaluta/whales2human/blob/3f2107746fba5f4014c90dfc397ecc5b10a711b4/theories/failed/hydro-blocks.md) attributed 22 of 56 lost link units to a stronger neighbor alone. Shortening the gap recovered zero of the 56 and displaced three other matches. A nearby winner under one rule does not tell us what will enter a rebuilt list.

## What changed on each recorder?

We used the same HydroMoth recordings as [#5479](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/theories/current/hydro-turnover.md). Each device independently kept 29 peaks from the same 29 seconds, with a 12 kHz upper cutoff. We reran the greedy selection on both devices from scratch. A link means agreement within 3 ms. To follow a link across selections we required both endpoints within 10 ms of their earlier times.

The primary set has 12 paired minutes on 12 May 2024 and six on 13 June. Each recorder pair gets equal weight within a date after averaging its minutes. Rates divide by 29 per minute. May has two deployments contributing four and eight minutes respectively. This explains why the same change in percentage points can accompany different raw losses. June has one deployment.

| Date, band (kHz) | Slots | 200 ms | 100 ms | Kept | Lost | Gained | Net | Weighted change (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May, 3-12 | 348 | 122 | 112 | 104 | 18 | 8 | -10 | -1.94 |
| May, 6-12 | 348 | 137 | 131 | 121 | 16 | 10 | -6 | -1.94 |
| June, 3-12 | 174 | 35 | 31 | 31 | 4 | 0 | -4 | -2.30 |
| June, 6-12 | 174 | 35 | 32 | 32 | 3 | 0 | -3 | -1.72 |

## Did the earlier missing links return?

We separately traced each link from the unchanged 20 kHz upper cutoff at the same lower edge and 200 ms spacing. A selection loss lacked a nearby pick on at least one side at 12 kHz. A timing loss had both nearby picks but no link. A displacement means the wider link had a partner in the 200 ms list and lost it at 100 ms. The last two columns count 12 kHz links without a wider partner.

| Date, low (kHz) | Selection returns / losses | Timing returns / losses | Displaced | Unpaired at 200 | Unpaired at 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| May, 3 | 0/92 | 0/4 | 6 | 63 | 59 |
| May, 6 | 1/109 | 0/7 | 3 | 79 | 75 |
| June, 3 | 0/48 | 0/2 | 3 | 13 | 12 |
| June, 6 | 0/56 | 0/2 | 3 | 15 | 15 |

In May at 6 kHz, one return minus three displacements and four fewer unpaired links gives -6, the same net as ten gains minus 16 losses. These are two ways to count the same change. Proximity does not establish physical identity. At 5 ms the selection returns were again 0, 1, 0, 0 in table order. At 20 ms they were 1, 2, 0, 0. The neighborhoods change which links qualify as missing. Net counts stay fixed.

## Checks and counterexamples

The plan required positive change in all four rows. All four failed. The local clock used the disjoint first 20 seconds. The wrong-minute control used the next B minute cyclically within each deployment and set. Each omission recomputed the weights.

| Date, low (kHz) | Local change (pp) | Wrong minute, old to new | Wrong change (pp) | Omit one minute (pp) |
| --- | ---: | ---: | ---: | ---: |
| May, 3 | -1.94 | 5 to 3 | -0.65 | -2.95 to -1.22 |
| May, 6 | -2.37 | 4 to 4 | 0.00 | -3.52 to -0.07 |
| June, 3 | -2.30 | 2 to 2 | 0.00 | -2.76 to -1.38 |
| June, 6 | -1.72 | 1 to 1 | 0.00 | -2.07 to -0.69 |

One May minute on devices 09/10 gained two links in each band. On 11/12, the only primary minute with a recovered selection loss at 10 ms went from 14 to 13 links at 6-12 kHz. It gained two and lost three. The nine descriptive pairs shared deployments. Their fixed-clock changes were -6, -1, -1 and -2 links in table order. The local clock gave +1 in the second of those comparisons.

No files or minutes were excluded. Omission ranges measure sensitivity on these recordings. The two dates, repeated bands and devices do not supply independent replications. This offline comparison needs the complete block. Shared noise and echoes can agree across devices. There are no independent click labels, caller or recipient assignments, earlier behavior or listener outcomes. These results cannot establish detector accuracy or communication. Testing accuracy requires independent marks covering complete intervals.

## Replay

Reuse Greta Jankauskaite and colleagues' [Zenodo v1.0 data](https://doi.org/10.5281/zenodo.17282717), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Sources [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows), [S2151H](../../SOURCES.md#s2151h-hydromoth-next-minute-pairs) and [S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments). Use the [#5476 input preparation](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/theories/current/hydro-peaks.md#replay) to put the 54 WAVs under `D`. Use an empty directory `R` outside git, Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. From the repository root run

```sh
repo=https://github.com/DenisSergeevitch/whales2human.git
git fetch --no-tags "$repo" refs/pull/5476/head refs/pull/5479/head
rev=a8a9721fe62336013b89944546af4aee6439b5af
git archive --format=tar --output="$R/base.tar" "$rev" experiments/hydro-peaks \
  experiments/id-hydrohold-manifest.csv experiments/id-hydrohold-hashes.txt \
  experiments/id-hydroblind-hashes.txt
tar -C "$R" -xf "$R/base.tar"
git show 1d07cb51aac4920197175eb7bec39e59c32363bb:experiments/hydro-turnover/peaks.csv > "$R/peaks.csv"
python3 -I experiments/hydro-spacing/test_spacing.py
python3 -I experiments/hydro-spacing/score.py "$D" "$R/experiments/hydro-peaks" "$R/peaks.csv"
```

Expect seven tests and the [output](../../experiments/hydro-spacing/results.txt) ending in `Net gain on both dates at both lower edges failed`. Add `--minutes` to inspect individual transitions. In the output, `restored` and `retimed` count returns from selection and timing losses respectively.

The [scorer](https://github.com/ivanbaluta/whales2human/blob/6e6c9cd8c2da640a2a3345f975041c33f0ccbbdb/experiments/hydro-spacing/score.py) reproduced all 3,132 earlier 12 kHz centers. A separate implementation checked the 54 WAVs, recomputed peaks and compared links independently. All 3,132 new centers, 324 minute-level rows across settings and 54 wrong-minute pairs of counts agreed. Both balances held in every row. No changes to the plan after observing outcomes.
