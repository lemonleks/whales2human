# T-5356 · Keep both edges of the SB02 files

[PR #5448](https://github.com/DenisSergeevitch/whales2human/pull/5448)
· @ignatnikitenko with OpenAI Codex · [Plan](plan.md) at 599414cb2
· [Start detection guide](../../theories/current/start-detection-guide.md)

[The header audit](../stellwagen-flanks/README.md) placed two SB02
files over the same nominal fraction of a second on each of 56 dates.
**Do not trim those samples as duplicates on the strength of the names.**
On 13 April, for example, the 08:48:16 file ran 39,648 samples past
the nominal 12:48:16 boundary. Its final 39,648 samples differed from
the next file's first 39,648.

| Exact nonconstant suffix matching the next prefix | Joins |
| --- | ---: |
| At the nominal overlap (33,040–41,296 samples) | 0/56 |
| Anywhere from 4,800 to 48,000 samples inclusive | 0/56 |
| Next day's head instead, wrapping at the end | 0/56 |
| Copy the nominal suffix into the next file's start | 56/56 |

The repeated-buffer prediction failed. Every injected length was recovered
exactly. No one-second edge was constant, no join was excluded and both
search directions agreed on all three sets. Removing any date leaves
0/55 real and rotated matches and 55/55 recoveries under fixed pairing.
These are exhaustive counts for [these joins](joins.csv). Dropping the
one deployment leaves no evidence. The 56 dates (13 April–7 June 2020)
overlap [#5356](https://github.com/DenisSergeevitch/whales2human/pull/5356)
on SB01. No natural call, independent encounter or recipient was scored.

Whole-second rounding remains possible. So do gaps, shorter repeats,
a longer overlap or changed sample values. Keep the join flagged. To
use five minutes of prior context for [train loss](../../theories/current/train-loss.md),
compare identifiable natural arrivals on SB01 and SB02 before and after
each boundary against shifted matches, allowing for changing path length.

## Replay

Use Python 3.9+, curl and the FLAC command line (tested with 1.5.0).
From the repository root run

```sh
python3 -I experiments/sb02-pcm/check.py | diff -u experiments/sb02-pcm/joins.csv -
```

Expect no difference. NOAA and U.S. Navy [SanctSound S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank)
provided the recordings. The [manifest](../stellwagen-flanks/windows.csv)
pins generations and header hashes. Each date in joins.csv gives lengths
in samples (zero for no match), a nominal match flag, constant edge count
and byte counts and SHA-256 for both compressed ranges. All tails and
50 heads used 131,072 bytes. Six heads doubled to 262,144 to allow
for metadata and twelve maximum-sized frames. A replay check assuming
uniform lengths caught this reporting error. Logging sizes reproduced
all original hashes and scores.
Only these ranges and the headers enter memory. For the tail, check.py
locates the fixed-block frame containing the start of the last second,
supplies a shortened STREAMINFO with the whole-file MD5 cleared and
checks the decoded length. The initial decoder trial lost the bit depth
when replacing the sample count and stopped before scoring. Restoring
the 16-bit field left the plan unchanged.
