"""Recount selected pairs directly from workbook XML, without the scorer."""
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

INPUTS = Path("../private")
XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EXCEL_EPOCH = date(1899, 12, 30)


def read_cells(name):
    with ZipFile(INPUTS / name) as workbook:
        shared = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = ["".join(text.text or "" for text in item.iter(XML + "t")) for item in shared]
        sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    data = sheet.find(XML + "sheetData")
    for row in list(data)[1:]:
        values = {}
        for cell in row:
            value = cell.findtext(XML + "v")
            if value is not None:
                value = strings[int(value)] if cell.get("t") == "s" else value
                values[cell.get("r").rstrip("0123456789")] = value.strip().lower()
        yield values


def seconds(value):
    return round(float(value) * 86_400_000) / 1000


def observed_day(value):
    return EXCEL_EPOCH + timedelta(days=int(float(value)))


def date_components(edges):
    neighbours = defaultdict(set)
    for left, right in edges:
        neighbours[left].add(right)
        neighbours[right].add(left)
    groups = set()
    while neighbours:
        pending = [next(iter(neighbours))]
        seen = set()
        while pending:
            current = pending.pop()
            if current not in seen:
                seen.add(current)
                pending.extend(neighbours.pop(current))
        groups.add(frozenset(seen))
    return len(groups)


def recount(data, bouts, raw_marks, rh_marks, exact_roster):
    counts = Counter()
    edges = []
    used_controls = set()
    used_cues = set()
    for pair in data:
        cue_id = str(pair["cue_bout"])
        comp_id = str(pair["comparison_bout"])
        assert cue_id != comp_id and cue_id not in used_cues and comp_id not in used_controls
        used_controls.add(comp_id)
        used_cues.add(cue_id)
        cue, comp = bouts[cue_id], bouts[comp_id]
        signal = seconds(cue["L"])
        age = signal - seconds(cue["C"])
        control = seconds(comp["C"]) + age
        raw_key = (cue["B"], cue["I"], cue["J"], signal)
        cue_roster, comp_roster = set(cue["S"].split(";")), set(comp["S"].split(";"))
        assert raw_marks[raw_key] == 1 and cue["H"] == "other"
        assert cue["K"] == comp["K"] == pair["focal"] and cue["J"] in cue_roster & comp_roster
        assert len(cue_roster) == len(comp_roster) == int(cue["T"]) == int(comp["T"])
        assert not exact_roster or cue_roster == comp_roster
        assert age >= 15 and abs(signal - control) <= 7200
        assert signal == pair["cue_seconds_since_midnight"]
        assert control == pair["comparison_seconds_since_midnight"] and age == pair["age_seconds"]
        date_a, date_b = observed_day(cue["B"]), observed_day(comp["B"])
        assert date_a.isoformat() == pair["cue_date"] and date_b.isoformat() == pair["comparison_date"]
        assert (date_a <= date(2019, 2, 26)) == (date_b <= date(2019, 2, 26))
        assert not any(value <= control for value in rh_marks[comp["B"], comp["K"], seconds(comp["C"])])
        if comp["G"] == "yes":
            assert seconds(comp["L"]) > control
        else:
            assert comp["G"] == "no" and all(comp.get(field) in ("na", "", None) for field in ("H", "I", "J", "L"))
        assert pair["weight"] == 1
        cue_left, comp_left = seconds(cue["D"]) - signal, seconds(comp["D"]) - control
        assert min(cue_left, comp_left) > 0
        assert cue_left == pair["cue_residual_rest_seconds"] and comp_left == pair["comparison_residual_rest_seconds"]
        outcome = (int(cue_left > 60), int(comp_left > 60))
        assert outcome == (pair["cue_continued"], pair["comparison_continued"])
        counts[outcome] += 1
        edges.append((date_a, date_b))
    cue_yes = counts[1, 0] + counts[1, 1]
    comp_yes = counts[0, 1] + counts[1, 1]
    print(f"Independent {'identical-roster' if exact_roster else 'primary'} recount: "
          f"{cue_yes}/{len(data)} vs {comp_yes}/{len(data)}; "
          f"{counts[1, 0]} vs {counts[0, 1]} discordant; {date_components(edges)} date components")


def main():
    audit = json.loads((INPUTS / "rest-hoo-pairs.json").read_text(encoding="utf-8"))
    bouts = {row["A"]: row for row in read_cells("R-bouts.xlsx")}
    raw_marks = Counter((row["B"], row["A"], row["D"], seconds(row["C"]))
                        for row in read_cells("Rest-hoo.xlsx"))
    rh_marks = defaultdict(list)
    for row in read_cells("RH-bouts.xlsx"):
        rh_marks[row["E"], row["K"], seconds(row["F"])].append(seconds(row["M"]))
    recount(audit["primary"], bouts, raw_marks, rh_marks, False)
    recount(audit["identical_roster"], bouts, raw_marks, rh_marks, True)


if __name__ == "__main__":
    main()
