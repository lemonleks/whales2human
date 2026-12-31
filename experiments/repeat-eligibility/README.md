# Replay T-368 with the same eligible minutes

[Result](../../theories/current/repeat-eligibility.md) · [Plan](plan.md)
· [Primary output](output.txt) · [Independent calculation](check.txt)
· [Post-score challenges](challenge.md) and [results](challenge.txt)

Use Python 3.12 with assertions enabled, from the repository root.
Keep downloads and generated details outside the checkout. No manual
matching, R runtime, source programs or private inputs required.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.3.5 pandas==3.1.2 rdata==1.0.0 xarray==2026.12.0 scipy==1.17.0
F="$D/Supplementary_data.Rdata"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$F"
E=experiments/repeat-eligibility
"$P" -I "$E/score.py" "$F" > "$D/output.txt"
"$P" -I "$E/check.py" "$F" > "$D/check.txt"
"$P" -I "$E/challenge.py" "$F" > "$D/challenge.txt"
diff -u "$E/output.txt" "$D/output.txt"
diff -u "$E/check.txt" "$D/check.txt"
diff -u "$E/challenge.txt" "$D/challenge.txt"
"$P" -I "$E/score.py" "$F" --details > "$D/rows.txt"
```

Expect empty diffs on the tested stack (Python 3.12.14). Compare
floating scores to 1e−9 across solvers. A and B row numbers are
original R row names. Each `row` has A tag and row, B tag and row,
lag in seconds, repeat, outcome, then the eight columns printed above
the fold. H, C and F are own, both and updated losses. G = C − F.
The next three are average gains with all offsets and fixed predictors,
permitted offsets and fixed predictors, then permitted offsets with
rebuilt predictors. D is G minus the last. Negative G identifies each
worsened forecast. A `run` gives B, first and last B rows, the cue
string and number of retained offsets. Each `reject` gives A, first
A row, left shift and affected cue indices relative to that row.

[score.py](score.py) reuses [T-368](../buzz-direction/score.py) for
history, logistic fits and loss. In each direction two adjacent A bins
can intersect only one run of moving marks. Thus checking each run
alone is sufficient to preserve the set of scored targets. Each loss
uses just five A bins. Enumerating the product of retained offsets
touching them gives the exact average without drawing sequences.
B remains fixed. The opposing direction has a separate control.

[check.py](check.py) starts from A, independently reconstructs the
minute keys, screens all candidate positions after each rotation
and solves the penalized score equations with SciPy. Both programs
use the same R decoder, annotations and correction index. Expect
identical SHA-256 over sorted ASCII `Arow,Brow` lines (LF after each)
and agreement on 392 decisions, 60 returns, each pair’s forecast
losses and rebuilt control and 46 rejected offsets. Equal-pair
G is .005157629 and D is .003232447. After the first run we skipped
subtraction on missing marks in the cutoff check to avoid a warning.
All scores stayed the same. [challenge.py](challenge.py) adds the
weighting, refit and alignment checks. The independent check also
repeats the 259b boundary test at +5.9, +6.0 and +6.1 seconds.

## Coverage and attribution

Of 8,774 potential B minutes after [repair](../buzz-marks/README.md),
1,773 lacked B history, 2,037 were shallow, 3,212 had recent B starts,
786 lacked A history and 573 lacked recent A activity. Of 393 issued,
one after a repeat fell outside the target baseline on 244a/245a,
none after a zero. No other target was missing. Inserting a start
at the forecast boundary and changing later marks left every issued
history unchanged, including the one outside the target baseline. See the
[per-fold exclusions](output.txt) for every reading. The unmodified
and dive-excluded versions have 411 and 310 scored targets.

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul J.
  Wensveen and colleagues (2025) and the 3S-2019-OPS field and audit
  teams. Minute clocks, mask, pressure, strokes and wearer buzz flags.
  Article CC BY 4.0, archive terms unclear. Link only.
* [S164F](../../SOURCES.md#s164f-double-deployments), Kvadsheim, Lam
  and the cruise team, via the prior pairing audit. [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
  by Kvadsheim and colleagues via @sergey-nechaev's chart reading
  and @Waland2's [T-3375 index](../buzz-key/reference.csv), previously
  checked against [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
  by Burslem, Miller and Isojunno. We used the index, without extracting
  charts or processing the OSF archive again. Same deployments, no
  additional animals. [Checksums and full split](plan.md#inputs-and-split).
