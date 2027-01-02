# Following a second direction around a rapid run

T-4258 / [#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430)
by @TeaOwl with Codex, 31 December 2026.
[Plan](plan.md) / [Scores](result.txt) / [Interpretation](../../theories/failed/buzz-bearing.md).

## Replay

Use Python 3.14 with NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1,
SoundFile 0.14.0 and curl. Run from the root with an empty external
directory. Keep the private measurements outside git.

~~~
DATA=$(mktemp -d)
export NUMBA_CACHE_DIR="$DATA/numba"
python -IB experiments/buzz-bearing/boundary.py
python -IB experiments/buzz-bearing/inputs.py "$DATA"
python -IB experiments/buzz-bearing/measure.py "$DATA" > "$DATA/rows.jsonl"
python -IB experiments/buzz-bearing/score.py "$DATA/rows.jsonl"
~~~

inputs.py downloads 98 NOAA files (6,246,439,485 bytes). Check
for failed lines and repeat to resume. The reader verifies size and
MD5 against [the parent manifest](../whale-buzzes/recordings.csv),
SHA-256 against [audio.tsv](audio.tsv)
and checks four channels at 16 kHz. Expect 492 lines of private output,
two per candidate. The score checks the keys and prints result.txt.
Floating point libraries may affect the last digits. No manual selection.

## Independent audio checks

Each row in [audio.tsv](audio.tsv) pairs the exact #4066 NOAA URL with
its byte length and SHA-256 of the complete downloaded object before
decoding. These are our local pins. All 98 also passed the parent MD5
and size checks. To check one recording, download its URL and run
`sha256sum FILE` on the original WAV or FLAC. Match by URL to the
recording column of [buzzes.csv](../whale-buzzes/buzzes.csv).

| Primary example or matched control | File in audio.tsv | Start in file (s) |
|---|---|---:|
| Savannah focal | AMAR509.20181130T024141Z.flac | 191.96 |
| Savannah uncertain | AMAR509.20181130T024141Z.flac | 208.28 |
| Jordan sole May 24 focal grade | AMAR504.20220524T190110Z.wav | 398.41 |
| Jordan rejected | AMAR504.20220425T220110Z.wav | 110.98 |
| Jordan uncertain | AMAR504.20220524T194110Z.wav | 216.20 |

No rejected Savannah case qualified. A second analyst can check the
boundaries without audio using [boundary.py](boundary.py). Seven picks
at 150 degrees beat six at 60. Eight picks at 170 are ineligible as
centers. The test also covers both endpoints and values just outside.

## Selection and interpretation

Use the 278 Jordan Basin and 72 Savannah Deep rows in
[#4066](../../tools/whale-buzzes.md). Require counts=yes, empty set_up,
agreeing readers and a start at least 65 s into the recording.
This leaves 247 representatives with no same_sound pointer to another
retained row. One Jordan possible run lacks duration and level.
The remaining 246 in 97 files comprise 126 B/B (both models say buzz),
26 N/N (both reject) and 94 P/P (both uncertain). Readers are Astra
and Claude Fable, with access to context. They are not human labels.
Only two Savannah N/N candidates existed even before tracking.
The planned three negative dates there were unattainable from the start.

Use second_in_recording and lasts_s as tabulated. A is the normalized
negative sum of tetrahedron vertices weighted by late1_us through
late4_us. This is the steering direction for the proposed run. A common
rotation or reflection preserves angular separation. The nominal geometry
can still distort angles. The beam and label were chosen retrospectively,
so even the pre-run screen is conditional on a later selected candidate.

Read 15 s bins independently as float32, resetting the detector in each.
Use [lander.py](../adeon/lander.py) by @abarsegov. Require coherent
arrivals (misclosure below 0.5 samples, minimum correlation above .35),
slowness norm .7 to 1.3 after scaling by sound speed and centroid below
4.6 kHz. In the last pre-run bin choose the most populated six-degree
cap centered on a pick 20 to 160 degrees from A (40 to 160 in the
stress run), with earliest ties. Check the limits separately before
ranking. All picks can contribute to a cap. Follow the normalized
mean backward for three bins, then from the last pre-run mean forward
for two bins starting ten seconds after the listed end. Require five
marks spanning at least five seconds per bin. Every pre-run mean must
be 20 to 160 degrees from A (40 to 160 in the stress run, reselecting).
No complete-recording track IDs or echo flags enter the reconstruction.

For separations z1 to z6 in time order, the prior drift per bin is
z4 minus z3. Extrapolate z4 by that drift times (duration + 40)/15,
the midpoint gap in bin units. Subtract z6. Positive means closer than
projected. The persistence comparison is z4 minus z6. Before onset use
z2 plus twice (z2 minus z1) minus z4. This shorter lead is a diagnostic.
The pre comparison and post score share z4. They are dependent.

Match each graded focal to the nearest graded control of each type
within site, allowing reuse, breaking ties by candidate ID. Sum absolute
differences in z4, drift and level divided by 20 degrees, one degree per
bin and six dB respectively. No distance cutoff. Report mean distance,
unique controls and dates. Average by focal file date then equally across
dates, including when controls come from elsewhere. Omission ranges drop
focal dates with matches held fixed. Controls can repeat across dates.
They cannot supply independent replication or fully adjust for recording
conditions. The additional coincidence screen removes cases where at least
half the pre-run B picks fall within 0.4 s either side of a pick within
six degrees of A. This operational cutoff was set after seeing one
Savannah example. Frequent clicks can coincide by chance. Slow echoes
and swaps can remain. Keep the original matches for this diagnostic.

## Sources

Use the repository inputs at 371235d331dc6834dfd90f348e8b898cb2e95cd4,
including @lemonleks's [candidate list](../whale-buzzes/buzzes.csv)
and [previous sample](../turn-to-hunter/minutes.csv). Only original
code and derived counts and examples are added. Archive terms apply
to the sound. No audio redistribution.

University of New Hampshire and JASCO Applied Sciences, NOAA NCEI,
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12)
(2025), AMAR504 and 929. [Requested credit](https://eos.unh.edu/aeon/data/aeon-data-portal)
for Jennifer Miksis-Olds, AEON PI, University of New Hampshire, with
funding from the U.S. Department of Defense, Office of Naval Research
Awards N00014-20-1-2312, N00014-23-12767 and N00014-24-12740.
The same archive stewards supply [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90)
(2020), AMAR509 and 679.
