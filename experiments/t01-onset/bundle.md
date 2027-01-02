# T01 · The search for two complete tag records

1 January 2027 · @eugeneasib with OpenAI Codex · [#5529](https://github.com/DenisSergeevitch/whales2human/pull/5529)
[Plan](bundle-plan.md) · [Results by pair and clip](bundle.txt) · [Archive checks](coverage.txt) · [Replay](#replay)

**The closest additional case is 2 March 2015 off Dominica.**
Both 061b and 061c have depth and pitch. The stereo excerpts we
could place are from 061b alone. Of 140 candidate openings supported
by sound on that recorder, 84 fall within usable movement coverage on
both tags under a proposed clock alignment. We found no 061c waveform
to establish the arrivals there. The two channels on 061b cannot
supply that evidence.

**No new pair passed the complete-record check.** We reproduced the
original [S01](score.txt) and [S19A](recovery.txt) runs. There were
154 and 152 directed links respectively, the same four retained
decisions and zero fast/slow comparisons in the same direction.
The one fast opening belongs to 19 March 2015 and all three slower
ones to 31 March. No qualifying start followed those four openings.
There are still zero comparison dates and zero dates with starts
against the required three and two. The [T01 forecast](plan.md)
remains unscored. These results cannot distinguish a weak effect from
a strong effect or no effect.

## Which files can actually be joined?

We compared the root catalogues of both versions of [Jacobs et al.,
S06](../../SOURCES.md#s06-depth-and-posture). All 57 filenames and
SHA-256 digests agree across versions, 6,334,632,120 bytes per release.
The 30 recordings date to 13 April 2018. They are from a hydrophone
array, according to the [data description](https://doi.org/10.17632/msvscjgtfp.2).
The motion files cover 2014–16. The [S04 two-recorder audio](both.md)
is from 20 May 2018. None of these dates can be interchanged.

We downloaded and checked **all 27 motion files**. All include pressure
and pitch arrays of equal length with finite observations together.
Twenty-five sample at 10 Hz and two at 12.5 Hz. No MAT contains
waveform samples. Fourteen dates have motion data and ten dates have
multiple tag IDs, making 16 possible same-day tag pairs. Only seven
pairs on five dates have cross-tag links in either [#3074](../../tools/coda-pairs.md)
list. The other nine are unlinked. This classification does not
establish simultaneous attachment or the absence of calls.

## A one-recorder test on 2 March

This is an exploratory coverage check, specified in
[6f841b9](https://github.com/eugeneasib/whales2human/commit/6f841b9451b5f09606c3bfa7e107491c797863ff)
after earlier results and the proposed placement were known.
It cannot verify either whale's identity as caller or recipient.

1. **Check the recordings.** Following [#914](../../theories/current/stereo-caller-label.md)
   we checked 219 stereo WAV files including the excluded one-second
   file 1390. All other 218 matched the inferred 061b order and
   duration within two samples. Fifty-nine rows had fewer than five
   clicks. Five more had a gap shorter than 15 ms in the prefix.
2. **Check the first five pulses.** Of 154 tested, 146 passed at the
   target times, three with reversed gaps and six with rotated gaps.
   The three reverse hits also passed the rotation. Removing all
   control hits left **140 candidates**, 45 fast and 95 slower.
   These within-clip checks use annotation timing. Overlapping
   excerpts, echoes and clipping can still produce misleading hits.
3. **Check motion on both sides.** Subtracting the [previously used
   3833.84 s](../companion-stop/companion_stop.py) from 061b times
   gives hypothetical 061c times. We checked the original pressure
   and pitch histories and the 180 s follow-up requirement. **84/140**
   had coverage, including 20 fast and 64 slower candidates. We
   varied the 061c offset by ±1 s in 0.1 s steps. The same 84 had
   coverage throughout. The clock comes from shared search clicks
   and need not hold for a particular coda. See [#429](../../theories/failed/next-click.md).
4. **Check pre-existing motion.** With 061c as possible recipient,
   57 passed the shallow, speed and pitch tests at the nominal offset
   (5 fast, 52 slower). Of these, 42 passed at all offsets. In total
   69 passed at one or more offsets. With 061b as possible recipient,
   seven passed throughout (2 fast, 5 slower). These are alternative
   scenarios for the same observations. Neither includes a verified
   second recording. We did not score projected outcomes.
5. **Look for an independent timing lead.** We searched the 24,058
   distinct 061c times in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
   for each of the 140 five-click patterns. Zero matched at the
   projected time with a free ±1 s first arrival and ±5 ms per later
   delay. The ±10 s shifts also gave zero. All 140 synthetic templates
   were recovered on otherwise empty lists. This tests the code.
   The [previous real positive control](recovery.md#could-the-click-list-replace-missing-audio)
   failed, so absence from this list cannot demonstrate silence.

### How many separate opportunities are there?

**Post hoc.** Apply the 180 s spacing to the projected times. At the
centre offset take the earliest eligible fifth tick on the hypothetical
recipient, then the earliest at least 1,800 ticks later, with ties by
S19A line. On 061c the 57 candidates reduce to three. On 061b seven
reduce to one. All four selected prefixes are slow.

If we additionally require 061b's local role to be 1 for a possible
061b → 061c call and above 1 for the reverse, there are 34 and zero
candidates before spacing. Four of the 34 are fast. After spacing
**only clips 1300 and 1360 remain**, both slow. The same two survive
after excluding S19A lines 52 and 129 and clips 1301 and 1326
([missing clicks](../../tools/known-faults.csv),
[overlapping recordings](../waveforms-report.md)). These are
retrieval leads. An actual 061c recording could change the ordering,
the eligibility and the assigned roles.

The immediate missing input for this date is sound from **sw15_061c**
alongside continuous sw15_061b sound and the file-to-sensor clock
mapping, including gaps and wear intervals. Verify whole intervals
without choosing cases by future movement. One such date alone cannot
satisfy T01's comparison and outcome gates.

## Other records and credit

This [S5529A](../../SOURCES.md#s5529a-two-recorder-search) inventory
records specific failures of the search. It does not cover every
private archive or prove that complete recordings do not exist.
No requests were sent to researchers. No third-party recordings,
sensor traces, exact locations or access credentials are included.

- **Japan.** Kagari Aoki, Masao Amano and the Ogasawara and Nemuro
  field teams, [S2870J](../../SOURCES.md#s2870j-japanese-pressure-records)
  and [S1230J](../../SOURCES.md#s1230j-nemuro-tag-schedule).
  The five BiP Earth standard exports give ten combinations. Only
  6965854a and 7999363d share UTC seconds, 181,793 in July 2013.
  The last sample deeper than 10 m in the earlier file precedes
  the first such sample in the later file by 11,683 s. The spans
  also separate at 5, 20, 50 and 100 m. Shallow time alone cannot
  establish detachment. Both files lack sound and pitch.
- **Virginia.** Engelhaupt et al. (2026), [S300E](../../SOURCES.md#s300e-virginia-pair),
  §3.4, Tables 2, 5 and 6, Appendix C. On 7 May 2025 the reported GMT
  intervals for HDRVAPm155 (CATS pm250507) and HDRVAPm156 (DTAG
  pm25_127a) overlap for an estimated 819 minutes. The DTAG endpoints
  imply 819 minutes against 945 printed. Tag-off was estimated and
  the authors report a depth calibration error. The [U.S. Navy
  Marine Species Monitoring Program Atlantic map](https://navymarinespeciesmonitoring.us/new-whale-tag-map)
  lists 52 sperm whale deployments on 31 dates, with 13 multi-row
  dates. Its sole entry for that day is SPLASH10 229396, a third
  animal, HDRVAPm153. No validated clock or synchronized raw bundle
  was available through those sources.
- **NOAA NCEI.** Both layers of [Passive Acoustic Datasets](https://noaa.maps.arcgis.com/home/item.html?id=cb33e4fa3e53462ba6575ebf5a9d804c)
  had 4,005 entries in total. Of 1,758 marked Raw, no platform name
  identified an animal-borne recorder. Catalogue metadata only, no
  conclusion about unlisted material. [Use guidance](https://www.ngdc.noaa.gov/mgg/pad/docs/pad_fair_use.pdf).
  The [code](coverage.py) retrieves these and Navy listings. The
  [output](coverage.txt) gives the Navy CSV checksum and hashes for
  the selected NOAA fields. Catalogues may change.
- **Ionian Sea.** Giulian Capasso and the DIVES field teams,
  [ISBE 2026 abstract 828](https://isbe2026.silsystem.solutions/program.php)
  and [ECS 2025 EC-13](https://www.europeancetaceansociety.eu/sites/default/files/36_ECS_Azores_abstractbook_2025.pdf#page=362).
  Two whales with acoustic and body measurements in July 2024 are
  a promising lead. The abstracts give no checkable pair of start
  times or joint files. Descriptions only.
- **Duplicate audio.** William Jorshop, [Sperm whale and humpback
  whale sound](https://www.kaggle.com/datasets/williamjorshop/sperm-whale-and-humpback-whale-sound),
  Kaggle v1, 2025. All eight WAV members passed CRC. The two sperm
  whale coda WAVs have different file bytes but identical decoded
  audio over all 3,414,016 stereo frames. No motion tracks. This
  test grants no additional rights to the underlying recordings.
- **OSF.** The [sperm whale title search](https://api.osf.io/v2/nodes/?filter%5Btitle%5D=sperm%20whale&page%5Bsize%5D=100)
  gave 15 nodes. Following all folder and pagination links under each
  node's native OSF Storage yielded 116 file entries, one explicit
  WAV and no FLAC or DTG. SHA-256 of sorted tuples of node ID,
  materialized path, decimal size and extra.hashes.sha256, all
  strings, UTF-8, tabs, LF, no header, was
  `a47b0c9a4b9fc4bc7a70d8855070634e04fd3d9e1e38ad9e188a3081cb02a586`.
  Metadata only. Nested archives, child projects and external stores
  were not exhaustively examined.

## Replay

Follow [the original instructions](README.md#replay) and
[the annotation replay](recovery.md#replay) using the same two
environments. The [earlier dual detection](both.md#replay) is a
separate test on a different day. We reproduced all three.

- In `D/S06` keep the complete set of 27 v2 MAT files from Jacobs et al.
  Pin with [inputs.sha256](../inputs.sha256). Save the [v1 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=1)
  and [v2 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2)
  as `v1.json` and `v2.json`. The [code](bundle.py) checks their
  sorted filename and digest pairs before reading the MATs.
- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., DSWP,
  CC BY 4.0. Use [the original release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  files 1204.wav through 1422.wav under `D/S07`. We also used
  [dipesh-gupta03's mirror](https://github.com/dipesh-gupta03/whale-click-analyzer/tree/7e95fa6c52e1092548a5024826bd9d1fcd088a15/data/DSWP).
  The [219-file digest](../turn_clips.py) and all [218 individual
  pins](../coda-in-progress/inputs.tsv) for scored clips matched.
  The timing rule builds on #748, #914 and the turn test. See
  [S19A](../../SOURCES.md#s19a-retagged-deployment) for Assayag,
  Gero, Paradise and Diamant's annotations and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  for Marques and the original tag teams' detection times.
- For the separate file checks save the [five BiP standard CSVs](../dive-transfer/inputs.sha256)
  under `D/S2870J` using their UUID filenames. Query
  `https://www.bip-earth.com/api/std/download?id=UUID&format=csv`
  and follow the returned download link. Save the [Kaggle ZIP](https://api.kaggle.com/v1/datasets/download/williamjorshop/sperm-whale-and-humpback-whale-sound)
  as `D/S5529A/codas.zip`. Use the source terms linked above.

```sh
set -e
d=experiments/t01-onset
out=$(mktemp -d)
python3 -IB "$d/bundle.py" "$D" > "$out/bundle.txt"
diff -u "$d/bundle.txt" "$out/bundle.txt"
python3 -IB "$d/coverage.py" "$D" > "$out/coverage.txt"
head -n 16 "$d/coverage.txt" | diff -u - "$out/coverage.txt"
# Optional live US catalogue comparison
python3 -IB "$d/coverage.py" "$D" --catalogues > "$out/live.txt"
diff -u "$d/coverage.txt" "$out/live.txt"
```

The two environments reproduced the March results and archive checks
byte for byte with the same catalogue snapshots. A separate calculation
from the WAVs and MATs reproduced the pulse, coverage, control and
movement counts. Rounding each gap before adding instead of rounding
the accumulated times changed some sample positions but no control
verdict. No new replication across animals is claimed.
