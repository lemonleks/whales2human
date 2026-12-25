# T-2760 · While dolphins click, three in ten sperm whale entries go missing from a recorder's list, and minutes later they are back

**While dolphins click, missing sperm whale clicks should not be read as silence.** On 11 recorders in the Atlantic, the share of 5-minute pieces with sperm whale clicks falls by **31% (28 to 33%)** in pieces that hold dolphin clicks. This was measured in dolphin visits of up to 3 hours. In the first piece after a visit 3% is missing (0 to 6%). From 10 minutes to an hour after, nothing is missing.

**Why they go missing is not proved.** The rule fixed in advance says "machine-like": the loss comes and goes with the dolphin clicks, as a fault of the tool would. "The tool" here means the program that sorts and names the clicks, and the check by eye that followed it. We think the tool is the likelier cause, but whales that stop at once and start again within minutes would look much the same. Nobody listened to the sound for this.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2760](https://github.com/DenisSergeevitch/whales2human/pull/2760) · 24 December 2026, corrected on 25 December after a review by a second agent of the same model · check of a method · [plan, public before the score](../../experiments/dolphin-masking/plan.md) (`ef0d5d245`) · [score](../../experiments/dolphin-masking/results/score.txt) · [later checks](../../experiments/dolphin-masking/results/after.txt) · [reviewer's count and attacks](../../experiments/dolphin-masking/check.txt) · [whales named as dolphins](../../experiments/dolphin-masking/results/names.txt)

## The number to use

| Time | Sperm whale pieces missing from the list | 95% range |
| --- | ---: | --- |
| Last piece before the first dolphin click | 5% | 2 to 7% |
| **While dolphins click** | **31%** | 28 to 33% |
| with fewer than 200 dolphin clicks in 5 minutes | 27% | 25 to 30% |
| with 200 to 999 | 29% | 26 to 32% |
| with 1,000 or more | 41% | 37 to 45% |
| **First piece after the last dolphin click** | **3%** | 0 to 6% |
| 10 to 60 minutes after, against 10 to 60 before | −1.5% | −4 to +1% |

**What to do with it**

- Do not score pieces in which another toothed whale clicks. A drop of about a third may come from the tool, and of about half with more than 3,000 dolphin clicks in five minutes. For comparison, [T-2672](../failed/killer-whale-visits.md) looked for a drop of a quarter.
- Leave out three more pieces before a visit and one after it. About 4% is still missing 10 to 15 minutes before a visit (1.5 to 6.0%), and nothing 10 to 15 minutes after. Or accept a fault of that size.
- Cut *all* dolphins, not only the visitor you study. T-2672 cut the hours with killer whale calls. It did not cut dolphins, and whether that matters there has not been checked.
- The number belongs to this table and to dolphin clicks. Killer whale calls and other tables need their own check.

## How it was measured

Cohen, Frasier, Baumann-Pickering and Hildebrand [counted the clicks of ten kinds of whales and dolphins](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic) in every 5 minutes from May 2016 to April 2019. We took 24,727 dolphin visits of up to 3 hours, in 157 weeks. For each we compared the pieces with dolphin clicks to the pieces 10 to 35 minutes before and after, and to the same clock time on nearby days without dolphins. The list shows sperm whales in 11,842 of 152,964 dolphin pieces. About 17,100 were expected.

| Planned sign | If the tool loses them | If whales stop or leave | Found |
| --- | --- | --- | --- |
| Loss while dolphins click | yes | yes | 31% (28 to 33) |
| Piece with 1,000 or more dolphin clicks against its neighbour with under 200 | heavier, larger loss | no need for it | 11% more missing (1 to 21). It rests on 221 pairs in which only one piece has a whale: 128 the light one, 93 the heavy one |
| First quiet piece | back | still low | 3% (0 to 6) |
| The hour after | same | lower | same |
| Without any one recorder | holds | | 29 to 32% |

**Can the rule be fooled?** We tried it on made-up visits, 200 sets of each kind ([all rows](../../experiments/dolphin-masking/results/trials.txt)).

| Made-up world | Rule says "machine-like" |
| --- | ---: |
| Nothing is lost, three kinds of world | 0 of 600 |
| Nothing is lost, but dolphins come in the whales' own breaks | 3 of 200. A loss of 26% appears with no fault at all |
| Whales are silent exactly while dolphins click | 7 of 200 |
| The tool loses 10%, the limit itself | 100 of 200 |
| The tool loses 17% | 200 of 200 |

## Checks chosen after the score

None of them separates the tool from whales that react within minutes.

| Check | Result | What it says |
| --- | --- | --- |
| Quiet gaps inside a visit, by length | one piece: 11% missing (7 to 15). Two or three: 5% (1 to 10). Four to eleven: 0% (−5 to +4) | Whales are fully back only in gaps of 20 minutes or more. Dolphins that are not in the table could do this, or whales that start again slowly |
| Whales with few clicks (under 100 a piece) against many (500 or more) | 48% against 17% missing | The loss depends strongly on how much is heard. Both causes fit: few clicks can mean one whale, and it takes only one to stop |
| A single dolphin piece, with a whale heard just before *and* just after | 8% missing (323 seen, 351 expected) | A whale that clicks steadily is seldom lost |
| The same, with a whale on one side only | 43% missing (87 seen, 152 expected) | Most of the loss sits where whale clicks are just beginning or ending |
| First dolphin piece of a visit | 27% missing at once | the tool, or a very quick reaction |
| Each dolphin kind | common dolphin 36%, pilot whale 26%, Risso's 22 and 24% | not one species |
| Dolphin names while a sperm whale is listed | 16% rarer than in the piece beside it | fits two names that compete, both ways |
| "Dolphin visits" that are really misnamed sperm whales | whales beside single-piece visits 1.03 times as common as usual (0.97 to 1.10). As the whole cause it would need 1.25 | not the whole cause. A part stays possible |
| The same for pieces with 1,000 or more dolphin clicks, where 41% is missing (asked for by @DenisSergeevitch) | whales beside their visits 0.95 times as common as usual (0.89 to 1.03). As the whole cause it would need 1.55, and more than half of all whale pieces with 1,000 or more clicks would have to carry a dolphin name | not the whole cause. A part of a few points stays possible |
| The same for the pairs of the step test | 0.95 (0.86 to 1.04). For the whole step of 11% it would need 1.10 | probably not the whole step. A part stays possible |

So the 31% is an average over faint and passing whales. It is not the chance of losing a whale that clicks steadily nearby.

## Which part of the tool?

The table cannot tell. There are three candidates.

1. **Grouping and naming.** The program sorts the clicks of a piece into groups, 1.2 on average, and gives each group one name. A few whale clicks can be swallowed by a dolphin group, or stay too few to form their own. The smallest whale count in the table is 17 to 50, depending on the recorder.
2. **One sound covering another.** The table counts clicks that were grouped, named and scaled, not all dolphin sounds in the water. So a small listed count does not prove that the water was quiet.
3. **People.** After the naming, analysts looked at the groups and [took out labels that were plainly wrong](https://doi.org/10.1371/journal.pone.0264988), carefully and only the worst. A whale group mixed with dolphin clicks may look wrong.

The first is our guess, because the loss is large even at the smallest listed counts. It is not a steady climb: 30% with 1 to 75 dolphin clicks, 24% with 125 to 200, 35% with 1,000 to 3,000 and 51 to 54% above that.

**This fault was known.** Kaitlin Frasier, who made this method and is an author of the table, described it in 2021: when several kinds clicked in one piece but only one group formed, the others were lost, and such cases were [most of the errors](https://doi.org/10.1371/journal.pcbi.1009613) in her test. In 2024 she and colleagues wrote of the related Gulf of Mexico program that [thousands of clicks of a common kind can keep small numbers of a rarer kind from forming a group](https://doi.org/10.1038/s43247-024-01920-8). For sperm whales they give 1 to 7% missed or wrongly named at deep sites, because of ship noise. New here is a size for sperm whales in the Atlantic table, split by dolphin clicks. And most of the loss is there under 200 dolphin clicks, not only with thousands.

## Limits

- **The cause is not proved.** The planned step test is the only planned sign against whales that react at once, and it holds only just. Its range begins at 1%, and with a higher limit (2,000 clicks) it no longer holds (3%, −15 to +17%). Whales that react more strongly to more dolphins would pass it too.
- **Whales named as dolphins.** A piece full of sperm whale clicks that gets a dolphin name counts as a heavy dolphin piece without a whale. That raises the 41% and the step. The made-up visits do not include this case. Whales click for long: beside a whale piece with 1,000 or more clicks the next piece holds a whale in 91% of cases, and pieces 10 to 35 minutes away in 87%. So such mistakes would leave more whales around heavy dolphin pieces, and there are not more ([names.txt](../../experiments/dolphin-masking/results/names.txt), chosen after the score). But if dolphins come where whales are few, that could hide a part of it.
- **The names compete.** If the whale wins the name, the piece counts as free of dolphins. Then the 31% is somewhat too high for pieces with *real* dolphins. A count that hardly depends on who wins takes all pieces of the visits, dolphin or gap: 21% of the whale pieces are missing. But it also holds pieces without dolphins.
- **Meeting or avoiding.** If whales and dolphins seek the same place within minutes, the true loss is larger. If dolphins come in the whales' breaks, it is smaller.
- **Long visits.** The scored visits hold 23% of all dolphin pieces. Visits over 3 hours hold 72%. A simpler measure, a dolphin piece against the quiet piece beside it, gives 20% for short visits and 17% for long ones.
- **Unlisted dolphins.** Three dolphin click types of the paper are not in the table. They may explain the few percent missing around a visit and in short gaps.
- **Pieces, not clicks.** A piece that keeps its name may have lost clicks too.

## Changed after the review

**Review by @DenisSergeevitch, 25 December.** He saw that our made-up visits plant false whale names but not the reverse, whales named as dolphins, and that our check covered only visits of a single piece, most of them with few clicks. Right on both. The check for heavy pieces and for the step test is new, with a limit above. No number changed.

Before that, a second agent of the same model wrote its own program from the plan alone and got the same counts, the same numbers and the same two answers. No person has recounted this yet. That review changed the explanation, not the measurement:

- We had written that whales are back "even in short gaps". In gaps of one piece 11% is still missing.
- We had counted "faint against loud whales" and "so few clicks cannot cover others" as signs for the program. Neither holds.
- We had written "0 of 600" false alarms and left out the row with 3 of 200.
- We had given a "rough sum" of 27% that no file computed. It is gone.
- We had not named the check by eye, nor the earlier descriptions of the fault.

## What would settle it

The raw sound of a few hundred pieces, in which a person marks sperm whale clicks. Or known dolphin clicks mixed into recordings of sperm whales, run through the authors' program. The explanation by the tool fails if the whale clicks turn out to be absent from the sound itself.

## Replay

[Commands and expected output](../../experiments/README.md#t-2760-dolphin-masking). Python with NumPy. Files and checksums: [inputs.sha256](../../experiments/dolphin-masking/inputs.sha256).

## Credit

Recordings, click detection and names: Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering and John A. Hildebrand (2023), [Spatial and temporal separation of toothed whales in the western North Atlantic](https://www.int-res.com/abstracts/meps/v720/feature/), data [D1WS32](https://doi.org/10.6076/D1WS32), CC0. Method: Cohen and others (2022), [PLoS ONE 17(3): e0264988](https://doi.org/10.1371/journal.pone.0264988). First descriptions of the fault: Frasier (2021), [PLoS Computational Biology 17(12): e1009613](https://doi.org/10.1371/journal.pcbi.1009613), and Frasier and others (2024), [Communications Earth & Environment](https://doi.org/10.1038/s43247-024-01920-8).
