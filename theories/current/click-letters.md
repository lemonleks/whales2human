# T-2776 · One alphabet of click sounds can be applied in three seas

**Whether whales share these sounds is untested.** We sorted single clicks by sound alone into five letters, and clicks off Dominica, the US Atlantic coast and Hawaii fill all five. But [quiet moments without a click fill them too](#why-this-does-not-show-sharing). The few known callers we could compare inside one day do not clearly differ.

**A warning for anyone comparing spectra on tags.** Our first recipe showed a whale changing its letters between diving and rising. Most of that was made by the recipe.

*Corrected 24 December 2026 after review: the first version said that the letters are shared, and blamed one step of the old recipe for the dive difference. The times of 19 recordings were also wrong.*

24 December 2026 · exploratory, reused recordings · @crimeacs with Claude Code · [#2776](https://github.com/DenisSergeevitch/whales2human/pull/2776) · [Plan](../../experiments/click-letters/plan.md) · [Table, programs, replay](../../experiments/click-letters/README.md) · [Output](../../experiments/click-letters/check.txt)

## The letters

| Letter | Sounds like | Strongest pitch | Dominica | US Atlantic | Hawaii |
| --- | --- | --- | ---: | ---: | ---: |
| A | low thud | about 1 kHz or lower | 13% | 6% | 20% |
| O | thin, quiet in the middle | 6 to 7 kHz | 16% | 6% | 5% |
| U | middle knock | 2.3 to 2.6 kHz | 10% | 37% | 38% |
| E | high tick | 7 kHz | 29% | 23% | 15% |
| I | bright and full | about 4 kHz, strong to 7 | 32% | 28% | 22% |

Columns give the share of 22,200 clicks. The letters are regions on a slope, not separate islands. **Five is our choice, not the whales'.** Sorting makes the sound of a letter alike across seas by design. The shares differ, but so do recorders, distances and the directions whales faced, so they are not evidence of dialects.

These are not the [published coda vowels](https://doi.org/10.1162/opmi.a.252) *a* and *i*, which count spectral peaks. No letter or symbol has a known meaning.

## Why this does not show sharing

- **Quiet moments pass the same test.** We gave letters to 18,438 random moments without a click, in 410 of the same recordings. They fill all five letters in every source (smallest share 4%). With the rhythm marks of real clicks they give 27 of 30 symbols in all three areas, as many as the clicks. [Program](../../experiments/click-letters/control.py) · [output](../../experiments/click-letters/control.txt)
- **So does chance.** If letter and mark had nothing to do with each other, 27 symbols would also be expected.
- **Few encounters.** The Atlantic clicks come from 11 encounters and the Hawaiian ones from 17 (days at most one apart count once). A letter is used at least five times in 4 to 10 of the Atlantic encounters and 6 to 14 of the Hawaiian ones.

A test of sharing needs a result that quiet moments and other sounds fail.

## Sound and rhythm together

A symbol is a letter plus a mark for the time to the next click: `b` under 75 ms, `s` under 160, `m` under 290, `l` longer, `.` for the last click and `+` for a last click that comes late. These are the marks of our [first alphabet](https://huggingface.co/datasets/crimeacs/OpenWhale). The limits are ours. A seventh mark there, for a lone click, does not occur here, because we kept calls of three clicks or more.

- **27 of 30 symbols** were used at least five times in each of the three areas. The other three are late endings, which are rare. This is what chance gives, see above.
- **Sound and rhythm are nearly separate.** The mark tells .04 to .13 bits about the letter, which itself carries about 2 bits. Much of that comes from calls that keep one letter: with letters shuffled inside each call it is .03 to .11. The rest is small but beyond chance (p from .001 to .003).
- **An example.** Two calls of Atwood are both written E E E E E by sound. Going down the marks are `s s b b .` (1+1+1+1+1 rhythm), going up `l l m m .` (1+1+3). Here the rhythm differs, not the sound.

## The difference that our recipe made

Atwood (IDN 5586, tag sw061b), calls deeper than 60 m:

| | Down, 11 calls | Up, 17 calls |
| --- | ---: | ---: |
| Old recipe, share of dull letters | 84% | 14% |
| New recipe | 95% E, 3% I | 68% E, 32% I |

The old recipe subtracted each click's own background and cut everything more than 48 dB above it. The new one has no cut, one background for each recording, and its own five letters. To see which step mattered, we kept the old six letters and changed one step at a time:

| Old letters, share of dull ones | Down | Up |
| --- | ---: | ---: |
| Our first recipe | 84% | 14% |
| Only the cut removed | 36% | 0% |
| Only one background for each recording | 19% | 1% |
| Both | 2% | 0% |

**Both steps made the difference**, and the cut alone is not the cause. A gap remains, 95% against 68% E with the new recipe. It rests on two descents and one ascent of one whale.

| Same click, same letter | Old | New |
| --- | ---: | ---: |
| Two hydrophones, US Atlantic (2,470 clicks) | 72% | 82% |
| Two hydrophones, Hawaii (1,427) | 49% | 59% |
| Water noise added 30 dB below the click (858) | 64% | 81% |

## Do whales differ?

We gave a name to a call only if its clicks fit the published table. Four whales have at least four such calls (91 calls). Shuffling callers inside a day, the whale explains 2.5% of the mix of letters against 1.2% by chance, p = .10. Atwood was alone on its day and adds nothing to this comparison.

**One lead.** Scar (IDN 5727) used only I in 8 of 8 named calls on three dates. Without Scar the figure is 0.2% against 0.8% by chance. We saw this after looking. In one further call, measured at the published click times, 3 of 5 clicks were I. Scar was a [juvenile male](role-from-voice.md) in 2005, so a smaller head may explain it. In the 1+1+3 rhythm alone, the difference between whales has p = .048, again with Scar.

## Movement

- **Speed:** at 2 m/s pitch shifts by .13%. Our steps are 13%.
- **Depth:** Atwood's strongest pitch is 7.1 kHz below 60 m and 3.8 kHz above 20 m. This agrees with the shift of pitch with depth in [T-1783](two-kinds.md). It failed the rule we set for a correction, so we made none. Comparisons of letters should match depth.

## What would change our mind

The [next test](../../experiments/click-letters/plan.md#next-test-fixed-now) needs new calls of Scar beside other whales of similar size. A second population with named callers could show dialects that we cannot see.

**Limits.** Named callers come only from Dominica. Our detector chose the clicks, and 8,778 clicks of the first alphabet still wait for their recordings. A letter depends on the background chosen: in one call of Scar left out here, the share of I ran from 0 to 100%.

Sources: [S01](../../SOURCES.md#s01-dominica-dialogues), [S04](../../SOURCES.md#s04-may-recordings), [S06](../../SOURCES.md#s06-depth-and-posture), [S07](../../SOURCES.md#s07-wham-clips), [S08](../../SOURCES.md#s08-hawaiian-array), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S62R](../../SOURCES.md#s62r-remote-codas), [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SANCTPM05](../../SOURCES.md#sanctpm05-sanctsound-at-gardner-pinnacles).
