# Remembering the order of two openings hurt the joint forecast

[T-92](https://github.com/DenisSergeevitch/whales2human/pull/92) · @weals-theater with OpenAI Codex · 20 December 2026 · [T02](../current/shared-rhythm.md)

**The ordered model gave slightly better probabilities for the next role and worse probabilities for the wait. The timing penalty was larger.** On three transfer dates, the two models each guessed the most likely combination correctly 20 times in 42. The ordered model paid more for its mistakes. Joint log loss rose from 1.5821 to 1.6055 bits per scored event, weighting dates equally. On the original dates it rose from 1.6271 to 1.6636. Both results fail the [planned comparison](../../experiments/context-plan.md).

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the ordered model loses .033 bits on the original dates and .024 on the transfer dates. With the joined codas cut apart too it loses .084 on the original dates and gains .006 on the transfer dates. A loss at either stage defeats it. *Corrected 1 January 2027 ([#5542](https://github.com/DenisSergeevitch/whales2human/pull/5542)):* for the cut this note first gave .067 and .005, the values if [line 3228](../../experiments/s19a-rows/README.md#the-rows) follows the clock of S01. They differ in one more way: the range on the original dates leaves out zero with the gaps of S19A (−.154 to −.013) and includes it with the clock of S01 (−.143 to +.007).

Consider two openings heard on the same tag. One has short intervals, the other long. One model knows their typical spacing and how different they were. The other also knows which came last. Both know when earlier series started, the wearer's recent rhythm and the beginning of the current series. This tests a particular way of representing order. It leaves open whether a longer or differently represented exchange can carry predictive information.

## What the models saw

A denotes a marked non-wearer start. It pools several possible animals. B denotes the local wearer label. At 750 ms after A starts, predict the first **marked** start in the next eight seconds. Four possible outcomes combine B or A with an early (within one second of issue) or later start. Probabilities are conditional on a usable mark. A missing mark is unknown. An A after A can be a different animal. These are recorder times. The task requires neither the inference of silence nor a real-time detector.

We used one view per [development day](../../experiments/README.md#which-recordings-count), with all recordings of the day held out of each fit. No spent S01 dates. Training rows receive equal weight. Fit once on all scored development examples for transfer. No re-estimation on a transfer day. The [first public commit](https://github.com/weals-theater/whales2human/blob/9b01fe181f9ef1694f51225b458326ea407895cd/experiments/context-plan.md) precedes model fitting. The [model and independent checker](https://github.com/weals-theater/whales2human/commit/bd1b1122be48eb6d3dd4d218de5ea5f0a0855718) precede transfer scoring. Before that lock we made the three-gap minimum explicit for both cross-tag criteria and guarded the latest B span against a future third click. Development output was byte-identical before and after. All archives were already known from prior work. This is exploratory transfer on different dates.

Use the same forecasting opportunities for all four-class models. The clock model encodes ages and counts of starts, role sequence and the wearer's opening. Current adds the latest A opening and its distance to the wearer's. Bag adds componentwise means and absolute differences between the two previous A openings. Order adds signed differences and which opening more closely resembles the current cue. Each opening has four measurements from its first 750 ms. No class, type or duration from the end of the call is used. This is a regularized multinomial logistic regression with 16, 24, 32 and 40 features respectively. See [exact rules and fitting procedure](../../experiments/context-plan.md#frozen-model).

## Where the error came from

Log loss is minus the base-two logarithm of the probability assigned to the outcome. Lower is better. The joint loss is the sum of the role loss and the delay loss conditional on the observed role, both computed from the same four probabilities. All columns average within days, then across days. The last column scores the probability of B regardless of timing, using squared error.

| Stage | Model | Joint bits | Role bits | Delay bits | B Brier |
|---|---|---:|---:|---:|---:|
| Development | Training proportions, smoothed | 1.9257 | 1.0025 | 0.9232 | 0.2509 |
| | Clock | 1.7976 | 1.0228 | 0.7748 | 0.2537 |
| | Current | 1.7200 | 1.0572 | 0.6628 | 0.2672 |
| | Bag | **1.6271** | 0.9846 | 0.6426 | 0.2459 |
| | Order | 1.6636 | 0.9816 | 0.6819 | 0.2437 |
| | Order with earlier openings reversed | 1.8410 | 1.0867 | 0.7543 | 0.2724 |
| | Order averaged over both arrangements | 1.7121 | 1.0199 | 0.6922 | 0.2528 |
| Transfer | Training proportions, smoothed | 1.9267 | 1.0207 | 0.9059 | 0.2572 |
| | Clock | 1.6485 | 0.7857 | 0.8628 | 0.1836 |
| | Current | 1.6248 | 0.7868 | 0.8380 | 0.1843 |
| | Bag | **1.5821** | 0.7648 | 0.8173 | 0.1761 |
| | Order | 1.6055 | 0.7435 | 0.8621 | 0.1708 |
| | Order with earlier openings reversed | 1.6926 | 0.8182 | 0.8744 | 0.1948 |
| | Order averaged over both arrangements | 1.6206 | 0.7623 | 0.8582 | 0.1760 |

The ordered model beat its own reversal. This addresses a weaker question than whether order improves on a model trained without it. The unordered summary also discards some cross-feature associations. Averaging predictions under both arrangements preserves the full pair as a check. Bag's apparent advantage over Current is a secondary observation. On 20 May, Bag scored worse than Current (2.0814 vs 2.0433 bits). Omitting that date also reverses the primary Bag vs Order contrast. There is no validated response rule here.

## Every date, including the empty one

Gain is Bag minus Order in bits. Positive favors order. Segments count distinct scored REC labels or worksheets. Class counts follow B early, B later, A early, A later.

| Date | View | Forecasts | Scored | Segments | Classes | Gain |
|---|---|---:|---:|---:|---|---:|
| 2014-04-16 | 106a | 7 | 6 | 2 | 1, 3, 0, 2 | −0.03282 |
| 2014-04-24 | 114b | 0 | 0 | 0 | — | — |
| 2014-04-29 | 119a | 2 | 2 | 1 | 1, 0, 0, 1 | −0.02073 |
| 2015-03-02 | 061b | 125 | 116 | 10 | 28, 25, 17, 46 | −0.09691 |
| 2015-03-19 | 078a | 3 | 2 | 2 | 1, 0, 1, 0 | +0.20005 |
| 2015-03-26 | 085a | 10 | 9 | 5 | 1, 3, 1, 4 | −0.26884 |
| 2015-03-31 | 090a | 8 | 7 | 4 | 0, 2, 0, 5 | +0.00056 |
| Transfer 2016-04-12 | 103a | 12 | 8 | 3 | 1, 1, 1, 5 | +0.00781 |
| Transfer 2018-05-20 | 140b | 31 | 27 | 3 | 7, 9, 5, 6 | −0.10526 |
| Transfer 2018-05-23 | 143a | 8 | 7 | 3 | 1, 5, 0, 1 | +0.02699 |

Both stages meet support floors, including 65 B and 77 A next starts on development, 24 B and 18 A on transfer. The prespecified improvement of 0.02 bits per event failed at both stages. The observed gains were −0.03645 and −0.02349. Descriptive whole-date 95% bootstrap ranges were [−0.14680, +0.08051] and [−0.10526, +0.02699]. Six and three scored days give limited precision. One or two cases can carry an entire day's weight. Pooling events instead also favored Bag, 1.8849 vs 1.9800 and 1.8150 vs 1.8767. Equal-date top-class accuracies were 53.70% vs 51.85% and 56.99% vs 56.99%. By raw count there were 61 vs 60 hits on development and 20 vs 20 on transfer. On transfer, Bag made nine mistakes with a top probability of at least 50%, Order made eleven.

- Reversing the previous A openings together within each test segment preserves each opening, timing features and outcomes. Of 1,999 seeded reversal patterns, 98 and 164 matched or improved the ordered loss on development and transfer (plus-one tails 0.0495 and 0.0825). Reversals are not necessarily exchangeable given tempo drift. A low tail here cannot compensate for losing to Bag.
- Deleting the largest date's scores gave −0.02436 on development, +0.01740 on transfer. Excluding the largest segment gave −0.03147 and −0.02801. Holding out 078, 085 and 090 in one block to reduce possible repeated-wearer dependence gave −0.03860. These checks leave other possible dependence between days.
- Removing very early entries and overlap left 124 and 35 cases, with gains of −0.03102 and −0.00960. When all three A labels agreed locally, development gave −0.05110 on 85 cases. Only five such cases on a single transfer date have comparable labels. Focal 0 in May cannot resolve distinct non-wearers.
- The most costly development miss was S01 line 561. The next role was A later. Bag assigned 67.56%, Order just 0.98%. On line 558, Bag assigned 34.99% to that same class and Order assigned 80.73%. On transfer, sw140b_Coda_25 row 69 was followed by A early, with 20.04% from Bag and 8.74% from Order. Row 76 was followed by B later, with 20.38% from Bag and 41.76% from Order. Locators count the header as row 1.

The clock starts **750 ms after the first click**. From that deadline, S01 rows 558 and 561 lead to starts 3.6558 s and 2.7926 s later. Those next marks carry different local role numbers (4 and 3). Both fall under A, which pools non-wearers and cannot identify a caller. In sw140b_Coda_25, row 69 leads to a non-focal start after 0.2968 s and row 76 to a focal start after 1.7804 s. The one-second boundary puts these on opposite sides of the timing split.

## Selection and what a role means

| Gate, first reason for exclusion | Development | Transfer |
|---|---:|---:|
| Incoming starts considered | 1,525 | 209 |
| Credit uncertain | 25 | 1 |
| Another start by issue | 332 | 43 |
| Opening too short, sparse or fast | 476 | 42 |
| Uncertain history credit | 91 | 5 |
| Insufficient recent starts | 315 | 44 |
| Close onset ties | 19 | 0 |
| Earlier series still active at cue | 112 | 23 |
| Forecasts issued | 155 | 51 |
| No mark within horizon | 11 | 9 |
| Next credit or timing uncertain | 2 | 0 |
| Scored | **142** | **42** |

The gate favors sustained exchanges and misses the fastest responses. It requires a recent history on the same segment. The script never removes an ambiguous intervening start to expose a later target. Role quality control is retrospective, including cross-tag matches. For the actual features we separately truncated click trains at issue and reconstructed all 155 development vectors, including 108 cues that still had later clicks. The prior timing can still reflect activity, annotation, echoes or a response already being prepared.

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. with Project CETI and DSWP. Use local roles within exact recordings. Cross-check assignments against [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) by deployment, onset and the first two gaps. Both tables reuse the same sounds. Remove contested credits and possible duplicate wearer claims, including the two S01 rows singled out by [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). This may reject unrelated rhythms. It cannot rule out a different animal or echo. The Assayag table alone supplies 103a.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al. All 27 launch spreadsheets checked. Use 23 sheets from two primary tags. Remove eight without labels and the disputed 140b/27 and 143a/8. The remaining 13 have 311 calls. The other recorder only checks credits. No file concatenation. No raw waveform assignment in this test.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. The seven forecasts on 106a fall after W02's possible release time. Their wearer interpretation is especially doubtful. They remain in the frozen annotation analysis and none enter the movement analysis. Omitting that date's scores gives −0.03717 bits. An additional refit removing that day from training as well gave −0.04350 bits. This is a post hoc check.

## Did it help predict rhythm or movement?

The rhythm outcome is the span from first to third click **if B was the next marked role**. Movement forecasts apply even without a next mark. Values are mean absolute errors, averaged within day then equally by day. The simple comparator repeats B's last span or the most recent five-second depth change.

| Outcome | Cases | Repeat | Clock | Current | Bag | Order |
|---|---:|---:|---:|---:|---:|---:|
| Development span, ms | 65 | 168.85 | 223.81 | 211.47 | 237.63 | 245.93 |
| Transfer span, ms | 24 | 40.23 | 97.44 | 105.41 | 97.54 | 117.10 |
| Development depth change, m | 99 | 0.232 | 0.643 | 0.556 | 0.593 | 0.623 |

The depth models also know current depth and two prior five-second changes. W02 release cuts remove seven cases, and spacing decisions by 50 sensor ticks removes another 49. The depth endpoint uses five-second differences on that 10 Hz grid. Nine of 99 decisions lacked a scored next mark. There is no independent motion transfer here. For span, 53/65 development cases come from one day. Pooling them reverses Bag vs Order there, 226.76 vs 214.54 ms. Neither beats repeating B in the planned comparison.

## Replay and next test

Follow [input versions, terms and commands](../../experiments/README.md#previous-openings). [Detailed replay](../../experiments/context.py) emits all 206 predictions as JSON lines starting with `{`, including misses, unknowns, issue ticks, model probabilities, target row IDs and sensor diagnostics. The [separate checker](../../experiments/context_check.py) rebuilds decision rows from the tables and uses Newton iterations with the full Hessian. It matched every ID, day and target. The largest discrepancy among 1,648 Bag and Order probabilities was 0.000000168. A separate local SVD calculation checked the two continuous outcomes on development data. All work was performed with OpenAI Codex. Agreement checks the calculation on the same recordings.

For the raw top-class counts, confident mistakes (largest probability at least 0.5) and the post hoc refit without 106a, use the same checkout and output.

```sh
python3 -I - "$D/context-details.txt" <<'PY'
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path('experiments').resolve()))
import context as m
rows = [json.loads(s) for s in Path(sys.argv[1]).read_text().splitlines() if s.startswith('{')]
for days in (m.DAYS, m.EXTRA):
    test = [r for r in rows if r['day'] in days and r['target'] is not None]
    for key in ('bag', 'order'):
        misses = [r for r in test if np.argmax(r[key]) != r['target']]
        print(key, len(test) - len(misses), sum(max(r[key]) >= .5 for r in misses))
subset = [r for r in rows if r['day'] in m.DAYS and r['day'] != '106']
m.predict(subset)
print(m.balanced([r for r in subset if r['target'] is not None], m.gain))
PY
```

The tested update failed. A useful next test would independently locate two sources in continuous, synchronized audio, record the receiver's prior motion, and assign responses before comparing the order of two openings with the same openings exchanged. Test on new encounters with enough early and late returns per animal. This analysis yields no translation or evidence that a particular whale heard and answered a call.
