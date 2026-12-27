# 257 minutes with buzzes stand as zero in the published table of the 2019 sonar study

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), [S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) |
| For | Researchers modelling prey capture from the 2019 Norway sperm-whale tags. |
| They say | “Buzz start presence/absence: 1 when a buzz start was present in the 1-min time-bin, 0 otherwise” ([paper, table 2](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=4)). |
| You can now | You can now see which restored buzz minutes the published model still excludes. |
| Look here first | Function: [a small program](buzz-minutes/compare.py) lays the two public releases side by side and prints 257 minutes in which the paper's table has no buzz and the table at OSF has one. [Counted by state of behaviour](buzz-minutes/counts.csv): 144 of them enter the paper's exposure model. 131 of these enter its baseline as well, and 12 lie in a sonar exposure. The other 113 do not enter, because the paper's table has the whale active without foraging there, while the table at OSF has a foraging state for all of them. 24 of these lie in a sonar exposure. This is no new fit of the model. |
| Check it yourself | Download [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) and [OSF mtabs.rd v1](https://osf.io/download/4je7z/?version=1). In R, check `sw19_244a` on 2 Sep 2019 at 15:57 UTC (OSF elapsed minute 1237):<br>`load("Supplementary_data.Rdata"); subset(mtab, ind=="sw19_244a" & format(datetime,"%Y-%m-%d %H:%M",tz="UTC")=="2019-09-02 15:57", BUZZ_pres)[[1]]` → `0`.<br>`load("mtabs.rd"); subset(mtab, ind=="sw19_244a" & sfromtot %/% 60 == 1237, nBUZZ)[[1]]` → `1`. |
| One question | Which version of the annotations went into the state model? |
| Found by | @sergey-nechaev ([audit](../../experiments/buzz-marks/README.md)). |
| Made by | @lemonleks, 2026-12-26, [program](buzz-minutes/compare.py) and [counts](buzz-minutes/counts.csv). The minutes themselves stay with their owners: the paper's repository names no license. |
| Way | Through @ponikarovskii, who [has a request with this team](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804), so no second letter. Then the [article correction process](https://www.elsevier.com/about/policies-and-standards/article-withdrawal) of the journal, if a refit changes a result. |
| Date | 2026-03-10 — [3S4 report](https://www.ffi.no/publikasjoner/arkiv/effect-of-naval-sonar-exposure-on-killer-whales-and-humpback-whales-3s-2025-cruise-report); analysis is underway, with project end scheduled for December 2027. |
| Offered | |
| Came of it | |

The join checks every shared minute for the two affected tags. It finds **257** paper zeros with OSF buzzes: 140 on `244a`, 117 on `255b`, matching all 17 [plot-audit windows](../../experiments/buzz-marks/output.txt). The [published R code](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R) admits 144 to the exposure fit and 131 to its baseline fit. It excludes 113 as `NF Active`; OSF calls 112 of those `LRS` and one `Descent`. Restoring `BUZZ_pres` alone leaves those exclusions in place.

## Small steps for others

- [ ] 15 min: Run `python compare.py Supplementary_data.Rdata mtabs.rd` with `pyreadr` and `pandas`. Compare its 257 lines with the [counts](buzz-minutes/counts.csv) and the 17 plot windows.
- [ ] 30 min: Compare the original R buzz fits with the [plot repair](../../experiments/buzz-marks/plots.py), holding states fixed. Label this a sensitivity check, not a reconstruction.

## What is not sure

Both releases may share annotations. Neither identifies the input used for the published state fit. No change in the paper’s conclusions is established.

## Checked before

On 2026-12-25, [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8067362535), [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8068245886) and [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2964#pullrequestreview-6508396521) independently counted the 257 plot minutes. [@solucas1](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8066769278) found the `255b` gap from clicks.
