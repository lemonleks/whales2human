"""Freeze the pooled clean-beginning listener inventory before any course is read.

    python3 -I experiments/clean-beginning-turn/inventory.py

Writes inventory.txt beside this file. Shares no code with the future turn scorer."""
import csv
import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIMIT, SPOT = 3.6, 5.0
FLOOR = 910
# Residual still-none shares among sound-clean beginners, frozen from
# experiments/turn-to-starter/results/even/tell.txt loudness bins (18–22 dB: 16%; 22+ dB: 12%).
RESIDUAL = ((18.0, 22.0, 0.16), (22.0, 99.0, 0.12))
EXPECTED = {
    ROOT / "experiments/turn-to-starter/results/marks.csv": "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9",
    ROOT / "experiments/turn-to-starter/begin.csv.gz": "70d77ae82b96c4a3ce877bc2e21935e1f75f8c41b0e5a9806e8e788b4df58aa2",
    ROOT / "experiments/savannah-later/results/around-mean.csv": "69be6bbfd43ccfe8eca0f1c32e6f6a4bfd8fcd01cf44949eeac1ae55050e337d",
}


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
    if r["faint_train_before"] != "no" or r["after_noise"] != "no":
        return False
    if float(r["loud"]) < 18:
        return False
    if int(r["clicks_before"]) > 3:
        return False
    if r["clicks_60_to_120"] == "":
        return False
    if int(r["clicks_60_to_120"]) > 3:
        return False
    return True


def rows_gz(path):
    return list(csv.DictReader(gzip.open(path, "rt")))


def load_kind():
    check_sha(ROOT / "experiments/turn-to-starter/begin.csv.gz")
    kinds = {}
    for r in rows_gz(ROOT / "experiments/turn-to-starter/begin.csv.gz"):
        if r["recorder"] not in ("BLE2018-384", "SAV2019-679"):
            continue
        kinds[join_key(r["recorder"], r["recording"], r["begin"])] = r["kind"]
    return kinds


def check_sha(path):
    expected = EXPECTED.get(path)
    if expected and sha256(path) != expected:
        raise SystemExit(f"{path} sha mismatch")


def load_ble_marks(kinds):
    marks_sha = sha256(ROOT / "experiments/turn-to-starter/results/marks.csv")
    if marks_sha != EXPECTED[ROOT / "experiments/turn-to-starter/results/marks.csv"]:
        raise SystemExit(f"marks.csv sha mismatch: {marks_sha}")
    out = []
    for r in csv.DictReader(open(ROOT / "experiments/turn-to-starter/results/marks.csv")):
        rec = "BLE2018-384"
        r = dict(r)
        r["recorder"] = rec
        r["kind"] = kinds[join_key(rec, r["recording"], r["begin"])]
        out.append(r)
    return out


def load_sav_marks(kinds):
    check_sha(ROOT / "experiments/savannah-later/results/around-mean.csv")
    begin = {
        ident(r["recording"], r["begin"]): r
        for r in rows_gz(ROOT / "experiments/turn-to-starter/begin.csv.gz")
        if r["recorder"] == "SAV2019-679"
    }
    clicks = {
        ident(r["recording"], r["begin"]): int(r["clicks_before"])
        for r in csv.DictReader(open(ROOT / "experiments/savannah-later/results/around-mean.csv"))
    }
    sav = ROOT / "experiments/savannah-later"
    out = []
    for half in ("odd", "even"):
        noise = {
            ident(r["recording"], r["begin"]): int(r["noisy_s"]) >= 10
            for r in rows_gz(sav / f"results/{half}/beside.csv.gz")
        }
        for r in rows_gz(sav / f"results/{half}/beginnings.csv.gz"):
            if r["turned"] != "0":
                continue
            i = ident(r["recording"], r["begin"])
            k = begin[i]
            b120 = int(k["before120"])
            c6020 = "" if b120 < 0 else str(b120 - int(k["before60"]))
            found = float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT
            rec = "SAV2019-679"
            out.append(
                {
                    "recorder": rec,
                    "recording": r["recording"],
                    "begin": k["begin"],
                    "loud": k["loud"],
                    "listeners": k["listeners"],
                    "clicks_before": str(clicks[i]),
                    "clicks_60_to_120": c6020,
                    "after_noise": "yes" if noise.get(i) else "no",
                    "faint_train_before": "yes" if found else "no",
                    "kind": kinds[join_key(rec, r["recording"], k["begin"])],
                }
            )
    if len(out) != 180:
        raise SystemExit(f"expected 180 SAV beginnings, got {len(out)}")
    return out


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


def summarize(name, subset, lines):
    beginnings = len(subset)
    with_listener = sum(int(r["listeners"]) > 0 for r in subset)
    raw, d, eff = effective(subset)
    lines.append(
        f"{name}: clean beginnings {beginnings}, with_listener {with_listener}, "
        f"raw_listener_votes {raw}, d {d:.4f}, effective_votes {eff:.1f}"
    )


def main():
    kinds = load_kind()
    ble = load_ble_marks(kinds)
    sav = load_sav_marks(kinds)
    ble_clean = [r for r in ble if clean_row(r)]
    sav_clean = [r for r in sav if clean_row(r)]
    pooled = ble_clean + sav_clean

    empty_ble = sum(r["kind"] == "" for r in ble_clean)
    empty_sav = sum(r["kind"] == "" for r in sav_clean)
    kind_ok = [r for r in pooled if r["kind"] != ""]

    lines = ["primary inventory (all clean rows on both recorders)"]
    for name, subset in (
        ("BLE2018-384", ble_clean),
        ("SAV2019-679", sav_clean),
        ("pooled", pooled),
    ):
        summarize(name, subset, lines)
    lines.append(f"frozen_floor effective_votes {FLOOR}")
    lines.append(f"primary_floor_met {effective(pooled)[2] >= FLOOR}")

    lines.append("")
    lines.append(
        "sensitivity: drop clean rows whose begin.csv.gz kind is empty "
        f"(Blake {empty_ble}, Savannah {empty_sav} of {len(ble_clean)} and {len(sav_clean)} clean)"
    )
    summarize("pooled_without_empty_kind", kind_ok, lines)
    lines.append(f"sensitivity_floor_met {effective(kind_ok)[2] >= FLOOR}")

    text = "\n".join(lines) + "\n"
    out = Path(__file__).parent / "inventory.txt"
    out.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()