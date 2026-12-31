"""Synthetic checks and verification of the released summaries. No archive needed."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from direction import axis, estimate, interrupted, POS
from measure import steering, wave, FS
import score
import count_directions


class TestPulse(unittest.TestCase):
    def test_offsets_follow_the_local_bearing_convention(self):
        for b,h in [(0,0),(-100,6),(145,-15)]:
            path = POS @ axis(b,h)
            shifts = steering(b,h)
            np.testing.assert_allclose(shifts, -(path-path.mean())*FS/1500, atol=1e-12)
            self.assertAlmostEqual(sum(shifts),0.)

    def test_changing_fourth_channel_cannot_move_peak(self):
        x = np.zeros((1000,4))
        x[500] = 1.
        raw = np.zeros_like(x)
        p = wave(raw,x,.001,500,np.zeros(4))
        x[:,3] *= -1
        x[400,3] = 10
        other = wave(raw,x,.001,500,np.zeros(4))
        self.assertEqual((p[0],p[-1]),(497,4))
        self.assertEqual((other[0],other[-1]),(497,2))

    def test_veto_clipping_at_any_microphone(self):
        x = np.zeros((1000,4))
        x[511] = .8
        raw = np.zeros_like(x)
        raw[503,3] = .999
        self.assertEqual(wave(raw,x,.001,490,np.zeros(4))[-1],3)

    def test_silent_reference_fails(self):
        x = np.zeros((1000,4))
        self.assertEqual(wave(x,x,0.,500,np.zeros(4))[-1],0)
        x[500]=.1
        self.assertEqual(wave(x,x,0.,500,np.zeros(4))[-1],0)

    def test_unsteered_recovery(self):
        # A band-limited pulse at the predicted phase on four channels.
        angles = (-75.,10.)
        p = np.arange(96)[:,None]-48-steering(*angles)
        w = np.cos(2*np.pi*.175*p)*np.exp(-.5*(p/3.5)**2)
        r = estimate(w,axis(*angles))
        self.assertLess(r[0],.1)
        self.assertLess(r[-2],1.)
        self.assertEqual(r[-1],5)
        self.assertEqual(estimate(w,axis(-45.,10.))[-1],4)

    def test_split_can_leave_another_gap(self):
        marks = np.arange(0.,16.,.5)
        self.assertEqual(interrupted(marks,15,16,.5),1)
        self.assertEqual(interrupted(np.r_[marks,17.],15,16,.5),1)
        self.assertEqual(interrupted(np.r_[marks,17.,19.,21.],15,16,.5),0)

    def test_equal_gap_weights(self):
        fake = [{'case':i} for i in [1,1,1,2]]
        trials = [{n:{'stage':s} for n in score.METHODS} for s in [4,4,4,0]]
        rates = score.fractions(range(4),fake,trials)
        self.assertEqual(np.mean(list(rates.values()),axis=0)[0],.5)

    def test_summary_replay(self):
        for f,expected in [(lambda:score.report(*score.load(HERE)),'results.txt'),
                           (lambda:count_directions.report(HERE),'bearings.txt')]:
            out = StringIO()
            with redirect_stdout(out):
                f()
            self.assertEqual(out.getvalue(),(HERE/expected).read_text())


if __name__=='__main__':
    unittest.main()
