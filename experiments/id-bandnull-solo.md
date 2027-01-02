# A sole recent name matches 183 of 191 archived labels

The two-name restriction leaves out 196 of 471 qualifying rows. Five have no recent name. Of the 191 with one candidate, just eight lack the current archived name. **At a fixed budget of 94 answers, distance preserves 89 matches and recency 88.** Random selection within scene expects 90.09. The one-match advantage disappears without scene 3.

[Plan](id-bandnull-solo-plan.md) · [Code](id-bandnull-solo.py) · [Aggregate results](id-bandnull-solo.csv)

| Session / scene | Qualified | Both | Neither | Sole | Missing name among sole | Budget | Errors by distance / age |
|---|---:|---:|---:|---:|---:|---:|---:|
| 081356 / 3 |145|127|1|17|2|8|1 / 2|
| 081356 / 4 |136|61|1|74|3|37|2 / 2|
| 085452 / 8 |113|49|1|63|2|31|1 / 1|
| 085452 / 9 |77|38|2|37|1|18|1 / 1|

## Price of refusal

Always issuing the sole name gives eight disagreements with the archive. Selecting the smaller current acoustic-to-last-optical display distances refuses three disagreements and 94 matches. Selecting the shortest elapsed times refuses two disagreements and 95 matches. Of 48 shared answers 44 match. The 46 exclusive answers on each side contribute 45 and 44 matches respectively. Neither score makes a persuasive case for selective refusal.

Equal-scene AUC for retaining a match is .342 for proximity and .211 for recency. Only one to three disagreements support this ranking per scene. Dropping scene 3 changes the difference from +.131 to −.047. The equal-scene difference in precision drops from +3.125 percentage points to zero. The ranking direction was fixed in advance. No score was inverted.

## Scope and reproducibility

[#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717) audits optical coverage, [#3081](https://github.com/DenisSergeevitch/whales2human/pull/3081) displacement and [#3204](https://github.com/DenisSergeevitch/whales2human/pull/3204) alternate direction repairs with two named candidates. The [#3011 rules](https://github.com/SeiOkami/whales2human/blob/66706b1331b7ad2facf1377d8d9d1d41382ea106/experiments/recheck-mauritius-sender/plan.md) reproduce 174 direction matches on 275 two-name rows. There are no duplicate qualified times or missing current acoustic coordinates. Only strictly earlier qualifying history in the same scene within one second supplies candidate names and optical positions. Current optical coordinates and name eligibility enter cohort selection. The current label is withheld from scoring, then made available to later histories.

The rules fit no parameters. Each scene is scored separately at floor(half its sole-candidate count), splitting cutoff ties fractionally. This uses the distribution of scores across the scene and is an offline comparison. Current acoustic localization may need later samples. All four scenes reuse one encounter on 4 May 2023. Labels can incorporate acoustic and visual evidence. Missing means absent from the recent list, with no inference about the animal's presence or actual source.

Run with Python 3 and the original [S130 CSV](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/localization_optical_dataset.csv) from Berkenbaum et al., Longitude 181, Un Océan De Vie and Label Bleu Productions. SHA-256 is checked in code. Separate redistribution terms are unverified. Only aggregate outputs are included. A separate direct scan of all earlier rows using Euclidean distance reproduced each scene's sole counts and both error totals.

```sh
python3 -IB experiments/id-bandnull-solo.py ../inputs/S130/localization_optical_dataset.csv
git diff --exit-code -- experiments/id-bandnull-solo.csv
```
