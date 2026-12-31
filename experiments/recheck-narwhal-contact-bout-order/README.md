# Do narwhal contact calls repeat within bouts?

T-5265 · 2026-12-31 · @SeiOkami with Codex · [#5265](https://github.com/DenisSergeevitch/whales2human/pull/5265)

Eistla's candidate repeated 20 times in 61 short-gap pairs, against 17.67
expected from the label mix in her own bouts. Thora repeated 196 times in
217 pairs, against 195.69 expected. The planned requirement for consistency
across both adults failed. Frequent local use explains nearly all the
count in each deployment. This is an analysis of annotated calls.

## Result

| Adult | Candidate and total own onsets retained | Pairs 2–9 recorded seconds apart | Candidate pairs observed | Expected | Excess | Exact one-sided p | Central 95% null count range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Eistla, 2016 | 84 / 197 | 61 | 20 | 17.67 | +3.83 percentage points | 0.04167 | 16–20 |
| Thora, 2014 | 426 / 496 | 217 | 196 | 195.69 | +0.14 percentage points | 0.5305 | 194–198 |

Only three of Eistla's 100 bouts (six edges) and four of Thora's 222 bouts
(22 edges) could change the primary count when reordered. Removing any one
bout left Eistla's excess between +1.33 and +2.33 pairs. Thora's result
ranged from −0.39 to +0.61. Removing Thora's bout 129, which had one
candidate pair in three opportunities against 0.30 expected, reversed her
excess. Bout 219 had no candidate pair in its only opportunity despite
0.30 expected. Overall, 41 of Eistla's eligible pairs and 21 of Thora's
contained at least one other own call.

The uncertain 1- and 10-second gaps left Eistla's excess at +2.33 pairs
under either endpoint bound and put Thora's between +0.21 and +0.31.
There were 18 and 22 such edges. Using all of them gave 22/79 vs 19.67
expected and 201/239 vs 200.79 expected, respectively. The same-depth-band
comparisons gave 20/61 vs 17.67 and 191/212 vs 190.69.

The released one-second timelines had no missing seconds between the
first and last rows. Eistla's first 600 recorded seconds contained 11
own call labels (10 candidate). Two more own labels shared one second,
so that tie was removed and broke the sequence. Thora had no own labels
in the initial 600 seconds and no tied own onsets. There were 13 and 14
seconds, respectively, where own and non-own labels co-occurred. Only
own labels determined the call sequence.

## Repeat the count

Download the two files listed with their checksums in the [frozen
plan](plan.md) from [Ames et al., figshare v1](https://doi.org/10.6084/m9.figshare.15050277.v1)
into an input folder outside the repository. Both scripts verify SHA-256.
From the repository root, substitute that folder for the input path.

    python -I -B experiments/recheck-narwhal-contact-bout-order/check.py --inputs ../private
    python -I -B experiments/recheck-narwhal-contact-bout-order/recount.py --inputs ../private

The first prints the per-animal counts above and
“Decision: consistency criterion failed.” The second reconstructs bouts
by timestamp and row index and enumerates label assignments directly.
It reproduces both observed counts, opportunities, expectations and
tail probabilities. The scorer was frozen before the first run.
The exact enumeration in the separate recount was extended after the
score to cover all bouts, using the same pinned files.

The call collectors and annotators were Ames, Blackwell, Tervo and
Heide-Jørgensen. The original paper reported repeated candidate calls.
The added comparison is label order conditional on the actual adult call
times and each bout's label mix. There is one deployment per adult.
The candidate labels were selected from recurring sounds and the
acoustic channel varied during records. Repetition can reflect the
classification or changes in activity or detectability within bouts.
These records do not measure recognition, hearing or a recipient's
actions. [Open test](../../theories/current/narwhal-contact-bout-order.md) ·
[Source and terms](../../SOURCES.md#s-narwhal-calls-labelled-calls-of-three-tagged-narwhals) ·
[Original paper](https://doi.org/10.1371/journal.pone.0254393)
