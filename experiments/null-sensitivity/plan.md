# Plan · Which "no" results about a listener's next move are informative?

Status: design only, fixed 24 December 2026 against upstream `main` at `673391f17`. Nothing planted has been scored. Exploratory audit on spent dates. It moves no progress check and changes no page's verdict.

## 1. Question

Ten published tests asked whether a sound of whale A predicts what a different tagged whale B does next (tilt, roll, turn, depth change, movement burst, feeding). All said no. None says what size of response it could have seen.

For each test we ask two separate questions, with lines fixed here:

- **Power.** If a stated share of listeners really made a stated move after the cue, how often would the test's own rule have passed? Line: 80%.
- **Compatibility.** Is the published statistic one that such a world would produce? Line: 5% of planted worlds at or below the published value.

Rival readings a test can end with: *the data speak against a response of ordinary size* versus *the test could not have seen one*.

## 2. Closest results and shared encounters

| Result | What it covered | What it leaves |
| --- | --- | --- |
| T-891 `theories/current/injected-response.md` | #13 turn, #18 activity, T-874 on the seven Dominica development tags. Response in every cue, 200 draws | Other outcomes; partial response; a base with the link broken |
| T-1667 `listener-map.md`, T-1791 `restart-dose.md` | Nine cues × five moves on six Dominica dates, with sensitivity | Uses its own forecast, not the older programs |
| T-1278 `listener-power.md`, T-2103 `reply-power.md` | Vocal outcomes | Movement outcomes |
| T-2289 `pooled-course-power.md` | ADEON course test | Tag data |
| T-1467 `fair-chance.md` | Paper audit of 60 pages | No program was run |
| T-2061 `towards-buzz.md` | States its own power (4 m pull found in 78%) on Norway 2019 and others | Minute-table tests T-163 and T-95 state none |

Shared encounters (all spent; see `tools/encounter-register.md`):

- Dominica, S01/S19A cues with S06 motion: 2014-04-16 (106), 04-24 (114), 04-29 (119), 2015-03-02 (061), 03-19 (078), 03-26 (085), 03-31 (090), 04-01 (091), 04-10 (100), 2016-04-12 (103). The same tags as T-891 and T-1667. 2 March 2015 dominates (165 of 337 roll windows).
- Norway 2019, S160W: 29 Aug (241a/b), 1–2 Sep (244a/245a), 12 Sep (255b/c), 16 Sep (259a/b). The same pairs as T-2061, T-1655, T-1643.

The observation that separates the two readings: the pass rate of the unedited rule, and the place of the published statistic, in worlds where the cue–listener link is first broken and a known response is then planted.

## 3. Selection rule (applied before any power was computed)

A test is in if all hold:

- **R1 outcome.** The scored outcome is a movement or feeding state of a whale other than the sound's maker, measured on that whale's own tag.
- **R2 cue.** The tested cue is a sound of another whale: a coda's presence, tempo, shape or vowel, a click rhythm, or a feeding buzz. A cue that is the other whale's *movement* is out.
- **R3 rule.** A plan file in the repository fixes a decision rule and the page reports a score under it.
- **R4 no stated size.** Neither page, plan, replay section nor program output gives a pass rate at a stated effect size, a smallest detectable size or an excluded size. A unit test that recovers an injected value is not a stated size.
- **R5 runs here.** The program is on `main`, and every input downloads from an allowed host at the pinned SHA-256.
- **R6 one per cell.** One test per outcome variable × cue kind × collection. Among several, the lowest PR number. The others are reserves, used in PR order only if the chosen one fails gate G1.
- **R7 plantable.** A response can be added to raw records. A test fails this if nearly all cue cases already show the outcome.

How the universe was listed: `work/inventory.py` scans all 2,086 theory pages for listener words, movement words and size words; `work/readme_sections.py` does the same for the 1,840 replay sections. 212 pages have ≥5 listener words and ≥8 movement words. About 45 were read by hand. The machine lists (`inventory.csv`, `readme_sections.csv`) are in the work folder. Package P0 has a second reader apply R1–R5 to the 212 and report anything missed. Additions are listed, not scored in this round.

