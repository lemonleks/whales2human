"""Only the seven W04 training dates and the earlier keyed records."""
import csv
from dataclasses import dataclass
from decimal import Decimal
import openpyxl
from sources import TRAIN, OLDER


@dataclass(frozen=True)
class Row:
    group: str
    view: str
    label: str
    gaps: tuple


DAYS = dict(zip("106 114 119 061 078 085 090".split(),
                "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 "
                "2015-03-26 2015-03-31".split()))


def read_tables(root):
    train, older = [], []
    with (root / TRAIN).open(newline="", encoding="utf-8-sig") as src:
        data = csv.DictReader(src)
        for pos, entry in enumerate(data, 2):
            tag = entry["REC"][:6]
            date = DAYS.get(tag[2:5])
            if not date:
                continue
            gaps = tuple(Decimal(entry[f"ICI{i}"]) for i in range(1, int(entry["nClicks"])))
            train.append(Row(date, tag, str(pos), gaps))
        print("S01", data.line_num - 1, "records in file,", len(train), "on training dates")
    book = openpyxl.load_workbook(root / OLDER, read_only=True, data_only=True)
    data = iter(book["allcodas"].values)
    header = next(data)
    keyed = set()
    for entry in data:
        if entry[0] is None:
            continue
        if entry[0] in keyed:
            raise ValueError("Repeated key")
        keyed.add(entry[0])
        date = entry[header.index("Date")]
        if not 2005 <= date.year <= 2012:
            continue
        gaps = tuple(Decimal(str(entry[i + 4])) for i in range(int(entry[2]) - 1))
        if min(gaps, default=1) < Decimal(".001"):
            raise ValueError(f"Sub-millisecond interval at key {entry[0]}")
        older.append(Row(date.date().isoformat(), entry[1], str(entry[0]), gaps))
    book.close()
    print("S82R", len(keyed), "keyed,", len(older), "in early years")
    return train, older
