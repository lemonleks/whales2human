"""Independent recount of inventory.py. Standard library only.

    python3 -I experiments/clean-beginning-turn/recount.py
"""
import csv
import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIMIT, SPOT = 3.6, 5.0
FLOOR = 910
RESIDUAL = ((18.0, 22.0, 0.16), (22.0, 99.0, 0.12))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def join_key(recorder, recording, begin):
    return recorder, recording, "%.2f" % float(begin)


def ident(recording, begin):
    return recording + "@" + ("%.2f" % float(begin))


def residual(loud):
    for lo, hi, rate in RESIDUAL:
        if lo <= loud < hi:
            return rate
    return 0.0


def clean_row(r):
    return (
        r["faint_train_before"] == "no"
        and r["after_noise"] == "no"
        and float(r["loud"]) >= 18
        and int(r["clicks_before"]) <= 3
        and r["clicks_60_to_120"] != ""
        and int(r["clicks_60_to_120"]) <= 3
    )


def effective(clean):
    raw = still = 0
    for r in clean:
        li = int(r["listeners"])
        if not li:
            continue
        raw += li
        still += li * residual(float(r["loud"]))
    d = still / raw if raw else 0.0
    return raw, d, raw * (1 - d) ** 2


def main():
    assert (
        sha256(ROOT / "experiments/turn-to-starter/results/marks.csv")
        == "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9"
    )
    kinds = {}
    for r in csv.DictReader(gzip.open(ROOT / "experiments/turn-to-starter/begin.csv.gz", "rt")):
        if r["recorder"] in ("BLE2018-384", "SAV2019-679"):
            kinds[join_key(r["recorder"], r["recording"], r["begin"])] = r["kind"]

    ble_clean = []
    for r in csv.DictReader(open(ROOT / "experiments/turn-to-starter/results/marks.csv")):
        if clean_row(r):
            ble_clean.append(r | {"kind": kinds[join_key("BLE2018-384", r["recording"], r["begin"])]})

    begin = {
        ident(r["recording"], r["begin"]): r
        for r in csv.DictReader(gzip.open(ROOT / "experiments/turn-to-starter/begin.csv.gz", "rt"))
        if r["recorder"] == "SAV2019-679"
    }
    clicks = {
        ident(r["recording"], r["begin"]): int(r["clicks_before"])
        for r in csv.DictReader(open(ROOT / "experiments/savannah-later/results/around-mean.csv"))
    }
    sav_clean = []
    for half in ("odd", "even"):
        noise = {
            ident(r["recording"], r["begin"]): int(r["noisy_s"]) >= 10
            for r in csv.DictReader(gzip.open(ROOT / f"experiments/savannah-later/results/{half}/beside.csv.gz", "rt"))
        }
        for r in csv.DictReader(gzip.open(ROOT / f"experiments/savannah-later/results/{half}/beginnings.csv.gz", "rt")):
            if r["turned"] != "0":
                continue
            i = ident(r["recording"], r["begin"])
            k = begin[i]
            b120 = int(k["before120"])
            row = {
                "faint_train_before": "yes" if float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT else "no",
                "after_noise": "yes" if noise.get(i) else "no",
                "loud": k["loud"],
                "listeners": k["listeners"],
                "clicks_before": str(clicks[i]),
                "clicks_60_to_120": "" if b120 < 0 else str(b120 - int(k["before60"])),
                "kind": kinds[join_key("SAV2019-679", r["recording"], k["begin"])],
            }
            if clean_row(row):
                sav_clean.append(row)

    pooled = ble_clean + sav_clean
    sens = [r for r in pooled if r["kind"] != ""]
    _, _, eff = effective(pooled)
    _, _, sens_eff = effective(sens)
    empty_ble = sum(r["kind"] == "" for r in ble_clean)
    empty_sav = sum(r["kind"] == "" for r in sav_clean)
    print(
        f"primary {len(pooled)} beginnings {effective(pooled)[0]} votes {eff:.1f} effective; "
        f"sensitivity {len(sens)} votes {effective(sens)[0]} {sens_eff:.1f}; "
        f"empty kind Blake {empty_ble} Savannah {empty_sav}"
    )
    inv = (ROOT / "experiments/clean-beginning-turn/inventory.txt").read_text()
    assert "pooled: clean beginnings 122" in inv
    assert "pooled_without_empty_kind: clean beginnings 97" in inv
    assert f"effective_votes {sens_eff:.1f}" in inv
    print("matches inventory.txt")


if __name__ == "__main__":
    main()