What I had seen before selecting: the published results, T-891's results, and one unplanted shifted run of `roll.py` (section 12).

### Selected (10)

Published numbers in bold were reproduced exactly here (section 12). Rule quotes are verbatim.

| # | Page · PR | Program (SHA-256 prefix) | Sources · dates | Published | Decision rule |
| --- | --- | --- | --- | --- | --- |
| A1 | `failed/recipient-pitch.md` · #30 | `recipient_pitch.py` (4486f2b0) | S01, S06 · March 2015: 2, 19, 26, 31 | **42 events; MAE 5.810903 / 6.385559 / 6.146825°; 1,788/3,600 shifts** | `recipient-pitch-plan.md:54–59` "Require ≥4 scored dates, ≥10 events per tempo and ≥3 dates with both, else inconclusive. Retire this forecast on this sample if improvement is below 0.25° or a fitted fast slope is nonpositive. … For a candidate also require positive gain after deleting each date and refitting, and chance tail ≤0.05 against 999 within-tag, within-fixed-120 s-bin circular shifts of the fast bit" |
| A2 | `failed/recipient-roll.md` · #31 | `roll.py` (406d914c) | S01, S06 · 2014-04-29, 2015-03-02, 19, 26, 31 | **161 events in 337 windows; Brier 0.26790422 → 0.27296312; 813/999** | `roll-plan.md:14` "Require ≥3 dates with both tempos, ≥20 windows per tempo overall and ≥10 events, otherwise inconclusive. With support, retire this forecast if gain <0.01 or any fitted slow coefficient is nonpositive. Candidate only if gain stays positive refitting without each date, and fewer than 5% of 999 cyclic shifts (add one to numerator and denominator, NumPy seed 0) equal or exceed it." |
| A3 | `failed/turn-window.md` · #454 | `turn_window.py --april` (4ee1ea09) | S19A, S06 · 2014-04-29, 2015-03-19, 03-31, 04-01 | **Four dates equally: B gain −.060988, A gain .031089, role contrast −.092077** | `turn-window-plan.md:76–82` "Require 20 pairs on three dates with April 2015 contributing and at least five cases on it. Otherwise inconclusive. With support retire the prediction if either B gain or primary role contrast is nonpositive on average or on April 1. Candidate for further testing only if both are positive for every date omission, both centered comparisons above are positive and the result survives the challenges below." |
| A4 | `failed/level-pitch.md` · #618 | `level_pitch.py` (427ecf65) | S01, S19A, S06 · 2014-04-29, 2015-03-19, 03-31; 04-01 with `--spent` | **MAE 6.195 → 6.401°** (6.19466088 → 6.40080461); spent date 2.847 → 4.808° | `level-pitch-plan.md:35–40` "Require ≥10 updates across ≥2 dates or inconclusive. Retire for nonpositive saving against history or loss on ≥2 dates. Otherwise require ≥0.1° saved, beating both rivals, pre-cue saving and the 95th percentile of all circular cue rotations within caller tag, positive without prior flattening and on spent April 1 scored separately, else inconclusive." |
| A5 | `failed/delayed-motion.md` · #391 | `delayed_motion.py` (c9dbeb89) | S01, S19A, S06 · test tags 114b, 061b, 085a, 103a | **524 test triples; Brier .190034 → .210804** (margin −0.020770) | `delayed-motion-plan.md:83–89` "At ≥3 test dates with ≥10 triples each and ≥15 triples with unequal outcomes overall, retire the specific rule if the gain is nonpositive or no better than either displaced gain. Otherwise require ≥.001 gain, positive on at least three dates, positive margin over zero and both shifts on every date deletion, and a one-sided rotation tail ≤.05 for a candidate." |
| A6 | `failed/vowel-move.md` · #244 | `vowel_move.py` (255c0245) | S19A, S58B, S01 (dates), S06 · 2014-04-29, 2015-03-19, 03-31, 04-01 | **206 retained; saving −0.020231 m², 2/4 dates, p = 0.368** | `vowel-move-plan.md:113–116` "**Supported** only if the primary date-mean saving > 0, positive on ≥ 3 of 4 dates, shuffle p ≤ 0.05, the future placebo saving is smaller than the observed saving, and the saving stays > 0 after dropping the dominant date and refitting." |
| A7 | `failed/pitch-neighbour.md` · #2536 | `pitch_neighbour.py` (716763ed) | S429C, S06 · 2015-03-02, 03-19, 03-31, 04-01, 04-10 | **745 cases; losses 41.642357 42.779387 42.547097 43.437659 42.99031** | `pitch-neighbour-plan.md:40` "Require ≥20 scored decisions in each of four groups in each full run. Otherwise inconclusive. With enough data require the own-body correlation positive in ≥3 nominal groups and the fitted cue slope positive in ≥3 nominal test folds. Require ≥1% lower overall loss than **each** main baseline, lower loss than both controls and a gain over context in ≥3 groups at nominal time. Require lower overall loss than context after every deletion, under each alternative clock and on common keys under all three settings … Failure of any condition with sufficient support retires this prediction." |
| A8 | `failed/depth-order.md` · no PR number on the page | `depth_order.py` (c0373011) | S01, S19A, S06 · seven development tags; 103a with `--transfer` | **349 cases; MSE 0.15410162 → 0.15458470 m²; 269/999**; 103a 0.21796528 → 0.22921920 | `depth-order-plan.md:59–64` "Need ≥5 development wearer groups with ≥5 cases and ≥10 cases on 103a, with q SD ≥0.02 in each qualifying group and on 103a. With support, a nonpositive MSE gain on either panel or a nonpositive full training q slope fails the proposed rule. A candidate needs ≥2% reduction in each panel (a design choice), beating persistence on both and passing the guards below." |
| B1 | `failed/buzz-depth-target.md` · #163 | `buzz_layer.py` (7d20f5c7) | S160W · four 2019 pairs | **1,737 forecasts, 778 buzz minutes; MSE H 1286.462786, C 1323.685817, F 1328.552055; saving −4.866237; tail .565** | `buzz-layer-plan.md:75–81` "Need ≥3 experiments with both directions, ≥60 cases and ≥10 in each acoustic class per experiment. Below this, inconclusive. With support, retire if equal-experiment saving over C is ≤0 or ≥2 supported experiments lose. Candidate only for ≥1% lower MSE than C, positive in every supported experiment and all guards, beating H, persistence, reverse and unconditional, rotation tail ≤.05." |
| B2 | `failed/delayed-buzz.md` · T-95, #160 | `delayed_buzz.py --transfer` (2502236c) | S160W · four 2019 pairs, trained on other tags | **3,499 training minutes, 1,090 positives; 3,644 transfers; Brier .12344544 → .12338420; tail .676** | `delayed-buzz-plan.md:80–86` "A candidate needs ≥3 supported groups, ≥.00015 equal-group saving over C, positive in every supported group and under both subset checks, beating history, opposite and recent, incremental gain over expected-A context and rotation tail ≤.05. If overall saving is nonpositive or two supported groups lose, retire this delayed update. Otherwise inconclusive if any required guard fails." |

