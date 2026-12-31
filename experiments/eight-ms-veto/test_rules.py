"""The two conflict causes that never occurred in the recordings, on made-up tracks."""
import unittest

import numpy as np

from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forecast import FS, LENGTH, rules

# Buoys 100 m apart: with the 20 m allowance the limit is 81.7 ms, or 1,307 samples.
TRACKS = {'A':np.zeros((LENGTH,3)),'B':np.zeros((LENGTH,3))+[100,0,0]}


def trial(apart,gap,policy='conflict'):
    return dict(state='pair',policy=policy,w1='A',w2='B',next1=20*FS,next2=20*FS+gap,
                first=1000,second=1000+apart,both=5000)


class Causes(unittest.TestCase):
    def check_rule(self,apart,gap,cause,one,two):
        r = rules(trial(apart,gap),TRACKS)
        self.assertEqual((r['cause'],r['old'],r['new1'],r['new2']),(cause,5000,one,two))

    def test_cutoff_alone_uses_a_witness(self):
        self.check_rule(129,1300,'apart',1000,1129)

    def test_distance_alone_falls_back(self):
        self.check_rule(128,1320,'limits',5000,5000)

    def test_both_fall_back(self):
        self.check_rule(129,1320,'both',5000,5000)

    def test_two_second_window_falls_back(self):
        far = dict(TRACKS,B=np.zeros((LENGTH,3))+[9000,0,0])
        self.assertEqual(rules(trial(0,2*FS+1),far)['cause'],'limits')

    def test_other_policies_are_untouched(self):
        r = rules(trial(0,0,'agree'),TRACKS)
        self.assertEqual((r['cause'],r['new2']),('',5000))


if __name__=='__main__':
    unittest.main()
