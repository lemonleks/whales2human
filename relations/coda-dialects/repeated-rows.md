# 33 codas stand twice in the Mediterranean coda table, 25 of them at IDcall too

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |
| For | The authors of the Mediterranean dialect study and the keepers of IDcall, and researchers who count Balearic or Hellenic codas or measure their timing. |
| They say | On filtering before fitting: “[it has downstream implications for how repertoire sample sizes are calculated later on](https://osf.io/download/b38c7/?direct=1).” |
| You can now | You can count each of these codas once. No result of the paper that we counted again changes. |
| Look here first | Corrected list: [the 33 pairs](../../experiments/mediterranean-repeats/repeats.csv) with both numbers, in seven recordings. 19 are equal in every digit, the others differ by 8 ms at most. Without the second rows seven groups shrink, the most `grpvar` 71 from 229 to 215 calls. All 68 groups keep the paper's 25 calls, and identity codas of the other dialect stay in 15 of 42 eastern and 2 of 26 western repertoires. |
| Check it yourself | In [IDcall v2](https://osf.io/download/y5nrv/?version=2) or the [Mediterranean analysed codas](https://osf.io/download/hvj6k/?direct=1) take the rows of `BAL`. `codanum` 269 and 278 both have 1 August 2004 and four clicks with gaps of 157, 126 and 357 ms. On 31 July 2004 the 14 codas 121 to 134 come again as 135 to 148, in the same order and equal in every gap. |
| One question | Do 121 to 134 and 135 to 148 of recording 18 (31 July 2004) mark the same 14 codas? |
| Found by | [@sergey-nechaev, T-3340](../../experiments/mediterranean-repeats/README.md) (all 33 and what depends on them). Before: @DenisSergeevitch ([the first 14](https://github.com/DenisSergeevitch/whales2human/pull/44#pullrequestreview-6458734686)), [@ilyakaznacheev](../../discoveries/balearic-pace.md), [@makifag](../../experiments/discovery-numbers/README.md) and [@lebedevilya](../../theories/current/near-collision-cross-ocean.md). |
| Made by | [@sergey-nechaev](../../experiments/mediterranean-repeats/README.md#the-pairs), 2026-12-26. @abarsegov [found the same 33](https://github.com/DenisSergeevitch/whales2human/pull/3340#issuecomment-8092313303) from the rule alone. Groups and dialects without them counted by @lemonleks, 2026-12-27. |
| Way | Archive: [IDcall file note](https://help.osf.io/article/126-comentarios-en-un-proyecto-en-osf-comment-on-a-project). Archive: [link the pair list to the Mediterranean registration](https://help.osf.io/article/330-registrations#Add-Resources-to-your-Registration-wvpiz). |
| Date | 2027-02-19: the IDcall project becomes [read-only on OSF](https://help.osf.io/article/727-osf-projects-transition). |
| Offered | |
| Came of it | |

This writes a copy of either table without the second rows:

```sh
python3 -I experiments/mediterranean-repeats/repeats.py write TABLE.csv OUT.csv
```

## Small steps for others

- [ ] 15 min: Do you have the recordings? Three more pairs are in doubt and are not on the list: 268/277, 5871/5919 and 1039/1040, 1 to 7 ms apart.

## What is not sure

- The tables do not say why a coda stands twice. Equal gaps on one day are strong evidence and no proof. Whoever has the recordings can tell.
- 14 pairs are not equal in every digit. Seven lie within 0.2 ms, seven within 8 ms and in the order of the first marking. The weakest is 3094 and 3096 (6.1 ms).
- Labels, types and dialects are those of the paper. No model was fitted again.
