"""Rebuild the published-input pace comparison without importing the scorer."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
REV = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"


def rows(name, digest):
    data = subprocess.run(
        ["git", "show", f"{REV}:experiments/pacific-pace/{name}"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    assert hashlib.sha256(data).hexdigest() == digest
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def pace(sequence, low, high):
    gaps = []
    for i in range(2, len(sequence)):
        t0, t1, t2 = sequence[i - 2:i + 1]
        if not low <= t0 < t2 < high:
            continue
        left, right = t1 - t0, t2 - t1
        if min(left, right) <= 350 or max(left, right) >= 2000 or not 4 * right < 5 * left < 6 * right:
            continue
        gaps.append(right)
    if len(gaps) < 10:
        return None
    gaps.sort()
    mid = len(gaps) // 2
    return math.log((gaps[mid - (len(gaps) % 2 == 0)] + gaps[mid]) / 2000)


def audit():
    clicks = {
        (row["file"], row["whale"]): tuple(map(int, row["clicks_ms"].split()))
        for row in rows("whale-clicks.csv", "776d48e43b525fe59e5fbc4df1ab2160770f5e5f2ef2a872941c95c80004a994")
    }
    tracks = rows("held-out.csv", "9e6e45bf4b0ec0574634c8920df635bd8a1638582769e1659c88a96f857b2c27")
    visible = {key: [t for t in seq if 0 <= t < 60_000] for key, seq in clicks.items()}
    history = {key: pace(seq, 0, 60_000) for key, seq in clicks.items()}
    files = {}
    for track in tracks:
        files.setdefault(track["file"], []).append(track)

    result = {}
    for receiver in tracks:
        file, whale = receiver["file"], receiver["whale"]
        key = file, whale
        own = history[key]
        src = []
        label = math.log(float(receiver["pace"]))
        case = dict(file=file, encounter=receiver["encounter"], receiver=whale, whole=label,
                    own=own, companion=None, peers=[], outcome=None)
        if "160905013146" in file:
            case.update(status="fault_alias", own=None)
        elif own is None:
            case["status"] = "short_prefix"
        else:
            delay = round(float(receiver["delay"]) * 1000, 8)
            left, right = visible[key][0], visible[key][-1]
            for donor in files[file]:
                other = file, donor["whale"]
                if other == key or history[other] is None:
                    continue
                separation = round(abs(round(float(donor["delay"]) * 1000, 8) - delay), 8)
                if separation < 300:
                    continue
                interval = range(max(left, visible[other][0]), min(right, visible[other][-1]))
                if len(interval) >= 20000:
                    src.append(other)
            if not src:
                case["status"] = "no_companion"
            else:
                neighbor = statistics.median(history[other] for other in src)
                future = pace(clicks[key], 60_000, 120_000)
                case.update(companion=neighbor, peers=sorted(other[1] for other in src), outcome=future)
                if future is None:
                    case["status"] = "outcome_missing"
                    span = sorted(2 * (own - neighbor) * (label - math.log(y)) for y in (.35, 2))
                    case["lower"], case["upper"] = span
                else:
                    d = 2 * (own - neighbor) * (label - future)
                    case.update(status="scored", delta=d, lower=d, upper=d,
                                replayed_whole=pace(clicks[key], 0, 120_000))
                    for field, y in (("whole", label), ("outcome", future)):
                        case[f"advantage_{field}"] = (neighbor - y) ** 2 - (own - y) ** 2
                        case[f"own_{field}_loss"] = (own - y) ** 2
                        case[f"companion_{field}_loss"] = (neighbor - y) ** 2
        result[key] = case
    return result


def reductions(cases, statuses):
    files = {}
    encounter_files = {}
    for row in cases.values():
        if row["status"] not in statuses:
            continue
        group = row["encounter"]
        files.setdefault(row["file"], []).append(row)
        encounter_files.setdefault(group, set()).add(row["file"])
    weights = {}
    for group, members in encounter_files.items():
        for file in members:
            for row in files[file]:
                weights[file, row["receiver"]] = 1 / len(files[file]) / len(members) / len(encounter_files)
    return weights


def compare(rebuilt, original):
    common = reductions(rebuilt, {"scored"})
    issued = reductions(rebuilt, {"scored", "outcome_missing"})
    assert rebuilt.keys() == original.keys()
    for key, row in rebuilt.items():
        recorded = original[key]
        for name, value in row.items():
            if isinstance(value, float):
                assert math.isclose(value, recorded[name], rel_tol=0, abs_tol=1e-14), (key, name)
            else:
                assert value == recorded[name], (key, name)
        for weight, values in (("common_weight", common), ("issued_weight", issued)):
            if key in values:
                assert math.isclose(values[key], recorded[weight], rel_tol=0, abs_tol=1e-14), (key, weight)
            else:
                assert weight not in recorded, (key, weight)
    contrast = math.fsum(rebuilt[key]["delta"] * w for key, w in common.items())
    print(f"Independent agreement: {len(rebuilt)} tracks, {len(common)} paired cases, contrast {contrast:+.8f}")


def main():
    if len(sys.argv) > 1:
        original = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        import tempfile

        with tempfile.TemporaryDirectory() as temporary:
            p = Path(temporary) / "cases.json"
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("score.py")),
                            "--cases", str(p)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
            original = json.loads(p.read_text(encoding="utf-8"))
    compare(audit(), {(r["file"], r["receiver"]): r for r in original})


if __name__ == "__main__":
    main()
