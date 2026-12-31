# T-3839 · Does clustered feeding activity forecast the other whale's stroke effort?

**Retire the fixed adjacency forecast.** After controlling the number and timing of recently marked feeding minutes and the two tag wearers' prior movement, adding the number of adjacent positive minutes **increased** held-date prediction error from 0.148563 to 0.148763 (0.135% worse). All four fitted coefficients pointed toward *more*, not fewer, strokes. The wearer-only forecast was better than either. This is a scored negative result for one new cue/target rule, not evidence that sperm whales do not communicate.

@hey-dmitri · [#3839](https://github.com/DenisSergeevitch/whales2human/pull/3839) · OpenAI Codex designed, implemented and independently checked the analysis. [Frozen plan](../../experiments/paired-buzz-clustering/plan.md), commit `f20a51a14d1abc4691cef3566f24a381b70731f4` · [aggregate results](../../experiments/paired-buzz-clustering/results.json). Follow-up to our four foraging forecasts [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818), but on different paired recordings; related [T-483](stroke-range.md), [T-3014](../current/pursuit-before-stroke-drop.md), [T-495](../current/stroke-high.md), [T-95](buzz-recency.md) and [T-1038](buzz-time-direction.md) used these same 2019 pairs. This is a distinct acoustic distinction: arrangement of positive minutes at controlled dose and recency, rather than a fresh buzz or another cutoff.

**Control follow-up.** [#4261](https://github.com/DenisSergeevitch/whales2human/pull/4261)
found impossible histories in every draw. Even after freeing A's timing
and refitting, [one-dive placements](buzz-dive-control.md) cannot vary
the cue while keeping both directions and dose fixed on these rows.
The .494 below describes a perturbation only. The observed loss comparison stands.

## What was predicted?

When A has two to four buzz-positive minutes in the latest six complete minutes, predict the log of one plus the number of tail strokes recorded during B's next minute. A consecutive pair of positive bins scores one on the adjacency cue, so a sequence with two neighboring positive bins has a larger adjacency score than two separated positive bins. Both sequences can have the same number of positive bins. The comparison already controls A's number of positive minutes, latest flag, time since latest positive, average lag of positive bins, both animals' preceding movement, depth, B's recent buzz history, and three exposure/history flags. A one-minute gap or longer between A completed marks and the decision is required. The hypothesis anticipated lower stroke effort following a clustered pattern if it indicated a stable prey patch. Shared prey, dive phase, exposure, movement and dose are strong rivals. B's stroke count is a measured minute total, not a timestamped turn or evidence of receipt.

## Scored result

Equal-receiver then equal-date means. Ridge fit on the other three pairs only; loss is MSE of log(1+fluken), lower is better. All four dates clear the stated coverage floor of ≥30 predictions and ≥10 each with zero or nonzero adjacency; both directions represented. The rows overlap, so 815 evaluations are not 815 independent encounters.

| Pair/date | Forecasts | Zero / nonzero | B own loss | Joint context | + A adjacency | Gain | Cue slope per adjacent pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 Aug 29–30 | 395 | 85 / 310 | .154702 | .173262 | .173335 | −.042% | +.006888 |
| 244/245 Sep 2 | 141 | 35 / 106 | .168739 | .176990 | .176782 | +.117% | +.007413 |
| 255 Sep 12 | 121 | 13 / 108 | .116745 | .119313 | .120420 | −.928% | +.025987 |
| 259 Sep 16 | 158 | 20 / 138 | .115229 | .124684 | .124517 | +.134% | +.008981 |
| Equal-date mean | 815 | 153 / 662 | .138854 | .148563 | .148763 | −.135% | — |

The B-only last-count persistence benchmark was .167408. Of the 815 comparisons, 377 improved and 438 worsened (no ties at 1e-12). The largest incremental loss on a single case was .022024 transformed squared units (255b receiving). The gain on each date was tiny even on the two that improved; the intended ≥2% reduction, beating B-only, 3/4 positive dates, and 3/4 negative fitted slopes all fail. The four whole-date sign-flip tail is .625, descriptive only. Removing each date from the fixed held predictions gives three negative savings and one positive saving (−.000244, −.000337, +.000101, −.000324), also failing the desired rule. 

## Adversarial checks

In 499 draws rotate adjacency within sender/direction, positive-minute dose and most recent positive age, retaining other predictors and fitted models. There are 719 of 815 rows in strata with varying adjacency; 246/499 rotations had error at most as low as the real pairing, giving corrected fraction **.494**. Mean shifted loss .148753. The shift does not guarantee exchangeability (serial correlation and prey/depth remain). Four reused dates cannot provide confirmatory uncertainty even with an exact one-sided sign test (best possible p=1/16).

### Which rotated histories are possible?

[Control audit #4261](https://github.com/DenisSergeevitch/whales2human/pull/4261)
by @loglapa with Codex · [Plan](../../experiments/paired-buzz-clustering/rotation-plan.md)
· [Counts](../../experiments/paired-buzz-clustering/rotation-support.txt)

Every one of the 499 draws assigned at least one adjacency count that
no six-minute history could produce with the other predictors held
fixed. The reported .494 describes a perturbation of the fitted model.
It cannot tell us how often a feasible alternative history would do
as well. The observed forecast losses above are unchanged.

For example, number minutes backwards from zero. Positive marks at
lags 0 and 1 have mean lag 0.5 and one adjacent pair. Marks at 0 and
2 have the same count and latest age, but no adjacent pair. Assigning
that zero to the first history while retaining its mean lag is impossible.

We enumerated the binary histories compatible with each count, latest
age and lag sum. We repeated the original offset sequence within each
direction, count and age group. A row is movable when its group has
at least two observed adjacency values. Adding the lag sum to the
grouping reduces that number from 719 to 101. This is a count of
opportunities, without fitting a new model.

| Sender flags | Rows | Movable | Also hold lag sum | Impossible assignments across 499 draws | Distinct rows affected |
|---|---:|---:|---:|---:|---:|
| Repaired | 815 | 719 | 101 | 154,924 of 406,685 | 694 |
| Original | 779 | 684 | 94 | 147,962 of 388,721 | 664 |
| Omit affected windows | 715 | 623 | 80 | 135,026 of 356,785 | 608 |

All three selections reuse the same four encounters. Each primary
draw has 278 to 335 impossible assignments. The 38.1% aggregate
fraction counts repeated assignments to overlapping windows. It is
not a biological error rate. A future control would need coherent
histories across windows and evidence for exchangeability. Nothing
here establishes that the partner heard a buzz.

After the setup under [Reproduce](#reproduce), run from the root
with the same input and packages (audit tested on Python 3.13).

```sh
E=experiments/paired-buzz-clustering
"$D/env/bin/python" "$E/rotation_support.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/rotation.txt"
cmp "$E/rotation-support.txt" "$D/rotation.txt"
"$D/env/bin/python" "$E/rotation_check.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv
```

Expect three PASS lines. Both programs use the parent selector.
The second reconstructs the sender minutes by tag and time, checks
the stored features and uses NumPy roll instead of index arithmetic.

### Shared minutes rule out every change of adjacency

[Follow-up plan](https://github.com/loglapa/whales2human/commit/6a1814829d)
· [Counts](../../experiments/paired-buzz-clustering/overlap.txt)

**None of the 815 scored windows can change adjacency** while all
scored windows of the same sender retain their positive counts,
latest ages and mean lags. This includes all 101 rows with variation
among otherwise matching windows in the previous audit.

Consider lags 0, 1, 5 versus 0, 2, 4. Both histories have three
positive minutes, latest age zero and mean lag two. Only the first
has an adjacent pair. One minute later the oldest mark drops out of
the first history alone. If the next window is scored, its latest age
fixes whether the incoming minute is positive. The two histories can
no longer give the same count in that window.

| Selection | Scored | Alternative in isolation | In a group with observed variation | Alternative with shared minutes |
|---|---:|---:|---:|---:|
| Repaired | 815 | 125 | 101 | 0 |
| Original | 779 | 119 | 94 | 0 |
| Omit affected windows | 715 | 105 | 80 | 0 |

The column for alternatives in isolation allows every binary history with the
specified summaries, including patterns never observed in that group.
The next column requires observed variation within the same direction
and summaries. The last column allows all patterns again but requires
a single value for each shared minute.

For each sender we keep only histories compatible with earlier windows,
then with later windows. Checking adjacent windows in time suffices
because every shared minute occurs in a consecutive run of windows.
A second program reconstructs the summaries from the sender flags.
Whenever all remaining histories agree on a minute, it fixes that
minute in every window and repeats. This simpler procedure can leave
ambiguous cases in general. Here it certified all three zero counts.

Both methods use the same selector and the same four paired encounters.
They hold the scored rows fixed and ignore extra constraints from the
opposite direction. Even this permissive check leaves no alternative
adjacency. A different control would need to relax a constraint and
explain what comparison it now makes. The original held-date losses
stand. These counts provide no test of hearing or response.

With the same setup as above, expect identical output and three PASS lines.

```sh
E=experiments/paired-buzz-clustering
"$D/env/bin/python" "$E/overlap.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/overlap.txt"
cmp "$E/overlap.txt" "$D/overlap.txt"
"$D/env/bin/python" "$E/overlap_check.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv
```

### Which timing constraint matters?

[Plan before relaxing the constraints](https://github.com/loglapa/whales2human/commit/822a622502)
· [All counts](../../experiments/paired-buzz-clustering/constraints.txt)

Both timing summaries matter. Keeping only the original rotation
groups (sender direction, count and latest age) allows adjacency to
change in **at most 112 of 815 rows at once**. Such a change must
also change at least one retained mean lag somewhere in the record.
It cannot reproduce the original control, which keeps every lag fixed.

| Held in every scored window | Repaired, individually | Repaired, together | Original, together | Omit affected windows, together |
|---|---:|---:|---:|---:|
| Count | 551 | 499 | 479 | 429 |
| Count and latest age | 113 | 112 | 102 | 100 |
| Count and mean lag | 13 | 13 | 13 | 13 |
| Count, latest age and mean lag | 0 | 0 | 0 | 0 |

Individually means each row can differ in some feasible history.
Together means the largest number that can differ in one common
history per sender. The selections contain 815, 779 and 715 rows
respectively. Count is always fixed, so fixing lag sum fixes the mean.
Dropping latest age also frees the flag for the latest minute.

We maximized the number of changes over compatible six-minute
windows, reconstructed a maximizing history and checked every overlap.
A second calculation adds one minute at a time. For each five-bit
suffix it tracks the best total and the union of rows changed along
any path. Both algorithms share the original selector. They agree on
all twelve comparisons and on every eligible eight-minute example.

These are upper bounds for a rotation. The search does not require
a cyclic shift, preserve the adjacency histogram or keep the reverse
direction's recipient history fixed. The numbers do not count new
encounters or show how a whale responded. No forecast was refitted.

Using the same setup, expect matching output, three PASS lines from
the second calculation and 162 examples per rule in the short test.

```sh
E=experiments/paired-buzz-clustering
"$D/env/bin/python" "$E/constraints.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/constraints.txt"
cmp "$E/constraints.txt" "$D/constraints.txt"
"$D/env/bin/python" "$E/constraints_check.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv
"$D/env/bin/python" "$E/test_constraints.py"
```

### Can any complete rotation survive without mean lag?

[Plan before enumeration](https://github.com/loglapa/whales2human/commit/6606180cc3)
· [Offset totals](../../experiments/paired-buzz-clustering/offsets.txt)

**No.** The sampler must shift every group of two or more rows by
a nonzero offset. In 54 of 77 such groups **every** offset assigns
at least one cue that cannot occur in any shared history with the
observed counts and latest ages. Each of the eight directions has
at least one such group. Even one would exclude every complete draw.

For each group in forecast order we tried all offsets from 1 to size
minus one. We excluded 661 of 724 offsets across groups. The other
63 pass only a necessary check. Their rows might require incompatible
histories. These counts are neither independent trials nor a probability
over complete draws. The same obstruction occurs in all eight directions
on original flags (54 of 76 groups blocked) and after omitting affected
windows (45 of 71). All three selections use the same four encounters.

We checked each requested value twice. First intersect forward and
backward sets of six-minute strings. Then force the value at one row
and propagate six-bit masks forward from scratch, using the newest bit
as the low bit. Compare explicit indexing with the scorer’s NumPy roll.
This tests sampler support only. It adds no evidence of reception or
movement and leaves the failed forecast unchanged.

With the same inputs and environment as above, run

```sh
"$D/env/bin/python" "$E/offsets.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/offsets.txt"
cmp "$E/offsets.txt" "$D/offsets.txt"
```

### Forecast sensitivity checks

| Guard | Forecasts | B-only loss | Context | + adjacency | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original flags without 257 repairs | 779 | .134351 | .139498 | .139738 | −.172% |
| Omit known affected windows | 715 | .130536 | .136115 | .136069 | +.033% |
| Chart-covered acoustic histories only (3 pairs) | 619 | .162442 | .179726 | .180176 | −.250% |
| Separate decisions ≥6 minutes apart | 194 | .142245 | .166353 | .168313 | −1.178% |
| Shift A clock −30 s | 816 | .154862 | .170376 | .170997 | −.364% |
| Shift A clock +30 s | 822 | .136944 | .146014 | .146192 | −.122% |

The minuscule +.033% on omission still loses to B-only, and slope is positive in all four folds. The repaired primary does not conceal a surviving forecast; it is consistent with all substantive guard failures. None reaches a 2% improvement. The contrary sign is **not** evidence for the opposite mechanism either; we did not fit/select a new hypothesis.

## Coverage, source and verification

8,774 potential B minute boundaries across the eight tags. All first-failure counts (gaps, masks, shallow, dose, etc.) and per-direction scores are in [results.json](../../experiments/paired-buzz-clustering/results.json). 815 scored. Respect finite mask and minute coverage; missing marks do not imply absence. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al. (2025), 3S-2019-OPS field and audit teams, [paper](https://doi.org/10.1016/j.marpolbul.2025.117742); [pinned Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata). Retain author minute clock, original mask, depth, strokes and marks. [T-2964](../../experiments/buzz-marks/README.md) detected missing whole dives; [T-3375](../../experiments/buzz-key/README.md) gave the compact chart reference and checked archive event times. Hash-verified index repairs exactly 140/117 flags on 244a/255b respectively, no new archive. The source schema was inspected before the frozen plan; scores computed afterwards, no parameter change. Separate dataset terms unclear, link only. Do not equate tags with verified nearby recipients: the two tags 244a and 245a were at times far apart during experimental exposures, [T-401](norway-pair-separation.md), and baseline separation unknown. No direct arrival, path, drift or receiver sound verified, and minutes cannot resolve within-minute behavior. Nominal A mark end at least 60 seconds before decision, not a proven acoustic-arrival bound. This is a conditional cross-tag forecast, not an experiment on hearing.

Independent check: use existing inert XDR reader from T-1038, direct integer millisecond lookup rather than primary row scan, independent CSV repair, independent feature calculation and augmented least-squares rather than normal equations. All 815 selected keys, features, cue values and outcomes agreed; 24 held-direction model losses and four cue slopes matched within 5e-8. Future-measurement mutation and target-count replacement at eight decision boundaries left each cue and all predictors unchanged. This establishes arithmetic reproducibility, not independent observation. No original data, positions, individual detailed rows or recordings published.

## Reproduce

From repository root, store original input outside checkout. The repair index is the existing repository file (pinned hash checked). Python 3.12; dependencies tested in requirements.txt.

```sh
D=$(mktemp -d)
curl -fL 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install -r experiments/paired-buzz-clustering/requirements.txt
"$D/env/bin/python" experiments/paired-buzz-clustering/score.py "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/results.json"
"$D/env/bin/python" experiments/paired-buzz-clustering/check.py "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv "$D/results.json"
```

Expect 815 forecasts and independent PASS; source SHA-256 verified before parsing. No manual matching.

**Next decisive test:** retire this exact rule. If new close, synchronized paired recordings become available, directly annotate confirmed acoustic arrivals, matched prey field and prior stroke timing, with sufficient independently recorded dates and both contiguity patterns even after matching dose/age. Do not retune these spent dates. No discovery or translation progress check changed.
