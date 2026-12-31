# A missing direct click, checked from one stereo file

[T-5315](../../theories/current/missing-direct.md) · [Plan and controls](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5315)

The main test requires **one unchanged 831,052-byte recording** and
Python 3.12 with assertions enabled. All programs use the standard
library. No audio is stored here. Commands assume the repository root.

## Source and credit

[S07](../../SOURCES.md#s07-wham-clips) · Dominica Sperm Whale Project
field recordings, released for [WhAM](https://arxiv.org/abs/2512.02206)
by Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores
García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and
Shafi Goldwasser, 2025. [Pinned release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We measured energies, stereo lags and time constraints. Controlled
copies are made in memory only. Recordings retain the archive terms.

Download [1387.wav](https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/1387.wav).
Use the local filename in place of /data/1387.wav. The programs
check the [input hashes](inputs.sha256). Target SHA-256
`4ab76d95ed34cda0e8df8fbd0372f2bbc25162c1c1c457a709f4f7b4fff99026`.

## Reproduce the target

```sh
python3 -IB experiments/missing-direct/verify.py /data/1387.wav
python3 -IB experiments/missing-direct/shared.py /data/1387.wav
python3 -IB experiments/missing-direct/controls.py /data/1387.wav
```

* [Detector and interval screen](screen.py) · [verification](verify.py).
  The program first recounts survey totals from the small table.
  It then reads the WAV, checks all [13 packets](marks.tsv) and
  tests both orientations. The 50 dB delay sets empty in both
  directions. The full chain first survives at 139508381/566
  (about 53.918 dB). A printed grid value is the greatest cap
  rejected in 10 dB steps. None means the test did not reject
  even at 0 dB. It does not imply a genuine return.
* [Shared clock](shared.py). At a different cap of 40 dB the
  two-return cycle sums are −91.882 and −3.879 frames at 0 and
  11 frames of pick uncertainty. The [witness table](clocks.tsv)
  passes for three returns with exact marks and two with 12 frames
  of uncertainty. Each row gives the mark ID, delayed path, emission
  coordinate (arbitrary origin), earlier and later arrival and
  earlier recorded energy centre, all times in frames. The program
  checks the coordinates as exact fractions. It supplies no track
  in physical space.
* [Copy controls](controls.py). Expect 0/12, 0/12 and 12/12
  rejections at 40 dB with no omission, a missing return and
  a missing direct waveform respectively.

## Recount the wider screen

```sh
python3 -IB experiments/missing-direct/verify.py
```

This checks [the file table](survey.tsv) without audio. `peaks`
is the count after suppression, `accepted` after lag screening.
`open` means no split is needed, `test` means two lag classes are
tested. `reject_dB` is the greatest rejected grid cap or a dash
if none. The 120 kHz row gives 219 files, 35 splits and 11 and 7
rejections at 40 and 50 dB. All 42 at 96 kHz are open.

For the optional full check, put the 261 files in the manifest
in a single directory with their original basenames. They use the
same pinned address as 1387.wav with the filename replaced.

```sh
python3 -IB experiments/missing-direct/verify.py /data/wham
```

This verifies every hash, reruns the one-return screen, compares
all survey rows, and checks the exact 1217/1241 overlap. The corpus
counts describe selected files, including repeated sound. No
recording clock or cross-file identity is needed for either test.
