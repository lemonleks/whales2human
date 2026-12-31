# Listener data, second archive screen: three open narwhal tag pairs, labelled calls in two; group membership and tag clocks unresolved

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: T-3256, data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Plan](archive-screen-2-plan.md), committed before any search. A dated note in the plan approved downloading only the three figshare call files (about 31 MB). **Two reads fell outside the plan:** 44 KB of beluga `.dtg` headers were range-read before that note was written, and the 124.8 MB Zenodo narwhal file, on which the three pairs rest, was downloaded after it without any note approving it ([deviations](#deviations-from-the-plan)). **Corrected on 26 December 2026** by Claude Opus 5.6: the call labels are under CC BY 4.0, the page said they had no licence ([correction](#licence-correction-2026-12-26)). Sources: [S-NARWHAL-CLICKS](../SOURCES.md#s-narwhal-clicks-scoresby-sound-narwhal-tags-1-s-depth-and-clicking), [S-NARWHAL-CALLS](../SOURCES.md#s-narwhal-calls-labelled-calls-of-three-tagged-narwhals), [S-BELUGA-DTAG](../SOURCES.md#s-beluga-dtag-bristol-bay-beluga-dtags) and the catalogue screen [S-SCREEN2](../SOURCES.md#s-screen2-second-listener-data-catalogue-screen).

## Short answer

- **No collection meets all six usability criteria (U1–U6) of the plan.** The verdict of the plan therefore stands: no usable collection.
- **The closest open candidate, found here and new to this repository:** narwhals (*Monodon monoceros*) tagged with Acousonde sound-and-movement tags in Scoresby Sound, East Greenland. On the file clocks (no common clock is documented), **three pairs overlap in time:** Mára and Thora (2014, 10.0 h), Balder and Eistla (2016, 101.0 h), and Jonas and Mutti (2019, 101.6 h). Each pair was tagged from the same field station on the same day, and the two series of a pair start 43 min, 26 min and 1 h 30 min apart on the file clocks. So the paired whales were in the same area on the same days; nothing shows they were together. The 1 s depth, clicking and buzzing series of all eight whales are open under CC0 (Zenodo 7991775). For one whale in each of two pairs (Eistla, Thora), a second release gives **each call labelled by caller** on the same 1 s timeline: the tagged whale, Eistla's calf, another whale or unknown (figshare 15050277). All 500 of Eistla's labels fall inside Balder's series. Inside the 10 h overlap with Mára, Thora has 32 contact calls of her own and 3 calls of another whale. So for Eistla's own calls we have a known caller, plus the depth of a second tagged narwhal, Balder, before and after each call, over 101 h.
- **The call labels reproduce every count stated in the paper's Results text** (500 sounds in Eistla's record, 94 type E, 54 type C, 104 possible calf sounds, Thora's 586 signals with 426 type T, and more), checked post hoc after the second review. The pre-stated check failed because it named the wrong numbers, and the file ends 93 min before the paper's stated tag-off.
- **Why it is not yet usable:** (U3) nothing documents how the two tags' clocks relate; (U4) nothing in the data or the papers says the paired whales were in one group. Their depth series barely correlate (r = 0.17, 0.06 and −0.09 at zero lag). That is uninformative: whales in one group need not dive in phase, and the clock relation is unknown. The whales were caught in nets on the same days at the same field station, which is not evidence that they swam together after release. Only Eistla and Thora have call labels, and their partners (Balder, Mára) have none.
- **Stage 4, check `found`: not passed.** No listener pattern was scored. Nothing in the progress bar or the discovery table changes.

## A. Narwhal tags (new sources)

**S-NARWHAL-CLICKS.** Carolina S. Marques, Diana A. Marques, Susanna B. Blackwell, Mads Peter Heide-Jørgensen, Chloe E. Malinka and Tiago A. Marques, data for "Narwhal (*Monodon monoceros*) echolocation click rates to support cue counting passive acoustic density estimation". Zenodo [7991775](https://zenodo.org/records/7991775) (CC0; open mirror of Dryad [doi:10.5061/dryad.zcrjdfnj2](https://doi.org/10.5061/dryad.zcrjdfnj2), whose files need a login). `originaldata.txt` has one row per second for eight narwhals: time, depth, clicking and buzzing.

**Row-count check, not stated in advance: matches.** This file was downloaded outside the plan ([deviations](#deviations-from-the-plan)), so no check for it was fixed beforehand. The README states 3,233,313 rows. [`narwhal_pairs.py`](archive_screen_2/narwhal_pairs.py) reads 3,233,313 (3,125,611 with a parseable time, plus 107,702 Balder rows whose time does not parse; the README warns that some times have errors). Whale names, sexes and years agree with the authors' analysis code (Balder and Jonas male; 2013 Freya, 2014 Thora and Mára, 2015 Frida, 2016 Eistla and Balder, 2019 Jonas and Mutti).

| Pair | Year | Both recording (file clock) | Depth r, 1 min means, lag 0 | Best r within ±30 min | r at ±12 h |
| --- | --- | --- | --- | --- | --- |
| Mára & Thora | 2014 | 08-11 16:15 to 08-12 02:15, 10.0 h | −0.089 (600 min) | 0.323 at −25 min | −0.058 / n.a. |
| Balder & Eistla | 2016 | 08-24 13:16 to 08-28 18:14, 101.0 h | 0.172 (6,058 min) | 0.275 at −26 min | 0.082 / 0.068 |
| Jonas & Mutti | 2019 | 08-29 23:26 to 09-03 05:03, 101.6 h | 0.064 (6,097 min) | 0.097 at −26 min | −0.085 / 0.052 |

**Post hoc:** the pair overlaps, the 1 min bins, the 30 s minimum, the lag window and the ±12 h reference were all chosen after the data were open; none is in the plan note. "Best r" is a maximum over 61 lags and is biased upward. The correlations are descriptive only and say nothing either way about group membership. All three best lags fall near −25 min, close to the edge of the searched window; I read that as dive-cycle periodicity, not a clock offset, but it is not tested.

**S-NARWHAL-CALLS.** Audra E. Ames, Susanna B. Blackwell, Outi M. Tervo and Mads Peter Heide-Jørgensen (2021), figshare [10.6084/m9.figshare.15050277.v1](https://doi.org/10.6084/m9.figshare.15050277), data for Ames et al. 2021, [PLOS One 16: e0254393](https://doi.org/10.1371/journal.pone.0254393), "Evidence of stereotyped contact call use in narwhal (*Monodon monoceros*) mother-calf communication". Three files (Eistla, Freya, Thora), 1 s timeline, depth and up to three call columns. **Licence: CC BY 4.0**, by its [DataCite record](https://api.datacite.org/dois/10.6084/m9.figshare.15050277) and figshare's [OAI-PMH record](https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/15050277) (corrected 26 December 2026; the page said "No licence is shown on figshare"). [`narwhal_check.py`](archive_screen_2/narwhal_check.py) counts labels. figshare defines each label as one call that starts in that second, so each label is one call. The runs of consecutive labelled seconds in brackets are kept from the first version; they are not call counts.

| Whale | Tagged whale's calls (contact / pulsed / mixed / tonal) | Calf calls | Other whale | Unknown |
| --- | --- | --- | --- | --- |
| Eistla 2016 | 94 (92) / 98 (89) / 18 (16) / 0 | 104 (contact 54, tonal 21, mixed 23, pulsed 6) | 164 (137) | 22 |
| Thora 2014 | 426 (424) / 57 (50) / 13 (8) / 0 | — | 82 (69) | 8 |
| Freya 2013 | 7 / 6 / 0 / 1 | — | 10 | 2 |

**Sanity check: the pre-stated check failed as written. Against the totals in the paper's Results text, the labels reproduce every count (post hoc).**

- **Pre-stated check B: failed.** It compared Eistla's contact calls with 40, 33 and 7. Those are Table 1's parameter-extraction sample sizes, not totals, so they were the wrong target. The file gives 94 labels.
- **Pre-stated check A, span: does not reproduce.** The file runs from 24 Aug 13:09:07 to 28 Aug 18:14:00. The paper gives 24 Aug 13:07 to 28 Aug 19:47, so the last 93 minutes are missing from the file.
- **Results-text check, post hoc after the second review** ([`review2_checks.py`](archive_screen_2/review2_checks.py), [saved output](archive_screen_2/review2_checks-output.txt), part 1). The file reproduces every count stated in the Results text of Ames et al. 2021 exactly:
  - Eistla: 500 sounds in her record; 148 of the two call types; 210 by Eistla (94 type E, 98 pulsed, 18 mixed); 104 possible calf sounds (54 type C, on 25, 26 and 28 Aug; 21 whistles; 50 calf sounds outside type C).
  - Thora: 586 signals, 426 of them type T.
  - Freya: 26 signals, 7 of them type F.
  - The text's four percentages and four depth summaries also agree: type E 66.0 ± 111.1 m, type C 3.1 ± 5.3 m, pulsed 21.7 ± 68.1 m, mixed 22.4 ± 17.8 m.
  - Thora's first type T call comes 4.4 h after the file starts.
  - Three durations do not quite agree. Thora's record from her first type T call is 101.0 h in the text but 97.0 h in the file (the whole file spans 101.4 h). Freya's silent and calling times are 36.8 h and 31.4 h in the text but 37.2 h and 31.1 h in the file; the sum, 68.2 h, agrees.
- **Check C of the first version is withdrawn.** It summed Table 2 columns. The Methods say one signal can count in several columns (a call can be in a series and also be a response), and the text's own shares use 94 and 54 as denominators (for example, type C in series 46 = 85.2%, responses 20 = 37.0%). So column sums are not call counts. The type E sum of 94 was an artefact of which columns were added. With the bouts column it is 100, and per date 10, 34, 14, 16 and 26 against the file's 10, 34, 14, 16 and 20. The 73 for type C (calls 7 + responses 20 + in series 46) is not a count either. The text gives no per-date totals, so per date there is nothing to check.

Every one of the 104 calf-call labels has at least 60 s of Eistla's depth on both sides (check D, recorded only).

**Status of the call labels.** The plan's rule is that a source whose sanity check does not reproduce the published count is recorded as unverified. The pre-stated check named the wrong numbers. Against the counts the paper actually publishes (Results text), every count reproduces; that comparison was chosen after the review, not in advance. I record S-NARWHAL-CALLS as: **counts verified post hoc against the Results text; pre-stated check failed (wrong targets); the record ends 93 min early.**

**How calls were attributed (from the paper):** two authors judged by eye and ear on spectrograms, using energy and bandwidth. They labelled a call "another whale" when its energy looked different, and they attributed type C to the calf mainly because it answered Eistla's type E. That is an expert judgement made from the sound itself, not an independent identification (compare [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) on caller truth).

**What a later listener test could use:** Eistla's own labelled calls (caller known: the tag wearer), with Balder's depth and clicking before and after each one, over 101 h. Before scoring it would need (i) evidence that Balder was within hearing range and (ii) a clock relation between the two tags. Thora with Mára gives a further 10 h, in which Thora has 32 contact calls and 3 calls of another whale. Jonas and Mutti have no call labels.

## B. Belugas, NCEI accession 0142174 (open, US government)

Manuel Castellote and Aran Mooney (2016), [NCEI Accession 0142174](https://www.ncei.noaa.gov/archive/accession/0142174), Bristol Bay beluga DTags, 76.8 GB of raw `.dtg` audio and sensors, public access. [`beluga_manifest.py`](archive_screen_2/beluga_manifest.py) reads NCEI's manifest (134 files, 76,787,629,026 bytes; MD5 of the four small text and XML files checked). There are **four deployments on four days**: 2011 (dl138a), and 2014 days 237, 238 and 240. Tags were "applied to the beluga while temporarily restrained", one whale at a time. The folder "2014-Whale-4" holds three day-238 files that are byte-identical (same SHA-256 in the manifest) to Whale-3's, so they are copies, not a second tag. **No simultaneous pair (fails U3).** It could serve a single-tag design: the wearer as listener and other belugas' calls as cues. That would need call annotation of the raw audio and a decoder for DTAG-2 and DTAG-3 files. Headers of 11 files (the first 4,096 bytes each) were range-read with [`beluga_heads.py`](archive_screen_2/beluga_heads.py), before the plan's dated note and outside its metadata-only rule ([deviations](#deviations-from-the-plan)). The DTAG-2 header layout of #1949 reads tag 232 and 2011-05-21 for the 2011 deployment, three days after the file name's day 138 (18 May). The DTAG-3 headers do not follow that layout.

## C. Catalogue screen

[`query.py`](archive_screen_2/query.py) ran the plan's fixed terms on 2026-12-23 against the plan's seven catalogues: figshare, PANGAEA, the Movebank Data Repository, DataONE, OSF, NCEI OneStop and Zenodo (species terms). **Not in the plan:** it also queried Dryad metadata, with the plan's 11 terms plus three terms I added (`simultaneously tagged`, `tag pair`, `CATS tag whale`). The Zenodo strings add "acoustic" or "dolphin" to the plan's species-plus-tag terms (`narwhal acoustic tag`, `beluga acoustic tag`, `pilot whale tag`, `beaked whale tag`, `Risso dolphin tag`, `bottlenose dolphin tag acoustic`). Hits per catalogue across all terms: figshare 323, PANGAEA 116, Movebank 5, DataONE 106, Zenodo 150, Dryad 156 (566 distinct identifiers without Dryad; 127 distinct in Dryad). OSF's title filter returned 0 hits or errors for every term. The NCEI OneStop API returned only a total count (106,089) and ignored the query, both for a GET with `q` (first run) and for the POST with `queryText` in the committed script (second run, the one reported here). NCEI was therefore searched by web search instead. Each query returns at most one page: 50 results for figshare, Dryad, OSF, PANGAEA, Movebank and DataONE, and 25 for Zenodo, the unauthenticated maximum. **Twelve queries reached the cap and were cut**, so these counts are lower bounds ([saved output](archive_screen_2/review2_checks-output.txt), part 4): figshare `DTAG`, `Risso` and `acoustic tag whale`; PANGAEA `Risso`; DataONE `Risso`; Dryad `tag pair`; and all six Zenodo queries. The raw replies are kept outside the repository. Leads with tags on toothed whales, checked one by one (beyond section A and B):

| Lead | Holds | Two tags recording simultaneously (as reported)? | Access | Status |
| --- | --- | --- | --- | --- |
| Kok et al. 2020, J Exp Biol 223: jeb207878, long-finned pilot whales, Norway 2009–10 | DTAG pairs gm137, gm138, gm158; "tagged whale pairs were always two individuals from the same group"; calls marked as the tagged whale's "or an individual in its close vicinity" | **Yes, 3 pairs** (as reported by a fetch agent from the journal page; the pair statement came from a summarised part, not a verbatim quote); clock drift known for 1 of 3 | No data statement or repository found on the journal page | Request (St Andrews / Leiden / 3S) |
| Alcázar-Treviño et al. 2021, Proc B 288: 20201905, beaked whales | `Blainvilles_per_min.xlsx` (46 KB) per-minute data; figshare supplement is a PDF only | Yes (group members) | Dryad CC0, files need a login | Echolocation only, no social calls (fails U5) |
| Narwhal noise exposure, Dryad [8gtht76tq](https://doi.org/10.5061/dryad.8gtht76tq), and prey capture, Dryad [15dv41p1f](https://doi.org/10.5061/dryad.15dv41p1f) | 1 s depth and buzz times for 6 and 3 narwhals | Not checked (same field programme as A) | Dryad CC0, files need a login (README download returned 401 without login on 2026-12-23) | Buzzes only |
| Narwhal habitat, Dryad [zcrjdfn81](https://doi.org/10.5061/dryad.zcrjdfn81) | `Acou_data_13-18.txt` (320 MB) from 16 Acousondes | Unknown | Dryad CC0, login | Content unverified |
| Icelandic killer whales, Dryad [tmpg4f59x](https://doi.org/10.5061/dryad.tmpg4f59x) | `Focal_slurps.csv`, `NonFocal_slurps.csv`, video scores (small tables) | Not stated | Dryad CC0, login | Feeding sounds, not calls |
| DECAF AUTEC beaked whales, DTag plus seafloor array (DataONE) | Array presence and DTag | Array plus one tag | Not checked further | Echolocation only |
| Bottlenose dolphins, cheap wearable tags (Frontiers Mar Sci 2022, 915168) | Supplementary tables and figures only | Unknown (likely captive) | figshare | No event data |
| Captive dolphins, cooperative task (Dryad 931zcrjjm; Zenodo 4566054 mirror) | Three videos only | Yes (captive dyad) | CC0 | No event data |

Already screened elsewhere and not repeated: the leads of [#1949](https://github.com/DenisSergeevitch/whales2human/pull/1949), [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476), [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575), [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) and issue #1062. *(Added 25 December, after the screen.)* [#2797](https://github.com/DenisSergeevitch/whales2human/pull/2797), merged that day, added six tagged narwhals of the same Greenland programme as [S2797N](../SOURCES.md#s2797n-narwhals-ship-and-air-guns) (buzz starts and ship distance; its entry says no clock, no depth, no sound). It was not screened here for pairs. *(Added 26 December.)* Seven further regional metadata searches for paired sperm whale tags with sound, merged on 25 December, found no usable release ([#2913](https://github.com/DenisSergeevitch/whales2human/pull/2913), [#2915](https://github.com/DenisSergeevitch/whales2human/pull/2915), [#2932](https://github.com/DenisSergeevitch/whales2human/pull/2932), [#2935](https://github.com/DenisSergeevitch/whales2human/pull/2935), [#2941](https://github.com/DenisSergeevitch/whales2human/pull/2941), [#2954](https://github.com/DenisSergeevitch/whales2human/pull/2954), [#2989](https://github.com/DenisSergeevitch/whales2human/pull/2989)). Web searches for simultaneous tags on belugas, Sarasota bottlenose dolphins, short-finned pilot whales (Tenerife, Hatteras), melon-headed whales (Kaplan et al. 2014) and Norwegian killer whales (Selbmann et al. 2023) found no open event-level pair data. The Selbmann paper page and the PMC copies of two narwhal papers refused automated fetches. Ames et al. 2021 was read through the Europe PMC API instead.

**Group membership in the papers.** No paper read here puts any narwhal pair in one group. Ames et al. 2021 (saved full text) covers Eistla, Thora and Freya and their calls. Blackwell et al. 2018, [PLOS One 13: e0198295](https://doi.org/10.1371/journal.pone.0198295), covers six of the whales and gives the tagging days (Thora and Mára on 11 Aug 2014, Eistla and Balder on 24 Aug 2016), but never says that two tagged whales were together or recorded each other. Its only companion is Eistla's untagged calf. The branch's saved copy of Blackwell et al. 2018 is a failed fetch (a 150-byte server error), so this reading rests on the online full text at Europe PMC, read during the second review and again for this fix; no copy was saved. The 2019 pair (Jonas, Mutti) appears in neither paper; for it there is only the data release and its README.

## Claim limits

- "Overlap" and "simultaneous" use the file clocks as given. Nothing documents a common clock. If the clocks were set to different time zones or drifted, the overlaps shift, but 101 h overlaps cannot vanish under hour-scale errors. The whales of a pair were tagged from the same station on the same day, and their series start 43 min, 26 min and 1 h 30 min apart. That puts them in the same area on the same days; it does not show they were together.
- Group membership (U4) is unknown. The weak depth correlations say nothing either way: whales in one group need not dive in phase, and periods within hearing range are not ruled out.
- The call labels are expert judgements from the sound, with no independent identity check. I count them but do not redistribute them.
- 107,702 Balder rows have unparseable times and were left out of the spans and correlations. The authors' code repairs some of them (`01_data_processing.Rmd`), which I did not run.
- Catalogue coverage is incomplete: OSF and NCEI APIs did not return usable results; Dryad files need a login; institutional repositories were covered only through web search. Twelve queries were cut at the one-page cap. Dryad and three of its terms were not in the plan.
- Two reads fell outside the plan: the beluga header range-reads and the Zenodo narwhal file ([deviations](#deviations-from-the-plan)). The three narwhal pairs rest on the Zenodo file.

## Post hoc after review (2026-12-23, after the results commit)

A blind reviewer subagent raised eight points. None changes the verdict (no usable collection).

**Fix 1, cross-check of the two narwhal releases** (new script [`narwhal_xcheck.py`](archive_screen_2/narwhal_xcheck.py)). Eistla and Thora appear in both releases.
- **Thora:** the call file and the click series share all 365,067 seconds, and depth is identical on every one.
- **Eistla:** the click series holds 363,480 seconds, all present in the call file with identical depth. The call file adds 414 seconds at the start (13:09:07 to 13:16:00).
- **Shift test:** on a sample of about 20,000 seconds, depth agreement is best at a shift of 0 s for both whales (20,194 of 20,217 and 20,282 of 20,282 within 0.5 m).

So the call labels sit on the same timeline as the CC0 click series of the same whale. This does **not** settle U3, because the open question is how the two tags of a pair relate (Balder's clock against Eistla's). Both releases end Eistla at 28 Aug 18:14:00, so the 93 minutes missing against the paper's stated tag-off are missing from both.

**Fix 2, pair coverage.** Counted as seconds with a parseable row on both tags: Mára & Thora 35,995 s (10.0 h), Balder & Eistla 363,480 s (101.0 h), Jonas & Mutti 365,825 s (101.6 h), the same as the min/max spans. Balder's 107,702 unparsed rows are rows 645,000 to 752,701. Their times run from '09/01/2016 00:00' to '09/02/2016 05:55' (no seconds field), after Eistla's record ends, so they do not touch the overlap. Every whale except Freya was parsed month-first. Day-first parsing would place Eistla in a different month from the call file, whose dates agree.

**Wording fixes.**
- "were recording at the same time" now reads "overlap in time on the file clocks".
- "no sign of one group" now reads "uninformative".
- The pair-correlation choices are labelled post hoc.
- The NCEI text says what the committed script sent.
- Result caps per query are stated.
- The Kok et al. table cell notes that it rests on a summarised part of the page.

**Not changed.** The reviewer questioned the model name. This branch was written by Claude Opus 5.5, which matches the commit attribution.

**Replaced wording:**
- "On the timestamps as given in the files, three pairs were recording at the same time" (short answer).
- "…and their depth series barely correlate (r = 0.17, 0.06 and −0.09 at zero lag)." (short answer, U4).
- "The correlations are descriptive only. They do not show the pairs diving together." (section A).

## Post hoc after the second review (2026-12-23 to 2026-12-25)

An independent reviewer reran the narwhal and beluga scripts on the local copies, recounted the narwhal numbers with separate code, and raised seven points. The verdict stands: no usable collection, and Stage 4 Listener `found` not passed. Nothing new was downloaded for these fixes. New counts come from a new post hoc script, [`review2_checks.py`](archive_screen_2/review2_checks.py), with [saved output](archive_screen_2/review2_checks-output.txt). The plan and the earlier scripts are unchanged.

### Deviations from the plan

The plan allows only metadata and file lists unless a collection passes U1–U6. Its dated note approves one exception: the three figshare call files (about 31 MB). The order of events on 2026-12-23, from the commit times and the local file times (same clock):

| Time | Step | Covered by the plan? |
| --- | --- | --- |
| 11:43 | Plan committed | — |
| 11:44–11:49 | First catalogue run. Zenodo 7991775, the open mirror of the narwhal Dryad set, is among its hits | Yes (metadata) |
| 11:53–11:54 | NCEI beluga manifest and four small metadata files | Yes (metadata) |
| 11:53–11:54 | First 4,096 bytes of 11 raw beluga `.dtg` files (44 KB) | **No.** These are bytes of data files, read before the note was written |
| 11:57 | Dated note committed | — |
| 11:58 | The three figshare call files | Yes (the note) |
| 11:59–12:00 | Zenodo `README.md` and `originaldata.txt` (124.8 MB), by `narwhal_pairs.py` | **No.** No note approved it, and the collection does not pass U1–U6 |
| 12:04 | Results commit | — |

So the earlier statement that the note came "before any data file was downloaded" was wrong. The three-pair finding rests on the Zenodo file, and its row-count check was not stated in advance. The file is open under CC0 and its MD5 matches Zenodo's, so I keep the numbers. They come from a download the plan did not allow, and they should be read as exploratory.

### Fixes

- **Call-label sanity check (section A).** The first version read Table 2 as totals. The Results text states the totals, and the file reproduces them all. For Eistla they are 500, 148, 210, 94, 98, 18, 104, 54, 50 and 21; for Thora 586 and 426; for Freya 26 and 7. Four percentages and four depth summaries also agree. The 73 came from adding Table 2 columns that overlap. Thora's 101.0 h and Freya's 36.8 h and 31.4 h do not quite match the file (97.0 h; 37.2 h and 31.1 h). Check C is withdrawn, and the source status is stated in section A and in SOURCES.md. The runs in brackets are not call counts, because each label is one call.
- **Two pairs have labelled calls, not one.** Inside the 10 h overlap with Mára, Thora has 32 contact calls and 3 calls of another whale. All 500 of Eistla's labels fall inside Balder's series. 494 of them fall inside the overlap of the two click series, because Eistla's call file starts 414 s before her click series.
- **"At once" is now qualified.** It means simultaneous on the file clocks, in the same area on the same days, not shown to be together. The two series of each pair start 43 min (Mára, Thora), 26 min (Balder, Eistla) and 1 h 30 min (Jonas, Mutti) apart. This is changed in the short answer, the claim limits, DISCOVERY_REVIEWS.md, LOG.md and the PR text.
- **Catalogue screen.** Dryad and its three added terms are labelled as not in the plan. All twelve capped queries are listed.
- **Related work.** The reviewer reports that #1476 had already queried figshare, OSF, Zenodo, Dryad and DataCite for sperm whales. I could not recheck this without new downloads. So the PR text and LOG.md now say this screen adds species and terms, not archives that no one had searched. On 25 December #1950 is merged and #1949 is open.
- **Blackwell et al. 2018.** The branch's saved copy is a failed fetch. The group-membership statement now says it rests on the online full text (section C).
- **Private paths.** The frozen plan names a local data folder twice. As a frozen file it stays unchanged. No other committed file names one, and neither does the PR text.

**Replaced wording:**
- Title: "three open narwhal tag pairs, one with labelled calls; group membership and call licence unresolved".
- Header: "A dated note was added before any data file was downloaded."
- Section A: "**Sanity check, passed.** The README states 3,233,313 rows." (Zenodo row count).
- Section A: "counts labelled seconds (runs of consecutive seconds in brackets)".
- Section A: "**Sanity check, mixed.** Three checks:" and check C, "Table 2's type E emissions sum to 9 + 6 + 40 + 39 = 94, which matches the file total exactly. Per date it does not match: the file gives 10, 34, 14, 16 and 20 against Table 2's 6, 34, 13, 15 and 26."
- Section A: "The calf-call count does not match the 73 type C emissions of Table 2 under either label set (contact 54; contact + mixed 77)."
- Section C: "ran the plan's fixed terms on 2026-12-23 against figshare, PANGAEA, the Movebank Data Repository, DataONE, OSF, NCEI OneStop, Zenodo (species terms) and Dryad (metadata)" and "Terms that reached the cap (for example figshare `DTAG`, `Risso`; Dryad `tag pair`) were cut".
- Section C table: "Two tagged at once?".
- Claim limits: "\"Recording at the same time\" uses the file clocks as given." and "Weak depth correlations argue against close association for most of the overlap; they do not rule out periods within hearing range."

## Licence correction (2026-12-26)

This page, the plan's note, SOURCES.md, LOG.md, DISCOVERY_REVIEWS.md and the PR text said that figshare 15050277 has no licence. That was read from the licence field of figshare's article API, which is empty. The [DataCite record](https://api.datacite.org/dois/10.6084/m9.figshare.15050277) and figshare's own [OAI-PMH record](https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/15050277) both list CC BY 4.0 (read 26 December 2026). The figshare web page was not seen. The three files were fetched on 23 December without a login, so the call labels meet U1.

**The verdict is unchanged.** Nothing documents how the two tags' clocks relate (U3), and nothing shows that the paired whales were together (U4). No count changes. The rows are still not redistributed.

**Replaced wording:**
- Title: "three open narwhal tag pairs, labelled calls in two; group membership and call licence unresolved".
- Short answer: "(U1) the call labels state no licence".
- Section A: "**No licence is shown on figshare.**" and "(iii) the call licence".
- Claim limits: "and they carry no stated licence".

## Downloader correction (2026-12-29)

`narwhal_pairs.py` and `fetch_narwhal.py` replaced a file of the same name whose contents differed, although the instructions said that files are fetched only if missing. @DenisSergeevitch found this in review. Both now look at all their file names before any download. They reuse a verified file, stop with an explanation at any other file of that name and leave it unchanged, and never replace a file that appears during a download. `beluga_heads.py` had the same fault and now stops too. An independent review of the first fix found that it failed on disks without hard links; that is corrected as well. [`check_downloaders.py`](archive_screen_2/check_downloaders.py) tests this offline, including an unrelated `README.md` that stays byte-identical. No count changes: the files behind this page passed the same MD5 checks.

## Reproduce

See [experiments/README.md](README.md#second-listener-data-screen).
