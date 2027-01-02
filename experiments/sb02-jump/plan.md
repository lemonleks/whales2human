# T-5356 · Does concatenation introduce extreme steps?

1 January 2027 · @ignatnikitenko with OpenAI Codex

[No exact repeats](../sb02-pcm/README.md) at 56 noon joins on SB02
leaves open a recorder interruption. A large single-sample step relative
to ordinary adjacent samples would warn against searching across the
join for impulsive sounds even if the filenames suggest overlap.
A real transient or a level change could also give a large step.
This tests digital edges only. No caller, listener, behavior or
response horizon. See the [start guide](../../theories/current/start-detection-guide.md).

Exploratory, one [S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank)
deployment, all dates 13 April to 7 June 2020 inclusive used together
with SB01 in #5356. No holdout or fitting. Saw #5441 coverage and #5448
overlap results and checked one header, no jump scores. No applicable
known fault listed. For each [pair](../stellwagen-flanks/windows.csv)
use both its join and the next one in ascending filename timestamp
within SB02_09 (new edge samples on spent dates). No offset or trimming.
Use the [#5448 decoder](../sb02-pcm/check.py) unchanged for the last
and first second respectively (48,000 signed 16-bit mono samples each).
Check old hashes, pin added versions and ranges. Stop on missing files,
version or decoding errors. No exclusions.

For each join take absolute last-to-first difference. Flag if strictly
greater than the nearest-rank 99th percentile (rank 95,039 of 95,998,
one-based) of absolute consecutive differences pooled within those
seconds. Ties stay below alarm. Compare against the same threshold
for a normal pair (head indices 23999 and 24000, zero based) and a
simulated 0.5 s omission (tail last to head index 24000).
Predict at least ten more flagged joins than normal pairs separately
in each series of 56, a practical warning if roughly one in six
additional joins looks extreme. Require the same excess for artificial
gaps to interpret a miss, otherwise sensitivity is unresolved.
Report both series, date exceptions and range after removing any date.
Recount by counting differences strictly below the jump. Neither a
pass nor a miss measures clock error or establishes uninterrupted time.
