# T-2945 · Can a named coda library identify the animal photographed at a dive?

[Report](../../theories/failed/dive-to-coda-name.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. From the repository root use [T-2547](../photo-names/output.txt), [T-1632](../behaviour-labels/deployments.csv) and the original pinned S19A table. Each input is checked by SHA-256.

```sh
d=$(mktemp -d)
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$d/tag.csv"
python3 -I experiments/dive-to-coda-name/check.py experiments/photo-names/output.txt "$d/tag.csv" experiments/behaviour-labels/deployments.csv
```

Expect 18 reference tags and seven points out of 23 in the primary check. Known means the target ID was available that day after filtering. Absent and masked tests measure wrong accepts with no possible correct choice. A dash indicates an empty date subset.

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · Yaly Mevorach et al. [2025](https://doi.org/10.1038/s41598-025-23733-1), Project CETI, Dominica Sperm Whale Project (DSWP), workbook terms unspecified. Christine M. Konrad et al. [2018](https://doi.org/10.5061/dryad.34j84c0), sightings CC0, via @NikitaZhidkov's T-2547 join. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant [2026](https://doi.org/10.1080/09524622.2026.2684665), DSWP retagged table, separate dataset terms unclear. Ellen Jacobs et al., DSWP, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. No raw inputs redistributed.
