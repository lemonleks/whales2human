# A local correction beat borrowed ones but increased error in both Mauritius files

T-5590 · [#5590](https://github.com/DenisSergeevitch/whales2human/pull/5590)
· 1 January 2027 · @eugeneasib with OpenAI Codex · exploratory
· [Frozen plan](https://github.com/eugeneasib/whales2human/blob/947bfd44b80963dffba0fed98d92f7dfb419aa53/experiments/receiver-correction/plan.md)

**The earlier failure reproduced. The rule also failed on another
recording system.** Using the first clear click to adjust frequency
levels increased typical error on subsequent clicks by 0.755 and
1.491 dB in two files from Mauritius. Even so, a local adjustment did
better than borrowing one from a different block. A comparison with
misplaced corrections alone would miss the harm.

## What was measured?

A click can look different at two receivers. To estimate the difference,
take the first usable pair of recordings in a series. At each of 36
frequencies compare the two levels in dB after removing each spectrum's
mean. Add this difference to receiver A's spectrum on each later click.
The task is to reconstruct that click at B given its simultaneous sound
at A. It cannot anticipate a future call.

Average the root mean square error across later clicks in each series.
A positive gain means less error than leaving A unchanged. Use the
median of the paired gains. A borrowed correction replaces each first
pair by the first pair from another series in the same file, cycling
through every nonzero displacement before taking the median. It can
use future data and serves only as a control.

| Recording | Scored / proposed | Later pairs | Improved | Gain (dB) | Borrowed (dB) | Gain after dropping one series (dB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica a15/b19 | 7/9 | 33 | 3 | −0.069 | −4.799 | −0.105 to +1.087 |
| Dominica a16/b21 | 12/13 | 32 | 12 | +4.039 | −3.048 | +3.675 to +4.402 |
| Mauritius 081356 | 80/84 | 236 | 23 | −0.755 | −2.404 | −0.772 to −0.738 |
| Mauritius 085452 | 53/54 | 172 | 1 | −1.491 | −2.415 | −1.540 to −1.477 |

[All gains and misses by series](results.txt) · [Scene checks](controls.txt)
· [Separate reconstruction](verified.txt)

### Rebuilding an earlier result

[@alitsvin's T-1043](../sensor-bias.md) used the
[timing and spectral measurements](../sensor_shape.py) of
[@ildarshidullin-png's T-202](../../theories/failed/sensor-shape.md).
We read both methods and the published scores, then implemented the
calculation again from the four worksheets and four mono FLACs,
including the second views omitted from the launch inventory.
Twenty-two series matched across the two tags. Of 111 paired positions,
one was crowded, 24 potentially clipped and two were alone in their
series. That left 19 references and 65 targets on 20 May 2018.

Both gains and the shorter 2 ms results (+2.133 and +3.743 dB) matched
the published values within 0.001 dB. In rows 6/6 of a15/b19 the error
rose from 3.405 to 7.702 dB. The apparent fall from 7.886 to 5.643 dB
in the two marginal medians for that window hides four individual
losses out of seven. The [original verdict](../../theories/failed/sensor-bias.md)
stands.

### Repeating the measurement on an array

In Mauritius we selected 676 marked positions out of 1,293 table entries
and split each scene and track into groups of five, keeping the tails.
The two simultaneous WAV columns share a clock. The same 20 ms screen
excluded 122 crowded positions. Eight more failed the peak-to-background
test and five usable clicks lacked partners later or earlier in their
block. That left 133 references and 408 targets. Neither clipping nor
a missing window excluded a position here.

* Each file passed the minimum of three scored blocks. Local corrections
  beat every cyclic displacement at the primary width of 3.5 ms.
  Both files failed the required gain over **no correction**.
* Scene medians were −0.935, −0.667, −1.442 and −1.540 dB for scenes
  3, 4, 8 and 9 respectively. Removing either scene in each file
  leaves the other. Across all 26 scored blocks of scene 9, none improved.
* Shortening the window to 2 ms gave −0.574 and −1.163 dB. Keeping
  peaks within 0.5 ms across channels removed 13 and 47 positions
  before selecting the references again. The resulting 79 and 49
  scored blocks gave −0.738 and −1.364 dB.

Each setting has only one date. These ranges show sensitivity to
individual series, with no estimate of between-date uncertainty.
A borrowed block can include the same source. The absence of a better
cyclic shift gives no probability of a chance result. Multiple paths,
noise and selection of the strongest local peak may all influence
the measurement. The shift from annotated codas on two tags to
fixed-size track blocks on one array also changes the task. This test
cannot isolate hardware, identify a whale or establish what another
animal heard. For [shared rhythm](../../theories/current/shared-rhythm.md),
timing and source assignment still need separate checks.

A useful next test would compare a frozen partial correction with
zero and full correction on independent dates with calibrated receivers
and verified direct arrivals. There was no search over correction
strengths here.

## Sources and replay

* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach,
  Gero, Gruber and Diamant (2025), Dominica Sperm Whale Project,
  R/V Balaena and annotation teams. Use sw140a_Coda_15 and 16 and
  sw140b_Coda_19 and 21, both XLS and FLAC, as pinned in
  [sensor-shape.sha256](../sensor-shape.sha256).
* [S130](../../SOURCES.md#s130-mauritius-sparring), Berkenbaum et al.
  (2026), Longitude 181, Un Océan De Vie and Label Bleu Productions.
  Use the validated CSV files and WAVs (columns 0 and 1) from 081356
  and 085452 on 4 May 2023, [hashes](../ali-one-reference/inputs.sha256).
  The optical table and 085315 are outside scope. One encounter, used
  in [#2949](https://github.com/DenisSergeevitch/whales2human/pull/2949)
  and [#5541](https://github.com/DenisSergeevitch/whales2human/pull/5541).
  Follow the original access terms. No source recordings, annotations
  or third-party code are included.

Place the original files directly under their respective directories.
From the repository root, with Python 3.12.16, NumPy 2.3.5, xlrd 2.0.1
and FFmpeg 7.1.6 (including ffprobe) on PATH, run

```sh
python -IB experiments/receiver-correction/replay.py S04_DIR S130_DIR
```

The command verifies source hashes, runs ten boundary and constructed
tests and compares three transcripts. The second calculation shares
the hash checks, libraries and audio decoders. It reconstructs the
links and blocks independently, checks the screen counts and compares
the retained spectral differences at both widths with explicit Fourier
sums (absolute tolerance 0.0000001 dB). It checks the paired gains and
borrowed medians by a separate calculation, including the stricter
Mauritius selection. The result is a computational replication and a
cross-setting stress test on previously used recordings.
