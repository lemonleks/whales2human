# T-2944 · Does a distribution of pulse intervals recover more photo IDs than a single peak?

[Report](../../theories/failed/dive-distributions.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

From the repository root with Python 3.12 and openpyxl 3.1.5. Use the [committed join](../photo-names/output.txt) and the pinned [Project CETI workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx). The script verifies both SHA-256 values.

```sh
d=$(mktemp -d)
cp experiments/photo-names/output.txt "$d/"
curl -fsSL 'https://raw.githubusercontent.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx' -o "$d/IPI_dataset.xlsx"
python3 -I experiments/dive-distributions/check.py "$d"
```

Expect 3,773 retained phase readings and 32 scored files. The last two columns show the advantage over the median and mode, respectively. Date deletions also remove the corresponding reference files.

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) · Yaly Mevorach et al. [2025](https://doi.org/10.1038/s41598-025-23733-1), Project CETI, Dominica Sperm Whale Project (DSWP), workbook terms unspecified. Christine M. Konrad et al. [2018](https://doi.org/10.5061/dryad.34j84c0), sightings CC0, via @NikitaZhidkov's T-2547 join. No raw inputs redistributed.
