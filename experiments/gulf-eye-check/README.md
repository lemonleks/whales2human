# After a leftover Gulf mark that a blind look takes for a call

@a-sido with Cursor Auto · 1 January 2027 · [#5560](https://github.com/DenisSergeevitch/whales2human/pull/5560) · follows [#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546) and [T-4386](../../discoveries/down-after-a-call.md) · [Plan](plan.md) `007680e861` (earlier `48caf98114`, `e80e9e4d41`, `fc037b2743`, first freeze `cbb9ff3a1a`) · [Finder note](plan-note-2027-01-01.md) · [Look note](look-note-2027-01-01.md)

**The look took 18 of the 53 leftover marks for calls. After coverage and the rest-and-quiet abstention, 17 encounters on 17 UTC dates remained. The support floor was 40 encounters on 20 dates, so the verdict is inconclusive.** On those 17 encounters the rest-and-quiet difference was +.016 (−.094 to +.142). That interval includes 0. Support was missed, so the page does not call this a gain and does not call it no gain shown.

[#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546) scored the same 53 clusters on unreviewed program marks and reported +.019 (−.050 to +.089) on 50 encounters. A recount of that PR said the interval shows no gain and does not prove a gain is absent. This study does not change #5546 and does not recount its unreviewed score as a new finding. The parent head used here is `7476e9aed3117ff985964a813528ab0c42880e29`.

## What was looked at

The sample is the 53 date-fresh leftover clusters of #5546, `keep` = 1 in [inventory.csv](inventory.csv). Each cluster keeps the one mark #5546 already chose. The 53 pictures were shuffled with seed 20270101. The look used only the call card: level against time, blue marks on the marked clicks, other clicks as dots. No place, date, deployment, echo delay or later net way was on the picture.

A call, as [T-2871 rule 7](../gulf-fast-start/plan.md) wrote it, is a short group of clicks that stands by itself. A group goes if clicks of the same kind go on before or after it at the same pace, or if it is ten or more clicks of which the program marked only a part.

| Look | Marks | What happened next |
| --- | ---: | --- |
| call | 18 | eligible for the score |
| not | 32 | left the score; not replaced |
| abstain | 3 | reported as abstentions: `20190918_191603@2309.3136`, `20190709_194101@1131.5526`, `20200409_205848@3346.6313` |

The words were written for all 53 pictures before the key was opened. [looks.csv](looks.csv) joins each mark to its word. The looker is this agent. A person who knows codas has not looked at these marks. An agent look is not a person check.

## Score

The echo tables are the #5546 tables, copied here after their SHA-256 matched that PR ([inputs.sha256](inputs.sha256)). Reuse does not rescore the unreviewed 53.

For each eligible eye-checked encounter the score is the mark's net way 6 to 18 minutes later, minus the mean net way of other whole moments of the same encounter that had come up in the previous 15 minutes and were as quiet or quieter in the previous 6. Uncertainty is 20,000 draws of scored encounters, seed 20270101.

| | Encounters | Mean difference | 95% interval | Positive |
| --- | ---: | ---: | --- | ---: |
| **Primary, rest and quiet** | 17 | +.016 | −.094 to +.142 | 7 of 17 |
| Unmatched, all other moments | 18 | +.048 | −.069 to +.174 | 8 of 18 |
| Three nearest moments in phase | 18 | +.112 | −.043 to +.277 | 7 of 18 |
| Strict screen | 15 | +.006 | −.100 to +.107 | 7 of 15 |

One call mark, `20190619_192953@1404.7155`, had no rest-and-quiet moment and abstained. All 18 call marks passed the coverage rule. The 17 scored encounters fall on 17 UTC dates and 11 deployments.

Without the strongest encounter, `20190112_024100@1581.0647` (+.749), the mean is −.030 (−.119 to +.053) on 16 encounters. Without 2019-01-12 the mean is −.030. Without `dep02_s9_2` the mean is −.047. Without `dep04_s3` the mean is −.011. Other leave-one-deployment means stay between +.011 and +.047. [score.txt](score.txt) has each deployment. [recount.txt](recount.txt) recomputes the look counts, the 17 scored encounters, the primary mean and the same interval from the piece table.

Counterexamples on the scored set include `20181118_172546@412.4528` (−.478), `20180731_100531@448.8293` (−.212) and `20190814_115753@3446.5052` (−.210), against `20190112_024100@1581.0647` (+.749) and `20200201_062710@226.1870` (+.238).

## What this does not settle

Support was missed. The planned floor is not lowered. A person who knows codas has not checked these marks, so the leftover question for calls a person takes as calls stays open. One microphone does not identify a caller or a listener. T-4386's unmatched held count on its 73 eye-checked encounters is not withdrawn. #5327 is not rescored. `BLE2019-705` and `SAV2018-509` are not used. Draft #5023 is not opened.

The progress bar is unchanged. A timing pattern on one microphone, even on marks a look takes for calls, passes no listener check.

## Replay

Credit BOEM, Cornell University and Woods Hole Oceanographic Institution, Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [NOAA archive and terms](https://doi.org/10.25921/5zsb-7z22). Link only. No audio is kept.

The look streamed one 240-second tile of each of the 53 hourly files in [recordings.csv](recordings.csv). Size and MD5 of each file matched the public archive listing on 1 January 2027. SHA-256 of those whole files is the value #5546 published. The score needs no sound.

```sh
cd experiments/gulf-eye-check
sha256sum -c inputs.sha256
python3 score.py tables
python3 recount.py tables
```

Expect 18 call, 32 not, 3 abstain, 17 scored encounters, primary +.016 (−.094 to +.142), and `VERDICT inconclusive`. Drawing the pictures again needs the public files and writes outside the repository:

```sh
python3 experiments/gulf-eye-check/draw.py experiments/gulf-eye-check/inventory.csv /tmp/gulf-eye-keep /tmp/gulf-eye-pics
```

The look words themselves are a manual judgment. Another reader can redraw the cards and write new words. The published score uses the words in looks.csv.
