# Reproducing the D2 and D3 mixture comparison

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods only

[Question and results](../../theories/current/rhythm-mixtures.md) · [Plan](plan.md) · [Implementation decisions](decisions.md) · [Calibrated floors](calibration.txt) · [Frozen candidate](selection.txt)

## Inputs and provenance

The only inputs are arrays generated here. Use CPython 3.12.7 (64-bit Windows), NumPy 2.3.5 and SciPy 1.16.3, with assertions enabled and a single BLAS thread. Keep LF line endings for byte hashes. NumPy floating-point behavior can vary between builds. Preserve the environment and compare discrete counts before interpreting a replay. No dependency on a field collection or a random seed outside the code. No sensor is presented as an animal.

[Source S4955M](../../SOURCES.md#s4955m) from @eugeneasib (2026), repository MIT terms. We copied [scenes.py, estimate.py and cross_reader.py](https://github.com/eugeneasib/whales2human/tree/9feb737ed08f992886b6dae8ea268aab53d3f7af/experiments/rhythm-delay) from [T-5118](https://github.com/DenisSergeevitch/whales2human/pull/5118). The comparison uses the variable-span reader and the second label column. The old split keys in scenes.py are unused. The five competing offsets are fixed. Jitter applies to the three internal target times only.

[panels.py](panels.py) creates each background and all its derivatives. [compare.py](compare.py) shuffles windows, runs the readers with a batch of 45 windows at a time, verifies decisions and writes a local archive per split. [d3.py](d3.py) takes only four channels and the method settings. [independent.py](independent.py) calculates D3 with a single-window complex projection and explicit assignments. [recount.py](recount.py) reconstructs the contingency tables using scalar decisions. [score.py](score.py) rebuilds them with array operations and stops at disagreement, then applies the selection rule. [audit.py](audit.py) checks all joint tables and ranks methods in exact rational arithmetic.

## Commands

Use a clean copy of this directory for each replay. Run in its root with the packages installed. All code and chosen settings are included. Keep the four local .npz archives out of the PR. The code refuses to overwrite an existing decision archive. The reference commands below use a POSIX-style shell with byte-preserving redirection. The original run used an isolated Python launcher with the package paths added explicitly.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for split in check cal dev
do
    python -B compare.py "$split" &&
    python -B recount.py "$split.npz" > "$split-independent.txt" &&
    python -B score.py "$split" &&
    python -B audit.py "$split" || exit 1
done
python -B compare.py test &&
python -B recount.py test.npz test-limits.txt > test-independent.txt &&
python -B score.py test &&
python -B audit.py test &&
python -B verify_report.py
```

Record the output from each invocation. Expect 8, 100, 120 and 400 backgrounds. Calibration must select A3.75, B4.25 and C4.25. Development must select B4.25. Keep the stated thresholds and all failures. The check split has no vote. The calibration and selection files also contain the SHA-256 digests of the code used to read and score the comparison. The additional rational-arithmetic audit works on the tables after scoring.

## Reading the files

- [Calibration](cal-counts.txt), [development](dev-counts.txt) and [evaluation](test-counts.txt) contain one row per method, regime and rhythm family. Each row represents n paired backgrounds. The first five numeric columns sum to n. Forward and reverse indicate that only that direction was correct and the other was refused. Any wrong full result takes precedence. RR to WW is the complete 3 by 3 table with forward first, R for refusal including partial, C for correct and W for wrong. One-sided issuance includes RW and WR too.
- Abstain uses 2n complete windows. The denominator for right, span_ok and the six pairwise sign error counts s12 through s34 is issued_f plus issued_r. Swaps have n opportunities in each direction and each miss column has 2n. The shared background and endpoints-only controls have n each. Under overlap, the background retains the second train. Check individual positions before interpreting the pooled omission rate.
- Lost and gained are relative to D2 on matched backgrounds in the same cell. A cell can lose some pairs and gain others. [Evaluation rates](test-rates.txt) give numerators, denominators, percentages and descriptive percentile limits, resampling whole backgrounds within level. The false column pools 10n omission windows for description only. Each of the five positions is tested separately. The repeated background and endpoint controls are counted once per regime.
- The [evaluation partials](test-partials.txt) file separates partial readings of complete targets and omitted targets. A correct slot refers only to the omitted position. Unique counts infinite margins when no second distinct fit remained. The margin measures separation in the finite hypothesis set. It has no probability interpretation. The generated `*-failures.txt` lists every missed limit and `*-rank.txt` the criterion values. The test summary includes both minima, their difference and the two percentile limits.

[verify_report.py](verify_report.py) is an additional post-scoring check of the manuscript totals and descriptive breakdowns. It uses all ordered gap comparisons, counts the missing slots on complete P5 trains, checks uniqueness of every reported peak assignment and literally removes each background for the sensitivity range. We also tallied D2 separately before comparing methods. A fresh replay can omit the two optional local control tables. All the control counts are present in test-counts.txt and test-rates.txt.

## Moving only competing pulse 4

[Follow-up plan](shift-plan.md) · [Code](shift.py) · [Independent assembly and recount](shift_audit.py) · [Results](../../theories/current/rhythm-mixtures.md#moving-only-competing-pulse-4)

Use the same environment and the same frozen files as above. The additional diagnostic needs no previous decision archive. In a clean copy run

```sh
python -B shift.py check &&
python -B shift.py dev &&
python -B shift.py score &&
python -B shift_details.py
```

These commands create local shift-check.npz and shift-dev.npz. The program stops on an existing archive, an implementation discrepancy, a change in frozen files or a disagreement between the two tallies. The first run uses eight backgrounds and 1,200 windows. The second uses 512 separate backgrounds and 76,800 windows. Keep the archives local.

- [Counts](shift-counts.txt) use the same definitions as the parent with n = 512. Shift is in samples. Lost and gained compare each method to itself at zero shift. The shared negatives have one opportunity per background per shift. The partial_f and partial_r columns include all partial readings on complete inputs. The suffix 4 restricts them to responses marking position 4 absent. The letters refer to the input direction. A partial response does not give a full order label. The near_f4 column counts forward slot-4 flags with an assigned competing peak within four samples of the true target time. The flags under A have no assigned competitor by construction.
- [Rates](shift-rates.txt) give per-cell counts and pointwise 95% resampling limits. The false column pools all five omissions for description only. [Paired effects](shift-effects.txt) use percentage points. For B4.25 or A4.25 take the specified shift minus zero within reader. B-A is B minus A at the same shift. Only reduction_f4 reverses these signs, so positive means fewer forward fourth-slot flags. The two levels and the range from removing one entire background are shown separately.
- A4.25 omits the entire competitor stage, including its ambiguity veto. It is an ablation of B at the same floor. The earlier calibrated A3.75 result is unchanged. The diagnostic uses generated signals only with the same S4955M credit and terms.

### Verification and implementation note

During the first scoring attempt the parent ranking helper indexed 24 cells when the diagnostic passed only two. It stopped before printing a result. We switched the reporting step to the existing per-cell rational check in [audit.py](audit.py), added that file to the code digests, and reran the same commands with unchanged settings, keys and rules. The two archives agreed byte for byte on all arrays of labels, times, missing slots, competing assignments and reference times for the check and development splits. Only version metadata differed. We reproduced the indexing fault separately and compared the 20 cell verdicts plus four boundary cases against the 24-cell helper. This replay contributes no additional backgrounds.

A second implementation rebuilt 2,400 waveforms in the planned assembly check. The single-window reader agreed on 2,400 implementation and 4,096 development decisions across the two methods, including accepted margins within 1e-8. Both counters agreed on all 20 cells. Independent direct resampling, manual linear interpolation and explicit deletion of each background agreed with the weight-matrix calculation for all 21 primary summary values. These computational cross-checks use the same synthetic population.

Expect reductions of 18.359375 points in forward slot-4 flags, a pair gain of 17.1875 points and a rise of 0.09765625 points in fourth-omission completions for B at +64 versus zero. [shift_details.py](shift_details.py) adds two exploratory checks after scoring. Expected counts include 468 forward false completions at −16, of which 465 are close to the displaced center, and 105 coincident peak assignments at +64.

## Testing the assumed clock on the same input

[Plan](template-plan.md) · [Reader wrapper and scoring](template.py) · [Independent check](template_audit.py) · [Results](../../theories/current/rhythm-mixtures.md#testing-the-assumed-clock-on-the-same-input)

Use the original Python environment above. All scripts and both selection files in this directory are required. No decision archive from a previous experiment is needed.

```sh
python -B template.py check &&
python -B template.py dev &&
python -B template.py score
```

The check uses eight backgrounds. Development uses 400 different ones. B4.25 reads 90 shuffled windows per background under each of three fixed competing clocks. The template is never chosen in response to a window. The script restores the competing template on each call and checks that every input peak array is unchanged. The archives template-check.npz and template-dev.npz stay local. The first implementation check caught an inherited 150-window permutation before any reader was scored. The wrapper now generates a 90-window permutation from the prespecified stream and verifies each index appears once.

- [Counts](template-counts.txt) use the parent definitions. Actual and template are the physical and assumed shifts of the fourth competing center, in samples. Lost and gained compare with template zero within each physical shift. The miss4_f and miss4_r columns split false full reports on fourth omissions by direction. Each has 400 opportunities per row. The shared background and edge controls have 400 each per combination of actual and assumed timing.
- [Rates](template-rates.txt) give descriptive percentages and 95% pointwise intervals. [Effects](template-effects.txt) compare each template with zero at the same actual shift, in percentage points. Positive reduction_miss4 and reduction_partial_f4 mean fewer errors. All other differences use the test template minus template zero. The low and high columns separate target levels. The last two columns give the range across single-background deletions.
- The independent reader enumerates the competing sets by onset, then fits the remaining peaks. It also checks the assigned competing times when a complete or partial result is returned. The separate scalar tally uses the full joint outcomes. The second interval calculation resamples by direct indexing, interpolates the sorted effects and deletes each background explicitly.

On this run both implementations agreed on all 2,160 implementation decisions and the planned subset of 4,800 out of 108,000 development decisions. Independent assembly verified 1,440 windows. Vector and scalar counts agreed in 18 cells and both interval implementations agreed on all 42 summary values. A separate recount of the saved arrays confirmed all 126 rates and 126 effect estimates. There was no peak reuse among 50,462 complete and partial assignments. These are computational checks on generated mixtures.

Expect a P5 fourth-omission error reduction of 44.875 points and a pair loss of 49.25 points at −16. At +64 expect a gain of 42 points in pairs. A matched setting is a diagnostic comparison. No setting is selected for deployment.

## Checking the shared choice bound

[Plan](bound-plan.md) · [Sorting calculation](bound.py) · [Dynamic programming check](bound_audit.py) · [Results](../../theories/current/rhythm-mixtures.md#can-a-different-template-choice-rescue-the-failed-cells)

After reproducing the template timing experiment, run `python -B bound.py` in this directory. The only required outcome inputs are the local synthetic template-dev.npz and the corresponding [template-counts.txt](template-counts.txt). No windows are re-read by the signal algorithm. The script checks the archived code versions and reconstructs pair successes and fourth-omission errors for each setting. A second implementation recomputes all six gap relations per form and extends a dynamic program with one action per group. Exhaustive checks on two small examples and agreement at every budget are required before writing [bound-counts.txt](bound-counts.txt).

The cost columns are counts of groups by minimum false reports required to secure a pair. Impossible counts groups where none of the settings gives a correct pair. The max columns give correct pairs under the specified total error budget across 800 omissions. The two level columns use up to eight errors per 400 omissions in each level. The last three columns give percentages at budget 16 and two descriptive resampling limits. Expect 119, 153 and 364 P5 successes at shifts −16, 0 and +64, respectively. Sorting and dynamic programming agreed on all 4,806 maxima. A separate direct-index resampling check confirmed all 12 interval endpoints. This post hoc analysis reuses generated S4955M decisions and adds no evaluation data.
