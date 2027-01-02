# Check relative time on two tags before measuring coverage

1 January 2027 · @maximlafe with OpenAI Codex · exploratory audit for
[#5533](https://github.com/DenisSergeevitch/whales2human/pull/5533).
[Table plan](plan.md) · [Waveform plan](audio-plan.md) · [Pair results](results/pairs.csv) · [Audio results](results/audio.csv)

**One pair has an hour discrepancy.** On 31 March 2015, 090a/b, the
listed start of B is 2,150 s before A. Coda copies put B about 1,449.753 s
after A. Regular trains away from those calls give 1,449.797 s. Both
flag the known fault in [T-4543](../hour-early/README.md) without
using the log to choose matches. The relative difference alone cannot
identify which clock is early. Evidence that it is B comes from T-4543.

**Sign convention.** Add delta to a B timestamp to find the corresponding
time on A. At the same arrival delta is A minus B. Compare it with
start B minus start A. For excerpts use seconds since each clip began.

## How often was there enough support?

All 253 pairs from 23 tags were searched before comparing start times.
Two of ten same-date pairs cleared both screens. None of the 243 pairs
from different dates passed. These controls reuse the same files, so they
do not represent 243 independent experiments. A date match alone does
not imply two working tags were worn together. [Inventory](results/inventory.csv).

| Tags | Coda matches and offset (s) | Regular matches and offset (s) | Decision |
|---|---:|---:|---|
| 2015 090a/b | 162 at +1449.753 | 38 at +1449.797 | Listed −2150. Difference +3599.753 s. Review the log. |
| 2015 091a/b | 24 at +2011.432 | 54 at +2011.450 | Within 2 s of +2010 after known skip correction. |
| 2014 119a/b | 70 at +1870.161 | 53 at +1870.173 | Abstain. The two sets of matching events cover separate time spans. |
| 2015 078a/c | 9 at +2466.839 | No supported estimate | Abstain despite a known hour fault. |
| 2016 133a/b | 9 at +109.238 | No 133b stream | Abstain. Start A is missing too. |

106a/b, 114a/b, 078a/b, 078b/c and 100a/b lacked enough support.
For 078b/c the five coda matches cover only 20.29 s. In the full CSV,
c and r refer to coda prefixes and regular trains. n is the winning
band count, total is the count after uniqueness and overlap checks.
Other bands are diagnostics. Never use an offset just because the field
is populated. Only consistent and hour_error cleared both screens here.

On 091a, using raw coda times gives +2000.202 s, about **11.248 s**
from the regular estimate. Applying the previously documented
[11.23 s skip](../../theories/current/coda-clock.md) reduces the gap
to 18 ms. This correction was supplied to the program. Both listed
starts are an hour early, so a relative test cannot expose that shared
error. The screen does not fit drift or certify UTC.

## Waveforms without worksheets

All 64 pairings of four A clips and sixteen B clips, plus 64 B reversals,
were scored without a lag prior. Only the two known [T-749](../../theories/current/two-tag-labels.md)
pairs passed. The two clips come from one reused day on 20 May 2018.

| A / B | Add to B | Fit vs strongest rival | Withheld hits vs best shifted control | [Swapped blocks](results/swap.csv) |
|---|---:|---:|---:|---:|
| 15 / 19 | −1.190 s | 481 vs 163 | 454 vs 143 | −1.190 s |
| 16 / 21 | +18.277 s | 179 vs 86 | 181 vs 69 | +18.276 s |

The second fit barely meets the factor of two. Both survived swapping
the alternating blocks, including the same 62 and 64 abstentions.
This sensitivity check reuses the data. The median residuals of 2 and
3 ms are conditional on selection within 5 ms. Neither the residuals
nor stability under swapping bound clock error. Block assignment uses
only A. B is searched in both stages. A similar click rhythm, echoes,
clipping, motion or different travel times can all move the peak.
No claim of a shared emitter, listener, response or independent replication.
Do not pass these residuals to #5533 as error_ms. Check physical timing
anchors, gaps and drift first and use ? if the error is unbounded.

## Use and reproduce

Python 3.11+ from this directory. The catalogue run and synthetic checks
need only the standard library. Audio additionally needs NumPy and
SoundFile (tested on Python 3.12 with the versions in requirements.txt).
Keep inputs outside the repository. Set D to that directory.

~~~sh
python3 -I check.py
python3 -I replay.py "$D" /tmp/tag-sync-run
diff results/pairs.csv /tmp/tag-sync-run/pairs.csv
python3 -m pip install -r requirements.txt
python3 audio.py --replay "$D" /tmp/tag-sync-run/audio.csv
python3 audio.py --swap --replay "$D" /tmp/tag-sync-run/swap.csv
diff results/audio.csv /tmp/tag-sync-run/audio.csv
diff results/swap.csv /tmp/tag-sync-run/swap.csv
python3 check.py "$D"
~~~

The last command checks the 090a/b median by exhaustive comparison and
recounts the two audio lags by a sorted scan and nearest-neighbour
distances. It shares the input parsers and peak detector. All inputs are
version-checked. The scripts do not download data.

For another pair of short mono PCM16 FLACs at 60 kHz run both commands.
A candidate is a local offset for review. A weak peak should be ignored.
Do not treat two arbitrary excerpts as one deployment.

~~~sh
python3 audio.py A.flac B.flac
python3 audio.py --swap A.flac B.flac
~~~

For unannotated local click times use a CSV with header `side,seconds`
and a row per arrival, side A or B. Supply the optional nominal difference
in seconds. The command reports regular-train support alone. No independent
check is possible from that CSV alone. Split at known clock breaks first.

~~~sh
python3 -I tag_sync.py clicks.csv --listed -2150
~~~

## Sources and scope

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), DSWP. Save the [original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as retag.csv. Date, Tag, TagOnTime, TsTo, Duration, nClicks and ICIs only.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques (2024), DSWP and tag teams, clall.txt under Related
  Files in the [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  Read only tag and sss for these deployments. Both hashes in [replay.py](replay.py).
  Follow [T-3643](../click-source-clocks/method.md) for eight-click matching
  and coda exclusion. The catalogues reuse recordings. Missing clicks and
  duplicate marks can cause abstention. Silence is never inferred.
* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
  Gruber and Diamant (2025), DSWP field teams. Save [original FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
  under the names in [audio.sha256](audio.sha256). Of 21 sw140 files
  in two manifests, B26 lacked a download address in the project index.
  The other 20 matched the listed hashes. No annotation worksheet used.
* Separate data terms are unclear. Local analysis only. No original
  data, event lists or audio bundled. Code, audit design and checks by
  OpenAI Codex for @maximlafe. No contact or holdout reservation.
