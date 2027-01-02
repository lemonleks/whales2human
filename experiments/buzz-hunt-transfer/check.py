"""Reconstruct recipient hunts from two published omission tables."""
import hashlib
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
EPS = 0.00005
SELECTED = {"253b>a", "253c>a", "140b>a"}


def recover(total, average, count, omitted):
    return (total * average - (total - count) * omitted) / count


def read(folder, digest, endpoint):
    raw = (ROOT / folder / "output.txt").read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(folder)
    rows = {}
    for block in re.split(r"(?m)^sw\d+_(?=\d+[abc] ->)", raw.decode())[1:]:
        sender, recipient = re.match(r"(\d+[abc]) -> sw\d+_\d+([abc])", block).groups()
        key = sender + ">" + recipient
        total = int(re.search(r"cases=(\d+)", block)[1])
        pattern = r"    side  S=\S+ D=(\S+)" if endpoint == "D" else r" hunts=\S+ side=(\S+)"
        average = float(re.search(pattern, block)[1])
        line = re.search(r"  B hunt:.*", block)[0]
        parts = [(int(j), int(n), float(o)) for j, n, o in
                 re.findall(r"(\d+):(\d+):([+-][\d.]+)", line)]
        assert sum(n for _, n, _ in parts) == total and key not in rows
        # Each contribution occurs in every complement except its own.
        alt = sum((total-n)*o for _, n, o in parts) / (len(parts)-1)
        assert abs(alt / total - average) <= 2 * EPS
        hunts = {}
        for j, n, o in parts:
            h = recover(total, average, n, o)
            assert abs(h - (alt-(total-n)*o)/n) <= 2 * EPS * total/n
            hunts[j] = n, h, (2*total-n)*EPS/n
        assert len(hunts) == len(parts)
        rows[key] = average, hunts
    assert len(rows) == 8 and sum(n for _, hs in rows.values() for n, _, _ in hs.values()) == 440
    return rows


def score(rows):
    for key, (average, hunts) in rows.items():
        pred = mean(rows[k][0] for k in sorted(SELECTED) if k[:3] != key[:3])
        gains = {j: abs(h)-abs(h-pred) for j, (_, h, _) in hunts.items()}
        omit = {j: mean(g for i, g in gains.items() if i != j) for j in gains}
        largest = max(sorted(hunts), key=lambda j: hunts[j][0])
        base = mean(abs(h) for _, h, _ in hunts.values())
        weighted = sum(hunts[j][0]*g for j, g in gains.items()) / sum(n for n, _, _ in hunts.values())
        bound = mean(2*err+EPS for _, _, err in hunts.values())
        gain = mean(gains.values())
        status = "win" if gain > bound else "loss" if gain < -bound else "uncertain"
        print(f"{key} m={average:+.4f} pred={pred:+.4f} MAE={base:.4f}->{base-gain:.4f} "
              f"gain={gain:+.4f} ±{bound:.6f} {status} weighted={weighted:+.4f} "
              f"omit=[{min(omit.values()):+.4f},{max(omit.values()):+.4f}] "
              f"omit largest #{largest}={omit[largest]:+.4f}")
        for j, (n, h, err) in hunts.items():
            g = gains[j]
            flag = "?" if abs(g) <= 2*err+EPS else "+" if g > 0 else "-"
            print(f"  {j:2} n={n:2} contrast={h:+8.4f} gain={g:+8.4f} {flag}")


if __name__ == "__main__":
    assert recover(4, 2, 1, 3) == -1 and recover(4, 2, 3, -1) == 3
    d = read("buzz-distance", "e3a23883d3c3fedc21f29df2d44c696fff65d07ce9ef2b40147e201467355547", "D")
    s = read("buzz-hunt-control", "8d3b1f0460dc0dc60a88e2d0e2160baa390bf17c19edf0fb5b98309733d24008", "S")
    for key, (_, hs) in d.items():
        assert {j: v[0] for j, v in hs.items()} == {j: v[0] for j, v in s[key][1].items()}
    for label, rows in [("D", d), ("S", s)]:
        print(label)
        score(rows)
