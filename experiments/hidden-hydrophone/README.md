# Predicting a change of elevation does not identify a return

[Main argument and moving counterexample](../../theories/current/second-emitter.md) · @gulldan with OpenAI Codex · 25 December 2026

A pulse hits three arms and the corner of a deep lander. The direction of a later pulse on the horizontal arms tells us something specific about the late arrival on the mast. It cannot settle whether a return or another emitter caused that arrival. A [short calculation without recordings](#replay) shows why.

## What survived

All errors below are in samples at 16 kHz (62.5 μs each). A *win* means smaller absolute prediction error for the change of mast lead against the corner. The choices are between a flat-surface prediction and unchanged direction. Neither is a whale label. The observed outcome is a timing difference, not the next action of an animal.

| Step | Contrast | Decision |
|---|---|---|
| [First plan](plan.md) · [output](vertical.txt) | Hide both mast arrivals, infer elevation from horizontal length. 4,365 assigned, 3,679 measured, none clipped. Median absolute error 0.792 vs 1.367 for zero. On 31 July 2019, 1.386 vs 0.894. Leaving out 2 November reversed the average advantage. | Failed. |
| [Modified rule](projection-plan.md) · [output](projection.txt) | Use the early mast. When the horizontal vector shrinks as predicted, forecast the mirror change. When it hardly changes, forecast zero. Abstain where these are close or neither fits. On 16 April the choice won 704/706. On the other two days combined only three measurable mirror choices, all three lost. | Failed the requirement of two qualifying days. |
| [Other dates](transfer-plan.md) · [summary](transfer.txt) · [every day](results.csv) | Freeze choices before reading the later mast measurement for scoring. Across 63 dates, 22 had ≥20 usable choices of each kind. 20 passed, including 16/18 at BLE and 4/4 at SAV. | Passed as a conditional timing prediction. |
| [Delay controls](lag-plan.md) · [summary](lag.txt) · [every day](lag.csv) | Without the formula-based screen, 9/33 days beat every delay and false-depth control by the required 0.1 sample. Only 14/33 beat the angle alone. | Failed specificity. A nearby different delay was often worse. |
| [Signed waveform](shape-plan.md) · [summary](shape.txt) · [every day](shape.csv) | A candidate return should match its own pressure-reversed pulse better than a neighbor and better than preserving the sign. No eligible day passed both comparisons. | Failed. |
| [Finite spacing](extent-plan.md) · [summary](extent.txt) · [every file](extent.csv) | Regardless of tilt, a single ideal return imposes a bound on the change of gap between channels. Only five high-coherence pairs on four dates exceeded the loose bound by over half a sample of error per delay. | Failed as a broad rejection screen. |
| [Second emitter](alternative-plan.md) · [summary](alternative.txt) · [every day](alternative.csv) | On 4,996 fitted positions the image and a submerged source differ by at most 0.002394 sample between any receivers. Both beat unchanged direction in exactly the same 4,950 cases. | Counterexample to assigning the source from this score. |

### How the cases narrow down

On the 63 dates, [selection](panel-selection.txt) went from 248,649 corner peaks to 217,445 with usable horizontal positions. Of 819,370 pairs in the time window, 219,308 shared a bearing within 5°, 129,397 had support and 47,911 remained after prohibiting reuse. Of these, 18,503 had adequate early mast measurements, positive implied range and sufficient separation of predictions. There were 5,358 mirror and 10,391 stable choices, with **32,162 abstentions**. Four files gave none. Late mast quality removed 232 mirror and 642 stable choices. Keeping those in gave 15,350/15,749 wins. Filtering an isolated early mast snippet instead of the whole file changed no selected early lead by 0.01 sample. The initial detector and filtering operate offline. This is a held measurement, not a live call forecast.

| Choice | Measurable | Won | Median error | Rival error | Elevation from late horizontal length alone |
|---|---:|---:|---:|---:|---:|
| Mirror | 5,126 | 5,080 | 0.129 | 2.000 | 0.125 |
| Stable | 9,749 | 9,494 | 0.074 | 2.169 | 0.312 |

On the 22 qualifying days, 9,951/10,118 wins against 7,895 using each day's better single model. Giving the two classes and each day equal weight yields 96.71% (95% date bootstrap 94.01–98.51%, leave-one-date range 96.55–97.74%). The genuine choices beat even the best tested class rotation on all 22. In matched local comparisons the observed change was greater for the mirror case in 1,195/1,234 across 36 days. Two failures at BLE matter. On 17 June 2019 the stable model won only 25/49, with error 1.424 vs 1.400. On 5 April 2020 it won 18/24 but reduced error by just 0.052, below 0.25.

### What alternatives explain

* **Geometry.** On all 14,875 measurable choices, the selected model won 14,574, against 9,540 for a single model across the panel, 12,426 for each day's stronger single model and 14,244 choosing by the positive square root of the late unit direction (656 choices differed). After selection, simply predicting a mirror when the horizontal vector moves more than 0.5 sample gives 14,499 wins (16 days worse, 47 equal). Using a horizontal length decrease over 0.5 gives 14,469 (21 worse, 42 equal). Only 75 and 105 choices respectively change. The delay was already used to select these cases.
* **Remove that screen.** From the 47,911 assignments, the early mast requirements leave 7,002 contractions, 1,076 expansions and 36,425 smaller changes. Respectively 6,666, 983 and 34,187 had a usable late measurement, including 22, 5 and 957 algebraic predictions with nonpositive implied range. On 33 days with ≥20 measured contractions, equal-day mean median error was 0.240 for the mirror, 1.845 for zero, **0.203 for the angle alone**, 0.308 with the file median delay, 0.383 after rotating delays and 1.042 or 0.882 with half or twice the depth. The rotation advantage stayed ≥0.134 after deleting any day. Replacing the delay with a nearby one at least 50 ms different raised error in 3,301/4,003 comparisons. On 21/22 qualifying dates this raised median error by ≥0.10 (17 August 2020 missed at 0.096). The other delay can come from another sequence. On expansions and small changes the angle alone did better on average too.
* **Exchange neighboring pulses.** In the mirror class 558 links lacked a partner. Among 2,400 two-pair comparisons, the true assignment won 1,249 against crossing the later waveforms. Inversion beat preserving sign 1,234 times. No date passed both thresholds (0/24 mirror, 0/34 stable, 15 days qualifying for both). Using absolute correlation, the true assignment beat crossing in 1,236/2,400 mirror and 2,338/3,313 stable comparisons (3,765 unmatched stable links). A four-sample search in either direction spans at least half a period at 2 kHz, which can blur the sign. Different emission directions and a rough surface can also change the waveform. Failure to identify a particular reversed pulse cannot rule out reflection.
* **Physical limit.** With the six arm measurements passing ordinary quality, 960/41,932 pairs exceeded the nominal gap bound at half a sample, 751 with the looser geometry. Requiring high coherence on every arm and no clipping left 989 pairs. The five remaining loose conflicts were all abstentions. Examples include early sample 3,079,803 on 24 April 2019 and 4,582,436 on 4 July 2020. An incorrect cycle or pulse match could cause a conflict. [Synthetic checks](identity.txt).
* **Moving alternative.** Of 5,126 measurable mirror choices, 130 had a negative early sine. For the other 4,996 we reconstruct elevation from the mast and azimuth from the horizontal vector. This need not fit the exact lengths of both horizontal leads. The [analytic example](../../theories/current/second-emitter.md) tests a whole motion trajectory separately. A free submerged source is a harder rival than another pulse from a fixed direction. No later mast measurement is used to choose between those two physical stories.

## Recordings and prior use

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, 2020, via NOAA NCEI, [10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90). NCEI access and citation terms apply. We used the four-channel 16 kHz FLACs, no external annotations for individual marks or labels. One clock per file. The [T-1060 layout and nominal depths](../adeon-listener-plan.md) are assumptions here. The mast may tilt, channel response can differ and sound speed can vary with depth. No file level fit to the return marks. No audio, individual waveforms or raw event list redistributed.

* Development uses seven [pinned inputs](../adeon-listener.sha256) from **16 April, 31 July and 2 November 2019**. The two November files also occur in [T-1857](../adeon-trains/files.csv). The four-channel test uses a different [63 UTC dates and SHA-256s](dates.csv), one file per date. [Selection from existing inventories](choose.py) excludes every T-1060 manifest date. It favors periods rich in tracks. Credit @abarsegov for the [pair inventories](../../discoveries/shared-course.md) and [recording checksums](../dive-starts/recordings.csv). Existing selection used four channels. All these dates are spent.
* The 63 overlap T-1857 on 17 dates, 12 exact files. Five dates occur in the [T-2591 comparison](../echo-image-constraint/out.txt), 28 April, 18 May, 1 June, 7 June and 17 August 2020. [T-2099](../echo-spectrum/plan.md) shares 13 dates in 2020 (26 January, 15 and 17 March, 15 April, 7, 9, 12, 16, 21 and 26 June, 3, 4 and 6 July), 11 exact files, all except 9 June and 3 July. None of the nine ADEON filenames listed in the [#2730 plan](https://github.com/crimeacs/whales2human/blob/echo-lines/experiments/echo-lines/plan.md) share a UTC date here. Group partial or uncertain matches by the whole date, all channels, tags, cuts, tracks and reannotations together. Different dates can still share animals. No population replication.
* Development choices were revised after the first test failed. Subsequent plans name the results already seen. [Frozen pilot](selection.txt) and [panel](panel-selection.txt) files carry the pre-measurement digests. The [delay](lag-plan.md), [sign](shape-plan.md) and [moving alternative](alternative-plan.md) checks are deliberate challenges on reused dates. The [finite spacing test](extent-plan.md) was designed after seeing some selection counts. [Earlier work on pulse shapes](../stereo-path-veto/README.md) used a different recording and found poor recovery of known copies.

## Replay

Use an ordinary Linux x86-64 environment with uv, curl and cmp. Reference run with CPython 3.12.13, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1 and libsndfile 1.2.2. No model weights, notebook or fitting step. First check the analytic example without audio, from repository root.

```sh
E=$PWD/experiments/hidden-hydrophone
uv run --no-project --python 3.12.13 --with numpy==2.2.6 --with scipy==1.15.3 \
  --with soundfile==0.13.1 python -IW error "$E/alternative.py"
```

Expect the first three lines of [alternative.txt](alternative.txt), including maximum 0.00133813 and minimum 52.11937753 for the moving example. For the complete run, use a **fresh private directory outside this repository**. The optional download fetches 70 archived FLACs (about 1.6 GB). Review [access terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) first. Omit `--get` with existing originals in `input/` (seven pilot files) and `panel/` (63 others). A missing or changed file fails the replay.

```sh
work=$(mktemp -d)
cd "$work"
sh "$E/replay.sh" --get
```

[Replay script](replay.sh) gives each command and checks **17 text and CSV summaries** including hashes of the three unshared intermediate files. It stops on a mismatch. Last digits of filtered values can be platform sensitive. Preserve a mismatch and investigate before comparing scores. To regenerate the 63-file manifest separately, copy [choose.py](choose.py) to a fresh sibling of this experiment under `experiments/` and run it there with Python 3.12. It pins the four earlier inventories and refuses to overwrite an existing list.

### Independent calculations

A separate Codex worker implemented the selection and measurement from the plans before reading the main implementation or results. It found the same 15,749 pulse pairs, classifications and daily counts from the FLACs. It also independently checked the lag and waveform summaries. This verifies the arithmetic, not the source assignments. [Pilot reconstruction](verify.py) starts again from the seven originals. [A second calculation of the spherical times](image_check.py) uses rationalized distances and an independent bound. Run these optional checks from the same private directory after replay.

```sh
cp "$E/dates.csv" .
check_python() {
    uv run --no-project --python 3.12.13 --with numpy==2.2.6 --with scipy==1.15.3 \
      --with soundfile==0.13.1 python -IW error "$@"
}
check_python "$E/panel_check.py" panel select
check_python "$E/panel_check.py" panel measure >independent.txt
check_python "$E/image_check.py" dates.csv features.csv held.csv
```

Compare [results.csv](results.csv) with [panel_check.py](panel_check.py) by file using the class counts, wins, median errors, best single model, class rotation median and angle-only wins. Daily zero-choice rows have no defined median. The last line of the image check starts with `Total 5126 4996 4950 4950 0`. Its tighter bound integrates the nonnegative derivative magnitude of F in [the proof](../../theories/current/second-emitter.md) from R/3 to R. The integrand is at most b²/[2(s−b)²], so the total path difference is at most b²R/[(R−3b)(R−b)], giving 0.006323 sample or less. Both calculations allow precise enough timing or a second distant receiver to distinguish the sources.