Reserve: `buzz_coherent_shifts.py` (#1366, same cell as B1; ran here: RMSE 36.998080446 → 37.072676338, 188/200).

### Considered and left out

| Test | Why out |
| --- | --- |
| #13 recipient-turn, #18 acceleration, T-874 | Done in T-891 |
| F05 fast-listener | Done in `listener-sensitivity.md`; 0/9 against 2/28 |
| T-551 turn-timing | R4: its output prints "independent pairs p=0.60 chance of score <= 50% 0.225151". Ran here (27.1%) |
| `long-return.md` | R7: 8 of 9 fast cues already end in a long stay. Ran here (Brier .040816 → .020397) |
| T-49 recipient-depth-trend (#1694) | R2: the cue is the sender's movement. Ran here (.322412049 → .332287538) |
| #1038 buzz-time-direction, #1296 buzz-issue-gates | R6: same cell as B1, higher PR |
| young-depth #238, young-tilt #287, three-click-pitch #336, alignment #90, recipient-side #612 | R6: same cell as A1 or F05, or subgroup of it |
| acceleration-lull | R4 (plan has "Artifact and power checks"); same cell as A5 |
| one-minute-departure, T-1398 stop-or-turn-back, T-514 surface-chorus | R3: sample fell short of the plan; pages say so |
| layer-stay, buzz-recipient-gate, buzz-direction family, T-956 tempo-return | R5: need S148M on `pure.st-andrews.ac.uk`, not an allowed host |
| shared-foraging (T-95, 2005) | R5: S23 on Dryad |
| partner-fluke, buzz-braking, buzz-grid | R5: S04 on Google Drive; figure-read marks |
| companion-gain, sea-floor, far-drift, up-together | R5: S-GOC on Movebank. R2 for most |
| towards-buzz, down-again, buzz-next-move, companion-wait, companion-stop, companion-depth, stay-for-food, company-below, silence-or-schedule, heard-codas-next-move, listener-map | R4: page or `--plan` output states planted pass rates |
| recipient-pace, two-listeners, recipient-latency, recipient-clock | R1: outcome is a voice |
| gulf-ascent, gulf-turn, trio-choice, measured-companion | R5: read from figures |

## 4. Harness: original programs, unedited

1. Verify each program's SHA-256 against the table and each input against `SOURCES.md`.
2. Run each program in-process with `runpy.run_path(program, run_name="__main__")`, `sys.argv` set to the documented command, stdout captured.
3. Planted data enter only through wrapped readers, installed before the program is loaded: `scipy.io.loadmat` for S06, the `rdata`/`pyreadr` reader for S160W, and the click-table and CSV readers where a cue clock must move. The files on disk stay original, so every program's own checksum test still passes. No program line is changed.
4. Decision rules are coded once from the quotes above, in a separate file, and applied to the printed numbers. Unit-test them on the real output: each must return the page's verdict.

Known obstacles:

- `recipient_pitch.py` stops on `main` with "Expected the launch dialogue CSV and 12 sensor files", because `experiments/inputs.sha256` now lists 27 S06 files. Run it from `git worktree add <dir> e058ae1f2`, where the program is byte-identical and the manifest has 12.
- `buzz_coherent_shifts.py` imports a sibling module and fails under `-I`; it also needs `--details` and `--decoys`.
- Replay commands that name `data.mendeley.com` are replaced by `https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/<id>/file_downloaded` with ids from the version 2 catalogue.
- `clall.txt`: `https://dl.dropboxusercontent.com/scl/fi/eihokxcimaz15y83c4v37/clall.txt?rlkey=…&dl=1` (the key is in the supplement `.Rmd`).
- Set `OPENBLAS_NUM_THREADS=1`. Run python with `-I`. Never unpickle.

## 5. Bases

- **B0, link broken (primary).** Before planting, one side of the cue–listener link is displaced as a whole record, one draw per date and world.
  - A1, A2, A4, A5, A6, A8: all S06 traces of the date move by Δ seconds against the annotations, |Δ| uniform on [60, 300], random sign.
  - A3: the trace of the second tag of each pair moves by the same kind of Δ.
  - A7: caller A's click times and trace move together against B.
  - B1, B2: the rows of the second tag of each pair move by a whole number of minutes, |Δ| uniform on 10 to 40.
  - Displace only inside the on-animal span (`experiments/behaviour-labels/deployments.csv`, and the program's own release cut). Samples pushed outside become missing.
- **B1, real alignment (secondary).** Plant on the data as they are. This assumes the real data hold no response. It is read only if the check below passes.
- **Is the real alignment ordinary?** Place the published statistic in the B0 distribution at dose 0. Outside the central 95%: flag "base differs" and do not read B1.

B0 keeps each whale's own behaviour, slow shared states over minutes and the annotation's rhythm. It removes anything B does within a minute of a particular sound. It also removes the link between a wearer's own calls and its own movement, which weakens the history forecast equally for both models.

## 6. Planting

Common to all tests:

- **Whom the whale answers.** Every annotated cue of the tested class on the listener's tag that is not credited to the wearer, whether or not the program later selects it. S01 label 0 is included as a possible other whale; count such cues.
- **Bouts.** Cues whose first clicks arrive within 10 s of the previous cue form one bout. A bout gets one response, keyed to its first cue of the class. This is the independent unit.
- **Share.** Each bout responds with probability q ∈ {0.2, 0.5, 1}. Secondary run at the deciding cells: q varies by date, Beta with mean q and concentration 2.
- **Latency.** Uniform within the stated window, drawn per response.
- **Shape.** Raised-cosine onset `r(u) = (1 − cos πu)/2`.
- **Size.** m × S with m ∈ {0.5, 1, 2, 4}. S is the ordinary size of the scored outcome, measured before any planting from 200 B0 worlds at dose 0, by the rule in the table.
- **Posture and depth agree.** A vertical speed change Δw (m/s, downward) and a tilt change go together: `sin θ' = clip(sin θ − Δw/v)`, v = 1.0 m/s, `Δp = ∫Δw dt`. Cap |Δw| at 1.5 m/s, keep p ≥ 0, count caps.
- **Not planted:** on S06 off-animal time; in minutes outside the program's control mask on sonar days (`experiments/sonar-recheck/exposed.txt` lists 241a, 241b, 245a, 255b); on 2014 tags 106b, 114b, 119b for heading (`discoveries/compass-repair.md`).
- **Seeds.** `numpy.random.default_rng([20261224, test, cell, draw])`. Double precision.

| # | Raw variable | Which cues | Latency after | Planted move | S |
| --- | --- | --- | --- | --- | --- |
| A1 | `pitch`, `p` | Fast openings (five clicks < 0.5 s) | first arrival, 0.5–2.5 s | Nose down by m·S over 2 s, held to 10 s, back by 20 s; depth offset decays over the next 60 s | Median \|5 s pitch change\| |
| A2 | `roll` | Slow openings (≥ 0.5 s) | fifth arrival, 0–2 s | Roll by m·S, random side, over 2 s, held to 10 s, back by 20 s | Median \|5 s roll change\|; also event base rate |
| A3 | `head`, `pitch`, `roll` | Any coda not the wearer's | onset, 0–2 s | Steadying for 4 s: deviations from the start value shrink by f ∈ {0.1, 0.25, 0.5, 0.9}; the offset then decays over 30 s. Unwrap angles first | Median absolute deviation of log(1 + rate) |
| A4 | `pitch`, `p` | Three clicks with second gap shorter | first arrival, 0.5–2.5 s | \|pitch\| shrinks by f ∈ {0.1, 0.25, 0.5, 1} over 2 s, held to 8 s, back by 14 s | Median absolute deviation of \|pitch\| |
| A5 | `A` | End of any coda not the wearer's | last click, 4.0–5.5 s | 1 s burst: alternating-sign pulse on a random axis, peak sample-to-sample change m × the tag's 95th percentile | Spike base rate in the 4–6 s window |
| A6 | `p`, `pitch` | Codas labelled *a* | last click, 0.5–3 s | Descend an extra m·S over 10 s, hold 30 s, back over 60 s | Median \|10 s depth change\| |
| A7 | `Aw`, `p` | Each 40 s decision, scaled by A's standardised cosine coefficient z | decision + 2–6 s | Nose down by m·S·z over 2 s, held to t + 8 s, back by t + 24 s | Median \|outcome\| |
| A8 | `p`, `pitch` | Openings whose second half is quicker | onset + 1.5 s, 0–2 s | Descend an extra m·S over 5 s, hold 10 s, back over 30 s | Median \|5 s depth change\| |
| B1 | `depth_first` | A's buzz minutes while B is deeper than 100 m | start in the first or second minute after, equal odds | Move m·S toward A's buzz depth within one minute, keep 5 min, give back over 5 min | Median \|next-minute depth change\| |
| B2 | `BUZZ_pres` | A's buzz minutes | 10, 11 or 12 min, equal odds | B's minute becomes a buzz minute with extra probability r ∈ {.02, .05, .10, .20, .40}, only while B is deeper than 100 m. No share dimension | Buzz-minute base rate |

A3, A4 and B2 use the fractions shown in place of m. The step each rule itself assumes is on the grid where one exists: 10% (A3, A4), 5 m (B1, add as an extra row), +5 points (A5, read off the realised rate).

**Natural units, by simulation.** For every cell, report from the same draws: the mean planted-minus-unplanted scored target over all cue cases the program scored, responders or not, in the outcome's unit and as a ratio R to S. Report the sentence a newcomer can read, for example "one listener in five tilts 6° nose-down within 2.5 s of a fast opening; across all fast openings that is +1.1°". Never multiply q by δ.

## 7. Gates before any planted score

- **G1.** Each program reproduces its bold number at dose 0 with no displacement, in-process, to every printed digit.
- **G2.** The rule code returns the page's verdict on the real output.
- **G3.** Mechanics: at q = 1 and 8 × S on B1 the realised change in the scored target is at least half the planted size. Otherwise the plant does not reach the target and the cell definitions are wrong. This is a test of the plant, not a result.
- **G4.** False alarms: at dose 0 on B0 the full rule passes in at most 6.0% of 2,000 worlds.
- **G5.** Support: at dose 0 on B0, the rule's sample requirements are met in at least 80% of worlds. If not, the base starves the test; use displacements of 60–120 s once, and report it.

A test that fails G1 is replaced by its reserve or dropped. A test that fails G3, G4 or G5 is reported as not assessable.

## 8. Scoring

Per cell: 2,000 worlds on B0; 500 where one run takes more than 5 s (A3, A7). On B1: 500 worlds for the q = 1 row. Per world record:

- **PASS**: every part of the quoted rule that the standard run prints is met. List parts that need inputs we lack; PASS is then an upper bound.
- **SURVIVE**: sample requirements met and not retired.
- the primary statistic (the gain or saving the page leads with).

Quote: PASS and SURVIVE rates with Wilson 95% intervals; the share of worlds with statistic ≤ the published one, never reported below 1/(worlds + 1); realised change and R; counts of cells with no scored cue cases; each rate again with the dominant date left unplanted. The dominant date is the one with the most scored cases in the real output, fixed in P0 (2 March 2015 for A2, A5 and A8; 29 August 2019 for B1).

## 9. Verdicts

Cells are ordered by R. **D80** is the lowest R with PASS ≥ 80% on B0. **D5** is the lowest R with compatibility ≤ 5% on B0.

| Axis | Label | Threshold |
| --- | --- | --- |
| Power | Could notice an ordinary move | D80 ≤ 1 |
| | Only a large move | D80 > 1 |
| | Rule could never pass | PASS < 80% in every cell; "never" if the highest is ≤ 5% |
| Compatibility | Informative no | D5 ≤ 1 and base not flagged |
| | Limited no | D5 > 1 |
| | Open | No cell at ≤ 5% |
| Either | Not assessable | A gate failed |

Also give, for each test, the lowest share q at which a move of 1 × S reaches each line.

Study reading: **mostly informative** if at least 7 of 10 are "Informative no"; **mostly uninformative** if at least 7 are "Open" or "Limited no"; otherwise **mixed**.

## 10. What would make this study fail

- Fewer than 7 tests pass all gates.
- G4 fails for more than 2 tests.
- The independent check differs by more than 10 points in any pass rate, or by more than 20% in any realised change, or in any verdict.
- D80 and D5 change label when the displacement range is halved, in more than 2 tests.

Then report the failure and the cause, and no table of verdicts.

## 11. Independent check

A fresh worker, a different model family if one is at hand, gets this plan and no code. For A2, A6 and B1 (lowest PR in each block) it writes its own planting and rule code and runs 300 worlds at dose 0 and at the two cells either side of D80 and D5. It also checks 20 planted records per test for physical sense: pitch within ±90°, no depth above the surface, no step larger than the largest in the original record.

## 12. Limits

- Planted responses are prompt, of one shape and equal across whales. Late, rare, graded or whale-specific responses are harder to see. The date-varying share addresses only part of this.
- B0 displaces by one to five minutes. A response that lasts longer survives into the base and is counted as absent.
- Flipper strokes, speed and sound are not changed with the planted move. v = 1.0 m/s is a round value.
- A3 leans on headings; 119b has a wrong sensor axis. Report A3 with and without the 2014-04-29 pair.
- A7's response is planted on the program's 40 s grid, which favours the test.
- All dates are spent. Pass rates describe these records, not other whales.
- S01 and S19A are partial annotations. An unannotated coda gets no planted response.

What was run for this plan: the ten selected programs, the reserve and three excluded ones, once each on the real data; and a three-mode trial of the reader wrapper on `roll.py` (real data three times; one fixed 120 s displacement with nothing planted, gain −0.01002335, tail 833/999; one perturbation tied to no cue). No cue-linked plant was scored.

## 13. Work packages

Core-hours assume 13 cells (B2: 6) and the timings measured here on one core.

| Package | Content | Seconds per run | Core-hours | Wall time on 4 cores |
| --- | --- | ---: | ---: | ---: |
| P0 | Downloads, checksums, G1 and G2 for all ten, wrappers, rule code, S, second reading of the 212 pages. Commit this plan and the constants before P1 starts | | 3 | 3 h with reading |
| P1 | A1, A4 | 1.9; 1.3 + 0.6 | 14 + 14 | 8 h |
| P2 | A2, A3 (500 worlds) | 3.3; 6.4 | 24 + 12 | 10 h |
| P3 | A6, A8 | 2.0; 2.1 + 1.9 | 15 + 29 | 12 h |
| P4 | A5, A7 (500 worlds) | 3.0; 13.3 | 22 + 24 | 12 h |
| P5 | B1, B2, reserve if needed | 2.2; 1.4 | 16 + 5 | 6 h |
| P6 | Independent check | | 6 | 3 h |
| P7 | Tables, page, the three records; publication is the owner's decision | | | 2 h |

P1 to P6 run in parallel after P0. Each worker writes results to a per-world CSV so that a stopped run resumes.

## 14. Amendments before any planted score (24 December, same day)

These replace the matching parts above. No planted world had been scored.

1. **Grid.** q = 1 with m = 0.5, 1, 2, 4; q = 0.5 and q = 0.2 with m = 1 and 2. With dose 0 this is nine cells. A3 and A4 use f = 0.1, 0.25, 0.5, 0.9 at q = 1, and 0.25 and 0.5 at q = 0.5 and 0.2. B2 uses r = .02, .05, .10, .20, .40. B1 has the extra 5 m row at q = 1. A step that the rule itself assumes is run at q = 1.
2. **Headline cells.** Ordered R mixes different shares, and pass rates need not rise evenly with it. So the verdict is read at one ordinary move (m = 1; for A3 and A4 f = 0.5; for B2 r = 0.20) made by every whale that hears the cue, by half and by one in five. *Could notice*: PASS >= 80% there. *Speaks against*: <= 5% of worlds have a statistic as low as the published one. **Informative no** = speaks against it when every whale responds. **Strong** if also when half do. **Open** if not even when every whale responds. A test whose highest PASS over all cells is <= 5% has a **rule that could not pass**. D80 and D5 are still given, as the smallest m at q = 1.
3. **Worlds.** 2,000 at dose 0 and at the headline cells, 400 in the others. If a run is too slow for that, the count used is printed with its interval. No cell is stopped because of its result.
4. **Shorter runs.** A program is ended from outside, by the text it has printed, once every part of its rule is known, or once one part has already failed. This cannot change a verdict. It is checked on 40 worlds per test, short against full.
5. **Yes/no outcomes** (A2, A5, B2). S is the base rate of the event at dose 0; R = 1 is a doubling. The move of m = 1 is the median move itself.
6. **Date-varying share.** The headline cell with every whale responding is replaced here by a mean share of .8 (Beta, concentration 2). A test is called informative only if the published value is also <= 5% there; else the label is *limited*.
7. **Worlds share the same few days.** They do not contain the spread between days that new recordings would bring. So "speaks against" is about these records. The page must say this beside the table.
8. The first cue in a bout **of the tested class** triggers the response. Other codas in the bout do not.

## 15. Second amendments, after the programs were wired up and before the scoring (24 December, evening)

What had been seen: up to 40 worlds per cell, looked at to check the machinery, under the older answering rule below. The planting was not tuned to them. The reasons for each change are given.

1. **Who triggers an answer.** Chained bouts left most scored calls unanswered even when "every whale responds" (24% answered in A2, 14 of 101 in A3), because codas come every few seconds. That dose is not what its name says. Now a call triggers an answer if it comes more than 10 s after the last call that did. This is the kinder choice for the tests.
2. **Gate G3** is read over the answered cases: at least half of the planted size must arrive in the scored outcome. For B1 and B2 it is read against the metres or minutes that moved and could fall in the scored minute. Reason: 8 x S is impossible in one minute (B1) or as a share (B2), and the answer is allowed to fall before or after the scored minute.
3. **A3** moves both tags of a pair against the calls. Moving one leaves the link whole in 37 of 101 cases. The first version is kept as `one_zero` and `one_q1_f0.5`.
4. **A5** always moves 16 April 2014 earlier. Later, a training tag loses all cases and the program stops (56% of worlds).
5. **Two bases for the power.** Displaced listeners are calmer: the roll event rate is .26 against .48 at the real alignment, and the ordinary 10 s depth change is 0.2 m against 1.3 m in A6. So the three headline shares are also planted at the real alignment, with the ordinary move measured there. *Could notice* needs PASS >= 80% on both bases. If only one gives it, the label is *depends on the base*. *Speaks against* is still read on displaced worlds, because at the real alignment it would assume the answer. If the published value lies outside the central 95% of dose 0, no *informative* label is given.
6. **A7 statistic.** The best of the two main rivals minus the timed forecast (published -0.904740). Context minus timed is positive on the page (+0.232), although the test failed because all slopes had the wrong sign, so it cannot say how far the data are from an effect.
7. **B2 shares.** r = .20 for every whale, .10 for half, .04 for one in five.
8. **Worlds.** 1,000 at dose 0 and the headline cells (A5 and A7: 500), 400 at the real alignment, 200 elsewhere. All headline cells of a test are taken to 2,000 (A5, A7: 1,000) if any of its headline pass rates lies between 72 and 88%, or any headline compatibility between 2 and 8%, or the dose 0 pass rate between 4 and 8%.
9. **G4** needs a one-line reading: the full rule passes in at most 6% of worlds at dose 0.

Ordinary moves: `S-*.json` (displaced) and `S-real.json` (real alignment), measured before any planting.
