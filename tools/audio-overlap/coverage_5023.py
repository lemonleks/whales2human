"""Reproduce T-5528 on the public schedule tables. No audio or outcomes."""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import audio_coverage as ac  # noqa: E402
import audio_overlap as ao  # noqa: E402

# SHA-256 after CRLF -> LF. The last two pin T-5295's nominal reconstruction.
HASHES = {
    "encounters_roster.csv": "f7d032933ac9235109a30e39ae12e6c38d55b4b6761b95eec564a31afd4b830c",
    "tier3_candidates.tsv": "6db487f7cf54f06a8bcdb517e9523d8a2c066a059c82fcd92ee26a8c1126959b",
    "tier3b_candidates.tsv": "0fcf03e122464b153bbfd1dbe0d2a33a29ed4a8ba4456d0609245a5114d53001",
    "tier3c_files.tsv": "adeed13d6b21d9300bf155a3861a565ec51c249206d7514f2b3efd91b9db5007",
    "anchors.csv": "12fdc65e4fb36832339c71a001eac4673217072779aecadb7102b4cbc0aa469f",
    "used.csv": "4b36b3c871915c42d307e1f72da9f0f833a685d1541c947ae9d77ef49c2c450f",
    "windows.csv": "e60f5fb51894c6089600d84a2ce017f6a331a39ea82b9d5a1e952d930c68db88",
}
DAY = 86400 * ao.TICKS


def verify(path):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != HASHES[path.name]:
        raise SystemExit(f"unexpected version of {path.name}")


def tables(folder):
    anchors = TOOLS.parent / "experiments/postcoda-departures/anchors.csv"
    for name in HASHES:
        if name not in {"anchors.csv", "used.csv", "windows.csv"}:
            verify(folder / name)
    verify(anchors)
    with tempfile.TemporaryDirectory() as tmp:
        adapter = Path(__file__).with_name("from_5023.py")
        subprocess.run([sys.executable, "-IB", adapter, folder, anchors, tmp], check=True)
        u, w = Path(tmp) / "used.csv", Path(tmp) / "windows.csv"
        verify(u)
        verify(w)
        return ac.read(u, ao.USED), ac.read(w, ao.WINDOWS)


def period(w):
    start = w["a"] // DAY * DAY
    return dict(stream=w["stream"], a=start, b=start + DAY, clock=0,
                purpose="search", coverage_status="complete", source="simulated complete T-5295 schedule")


def show(name, results, expected):
    print(name)
    counts = []
    for state in ac.STATES:
        hits = [(int(i), d) for i, d, s, _ in results if s == state]
        counts.append(len(hits))
        print(f"  {state}: {len(hits)} on {len({d for _, d in hits})} dates",
              sorted(i for i, _ in hits))
    if tuple(counts) != expected or len({row[0] for row in results}) != 43:
        raise SystemExit(f"unexpected replay for {name}, expected {expected} across 43 encounters")


def replay(folder):
    used, windows = tables(folder)
    targets = [w for w in windows if w["role"] == "target"]
    days = {(w["stream"], w["a"] // DAY): period(w) for w in targets}
    print(len(windows), "pieces,", len(targets), "targets,", len(days), "stream-days")
    manifest = ac.freeze(used, days.values())
    show("No inventory", ac.check(used, windows), (5, 38, 0, 0))
    show("Intact reference", ac.check(used, windows, manifest), (5, 0, 0, 38))

    # This probe is tier3b_candidates.tsv line 528, centered on 15:20:39.058 UTC.
    probe, = [u for u in used if u["stream"] == "wat_bp_02" and u["purpose"] == "search"
              and u["a"] == 1528125609058000]
    show("Drop one probe", ac.check([u for u in used if u is not probe], windows, manifest), (4, 1, 0, 38))
    blank = {k: v for k, v in probe.items() if k not in ("a", "b")}
    blank.update(start="", end="")
    show("Erase its times", ac.check([blank if u is probe else u for u in used], windows, manifest), (4, 5, 0, 34))
    subset = [u for u in used if "tier3c_files.tsv" not in u["source"]]
    show("Drop Tier 3C", ac.check(subset, windows, manifest), (3, 4, 1, 35))
    scores = [u for u in used if u["purpose"] == "score"]
    show("Scores only", ac.check(scores, windows, manifest), (0, 0, 43, 0))

    masked = []
    for w in targets:
        p = period(w)
        kept = [u for u in used if u["stream"] != p["stream"] or u["b"] <= p["a"] or u["a"] >= p["b"]]
        parts = [row for row in windows if row["encounter"] == w["encounter"]]
        masked.extend(ac.check(kept, parts, manifest))
    show("Withhold each target day separately", masked, (0, 41, 2, 0))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass the folder containing the four original T-5023 tables.")
    replay(Path(sys.argv[1]))
