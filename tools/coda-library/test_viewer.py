import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

import serve


class Library(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.args = Namespace(csv=root/'input.csv', audio=root, tags=None, example=None)

    def read(self, rows):
        self.args.csv.write_text('id,place,recording,click_times_s,sound,sound_hold,copy_of\n'+rows)
        return serve.load(self.args)

    def test_marks_only(self):
        rows, files = self.read('coda-a,Site,run,0.1 0.2 0.4,missing.wav,,\n')
        self.assertEqual(files, {})
        self.assertEqual(rows['coda-a']['reason'], 'Timing marks only')
        self.assertEqual(rows['coda-a']['trust'], 'weak')

    def test_exclusions(self):
        self.assertEqual(self.read('coda-a,Site,run,0 1,,hold,\ncoda-b,Site,run,0 1,,,coda-a\n'), ({},{}))

    def test_paths_and_times(self):
        for cells in ('0 1,../escape.wav','1 0,','1 nan,','1 1,','0 500,'):
            with self.assertRaises(ValueError):
                self.read(f'coda-a,Site,run,{cells},,\n')

    def test_unique_id(self):
        with self.assertRaises(ValueError):
            self.read('coda-a,Site,run,0 1,,,\n'*2)


class TagAnnotations(unittest.TestCase):
    @staticmethod
    def entry(tag, name, start, role='1.0'):
        gaps = {f'ICI{i}': '0' for i in range(1, 41)}
        gaps['ICI1'] = '0.1'
        return dict(Tag=tag, Name=name, TsTo=str(start), Focal=role,
                    Date='', Unit='', guy_coda_type='', nClicks='2', **gaps)

    def unresolved(self, row, name, annotation):
        self.assertEqual(row['annotated_role'], annotation)
        self.assertEqual(row['annotated_name'], name)
        for field in ('whale', 'caller_label', 'tag_wearer'):
            self.assertEqual(row[field], '')

    def test_source_faults(self):
        import csv
        from unittest.mock import patch
        entry = self.entry('sw078a', 'A', 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'tags.csv'
            with path.open('w') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(entry))
                writer.writeheader()
                writer.writerows([entry]*174)
            with patch.object(serve, 'verify'):
                rows = {r['id']: r for r in serve.tags(path)}
        self.assertIn('Repeated click', rows['coda-s19a-106']['row_warning'])
        self.assertIn('Multiple codas', rows['coda-s19a-175']['row_warning'])
        self.assertNotIn('row_warning', rows['coda-s19a-2'])

    def test_sw106a_cutoff(self):
        rows = {3330: self.entry('sw106a', 'FRUIT', 31397.0402),
                2: self.entry('sw106a', 'FRUIT', 30624.9, '0.0'),
                3: self.entry('sw106a', 'FRUIT', 30624)}
        focal, other, early = serve.tag_rows(rows, {})
        self.unresolved(focal, 'FRUIT', 'focal')
        self.unresolved(other, 'FRUIT', 'other')
        self.assertIn('30,625', focal['caller_warning'])
        self.assertEqual(early['whale'], 'FRUIT')

    def test_dual_focal(self):
        rows = {2059: self.entry('sw090a', 'PINCHY', 5300.5731),
                2344: self.entry('sw090b', 'FORK', 3850.7676)}
        pairs = {2059: [2344], 2344: [2059]}
        left, right = serve.tag_rows(rows, pairs)
        self.unresolved(left, 'PINCHY', 'focal')
        self.unresolved(right, 'FORK', 'focal')
        for a, b in ((left, right), (right, left)):
            self.assertIn(b['id'], a['note'])
            self.assertIn('Both tags', a['caller_warning'])
        rows[2344]['Focal'] = '0.0'
        self.assertEqual(next(serve.tag_rows(rows, pairs))['whale'], 'PINCHY')
