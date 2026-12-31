"""Offline summary check. Optional fresh outputs are compared with all published entries."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_lean import match_inputs

ROOT = Path(__file__).resolve().parent


def require_same(a, b, path="root"):
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys(), path
        for key in a:
            require_same(a[key], b[key], path + "/" + key)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for k, item in enumerate(a):
            require_same(item, b[k], path + "/" + str(k))
    elif type(a) is float:
        assert (
            type(b) is float and math.isfinite(b) and math.isclose(a, b, abs_tol=1e-7, rel_tol=1e-9)
        ), path
    else:
        assert type(a) is type(b) and a == b, path


def evidence(r, certificate):
    assert r["prefix_controls"] == dict(issues_checked=182, links_checked=115, interventions=2)
    s = r["replay"]
    assert (s["issued"], s["graded"], s["absent"]) == (3583, 2085, 1498)
    assert round(s["saving_pct"], 2) == 23.65
    for d in r["identity"].values():
        for key, stats in d["scores"].items():
            for which in ("HP", "EQ"):
                a = stats[which]
                assert math.isclose(a["level"] + a["within"], a["total"], abs_tol=1e-8)
                assert math.isclose(a["a_centered"] + a["refit"], a["within"], abs_tol=1e-8)
                b = a["bounds"]
                assert b["min_baseline"] > 0
                assert b["min_pct"] <= b["actual_pct"] + 1e-8 <= b["max_pct"] + 2e-8
                assert (b["min_pct"] > 5) == (b["min_5_margin_m2"] > 0)
                assert abs(b["actual_pct"] - a["total"]) < 1e-7
    study = r["identity"]["original"]["scores"]
    m = study["at_least_2"]
    assert (m["n"], m["files"], m["blocks"], m["HP"]["n_rounds"]) == (1854, 263, 20, 702)
    for p in ("HP", "EQ"):
        assert m[p]["within_check"]["interval"][1] < 0 and m[p]["within_check"]["omit"][1] < 0
    assert round(study["all"]["HP"]["bounds"]["min_pct"], 2) == 22.67
    assert round(m["HP"]["relative_within"]["pct"], 2) == -36.19
    assert r["linkage"]["at_51"] == 115 and r["linkage"]["held_out_ge3"] == 114
    assert r["linkage"]["at_31"] == r["linkage"]["at_71"] == 0
    panel = r["primary"]
    assert [panel[k]["n"] for k in ("later", "later_matched", "recovered", "paired_after")] == [
        82,
        66,
        16,
        69,
    ]
    for k in ("HP", "EQ"):
        assert abs(panel[k]["post_saved"] - panel[k]["pre_saved"] - panel[k]["delta"]) < 1e-7
    assert panel["HP"]["delta"] < 0 and panel["later"]["HP_checks"]["day"]["interval"][0] < 0
    assert r["completion"]["availability"]["linked"]["none"]["only384"] == 2
    for k in ("history", "elevation", "measured"):
        t = r["completion"][k]
        z = t["all_issued"]
        e = certificate[k]
        assert t["observed"]["n"] == e["observed"] and t["issued"]["n"] == e["issued"]
        assert abs(t["cross_used"]["pct"] - e["cross_gain"]) < 1e-8
        assert abs(t["disjoint"]["pct"] - e["disjoint_gain"]) < 1e-8
        a, b, c = z["coefficients"]
        q0, q1 = z["coupled_pct"]
        for q in [q0 / 100, q1 / 100]:
            assert abs(b * q * q - a * q - c) < 1e-7
        choose = r["recovery"][k]
        assert e["subsets"] == choose["subsets"]
        for key, (full, select) in {
            "min": (q0, choose["min"]["pct"]),
            "max": (q1, choose["max"]["pct"]),
        }.items():
            assert abs(choose[key]["witness_pct"] - select) < 1e-7
            for prefix, value in [("all", full), ("select", select)]:
                lo, hi = e[prefix + "_billionths"][key]
                assert hi == lo + 1 and lo <= 1e7 * value <= hi
        print(
            k,
            e["observed"],
            "/",
            e["issued"],
            "completed upper %",
            round(q1, 6),
            "selective upper %",
            round(choose["max"]["pct"], 6),
        )
    m = certificate["measured"]
    assert m["files"] == 167 and m["leave_below_3_5"] == 16 and m["cap_sum"] == sum(m["caps"])
    match_inputs((ROOT / "Depth.lean").read_text(), certificate)
    print("2,085 outcomes, 115 links, 82 cross-checks, 167 file caps consistent.")


def main():
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fresh", nargs=2, type=Path, metavar=("RESULTS", "EXACT"))
    args = p.parse_args()
    folder = ROOT / "evidence"
    values = []
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, key = line.split()
        assert key in {"results.json", "exact.json"}
        text = (folder / key).read_bytes()
        assert hashlib.sha256(text).hexdigest() == digest, key
        values.append((key, json.loads(text)))
    assert sorted(k for k, _ in values) == ["exact.json", "results.json"]
    obj = dict(values)
    evidence(obj["results.json"], obj["exact.json"])
    if args.fresh:
        r, e = [json.loads(path.read_text()) for path in args.fresh]
        require_same(obj["results.json"], r)
        require_same(obj["exact.json"], e)
        print("Fresh outputs agree with both stored summaries.")
    else:
        print("No raw files read. Rebuild the measurements using the README.")


if __name__ == "__main__":
    main()
