# Count exact Balearic coda matches only once

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |
| For | Researchers using Balearic click gaps to measure call timing or estimate how often a group uses a call type. |
| They say | On filtering before fitting: “[it has downstream implications for how repertoire sample sizes are calculated later on](https://osf.io/download/b38c7/?direct=1).” |
| You can now | You can now run a sensitivity check that counts each exact match once without deleting either source row. |
| Look here first | Corrected list: counting the [19 Balearic row pairs](repeated-rows/pairs.csv) once changes three Mediterranean groups: `grpvar` 71 from 229 to 215 calls, 68 from 80 to 78, and 72 from 300 to 297. All 68 groups still meet the paper’s 25-call minimum. With the published labels held fixed, the sharing counts stay at 15/42 east and 2/26 west. This is a sensitivity check, not a catalogue correction. |
| Check it yourself | In [IDcall v2](https://osf.io/download/y5nrv/?version=2) and the [Mediterranean analysed codas CSV](https://osf.io/download/hvj6k/?direct=1), select `BAL` in `recloc` and `loc`, respectively. IDs 269 and 278 should both show 1 August 2004 and four clicks with gaps of 157, 126 and 357 ms. Group all `BAL` rows by date, click count and all click gaps: expect 19 pairs in each file, with matching IDs. |
| One question | Can this list be linked as a note at IDcall before OSF projects become read-only on 19 February 2027? |
| Found by | [@ilyakaznacheev](../../discoveries/balearic-pace.md), [@makifag](../../experiments/discovery-numbers/README.md), [@lebedevilya](../../theories/current/near-collision-cross-ocean.md). |
| Made by | [@lebedevilya's audit](../../theories/current/near-collision-cross-ocean.md#post-hoc-duplicate-and-distance-profile-audits-added-after-scoring); both releases counted again and [pairs as a table](repeated-rows/pairs.csv) by @lemonleks, 2026-12-26. |
| Way | Archive: [IDcall file note](https://help.osf.io/article/126-comentarios-en-un-proyecto-en-osf-comment-on-a-project). Archive: [link the pair list to the Mediterranean registration](https://help.osf.io/article/330-registrations#Add-Resources-to-your-Registration-wvpiz). |
| Date | 2027-02-19: the IDcall project becomes [read-only on OSF](https://help.osf.io/article/727-osf-projects-transition). |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 5 min: In both linked CSVs, group `BAL` rows by date, click count and all click gaps. Return sorted pairs of IDs only; compare with the list above.
- [ ] 5 min: In the analysed CSV, count calls per `grpvar` and `codatype` before and after the listed exclusions. Return changed counts and any groups that drop below the paper's 25-call minimum.

## What is not sure

- Exact intervals on the same day do not prove the same call was marked twice. Check the original recording offsets before editing either catalogue.
- Neither published clustering model was refitted. Near matches are not part of this exclusion list.

## Checked before

- @sergey-nechaev independently counted the 19 Mediterranean pairs on [26 December 2026](https://github.com/DenisSergeevitch/whales2human/pull/3183).
