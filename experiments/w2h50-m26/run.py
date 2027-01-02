"""M26. Read one pinned aggregate table and export descriptive contrasts."""
import csv
import hashlib
from datetime import date
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "inputs/public/experiments/recheck-ascent-before-companion-pursuit/README.md"
DIGEST = "4c13bbf6f335350b0086372fc14bf49490b80c94a9812c9b821a2ef6df8b62aa"


def cells(n, y, x, a):
    row = (a, x-a, y-a, n-x-y+a)
    if any(type(v) is not int or v < 0 for v in row):
        raise ValueError("Invalid 2x2 cells")
    if x == 0 or n == x:
        raise ValueError("Undefined group proportion")
    return row


def read_rows():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Source digest mismatch")
    rows = {}
    for line in raw.decode("utf8").splitlines():
        if not line.startswith("| "):
            continue
        fields = [s.strip() for s in line.strip("|").split("|")]
        if fields[0] == "Total or equal-date mean":
            totals = tuple(map(int, fields[1:5]))
            break
        if fields[0][:1].isdigit():
            key = date.fromisoformat(fields[0]).isoformat()
            if key in rows:
                raise ValueError("Duplicate encounter")
            rows[key] = cells(*map(int, fields[1:5]))
    else:
        raise ValueError("Missing totals")
    if (len(rows) != 6 or totals != (484, 230, 23, 10)
            or tuple(map(sum, zip(*rows.values()))) != cells(*totals)):
        raise ValueError("Encounter or margin mismatch")
    return rows


def change(value, reference):
    if value == 0:
        return "zero"
    if reference == 0:
        return "from_zero"
    return "reversal" if value * reference < 0 else "same"


def calculate(rows):
    if len(rows) < 2:
        raise ValueError("Omissions need at least two encounters")
    tables = [(k, *r) for k, r in rows.items()]
    weights, contrasts = [], []
    for omit in ["none", *rows]:
        group = {k:r for k,r in rows.items() if k != omit}
        A, B, C, E = map(sum, zip(*group.values()))
        u = F(1, len(group))
        D = M = X = Y = F(0)
        for key, (a,b,c,d) in group.items():
            p, q = F(a,a+b), F(c,c+d)
            w, v = F(a+b,A+B), F(c+d,C+E)
            pooled = 100*(w*p-v*q)
            equal = 100*u*(p-q)
            x, y = 100*(w-u)*p, -100*(v-u)*q
            weights.append((omit,key,w,v,u,p,q,100*(p-q),pooled,equal,x,y,x+y))
            D += pooled
            M += equal
            X += x
            Y += y
        if omit == "none":
            base = D, M
        contrasts.append((omit,A+B+C+E,A,A+B,C,C+E,D,M,X,Y,D-M,
                          change(D,base[0]),change(M,base[1])))
    return {
        "tables.csv": ("encounter,onset_hit,onset_miss,other_hit,other_miss", tables),
        "weights.csv": ("omit,encounter,w1,w0,u,p1,p0,diff_pp,D_part_pp,M_part_pp,X_pp,Y_pp,composition_pp", weights),
        "contrasts.csv": ("omit,n,a,n1,c,n0,D_pp,M_pp,X_pp,Y_pp,composition_pp,D_sign_change,M_sign_change", contrasts)
    }


def render(row):
    return [format(float(v), ".12f") if isinstance(v,F) else str(v) for v in row]


def main():
    outputs = calculate(read_rows())
    dest = ROOT / "results"
    dest.mkdir(exist_ok=True)
    for name, (header, rows) in outputs.items():
        with (dest/name).open("w", encoding="utf8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header.split(","))
            writer.writerows(map(render,rows))


if __name__ == "__main__":
    main()

