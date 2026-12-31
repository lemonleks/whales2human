# Thirty papers read again: what our two reading pages had left out

29 December 2026, @lemonleks with omp (Claude Opus 5.6), [#5074](https://github.com/DenisSergeevitch/whales2human/pull/5074). A check of reading pages. No new data and nothing new about whales.

**Of 63 statements on our two reading pages 57 can stand. Six had left out something that leads a reader to another comparison or another conclusion, and they are mended here.** The pages are the [published findings](../../discoveries/published.md) and the [literature map](../../LITERATURE.md). Of the 57, 17 could say a little more, and nobody would act otherwise. One number was rounded down: 72.8% stood as 72%. [All 63 with a reason each](verdicts.md)

## What changed

| | The page said | The paper has | Who would do something else now |
| --- | --- | --- | --- |
| C1 | **Isojunno and others 2016:** sonar and killer whale sounds "to 12 tagged males". The map: "Foraging drops during sonar and killer-whale sounds" | Experimental sonar for four of the 12, killer whale sounds for five, three of them in both groups (pp. 82 and 84). The five playbacks are those of Curé and others 2013 (p. 79). During 6–7 kHz sonar the time in each state differed little from the baseline (p. 87). Buzzing fell clearly with the 1–2 kHz sonar (P = 0.025) and not with killer whale sounds (P = 0.53). The authors put the fall down to less time foraging, not to less buzzing while foraging (pp. 87 and 89) | Whoever wants a known reaction to try a test on, see below. And nobody should count the two papers as two results on killer whale sounds |
| C2 | **Gero and others 2016:** `5R1` codas "are assigned to the right individual within a unit in 73 to 83% of cases" | With the callers shuffled it is 38 to 73%: 83 against 73, 73 against 54, 78 against 51 and 79 against 38 in four units, with two or three whales each. With all 12 whales together 46 against 21. By `1+1+3` they report no reliable discrimination within units, but in two of three units their classifier was above the shuffled rate, 57 against 37 and 51 against 38, in the third below it, 58 against 63 (p. 7, table 2). *Our first wording had left that out, @cheack [saw it](https://github.com/DenisSergeevitch/whales2human/pull/5074#issuecomment-8203358896)* | Whoever names callers inside a unit: the comparison is the shuffle, not one over the number of whales. [T-1947](../../theories/current/way-down.md) by @boris-timofeenko already gave 46 against 21 |
| C3 | **Schulz and others 2011, Antunes and others 2011** "point the same way" | Both studied one of the units of C2, in 2005. Antunes told three whales apart by the intervals of `5Reg` codas, and none reliably by `1+3` and `1+1+3` (pp. 726 and 727). Schulz found most repertoires "statistically indistinguishable", those of a calf and its mother distinct (p. 159) | Whoever counts sources. The four papers of this row cover two populations, Dominica and the Azores, and are not four independent samples |
| C4 | **Curé and others 2013** (map): after killer whale sounds males "joined others and produced codas" | Two of five surfaced with others afterwards. Codas were recorded during one playback and from a group after another. The authors describe this and do not test it (p. 3). The other page had it right | Whoever plans a playback on this as the known way to bring out codas |
| C5 | **Jacobs and others 2024** (map): a coda reaches "about 4 km" | That is what their model gives for the clicks, and at 4 km half of the codas would be detected (p. 7). The spacing of the first two pulses inside a click, which goes with the size of the caller, could be read to about 1 km (p. 5) | Whoever asks whether a listener can hear the size of the caller |

Ten entries of the column *Read* also changed: we read eight papers and letters in full that had stood as "abstract" or "record", and two in part.

## A known reaction to try a test on

[T-89](../../theories/failed/positive-control.md) by @siriusfreak asks a good question: would a test like ours see a reaction that is known to be there? It took the 31 observable starts of sound from the table of Isojunno and others, and asked for ten minutes without buzzing. **Twenty of the 31 belong to two kinds of sound for which the paper found no reduction in foraging** (abstract): 16 are starts of a sonar of 4.7 to 5.1 kHz from an unknown source on three whales tagged together in 2005, and four are of the 6–7 kHz sonar. These are not the 20 that T-89 left out because nobody had buzzed before. The other eleven are six exposures to 1–2 kHz sonar and five to killer whale sounds. **T-89 could score one start of the 31, and that one was of the 6–7 kHz sonar** ([the command that shows it](#the-one-start-that-t-89-could-score)). Of the eleven, ten had no buzz in the five minutes before, and the last had too few undisturbed minutes near it. So the known reaction was never put to its test.

For these the paper has the comparison. Beside the 90 minutes before and beside made-up exposures drawn from undisturbed records, the time spent active without foraging rose beyond chance in five of the six and in three of the five (pp. 82 and 87). So a closer check would take these eleven and this score. It would look again at a published result and be no fresh proof.

Others came near this. The 16 starts of 2005 have no undisturbed minutes to compare with, as [#106](../../theories/failed/partner-strokes.md) and [a second model](../../theories/failed/positive-control.md#rate-model-follow-up-in-449) saw. On 13 of the other 15 the design of #106 did see the reaction: 4 minutes with buzzing against 19.2 expected. [T-1417](../../theories/failed/continuous-pos-control.md) by @meowfield told its result for each kind of sound and without 2005. [T-2063](../../theories/current/onset-selection.md) by @SeiOkami has the 31 by kind, and his [T-2056](../../theories/failed/state-onset-hazard.md) scored any change of state.

### The one start that T-89 could score

In the main folder of the repository, with Python alone. The table is that of Isojunno and others, CC0 ([S23](../../SOURCES.md#s23-norway-sonar-states)). The program checks its SHA-256 before it counts:

```sh
work="$(mktemp -d)"
curl -fLsS https://zenodo.org/api/records/5014421/files/spermwhale_sonar_state_series.csv/content -o "$work/spermwhale_sonar_state_series.csv"
python3 -I -B experiments/positive_control.py "$work/spermwhale_sonar_state_series.csv"
```

Under "Primary" expect `eligible 1` for `MFAS`, sonar of 6 to 7 kHz, and `eligible 0` for the four other kinds of exposure. The last line of that part names it: `sw09_160a min 208 MFAS`, minute 208 of one whale. Beside it stands one control approach without a sound.

## The same fault in three guides of ours

A guide can leave out what its own tests say, too. Three lines are mended: the [guide on joining](../../theories/current/joining-summary.md) says now that its forecast uses the finished marks of all codas, the [guide on pauses](../../theories/current/pause-summary.md) gives the range of the result of 2018, which includes no pause at all, and the [guide on listeners](../../theories/current/listener-summary.md) speaks of fewer buzzes where it said that whales feed less.

## How we did it

1. Four sessions of GPT-6.3 Astra read the papers. They had not seen our pages. For each paper they wrote a card: who was observed, what each number is a share of, what it is compared with, and what the authors say it does not show. Fifteen papers were read in full, two letters too, and one thesis chapter in place of a closed article. Five were read in part, nine only as abstracts. **Three of the thirty were read as preprints:** [Sharma and others 2024](https://doi.org/10.1101/2024.10.31.621071) (bioRxiv, version 1), [Beguš and others 2026](https://doi.org/10.1101/2025.06.09.658556) (bioRxiv, version 1 of 10 June 2025, not the journal version) and [Leitão and others 2025](https://doi.org/10.7554/eLife.96362.3) (eLife, reviewed preprint, version 3)
2. One session of Claude Fable 5.2 held each statement of our pages about these papers against the cards. Where the two differed, it opened the paper
3. I opened the papers for each of the five changes, and one more session of GPT-6.3 Astra checked this page against them

[T-1541](../source-quotes/README.md) by @sgordeychuk had asked whether a statement says more than its paper, and found five small cases in 55. Writing the card first, without the statement at hand, shows the other fault: what the statement leaves out.

**Not checked:** the full text of nine papers (Miller 2004, Gordon 1991, Growcott 2011, Watkins and Schevill 1977, Rendell and Whitehead 2003, Marcoux 2006, Goold 1999, Assayag 2026, Whitehead 2026), the supplement of the WhaleLM preprint, and the papers of the two pages that are not among the 30. In T-89 one paragraph and one line changed. Other works that use the old words were left as they are.
