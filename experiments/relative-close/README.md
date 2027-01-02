# T02 · Relative tightening and vertical movement

[Result](../../theories/failed/relative-close.md) · [Plan](plan.md) `19ee589c7e` · [Post-score question](asymmetry.md) `f56d5794d7` · [Listener guide](../../theories/current/listener-summary.md)

@musashimiyomoto with OpenAI Codex · 2027-01-02. Exploratory reuse. The agent specified and implemented the forecast, with separate implementations of the held-block calculation and source checks. The first independent calculation used the original plan; the coding note in `0af334d0b2` clarifies the secondary screen and conventions, not a new primary rule. No score was used to pick a new forecast.

## Replay

Python 3.11+ with NumPy and SciPy (run here: 3.14.10, 2.6.0 and 1.18.1). Set `D` to a private directory outside the checkout. Use the Dominica Sperm Whale Project data retagged by Assayag, Gero, Paradise and Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment), [original CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `$D/S19A.csv`. Put the 14 original PRH files for the [listed tags](plan.md#inputs-and-split) directly in `$D/S06/` ([file names, hashes, sizes and URLs](../frame-qc/files.tsv), [download instructions](../frame-qc/README.md)). These are the Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture) release (2024, CC BY 4.0). The scorer verifies the CSV and every used MAT before reading them. Keep individual observations and the score file private; the annotation table has no clear separate redistribution grant.

```sh
E=experiments/relative-close
T=$(mktemp -d)
python3 -IB "$E/cutoff.py" "$D/S19A.csv" "$D/S06"
python3 -IB "$E/run.py" "$D/S19A.csv" "$D/S06" --scores "$T/scores.tsv"
python3 -IB "$E/check.py" "$D/S19A.csv" "$D/S06" "$T/scores.tsv"
python3 -IB "$E/attribution.py" "$D/S19A.csv" "$T/scores.tsv"
python3 -IB "$E/bounds.py" "$T/scores.tsv"
```

[run.py](run.py) reconstructs tag times and fits the ridge regression by normal equations. The private TSV gives block, recorder, two physical CSV lines, three adjustment signs, target, persistence and history prediction for every opportunity. A miss is a row where `(b*(1+0.1*D)-y)² > (b-y)²`. [check.py](check.py) walks the streams backwards, reads the source clocks again and uses augmented least squares with a different feature order. All 804 keys, signs, observations and forecasts agreed (absolute tolerance 10⁻⁸). [cutoff.py](cutoff.py) recovered a planted disagreement, agreement and tie. Removing later fields, inserting a start exactly at release and truncating pressure to each feature endpoint left the 804 cues and features unchanged. These checks condition on the published assignments and a common coverage screen. They cannot rule out retrospective segmentation or smoothing before release.

## Denominators

Starting with 3,933 views, 862 are off-panel, 838 in the ambiguous `sw061b00` record, 288 first in their stream, 851 fail the local other-label requirement, 84 fail onset lag and 187 fail the four-interval prefix. No additional tied-start or overlap rejection. Of 823 candidates, 2 tightening cases lack earlier coverage and 8 tightening plus 9 stretching fail the later wear/follow-up bound. No further skip, fault or finite-sample loss. Use only archived pressure, masking [known faults](../../tools/known-faults.md) and [S1639B wear estimates](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) by @yesetsissenov. No inference of silence or independent source count.

The 804 pairs use 985 distinct annotated rows in 127 local streams. Each block gets equal weight, then each forecast within it. Date rows below are descriptive, not the weights of the primary score. The last column is the block gain with that entire block removed and every fold refitted (one entry per block, m²). Positive gain means lower error.

| Date | Tag | Block | Tighter / looser | Opposed | History MSE | Relative MSE | Omit and refit gain |
|---|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 106 | 5 / 8 | 5 | .1570 | .2927 | −.1896 |
| 2014-04-24 | 114b | 114 | 10 / 8 | 5 | .1109 | .5500 | −.1551 |
| 2014-04-29 | 119a | 119 | 15 / 15 | 9 | .1821 | .1679 | −.2018 |
| 2015-03-02 | 061b | 061 | 50 / 39 | 25 | .3824 | .6227 | −.1728 |
| 2015-03-19 | 078a | 078 | 42 / 36 | 25 | .0957 | .1091 | −.2019 |
| 2015-03-26 | 085a | 085 | 99 / 83 | 58 | .0745 | .0764 | −.2032 |
| 2015-03-31 | 090a | 090 | 81 / 68 | 49 | .2299 | .3388 | −.1851 |
| 2015-04-01 | 091a | 090 | 18 / 28 | 17 | .3604 | .8163 | — |
| 2015-04-07 | 097a | 097 | 9 / 13 | 8 | .2336 | .6024 | −.1805 |
| 2015-04-10 | 100b | 097 | 54 / 43 | 33 | .1961 | .3823 | — |
| 2016-04-12 | 103a | 103 | 9 / 10 | 7 | .3203 | .7288 | −.1754 |
| 2016-04-24 | 115b | 115 | 14 / 16 | 12 | .2042 | .3621 | −.1843 |
| 2016-05-12 | 133a | 133 | 6 / 10 | 9 | .0579 | .3700 | −.1796 |
| 2016-05-13 | 134a | 133 | 5 / 10 | 10 | .1636 | .3286 | — |

## Challenges

| Check | Cases | History MSE | Relative MSE |
|---|---:|---:|---:|
| Main, 11 blocks | 804 | .190899 | .375834 |
| Pressure clock −1 s, refit | 804 | .181300 | .356637 |
| Pressure clock +1 s, refit | 804 | .248967 | .438680 |
| Earlier motion, −21 s, refit | 804 | .223857 | .472459 |
| Non-overlapping main windows | 185 | .219314 | .465607 |
| Neither call on fault or shared-mark lists | 642 | .193292 | .375032 |
| Same catalogue type and exactly five marks each | 645 | .156662 | .326232 |
| Compatible credit on another tag, 3 blocks | 56 | .178520 | .316656 |
| Same sign there, 3 blocks | 52 | .194675 | .333830 |

[attribution.py](attribution.py) reads the [S5064R list](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev, [shared marks](../shared-click/README.md) and [S3092L links](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks. The last four rows are retrospective subsets with fixed predictions; the first three of those screens are separate. Of 804 pairs, 618 lacked a required nonpartial link, 3 had multiple candidates and 127 failed the partner credit. Agreement was 15/15 on 119, 2/2 on 078, 14/15 on 090 and 21/22 on 091. Two other comparisons on 091 reused row 2708 with a 0.46 ms gap, too short to score. Besides the 31 March example in the result, lines 2680/2682 and 2750/2752 conflict on 1 April; both later rows have shared marks. These screens do not verify a second acoustic source. The −21 s comparison deliberately uses sound from the future to check time specificity, not as an operational forecast.

[bounds.py](bounds.py) computes the post-score limit both by direct minimization and by reconstructing the error quadratic from three losses. A common rescaling ignoring rhythm saves 0.0552%; two free factors save 0.4133%, only 0.3582 percentage points more. The two-factor saving ranges from 0.3619 to 0.7339% when omitting one evaluation block without refitting. This differs from the original refit check above. None of these fitted-on-answers choices is a test on new whales.
