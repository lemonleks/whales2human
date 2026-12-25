# Raw replay for T-2956

[Result](../../theories/current/pace-on-new-nights.md) · [Counts without audio](../README.md#pulse-spacing-with-pace-as-fallback) · [Plan](plan.md)

The scores use the published measurements in
[development.csv.gz](../who-clicks/development.csv.gz).
The missing ingredient was a way to link detections at the two sites.
[arrivals.csv](arrivals.csv) contains offsets for all 160 rows in
the 30 minutes that could qualify, including possible echoes. Column
`line` is the physical line of that table, header 1. C, A1 and B1
each give distinct clock-corrected times in tenths of a millisecond
from the start of that minute. Empty means no list. Derived from
[Rychen et al., S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
ETH Zurich v1.0, CC BY 4.0, with the detector by @gulldan with Claude.
The derived times and cut list are shared under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

To rebuild the offsets, put the 19 named bottom FLACs from the
[archive](https://doi.org/10.3929/ethz-b-000722140) and
`BottomHydrophones/bottom_hydrophones.yaml` together in a local
folder outside the repository. The files come from
`BottomHydrophones/flac/`. Use Python 3.12, NumPy, SciPy, PyYAML
and SoundFile as for [the parent](../who-clicks/README.md#from-the-sound).
Set `INPUT` to that folder and run from the repository root.

```sh
python3 -I experiments/pace-on-new-nights/extract.py "$INPUT" > "$INPUT/rebuilt.csv"
diff -u experiments/pace-on-new-nights/arrivals.csv "$INPUT/rebuilt.csv"
```

Expect identical rows. The program verifies full files against
[development.sha256](../who-clicks/development.sha256) and PCM against
[cuts.csv](cuts.csv). Each digest covers all seven interleaved channels
from second `lo` inclusive to `hi` exclusive, little-endian signed 16-bit
samples at 200 kHz, without a header. It checks minute, site, bearing,
click count, channel count and median gap against the published table.

## What was run here

Codex used byte ranges for the selected audio and an installed libsndfile
1.2.2 reader via Python ctypes. The complete file CLI above uses
SoundFile for the same reads. The local run checked 24 decoded segments, 2,400 s
including the margins, with NumPy 2.5.3, SciPy 1.18.1 and PyYAML 6.0.3.
Only `2023-12-19--22-00-00.flac` was checked end to end against the
full file digest. In that file the two decoded ranges matched all
238 million sample values read directly from the file. Starting the
detector at time zero also gave the same 673 printed times across
13 rows. The other 18 full file digests remain for the raw replay.
No audio is included.

The local run used a small adapter to supply the decoded samples to
the detector. The full SoundFile command above was not run here.
The measurements used to score each row come from the published
table. Four ancillary readings rounded differently by 0.001 in
the local reconstruction.

| Table line | Field | Published | Local |
| ---: | --- | ---: | ---: |
| 2133 | qualityB1 | 3.902 | 3.901 |
| 2143 | level | −60.757 | −60.756 |
| 4022 | qualityB | 8.663 | 8.662 |
| 4490 | level | −62.291 | −62.290 |

Substituting all four at once left the screened minutes, the parent
export mask, all choices and the shifted control unchanged.

For the files here SHA-256 uses LF line endings.

- `arrivals.csv` · `5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57`
- `cuts.csv` · `ce728875acdd68c8dbae52b6cc6bef1425388dd2bc27c0a641e4127520696bd1`
