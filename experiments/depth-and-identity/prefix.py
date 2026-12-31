"""Interventions on the issued minute tables and click prefixes, holding file screens fixed."""

from dataclasses import replace
from linkage import link
from minute import propose, predict, R38, R70, FIRST, LAST


def check_prefixes(files, issues, models, clicks, pairs):
    def signature(items):
        return [
            (
                r["row"]["file"],
                r["row"]["track"],
                r["second"],
                r["local"],
                r["coincidences"],
                r["shift2"],
                r["validation"],
            )
            for r in items
        ]

    # Remove every 384 outcome and all currently unseen 705 information.
    clipped = {}
    for (site, name), file in files.items():
        if FIRST <= name < LAST and site in (R38, R70):
            clipped[site, name] = replace(
                file, data={m: r for m, r in file.data.items() if site == R70 and m <= 6}
            )
    rows = [r for r in issues if r["file"] in clipped and r["file"][0] == R70 and r["m"] == 6]
    expected = {(r["file"], r["track"]): r for r in rows}
    assert len(expected) == len(rows)
    for plant in (False, True):
        regenerated = []
        for key, file in clipped.items():
            if plant:
                # Plant extreme values and a different pattern of missing future labels.
                m = 7 if key[0] == R70 else 2
                file.data[m] = {
                    w: dict(
                        depth=10000 + w, height=89, bearing=50, clicks=200, loud=80, interval=0.36
                    )
                    for w in file.ready
                    if w % 2 == 0
                }
            if key[0] != R70:
                continue
            for r in propose(key, file, 6):
                old = expected[key, r["track"]]
                for field in r:
                    assert old[field] == r[field]
                for model, formula in models.items():
                    assert predict(formula, r) == old[model]
                regenerated.append(r)
        assert len(regenerated) == len(rows)
        regenerate_clicks = {
            key: {i: t + [(420 if key[0] == R70 else 85) * 1000000] for i, t in group.items()}
            for key, group in clicks.items()
        }
        _, again = link(clipped, regenerated, regenerate_clicks)
        assert signature(again) == signature(pairs)
    return dict(issues_checked=len(rows), links_checked=len(pairs), interventions=2)
