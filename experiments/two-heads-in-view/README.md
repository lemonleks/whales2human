# T-2948 · When two whales are in view, can recent head positions assign a click?

[Report](../../theories/failed/two-heads-in-view.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.12, standard library. From the repository root use [the CIAN release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), [data dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) and [manifest](../sparring-raw.sha256). The program verifies all input SHA-256 digests.

```sh
d=$(mktemp -d)
base=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/
tr -d '\r' < experiments/sparring-raw.sha256 | while read -r digest file
do
    mkdir -p "$d/$(dirname "$file")" || exit 1
    curl -fsSL --retry 3 "$base$file" -o "$d/$file" || exit 1
done || exit 1
python3 -I experiments/two-heads-in-view/check.py "$d"
```

Expected output includes 459 eligible marks and 259 scored at one second. Scores labelled near, recent and side are counts until the macro section. For each age, omit None is the full comparison. The omitted scenes are sensitivity checks on the same day.

[S130](../../SOURCES.md#s130-mauritius-sparring) · Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet, [2026 preprint v1](https://arxiv.org/abs/2609.12593v1). Fieldwork and video credited to Longitude 181, Un Océan De Vie and Label Bleu Productions. The authors supplied the tracks and audiovisual validation. @Shalimov04 pinned the tables in T-2545. No separate reuse terms identified. No raw inputs redistributed.
