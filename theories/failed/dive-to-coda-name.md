# T-2945 · Neither of two confident cross-context matches identified the photographed whale

**A gallery built from tagged codas gave seven correct nearest names on 23 eligible echolocation files and no correct name at the strict cutoff.**

## Crossing the boundary between social calls and dive clicks

[The within-coda test](https://github.com/DenisSergeevitch/whales2human/pull/1734) found strong ranks between repeat deployments. Here each animal's numerical ID links two different sources of evidence. A reference uses pulse spacing from the first three clicks of each eligible social coda recorded on an attached tag. The query uses the published phase peak of a file associated with a photograph at a dive. The comparison learns no offset between instruments or contexts and excludes the dive's entire calendar date from the gallery.

Of 3,933 rows the filters retain **1,161 codas on 18 tags, 13 dates and 13 IDs**. Among the exclusions, 39 fail the conservative attachment interval and 90 are possible cross-tag duplicates. In the output, tag counts are before the five-coda minimum. One tag with a single usable row falls out. Motion-based attachment boundaries are approximate and cannot validate every focal label.

Of the 39 files, 23 have a reference for their photographed animal (eight IDs over 13 dates) and 16 do not. The nearest name receives seven points out of 23. Equal-date scores are 26.28% versus 7.74% for uniform choice. Apparent discrimination does not make a safe decision rule.

## The false matches matter

At ≤.050 ms to the nearest name and ≥.100 ms to every rival, both issued names are wrong, on **the same date, April 22, 2016**. The other 21 known and all 16 absent cases abstain. Masking the true name in each known query still yields two wrong accepts. These are overlapping challenges.

Restricting to names seen anywhere on the photo worksheet is an oracle check. It gives 38.64% versus 43.94% uniform by date on 20 known cases. Using only earlier deployments yields 29.17% versus 9.58% on 16 known files, with four strict errors on known cases and four on absent cases. Omitting sw106a leaves the primary nearest score unchanged but introduces two wrong names on absent cases.

These failures can arise from body size, measurement differences, changes with orientation or age, a misassigned coda, or a different whale clicking near the photographed animal. Neither a successful name nor an error resolves which explanation applies.

## Checks and limits

A separate dataframe implementation with a maximum-gap distance screen reproduced the 18 reference tags, 1,161 codas, 23 known cases, seven correct nearest choices and both strict errors.

Acquire independently localized social and dive clicks from the same photo-identified individuals before calibrating across contexts.

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2945](https://github.com/DenisSergeevitch/whales2human/pull/2945). [Plan](../../experiments/dive-to-coda-name/plan.md) · [Replay and credits](../../experiments/dive-to-coda-name/README.md) · [Results](../../experiments/dive-to-coda-name/result.txt).
