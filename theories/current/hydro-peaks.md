# Two recorders pick the same moments more often at 6-12 kHz

T-5476 · [#5476](https://github.com/DenisSergeevitch/whales2human/pull/5476) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/24616ca27fd35ac0141ec1b1e6cee41d95b04018/experiments/hydro-peaks/plan.md) · [Counts for every minute](../../experiments/hydro-peaks/results.txt)

**Filtering before picking peaks increased agreement on both recording dates.** With the same 29 places to inspect per recorder per minute, the gain was 24.35 percentage points in May and 20.11 in June. This measures the repeatability of peak times. Shared boat noise, echoes or recorder response could also produce agreement.

## What could we check blindly?

The [HydroMoth archive](../../SOURCES.md#s1575h-hydromoth) has full recordings. I checked the six annotation tables for these deployments before scoring. Each has just one selection, lasting roughly 394 to 659 seconds. The clips represent selections. They do not identify individual pulses or establish which other intervals are quiet. No independent reader supplied full-file marks. Calling every unmatched peak a false alarm would mistake a missing reference for a known absence.

Instead we asked whether two devices independently pick the same moments. [#5475](https://github.com/DenisSergeevitch/whales2human/pull/5475) used selected Watkins excerpts. [#2323](../../experiments/id-hydroweak.md) and the [earlier band test](../../experiments/id-weakbands.md) used previously detected HydroMoth events. Here neither list supplies the other's candidates. Each method ranks the continuous audio on each recorder separately. The fixed clock estimates came from [earlier minutes](../../experiments/id-externalpanel.md) on the same deployments.

## Which peaks agreed?

The primary set uses all 18 pairs of 55-second recordings left out by the [#2154 selection](../../experiments/id-hydrohold-manifest.csv). We score 23-52 seconds on A and the corresponding interval on B. Each method selects 29 separated peaks of roughly 1 ms mean square on each recorder. One uses the centered signal after conversion to 48 kHz, the other first filters at 6-12 kHz. A match requires centers within 3 ms after the fixed offset. No peak can count twice.

| Date and device pair | Paired minutes | Opportunities | 6-12 kHz | Broadband | Unmatched on each device, band / broadband |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 May 2024, 09/10 | 4 | 116 | 37 | 28 | 79 / 88 |
| 12 May 2024, 11/12 | 8 | 232 | 100 | 5 | 132 / 227 |
| 13 June 2024, 15/16 | 6 | 174 | 35 | 0 | 139 / 174 |

The band led in 17 of 18 paired minutes. At 09:31 UTC in May it found only 7 matches to broadband's 17. Even in June, 139 of 174 band peaks on each recorder lacked a partner. A larger margin can reflect failure of broadband. The two May deployments also differ sharply.

## Did the lead depend on the clock or one minute?

Give each deployment equal weight within its date. In May the two rates are the averages of 37/116 and 100/232 for the band and of 28/116 and 5/232 for broadband. Pooling minutes would give twice as much weight to 11/12.

| Date | Band | Broadband | Gain | Gain using local clocks | Gain replacing B by another minute | Range omitting one minute |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| May | 37.50% | 13.15% | +24.35 pp | +22.63 pp | +1.08 pp | +19.90 to +31.39 pp |
| June | 20.11% | 0% | +20.11 pp | +20.11 pp | -0.57 pp | +16.55 to +23.45 pp |

The clock check used the first 20 seconds, separated before resampling. It moved no detections and changed the lag by at most 2 ms. The wrong-minute control cycled B within the same deployment. Band agreement fell to 1.08% in May and 0.57% in June. [#4362](../../experiments/hydro-order/README.md) explains why timing agreement cannot settle arrival order.

For each date we also shifted B around the scoring interval by every integer offset, using the same shift in every minute for both methods. Both lists average 0.602% agreement over shifts by construction. Of 1,392,000 offsets including zero and ties, **70 in May and 206 in June** matched or exceeded the band rate. For the paired gain the counts were **89 and 43**. Both scores cleared the planned 5% limit on each date. Adjacent shifts are dependent. These ranks describe timing specificity within these files and give no population uncertainty.

**The planned cross-date comparison passed here.** On the separate nine [previously studied pairs](../../SOURCES.md#s2323h-hydromoth-waveform-controls), May gave 51 versus 37 matches in 174 opportunities and June gave 44 versus 8 in 87. These minutes share deployments with the primary set and had no vote in the decision.

## Checks and limits

The [first code](https://github.com/ivanbaluta/whales2human/blob/e9e331d4d461c3a1ac16035390cabb67900abca5/experiments/hydro-peaks/score.py) was committed before scoring. Independent implementations disagreed at eight of 3,132 centers by one sample. Sliding by one sample replaced a value by the same value. Summation order broke the mathematical tie. After scoring, the [replay](../../experiments/hydro-peaks/score.py) now compares exact sums of squares of the represented samples within 128 machine epsilons of the floating maximum. This margin only admits candidates for exact comparison. The planned earliest maximum wins. Eight centers moved one sample earlier relative to the first code. The complete printed output, including all eight rank counts, was unchanged.

A separate implementation ordered equal windows consistently, evaluated the clock correlations directly and accumulated a moving window over all pairwise time differences. After the tie check it matched all 3,132 centers, 27 local lags, 162 minute counts, all 54 circular count series and the omissions. It shared the SciPy filter and resampling routines. No method or threshold was selected by these outcomes.

The archive provides two dates, three deployments and no independent pulse truth. Common noise, equipment frequency response and the fixed suppression interval remain plausible explanations. No caller, listener, echo path, click type or response is assigned. Before preferring this particular band, compare it at the same budget with the wider 3-20 kHz preprocessing from #2149. Both remove low frequencies. A separate blind reference on complete recordings would still be needed for click accuracy.

## Replay

Use Greta Jankauskaite and colleagues' [Zenodo v1.0 release](https://doi.org/10.5281/zenodo.17282717), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments), [S2151H](../../SOURCES.md#s2151h-hydromoth-next-minute-pairs) and [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows). We verified bounded archive ranges against the ZIP directory and member CRCs, then pinned the [54 original WAVs](../../experiments/hydro-peaks/inputs.sha256) before analysis. Public files contain code, hashes and derived results.

Download `Physeter_macrocephalus.zip` outside git and set `ZIP` to its path and `D` to a new directory there. To repeat the annotation check, inspect the six tables in `1-annotation-tables` for devices 09-12 and 15-16, counting rows below the header and checking the signal type and duration columns. From the repository root with Python 3.12, NumPy 2.2.6 and SciPy 1.15.3, run

```sh
python3 -I - "$ZIP" "$D" <<'PY'
import hashlib, pathlib, sys, zipfile
archive, out = map(pathlib.Path, sys.argv[1:])
with archive.open("rb") as f:
    assert hashlib.file_digest(f, "md5").hexdigest() == "1b2e0905cb03698839fc424378768d37"
out.mkdir()
with zipfile.ZipFile(archive) as z:
    for line in pathlib.Path("experiments/hydro-peaks/inputs.sha256").read_text().splitlines():
        name, pin = line.split()
        data = z.read(f"Physeter_macrocephalus/3-complete-WAV/deployment-{name[:5]}/{name}")
        assert hashlib.sha256(data).hexdigest() == pin
        (out / name).write_bytes(data)
PY
python3 -I experiments/hydro-peaks/test_peaks.py
python3 -I experiments/hydro-peaks/score.py "$D"
```

Expect eight tests to pass and the [output](../../experiments/hydro-peaks/results.txt) to end with `Cross-date prediction supported here`.
