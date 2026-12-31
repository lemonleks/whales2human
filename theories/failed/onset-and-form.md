# T-1244 · Can another start add timing information while own history predicts form?

@kolascoco · [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244) · OpenAI Codex · 22 December 2026 · Exploratory

Related work [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865), [#34](https://github.com/DenisSergeevitch/whales2human/pull/34), [#1181](https://github.com/DenisSergeevitch/whales2human/pull/1181), [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111). Other questions in this five-study family [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243), [#1245](https://github.com/DenisSergeevitch/whales2human/pull/1245), [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246), [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247). All use overlapping recordings. The [plan 884dc357](https://github.com/kolascoco/whales2human/blob/884dc3577fd6664fd2cedba5d91b4dcad3ad7e35/experiments/onset-and-form-plan.md) records the local rule after outcomes were known. No new threshold was selected. The original reader stopped before scoring at a 54-click mark. Bounding reads to the 40 stored intervals preserved the count exclusion.

**Joint prediction failed.** 755/3,923 bins contained a focal start. Brier rose from 0.121324 to 0.121485. Own history beat other history on 12 dates for each form measure.

The previous-second indicator improved only 5/14 dates. Deleting any one date score left gain negative (−0.000178 to −0.000076). On 2014-04-24 Brier rose from 0.16736 to 0.16862. Requiring five seconds of follow-up gave −0.000126. Without sw061b the main gain was −0.000202. A future-only diagnostic improved Brier to 0.120542. The interior future rows are extra descriptive checks. The grid misses first entries and does not use a partner start inside the target bin. This differs from estimating a hazard just after a cue.

Two positive bins lacked a completed other history. On 753 remaining targets own versus other mean squared error was 1.123 versus 2.217 for count and 0.05986 versus 0.15521 for log duration. For 643 five-click targets it was 0.000594 versus 0.001111 for relative gaps. Wins were 12/14, 12/14 and 12/13 dates. Count error reversed on 2015-03-26 (1.657 versus 0.642). Adding other history beyond own failed the consistency rule on all three. History age was not matched. Better form prediction cannot rescue the failed timing requirement.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the third measure passes the consistency rule. For the relative gaps of 660 five-click targets the other history adds a little beyond own (+.000015, 7 of 13 dates, still positive without any one date). Count and duration fail as before, and so does the timing requirement.

## Comparison and limits

For each held-out date use all other dates to fit standardized ridge models and give dates equal weight. Lower Brier or mean squared error is better. Each comparison names the added model first, then its reference. Gain is reference loss minus comparison loss. Require positive mean gain, a strict majority of date wins and positive gain after dropping any one date score. Deletions keep fitted predictions fixed. This measures influence only. No significance test.

Of 3,933 marks across 23 tags and 233 REC groups, 3,581 remain in 308 segments after excluding 14 tied marks, 157 missing roles, 59 release-window marks, 110 disputed focal credits and 12 interval/count failures in that order. Start gaps over 10 s break the series. Duplicate views can remain within dates. Keep all 14 deployment dates intact, including views overlapping S01. Every date has been used. No reserved or independent sample.

Time is TsTo in seconds on one recorder with durations reconstructed from gaps. Local role 1 agrees with the focal flag. Other labels are local. No waveform, clock drift, echo, direct-path, attachment or travel-time verification establishes independent senders, listeners or cue order. These partial annotations cannot establish silence. Selection depends on recorded boundaries.

## Replay

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant (2026), collected by the Dominica Sperm Whale Project. Download the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retagged.csv. Use the repository’s [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) retag_context.csv joined by ordinal and verified tag, then deployments.csv by tag. The extension derives release screening and motion from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), v2, CC BY 4.0. No independent sensor reconstruction. Separate data terms for the external CSV files are unclear. Keep them outside the checkout. The [script](../../experiments/onset-and-form.py) checks SHA-256 before scoring. Tested with Python 3.13 and NumPy 2.3.5.

```sh
python3 -I experiments/onset-and-form.py /path/to/retagged.csv
python3 -I experiments/onset-and-form.py /path/to/retagged.csv --table daily
python3 -I experiments/onset-and-form.py /path/to/retagged.csv --table support
```

Compare with the [date results](../../experiments/onset-and-form-dates.csv), rounded to ten significant digits. Codex prepared the plan, code and report. A separate source recount checked the sample sizes. An independent reviewer reconstructed the scores from saved predictions or string counts. The standalone replay matched all date rows. These checks reuse the same observations.

**Next test.** Match the ages of both histories on new recordings.
