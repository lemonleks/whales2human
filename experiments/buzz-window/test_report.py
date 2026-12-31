"""Aggregate checks must detect mistaken labels, denominators and conclusions."""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import validate_numbers,compare


class ReportChecks(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path(__file__).with_name('expected.json').read_text())

    def reject(self):
        with self.assertRaises(AssertionError):validate_numbers(self.data)

    def test_moving_one_eligibility_class(self):
        self.data['matched']['shared']+=1
        self.reject()

    def test_using_seconds_as_milliseconds(self):
        self.data['grid']['pct']['ranges'][0][0]+=1000
        self.reject()

    def test_calling_a_shift_a_replication(self):
        self.data['audit']['native_pass_ages']['reverse_pct'][1]=1
        self.reject()

    def test_inverting_derivative(self):
        self.data['audit']['derivatives'][1]*=-1
        self.reject()

    def test_weaker_fit_instead_of_an_upper_bound(self):
        self.data['between']['max_pct_bound']=0.6
        self.reject()

    def test_silent_change_of_metric_or_ids(self):
        compare([0,1,1.0],[0,1,1.0+1e-9])
        for bad in ([0,1,1.0001],[False,1,1.0],[0,1,float('nan')],[0,1]):
            with self.assertRaises(AssertionError):compare([0,1,1.0],bad)


if __name__=='__main__':unittest.main()
