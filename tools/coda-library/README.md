# Coda library

Open a recording, see the calls around it and play the spectrogram at 1×. Pinch to zoom, swipe to pan and click to play. Space pauses playback. The waveform appears at two seconds or closer. The display uses multiple wavelet lengths and local contrast. Brightness is unsuitable for comparing absolute level across recordings.

## Try a real clip

Use Python 3.11 or 3.12 from this directory. Keep downloaded data outside the checkout.

```sh
python3 -m venv "$HOME/.venvs/coda-view"
. "$HOME/.venvs/coda-view/bin/activate"
python -m pip install -r requirements.txt
python -m unittest test_viewer
D=$(mktemp -d)
curl -fLsS https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/44.wav -o "$D/44.wav"
python serve.py --example "$D/44.wav"
```

Open [clip 44](http://127.0.0.1:7874/library#coda-f43a38e6bd). The four intervals match [S01](../../SOURCES.md#s01-dominica-dialogues), DominicaCodas.csv line 654, type 2+3, via the [clip join](../../experiments/s07-join-audit/clip-rows.csv). Five provisional marks start at 0.50 s in this 1.70 s excerpt. The example conservatively uses level D. It illustrates how to check a registration by ear and eye. The [S07 join audit](../../experiments/s07-join-audit/README.md) explains why clip order alone is unreliable. The program checks the original bytes before opening the clip. Credit to the Dominica Sperm Whale Project and Paradise et al., [WhAM S07](../../SOURCES.md#s07-wham-clips), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Timing overlays and normalized playback are local transformations. The original stays unchanged.

To compare the exact spectrogram before browser overlays, run this in another terminal with the example server running.

```sh
curl -fsS 'http://127.0.0.1:7874/library/viewport.webp?id=coda-f43a38e6bd&offset=0&duration=1.6&ch=0&width=1200&height=500' | shasum -a 256
```

The WebP SHA-256 was `279183ccd3045bffff62c0b241779a9e9f153237b9e7b74a057a2dd9e3bcfb5c` on Python 3.11.18, NumPy 2.4.6, SciPy 1.17.1, Pillow 13.0.0, libwebp 1.6.0 and SoundFile 0.14.0. Encoding differences can change the digest. Compare the onset near each mark. The strongest peak can follow it.

## Browse the tag catalogue

Stop the server with Ctrl-C. In the same shell run

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/tags.csv"
python serve.py --tags "$D/tags.csv" --example "$D/44.wav" --labels "$D/notes.jsonl"
```

Browse [the library](http://127.0.0.1:7874/library) or open [a paired annotation with all five clicks aligned on lines 1333 and 1474](http://127.0.0.1:7874/library#coda-s19a-1333). Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) uses DSWP field recordings. Dataset terms are unclear. Obtain the original directly and follow its terms. Both source hashes are pinned in serve.py.

Of 3,933 S19A rows, 3,918 have consistent counts and positive intervals with no extra positive intervals. Of those displayed, [T-4592](../../experiments/s19a-rows/README.md) flags 39 with repeated clicks and 23 containing multiple codas. The viewer warns on these rows, leaves their type blank and preserves the original marks for inspection. Times accumulate from TsTo on each tag clock. The final ID component is the original CSV line including the header. Focal 1 and 0 are source annotations for the wearer and another caller. Missing roles stay unassigned. The viewer keeps the original role and tag name but withholds caller identity in two cases.

- On sw106a, any click at or beyond [30,625 seconds](../known-faults.csv) makes attachment uncertain. This affects 25 focal and 33 other annotations, including [line 3330](http://127.0.0.1:7874/library#coda-s19a-3330).
- Both tags label a possible shared event focal in 51 pairs. Both views remain unresolved, including [2059](http://127.0.0.1:7874/library#coda-s19a-2059) and [2344](http://127.0.0.1:7874/library#coda-s19a-2344).

[T-3074](../coda-pairs.md) links possible repeat observations in the notes. Both views remain available. These are annotation counts. They include repeated sightings of the same call and cannot measure independent encounters. No sound is synthesized for timing-only entries.

## Use a local collection

```sh
python serve.py --csv "$D/codas.csv" --audio "$D" --labels "$D/notes.jsonl"
```

Use a trusted UTF-8 CSV with one row per annotation. Here is the minimal format for the same local example.

```csv
id,place,recording,click_times_s,sound,channel,level,sources
coda-f43a38e6bd,Dominica,dswp_44,0.50000 0.54780 0.83110 1.00810 1.20480,44.wav,0,D,S07
```

- Use a unique coda- ID, place, unique recording name per instrument and space-separated seconds from recording start. Supply 2–100 increasing marks spanning up to 15 s. Use relative WAV or FLAC paths and zero-based channels. Missing audio leaves the timing view available.
- Browse region → recording → nearby calls → individual entry. Within a recording and start date, consecutive starts up to 15 s apart stay together. Choose 5 s, 30 s or individual entries in Filters. This is a navigation aid. Distinct callers can share a group.
- Optional metadata includes date, utc, recorder, rhythm, whale, caller_label, unit, sources, terms and note. Only supply a caller when independently assigned. Inferred sound groups can mix animals, equipment and echoes. A is expert-labelled, B is likely, C is a candidate and D is weak. Confidence sorts evidence tiers and flags regular timing for inspection. It is not a probability.
- copy_of, sound_hold and rejected trust rows are skipped. Exclude protected material before import. Keep all views of an encounter in one split. Use separate notes files per catalogue. Labels are local, unblinded and append-only. Omit --labels for read-only use. The server binds to loopback. Do not expose it to the network.

## Optional terrain and analysis

For regional relief, install Three.js locally and request a NOAA DEM in a writable data directory.

```sh
npm install --no-save --package-lock=false --ignore-scripts three@0.160.0
python build_coda_dem.py "$D/coda-dem.json" Dominica
python serve.py --assets "$D" --example "$D/44.wav"
```

The [NOAA DEM](https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer) supplies regional context. Three.js is MIT licensed. An optional coda-land.json in the same directory supplies Natural Earth land TopoJSON. Short echoes and pulse spacing are diagnostic. A surface or bottom reflection can imitate a head pulse. A single microphone generally leaves bearing unresolved. A relative path depends on the assumed geometry. No animal position follows from a regional map. The optional longer delay search requires a separately installed trusted echo-forensics executable named by ECHO_KIT.

This is a standalone port of the Poseidon Coda library. No monitoring service, study keys, source datasets or private annotations are included. It contributes inspection tools only. No behavioral prediction was tested.
