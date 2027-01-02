import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

EXPECTED = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'

def read(path):
    path = Path(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f'input SHA-256 mismatch: {digest}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f)), digest

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    a = p.parse_args()
    rows, digest = read(a.input)
    prevalence = Counter(r['CodaType'] for r in rows if r['CodaType'])
    target = [r for r in rows if 1 <= int(r['codaNUM2018']) <= 4930]
    rare_types = {t for t, n in prevalence.items() if 1 <= n <= 5}
    rare_targets = [r for r in target if r['CodaType'] in rare_types]
    print('input_sha256', digest)
    print('all_rows', len(rows), 'types', len(prevalence), 'min_type_frequency', min(prevalence.values()), 'max_type_frequency', max(prevalence.values()))
    print('older_rows', len(target), 'older_types', len({r['CodaType'] for r in target}), 'rare_labels_frequency_1_to_5', len(rare_types), 'rare_target_rows', len(rare_targets))
    print('eligible_pairs 0; morphology estimate not defined; stop: no rare targets under frozen definition')
if __name__ == '__main__': main()
