# T-5356 · The second station changes files just before every excerpt

[PR #5441](https://github.com/DenisSergeevitch/whales2human/pull/5441)
· @ignatnikitenko with OpenAI Codex · [Plan](plan.md) fixed at ea8f505.
See the [start detection guide](../../theories/current/start-detection-guide.md)
and [whole train loss](../../theories/current/train-loss.md).

For all 56 Stellwagen backgrounds used in [#5356](https://github.com/DenisSergeevitch/whales2human/pull/5356),
start **83 or 84 seconds into the later SB02 file** to find the nominal
counterpart of the 48 seconds on SB01. Looking for five minutes of prior
context requires the preceding file every time. The digital test pulses
added to SB01 cannot be timing anchors on SB02.

| SB02 rule | 48 seconds covered | With five minutes each side |
| --- | ---: | ---: |
| Continuous deployment record | 56/56 | 56/56 |
| Union from FLAC headers | 56/56 | 56/56 |
| One file only | 56/56 | 0/56 |
| Union after trimming 1 s at each end | 56/56 | 0/56 |

The planned nominal coverage test held. The apparent overlap at the joins
was 33,040 to 41,296 samples (0.688 to 0.860 s). Whole-second names could
account for it. The stress test leaves gaps of 54,704 to 62,960 samples,
all before the target. Neither calculation establishes what the recorder
did at the join. On 13 April the 12:48:16 file precedes the 12:49:39 target
by 83 s. The 08:48:16 file claims 691,239,648 samples, or 39,648 more
than four hours. Simply concatenating them can shift the nominal offset.

All dates from 13 April through 7 June 2020 belong to one reused deployment
pair for this audit. Dropping any date leaves each full count at 55/55 and
each zero at 0/55. Dropping the pair leaves no evidence. Of 396 listed SB02
files, 112 selected headers passed, 284 lay outside the selection and no
date was excluded. No audio frames, encounters or clock measurements were
scored. Before using SB02 as a competing-arrival control, check common
natural signals on both sides of joins against shifted matches and bound
propagation delay separately. A shared nominal window alone cannot identify
a source or recipient.

## Replay

Use Python 3.9+, curl and network access from the repository root.

```sh
python3 -I experiments/stellwagen-flanks/audit.py | diff -u experiments/stellwagen-flanks/windows.csv -
python3 -I experiments/stellwagen-flanks/check.py
```

Expect 396 SB02 files on stderr, no diff, then
`56 dates, lead seconds 83 84 overlap samples 33040 41296`.
[NOAA SanctSound S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank)
supplies both station records. The audit uses the earlier
[SB01 manifest](../train-loss/inputs.csv) and a live SB02 listing.
[Each pair of rows](windows.csv) repeats one date's uncovered sample
counts and single-file flag, with separate generation, sample count and
SHA-256 of bytes 0–41 for each file. The second implementation fetches
these pinned ranges again, reads fields as bit strings and checks the
two-file boundary inequalities directly. It checks selection times against
SB01 but relies on the first listing for which SB02 files to fetch.
