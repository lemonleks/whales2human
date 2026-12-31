"""Upper bounds using #14's published tables only. No raw sensor replay."""
from pathlib import Path
import re
import sys


def parse_table(text, heading, cols, denominators):
    table = text.split(heading, 1)[1].split('\n\n', 1)[0].splitlines()
    result = {}
    for line in table:
        if not re.match(r'^\| (?:201[45]-|\d+ [A-Za-z]+ 201[45])', line):
            continue
        row = [s.strip() for s in line.strip('|').split('|')]
        key = row[0].split(' · ')[1]
        if key in result:
            raise ValueError('repeated tag pair')
        if denominators:
            counts = tuple(0 if row[i] == '—' else int(row[i].split('/')[1]) for i in cols)
        else:
            counts = tuple(map(int, row[cols[0]].split('/')))
        if len(counts) != 2 or min(counts) < 0:
            raise ValueError('expected two nonnegative counts')
        result[key] = counts
    return result


def describe(rows):
    # Every disjoint fast/slow match uses one of each on the same date.
    # Dropping the directed-pair, distance and time requirements can only add matches.
    bound = [min(fast, slow) for fast, slow in rows.values()]
    return sum(a + b for a, b in rows.values()), sum(bound), sum(v > 0 for v in bound)


def main(source):
    text = source.read_text(encoding='utf-8')
    eligible = parse_table(text, '| Date and tags | Linked before role checks', (4, 5), True)
    expanded = parse_table(text, '| Date and tags | Wearer openings', (3,), False)
    assert set(eligible) == set(expanded) == {'119a/b', '078a/c', '090a/b'}
    for label, rows, expected in [('eligible', eligible, (6, 0, 0)),
                                  ('relaxed', expanded, (85, 7, 1))]:
        openings, pairs, dates = describe(rows)
        assert (openings, pairs, dates) == expected
        print(f'{label}: {openings} openings, at most {pairs} pairs on {dates} dates')
    assert describe({'a': (5, 0), 'b': (0, 5)}) == (10, 0, 0)
    assert describe({'a': (7, 4), 'b': (4, 5), 'c': (2, 2)}) == (24, 10, 3)


if __name__ == '__main__':
    default = Path(__file__).resolve().parents[2] / 'theories/current/paired-descent.md'
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else default)
