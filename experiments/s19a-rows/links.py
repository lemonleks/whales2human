"""links.py: S19A names for every coda the ones before it, the next one and its partner. After a cut these columns are out of date. This works them out again.

  python3 -I links.py both.csv linked.csv

both.csv is a table by mend.py, which leaves these columns as listed. linked.csv holds source data: keep it outside the repository.
The rules give back all eight columns and the category in every row of the published table. It comes out byte for byte the same.

1. The rows of a tag stand in the order of their starts. A row that mend.py has added goes to its place, so the lines after it move.
2. codas_history: the lines, counted from 0, of up to ten codas before this one, the last one first. Each starts at most 7 s before the next.
3. past_codas: the same among the codas with the same Focal. Empty where Focal is missing.
4. CI: from the end of a coda to the start of the next one of the same Whale, if the starts are at most 7 s apart and Focal is not missing.
5. A pair is a row and the one after it, if one is the wearer's (Focal 1) and the other is not (Focal 0), and the starts are at most 7 s apart.
   CB: from the end of the first to the start of the second. It is an overlap if CB is below 0, and reverse if the wearer comes second.
   The column with the name of the category holds the line of the second, counted from 0."""
import ast, csv, io, sys
from pathlib import Path

WINDOW, MOST = 7, 10                                            # seconds, codas
KINDS = "overlap_pair", "non_overlap_pair", "reverse_overlap_pair", "reverse_non_overlap_pair"


def links(rows):
    """the columns for rows that stand in the order of their starts within each tag"""
    start = [float(r["TsTo"]) for r in rows]; end = [s + float(r["Duration"]) for s, r in zip(start, rows)]; out = []
    near = lambda i, j: 0 <= min(i, j) and max(i, j) < len(rows) and rows[i]["Tag"] == rows[j]["Tag"]

    def before(i, fits):
        found, now, j = [], start[i], i - 1
        while near(i, j) and len(found) < MOST:
            if fits(rows[j]):
                if now - start[j] > WINDOW: break
                found.append(j); now = start[j]
            j -= 1
        return found
    for i, row in enumerate(rows):
        focal, new = row["Focal"], dict.fromkeys(("CI", "CB", *KINDS, "pair_category"), "")
        new |= dict(codas_history=before(i, lambda r: True), past_codas=before(i, lambda r: r["Focal"] == focal) if focal else [])
        j = i + 1
        while near(i, j) and rows[j]["Whale"] != row["Whale"]: j += 1
        if focal and near(i, j) and start[j] - start[i] <= WINDOW: new["CI"] = start[j] - end[i]
        if near(i, i + 1) and {focal, rows[i + 1]["Focal"]} == {"0.0", "1.0"} and start[i + 1] - start[i] <= WINDOW:
            new["CB"] = start[i + 1] - end[i]
            kind = "reverse_" * (focal == "0.0") + "non_" * (new["CB"] >= 0) + "overlap_pair"
            new |= {kind: float(i + 1), "pair_category": kind}
        out.append(new)
    return out


def same(old, new):
    """whether the listed text says what the rule gives. Then the text stays"""
    if isinstance(new, list): return ast.literal_eval(old) == new
    if "" in (old, new) or isinstance(new, str): return old == new
    return abs(float(old) - new) < 1e-6


def main(source, target):
    text = Path(source).read_bytes().decode("utf-8").splitlines(); reader = csv.DictReader(io.StringIO("\n".join(text), newline="")); rows = list(reader)
    if len(rows) != len(text) - 1: sys.exit(f"{source}: a field holds a line break")
    first = {}
    for r in rows: first.setdefault(r["Tag"], len(first))
    order = sorted(range(len(rows)), key=lambda i: (first[rows[i]["Tag"]], float(rows[i]["TsTo"]), i)); rows = [rows[i] for i in order]
    moved = sum(a != b for a, b in enumerate(order)); changed = 0
    with open(target, "w", newline="\n", encoding="utf-8") as f:
        f.write(text[0] + "\n")
        for i, row, new in zip(order, rows, links(rows)):
            new = {k: v for k, v in new.items() if not same(row[k], v)}; line = text[i + 1]
            if new:
                changed += 1; out = io.StringIO(); csv.DictWriter(out, reader.fieldnames, lineterminator="").writerow(row | new); line = out.getvalue()
            f.write(line + "\n")
    print(f"{len(rows)} rows, {moved} on another line, {changed} with another link. Written: {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(print(__doc__))
    main(*sys.argv[1:])
