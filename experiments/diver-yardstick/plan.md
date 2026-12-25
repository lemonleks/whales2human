# Plan · How much does a companion's move tell in another deep diver? A yardstick for T-2544

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

[T-2544](../../theories/failed/companion-gain.md) asked: a sperm whale's companion has just come up, or gone down. How much does knowing this improve the forecast of what the whale itself does in the next ten minutes? The answer was about 0.5% of the squared error. Is that small because sperm whales are loose companions, or because the measure sees little in any deep diver?

**We point the same measure at goose-beaked whales (*Ziphius cavirostris*, also Cuvier's beaked whale) that were tagged together.** They dive for about an hour to a kilometre and more, and are known to dive almost as one while a group stays together.

## Closest results

- **T-2544 itself** tried its measure on five goose-beaked males, tags 54 to 56 and 67, 68, and got +59%. But [Cioffi and colleagues](https://doi.org/10.1111/mms.12799) had already shown that exactly these males dive in step for days. Two other groups of the same paper, a male with a whale of another age or sex, had parted within a day. So +59% is the scale's best case, not its usual reading.
- Tagged pairs of beaked whales in one group overlap in 99% of their dive time ([Aguilar de Soto and colleagues 2020](https://doi.org/10.1038/s41598-019-55911-3)). Two Blainville's beaked whales off Kaua'i made 41 deep dives in step over six days ([2025](https://doi.org/10.1186/s40462-025-00550-9)).
- [T-1565](../../theories/failed/together-again.md): four sperm whales left the surface within two minutes of a companion 55 times, against 28 by chance.
- Nobody has measured both species in one unit. T-2405 (joint returns) and T-2531 (who dives first) ask other questions of sperm whales.

**What separates this test:** groups that were *not* chosen for diving in step, and one unit for both species.

## Two explanations

| | Goose-beaked whales tagged together | Strangers of the same species, same waters and hours |
| --- | --- | --- |
| **The measure works, sperm whales are looser** | gain far above the 0.5% of sperm whales | none |
| **The measure is blunt** | little gain, although the whales do move together | none |
| Shared clock: day and night, food depth, a sonar exercise | some gain | **the same gain** |
| The whales had parted | little gain, and few joint moves | none |

## Data

Lists of dives and rests sent by satellite tags, start and end to the second or minute. No sound, and no useful distances between the whales. SHA-256 in [inputs.sha256](inputs.sha256).

| Encounter | Whales | Why they count as together | Source |
| --- | --- | --- | --- |
| ca11 | 14, 15, 16 | tagged on one day, 6 January 2011; records begin within 4.5 h | [Falcone et al. 2017](https://doi.org/10.1098/rsos.170629), [data](https://doi.org/10.5061/dryad.125g5), read from the [Zenodo copy](https://zenodo.org/records/4952811), CC0 |
| ca12 | 19, 20 | one day, 15 January 2012 | same |
| ca13 | 22, 23 | **same group**, 30 March 2013, says the [team's report](https://cascadiaresearch.org/files/NPS-OC-14-002CR.pdf) | same |
| ca14 | 24, 25 | one day, 4 January 2014 | same |
| ca15 | 36, 37 | records begin 6 s apart, 9 January 2015 | same |
| bz13 | 129712, 129714 | tagged half an hour apart | [Joyce et al.](https://doi.org/10.5061/dryad.14v89), [Zenodo copy](https://zenodo.org/records/4989990), CC0 |

These **six encounters, 13 whales, decide.** No one here has scored them, and we found no paper on whether these whales dived together.

**No vote:** groups A, D, F and I of Cioffi et al. (tags 54, 55, 56; 60, 61; 63, 64; 67, 68; GPL-3 repository, link only). Their result is published. One pair of Blainville's beaked whales (111664, 111670) and one trio of short-finned pilot whales (111678, 111679, 112031) from the Bahamas table: one group each cannot decide anything.

**Strangers:** eight pairs of goose-beaked whales tagged two days or more apart, on record at the same time in the same waters: 24 and 26, 25 and 28, 34 and 36, 35 and 37, 54 and 57, 56 and 58, 60 and 63, 61 and 64. They could have met. That would make the comparison harder, not easier.

**Sperm whales:** the 27 whales and 1,183 cases of T-2544, unchanged.

**Left out.** Tags 57, 58, 62, 66: tagged alone in their group, says the paper. Tag 21: tagged a day before 22 and 23. The [2018 tags of Hatteras](https://github.com/williamcioffi/zc_series): one depth every five minutes, too coarse for this measure. [Hatteras 2014 to 2016](https://zenodo.org/records/4954717): only one pair from one day, 17 hours. Pilot whales of [Shearer et al.](https://zenodo.org/records/6989989): only hunting dives with buzzes, about five a whale.

## What we have seen

- All published results above, and the sperm whale numbers.
- The number of cases for each encounter ([counts](counts.txt)). **This is a hint of the outcome.** A companion's move is no case if this whale moved within the same minute, so whales closely in step leave few cases. We saw the small numbers of some encounters and did not change the choice of encounters for it.
- From a rehearsal on made-up beaked whales, which prints the real sperm whales: they make 14.8% of their moves within two minutes of a companion, 11.8% by chance.
- **Changed before this plan, on made-up whales only.** A first rule asked that the whole range of goose-beaked less sperm whales lie above zero. It found groups in step in half of all encounters only 12% of the time, and common rests set it off in 15% of seas. So that comparison is now a second step, and strangers are part of the rule.

## Rules

1. **Measure:** the program of T-2544 is imported and not changed: case, outcome within ten minutes, own forecast, told forecast, gain beyond companions moved by 30 to 120 minutes. The own forecast is trained on every minute of the other dates, as in its [correction](../companion-gain/every_minute.py). It is trained for each species alone. On made-up whales our faster training gives the same forecasts to 12 digits.
2. **Deep dive:** 800 m for goose-beaked whales, as in T-2544. In the California table it is the authors' own class of deep dive. Rests longer than 150 minutes count as 150, as in T-2544 for this species. Blainville's: 500 m. Pilot whales: 200 m, rests to 30 minutes.
3. **A gap** of more than 2 minutes between the end of one row and the start of the next is missing coverage. Unknown is not "up".
4. **Together** means the first 48 hours after the last tag of the encounter began to report. Sperm whales had to be within 10 km, which satellite positions cannot tell here. Published mixed pairs parted within a day, so 48 hours is generous.
5. **Range:** whole encounters drawn again 10,000 times. p: 999 moved companions. Seed 20261225.

## Decision

| Verdict | When |
| --- | --- |
| **SEEN** | p ≤ .025, gain of 10% or more, and strangers show less than half of it |
| ... **SPERM WHALES LOOSER** | and the 95% range of goose-beaked less sperm whales is above zero |
| ... **DIFFERENCE OPEN** | and it is not |
| **BLUNT** | the whole range of goose-beaked whales is below 5%, the line of T-2544 |
| **UNDECIDED** | anything else |

**How BLUNT or UNDECIDED will be read.** A second scale counts moves made within two minutes of the same move of a companion, less chance. If at least 20% of the moves of the six encounters are joint beyond chance (p ≤ .025) and the gain is still small, the measure is blind to real companions, and the earlier no of T-2544 means little. If they are not joint, the whales had parted and this test says nothing on the measure.

## Would the test notice?

Made-up whales on the real dates with the real gaps. Every whale deals its own dives and rests anew. "In step": all whales of an encounter make the dives of one of them, each start and end moved by up to two minutes. ([Output](simulation.txt), 99 moved copies.)

| Made-up sea | Rounds | SEEN | with sperm whales looser | BLUNT | UNDECIDED | Mean gain (middle 90%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No link | 200 | **0.5%** | 0% | 60.5% | 39% | −0.2 (−4.2 to +6.2) |
| No link, common rests | 200 | **2.5%** | 2% | 36.5% | 61% | +1.4 (−4.2 to +9.2) |
| No link, long rests by day | 200 | **1.5%** | 0% | 61% | 37.5% | +0.1 (−4.3 to +6.7) |
| One encounter in four in step | 66 | 26% | 5% | 23% | 52% | +11 (−5 to +51) |
| Half in step | 66 | 56% | 11% | 0% | 44% | +26 (−1 to +64) |
| Half in step, for 12 hours only | 66 | 6% | 3% | 27% | 67% | +3 (−5 to +13) |
| All in step | 66 | **100%** | 100% | 0% | 0% | +83 (+75 to +90) |
| All in step, for 12 hours only | 66 | 36% | 26% | 0% | 64% | +13 (+4 to +21) |

The two traps without a link: everybody rests for 1 to 3 hours at common times, begun up to 15 minutes apart; or long rests fall in the same half of the day.

**What could this study detect?** Groups that stay in step for two days, almost surely. If only half of the encounters do, a little over half of the time. Groups that part after 12 hours, mostly not. **Whales with no link at all give BLUNT in six seas of ten.** So BLUNT alone does not show that the measure is blind. The second scale has to show that the whales were together.

## Planned rows, all reported, no vote

All ten encounters. The four published alone. Each kind of move. Moved by 10 to 30 minutes. First 12, 24 and 96 hours and all hours. Without times with sonar on record (California). Time turned round: if whales are in step and nobody leads, a companion's later move tells as much as its last one. Within 5 minutes. Blainville's pair. Pilot whale trio. Sperm whales with dive times only, since the other species have no depth between dives. The second scale for every set. Every encounter and the cases left out.

## What it cannot show

- **That any whale listens to another.** Whales in step for any reason give the same gain.
- That "together" was true. For four of the six encounters we only know that the whales were tagged on one day.
- A difference between species free of method: satellite lists against depth each second, 48 hours against 10 km, a dozen whales against 27.
- Anything on Blainville's beaked whales or pilot whales as species.
- Six encounters are few. One has 39 cases, four have 10 to 14, and the Bahamas pair has two.

## Replay

    python -I experiments/diver-yardstick/yardstick.py INPUTS --counts
    python -I experiments/diver-yardstick/yardstick.py INPUTS --simulate 200
    python -I experiments/diver-yardstick/yardstick.py INPUTS --rehearse
    python -I experiments/diver-yardstick/yardstick.py INPUTS --score

## Notes added after the score and the review, 24 December 2026

Nothing above was changed.

**Who was tagged with whom.** The table under "Data" was wrong or incomplete in three places. The team's own reports say:

- **ca11 was not a group.** Whales 14, 15 and 16 were tagged on one day, but "one each on unique individuals from different groups of Cuvier's beaked whales" ([report on 2010 and 2011](https://hdl.handle.net/10945/722), page 16). They hold 39 of the 90 cases. The planned score stays printed as it ran. The [result page](../../theories/current/diver-yardstick.md) gives it again without them, and there the verdict of this rule is UNDECIDED.
- **ca12, whales 19 and 20:** "tagged in the same group" ([report on 2011 and 2012](https://navymarinespeciesmonitoring.us/download_file/2e2fe075-f565-4027-aa7d-9728c36b0de4/330), caption of Figure 3A). The plan only knew the day.
- **ca13, whales 22 and 23:** the report we cited says one page further that they "do not appear to have remained associated long beyond the tag deployments" ([pages 15 and 16](https://cascadiaresearch.org/files/NPS-OC-14-002CR.pdf)). So "we found no paper on whether these whales dived together" was too strong. The pair stays in the score.

So two groups are confirmed, one is refuted, and for three (24 and 25, 36 and 37, the Bahamas pair) we know only the day.

**Strangers.** Two of the eight pairs were not in the same waters in the hours used. Whale 26 was in the Catalina Basin and 24 in the San Nicolas Basin. Whale 25 was outside both and 28 in the San Nicolas Basin. The two pairs hold 7 of 204 cases and 20 of 417 moves.

**Rules that stood only in the program:**

- The number for "a companion moved" is zero if fewer than 5 cases of that kind are left for training.
- Log odds of the own forecast are cut at −8 and 8.
- "Deep" goes by the smallest depth listed for a dive in the Bahamas table (`DepthMin`) and by the mean depth in Cioffi's.
- Second scale: "within 2 minutes" is counted in whole minutes. Each move goes to the first whole minute after it, so two moves up to almost 3 minutes apart can count as joint. By exact times it is 75% instead of 78% for the five goose-beaked groups and 3% for sperm whales in both ([seconds.txt](seconds.txt)). Noted on 25 December 2026 after a review by @DenisSergeevitch.
- Second scale: a move counts once for each companion on record 2 minutes before and after it. "Beyond chance" is (share − chance) / (1 − chance). Chance is the mean share with companions moved by 30 to 120 minutes, 199 times.
