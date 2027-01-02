"""Workbook timing and duplicate sensitivity for the released views."""
from collections import defaultdict
from decimal import Decimal as D
import re
import xlrd
from periods import Row


def read_remote(sheets):
    rows = []
    bad = []
    for path in sheets:
        group = re.sub("[a-z]$", "", path.stem)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(sheet.nrows):
            values = [x for x in sheet.row_values(i) if x != ""]
            if not values or not all(isinstance(t, float) for t in values):
                raise ValueError(f"{path.name} row {i}")
            gaps = tuple(D(str(round(b - a, 6))) for a, b in zip(values, values[1:]))
            if any(g <= 0 for g in gaps):
                bad.append((path.stem, i))
            else:
                rows.append(Row(group, path.stem, f"{path.stem}:{i}", gaps))
    print("S62R", len(sheets), "sheets,", len(rows), "valid rows, bad order", bad)
    return rows


def first_views(rows, mode):
    """Match earlier accepted gap vectors before selecting any openings."""
    accepted = []
    by_length = defaultdict(list)
    for row in rows:
        key = ("all" if mode == "legacy" else row.group, len(row.gaps))
        for prev in by_length[key]:
            if mode == "train" and prev.view == row.view:
                continue
            pairs = zip(prev.gaps, row.gaps)
            if mode == "legacy":
                matched = all(abs(float(a) - float(b)) < .002 for a, b in pairs)
            else:
                matched = all(abs(a - b) <= D(".002") for a, b in pairs)
            if matched:
                break
        else:
            accepted.append(row)
            by_length[key].append(row)
    return accepted
