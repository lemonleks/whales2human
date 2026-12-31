# Replay the waveform checks

T-5235 · Performed by: @weals-theater (with OpenAI Codex)

Run in `experiments/duration-traps` without optimization. Checked
on Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2, SoundFile 0.13.1 and
openpyxl 3.1.5. Keep repository manifests and outputs as LF.
Set the variables below to local paths before running.

* WAV is the [S07](../../SOURCES.md#s07-wham-clips)
  [WhAM subset](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  of the Dominica Sperm Whale Project (DSWP), Paradise, Muralikrishnan,
  Chen, Flores García, Pardo, Diamant, Gruber, Gero and Goldwasser.
  [Paper](https://arxiv.org/abs/2512.02206), CC BY 4.0 dataset.
  CANDIDATES can be the same directory. Read 246 and 1495 for the
  specific leads, 1204–1422 for calibration, 1423–1501 for the block
  check and the 117 selected mono recordings for the transfer.
* S01 is the [dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
  DOM is [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
  from the same release, Sharma et al., Project CETI and DSWP.
  See [S01](../../SOURCES.md#s01-dominica-dialogues). Use individual
  intervals, dates and the [T-1011 mapping](../s07-join-audit/clip-rows.csv).
* S19A is the [original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  of Assayag, Gero, Paradise and Diamant, DSWP. Keep the source order.
  [S19A](../../SOURCES.md#s19a-retagged-deployment) and S01 overlap.
  Separate terms for the source tables are unclear.
* BOOK is [S28V](../../SOURCES.md#s28v-caribbean-repertoires)
  [FULL](https://ndownloader.figshare.com/files/35056751), Vachon, Hersh,
  Rendell, Gero and Whitehead, [2022 study](https://doi.org/10.1098/rsos.211737),
  [deposit](https://doi.org/10.6084/m9.figshare.19732274.v1), CC BY 4.0.
  Shared records in this compilation are not new observations.
  We use the FULL sheet only. Clock and row conventions can differ.

## Commands

```sh
R=../s19a-rows/rows.csv
M=../stereo-caller-label.sha256
L=../s07-join-audit/clip-rows.csv
python3 -IB screen.py "$S01" "$S19A" sizes.txt | diff -u screen.txt -
python3 -IB check.py "$CANDIDATES" "$S01" "$S19A" "$R" "$M" "$WAV" | diff -u fixed.txt -
python3 -IB test_directions.py check.py independent.py | diff -u directions.txt -
python3 -IB independent.py "$S01" "$S19A" "$R" "$WAV" "$M" "$CANDIDATES" | diff -u independent.txt -
python3 -IB clips.py "$S19A" "$S01" "$DOM" "$CANDIDATES" "$WAV" | diff -u clips.txt -
python3 -IB alt.py "$CANDIDATES" "$BOOK" | diff -u alt.txt -
python3 -IB tail.py "$WAV" tail.sha256 "$BOOK" | diff -u tail.txt -
python3 -IB positive.py "$S19A" "$R" "$M" "$WAV" "$BOOK" | diff -u positive.txt -
python3 -IB peaks.py "$S19A" "$R" "$M" "$WAV" "$BOOK" | diff -u peaks.txt -
python3 -IB transfer.py "$DOM" "$L" "$BOOK"
python3 -IB transfer.py "$DOM" "$L" "$BOOK" "$WAV" | diff -u transfer.txt -
```

The first transfer command lists the required mono files before
reading audio. The second verifies them, reports every non-win
at zero shift (file, rival line, width in ms, median errors in
48 kHz samples), then reports the date scores. Use [the positive
test notes](positive.md) for the competing-date check. The ranking
code uses 80 integer units, half credit for ties and cue locations
rounded to the nearest sample, even ties. The ±1 ms exclusion in
the donor test uses rounded samples. Neither shifted score nor an
alternative pattern selects a new start time.

## Inspect the file inventory

[sizes.txt](sizes.txt) gives file bytes in numerical order, starting
at 1.wav. We compared sizes and LFS SHA-256 values in the pinned
Hugging Face listing with the [second listing](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08).
All 1,501 matched. These are the same waveforms. Only the indicated
subsets above were needed for decoding. To check the manifests
against a complete local copy, run `python3 -IB manifest.py "$WAV"`.
This additionally checks the ordered digest in [T-83](../waveforms-report.md).
The source metadata indicate file sizes, not verified recording dates.
