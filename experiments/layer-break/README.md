# T-175 · Replaying the pursuit depth forecast

[Result](../../theories/failed/layer-break.md) · [Frozen method](plan.md)
· [First commit](https://github.com/ormeilu/whales2human/commit/076fe63d4142a107871fae519dee781372d69b71)
· [#3745](https://github.com/DenisSergeevitch/whales2human/pull/3745)

## Inputs and commands

Use three files from the [T-3375 download table and chart replay](../buzz-key/README.md).
Keep them and all output outside the checkout in an existing directory D.

- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al. 2025,
  Supplementary_data.Rdata at 0a36e4c7. The 3S-2019-OPS crews and
  acoustic auditors supplied the wearer records. Link only.
- [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), Kvadsheim et al.
  2021, separate Appendix B as plots.pdf. Link only. These are
  charts of the same observations.
- [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno
  2020, Manuscript_mtab_etab.Rd, CC BY 4.0. Earlier field and audit
  teams' records enter panel assignment only.

Tested on Python 3.13.14. The [chart reader](../buzz-marks/plots.py)
checks all three SHA-256 digests and [score.py](score.py) checks the
original and both decompressed repairs. No manual matching.

~~~sh
python3 -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0 pymupdf==2.3
python3 -I experiments/buzz-marks/plots.py read "$D/plots.pdf" "$D/pages.npz"
python3 -I experiments/buzz-marks/plots.py repair "$D/pages.npz" "$D/Supplementary_data.Rdata" "$D/Manuscript_mtab_etab.Rd" "$D"
python3 -I experiments/layer-break/score.py "$D/Supplementary_data.Rdata" "$D/filled/Supplementary_data.Rdata" "$D/dropped/Supplementary_data.Rdata" > "$D/scores.txt"
python3 -I experiments/layer-break/check.py "$D/filled/Supplementary_data.Rdata" "$D/scores.txt"
~~~

The nominal listing gives one-based source positions of B at decision
and A's last cue bin, sign, outcome, displacement indicator for gaps,
three probabilities and every miss at .5. H missed 77 gaps and falsely
predicted five. C and F each missed 91 and falsely predicted one.
A constant forecast of no gap scored .16219, always gap .83781,
training prevalence .13673. Pairs have equal weight throughout.

## Who qualified?

In order of exclusion, of 8,774 potential B boundaries, 1,873 lacked
usable B history or initial depth, 4,853 lacked a last-minute B
start, 781 lacked usable A history and 653 lacked marks in both
halves as required. Of 614 decisions eight lacked target coverage,
leaving 606. No training abstentions. Forecast counts in listed B
order were 140/126, 37/22, 89/29 and 87/76. Windows overlap.
Overwriting both B targets from the cutoff with the opposite outcome
and deleting later records left all 606 signs, donor keys and forecasts
unchanged with training pairs fixed.

| Input or clock | Gaps / n | H | C | F |
| --- | ---: | ---: | ---: | ---: |
| Filled | 92/606 | .106723 | .122076 | .128012 |
| Original | 81/542 | .108331 | .125542 | .133600 |
| Drop affected dives | 80/540 | .108370 | .125666 | .133582 |
| A −15 s | 86/613 | .104170 | .116809 | .120932 |
| A +15 s | 92/611 | .104105 | .121098 | .125697 |

The repair restores 257 flags. The separate exclusion removes 487
baseline minutes. A −15 s loses 14 cases and adds 21, changing 100
signs in the 592 shared cases. A +15 s loses 16 and adds 21 with
120 signs changed among 590. These are stress tests, not clock bounds.

A same-depth shift was available in 266, 59, 116 and 162 cases.
Earlier shifts alone cover 246, 46, 106 and 123. On these 521 cases
C scores .12660, F .13227 and earlier shifts .13319. Different
times can represent different dives and prey. The comparison tests
timing conditional on final depth, without isolating an acoustic cause.

[check.py](check.py) independently selects rolling windows by binary
search, computes the contrast by signed weights and ranks training
cases by direct sums. It shares the chart repair and R reader.
Its first version kept A's last minute beyond the recording edge
(first discrepancy B row 1329). Enforcing the planned latest scheduled
minute with no backfill fixed the check. The scorer never backfilled.
All 606 forecasts then matched, with 92 gaps and 71 displacements.
Independent shifted losses were .12854424 observed vs .12786531 shifted.

## Could a smaller step work?

Post hoc, keep the same neighbours and replace .10 by any common
nonnegative step. Each forecast is linear up to clipping, then flat.
[check.py](check.py) evaluates every clipping point, zero, and each
interval's quadratic minimum with equal pair weights. Beyond the last
point all terms are constant. The minimum occurs at zero (.12207573).
This bound concerns this direction and this update family only.
