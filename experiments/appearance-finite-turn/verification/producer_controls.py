"""No-waveform independent controls for T-2986's actual table writer. Never reads a biological recording.
Run: python producer_controls.py PATH_TO_REPOSITORY (needs numpy, scipy and numba).
The truth is only used to generate source feature rows before the unmodified producer, and check its recovered outputs.
"""
import csv
import hashlib
import io
import json
import pathlib
import sys
import warnings
import platform


ROOT = pathlib.Path(sys.argv[1]).resolve()
EXPECTED = {
    'whale-minutes/listen.py': '7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153',
    'whale-minutes/tables.py': '4cce52f2060615cc0f6b44bad254d3c102197155a387a150d67e6a97754ad2d2',
    'whale-minutes/recorders.csv': '5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e',
    'whale-minutes/moved.csv': 'a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308',
    'whale-minutes/place.py': '26512051a060b82e62a21d95d17a6043b81c65d2749059526a69545821f52507',
    'adeon/lander.py': '0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643',
    'adeon/far.py': '070fa0947aaea5deb3154bc426b4f7346e2402165b9ba9391884f2e68a7fbbbb',
    'adeon/pace.py': '0b985606cad7616b0875d2e9de42cc119d77b4f282969ff5e141c8945456e6fe',
    'adeon/length.py': 'd07b28f638a0c620efc1300295e5c4f4060d056ad817b9bc19ce9fc5e9de2d3b',
    'adeon/neighbours.py': '966bba5b63922f28ebd411849e98bf831c70a456ca3e50e5d7078361d5bf4ea7',
    'slow-listeners/slow.py': '884795cb61d1e70e53d9e325521dae14f9b5ed32e075393367b5b9d740e96bbe',
}
for path, digest in EXPECTED.items():
    assert hashlib.sha256((ROOT/'experiments'/path).read_bytes()).hexdigest() == digest, path
def no_net(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        raise RuntimeError('No network is needed for either control.')
sys.addaudithook(no_net)
sys.path.insert(0,str(ROOT/'experiments/whale-minutes'))
import numpy as np
import tables
import listen
import numba
import llvmlite
import scipy
cal = listen.array('2022','20220101T000000Z')  # sensor calibration only.
assert np.array_equal(cal['up'], [0,0,1])
dur, onset = 600, 240
ta = np.arange(.25,dur,1.)
tb = np.arange(onset+.78125,dur,1.0625)  # 17/16 s rhythm; no adjacent pair is within the 8 ms detector dead time.

def fixture(slope, newcomer=tb):
    def emit(t, theta):
        # For this upright array, (cos(theta),sin(theta),0) is producer compass theta.
        theta = np.deg2rad(theta); el = np.deg2rad(10)
        unit = np.stack((np.cos(theta)*np.cos(el), np.sin(theta)*np.cos(el), np.full(len(t),np.sin(el))), axis=1)
        slow = unit @ np.linalg.inv(cal['T']).T  # uncalibrated detector slowness*C, not azimuth.
        a = np.zeros((len(t),10),'f4')
        a[:,0],a[:,1],a[:,2:5],a[:,5],a[:,6],a[:,7],a[:,8],a[:,9] = t,26,slow,-48,0,0.95,3.8,.72
        assert np.allclose(a[:,2:5].astype(float)@cal['T'].T,unit,atol=2e-7)
        return a
    x = np.concatenate((emit(ta,20 + slope*np.maximum(ta-onset,0)/60),emit(newcomer,np.full(len(newcomer),80.))))
    x = x[np.argsort(x[:,0])]
    np.testing.assert_array_equal(x[:,0],np.sort(np.r_[ta,newcomer]).astype('f4'))
    assert np.min(np.diff(x[:,0])) > .008
    # Check all generated arrivals satisfy the upstream post-detector usable() filter.
    assert len(listen.lander.usable(x)) == len(x)
    return x

def producer(x):
    # Truth labels, planted magnitude, onset, identifier of affected source never enter producer.
    f = io.BytesIO()
    np.savez(f,d=x,noise=np.full(dur,-48,'f4'),background=np.full((dur//60,9),-48,'f4'))
    f.seek(0)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Mean of empty slice', RuntimeWarning)
        warnings.filterwarnings('ignore', 'invalid value encountered in scalar divide', RuntimeWarning)
        rows, clicks, _ = tables.one(('2022','SYNTH.20220101T000000Z',f))
    assert np.array_equal(clicks['second'],x[:,0])
    def read(key):
        return list(csv.DictReader([','.join(tables.COLUMNS[key]),*rows[key]]))
    return read('whales'),read('minutes'),read('recordings')[0],clicks
def summary(x):
    whales, mins, rec, clicks = producer(x)
    if not whales:
        return {'tracks':0}
    assert int(rec['whales']) == len(whales) == 2 and float(rec['fit']) == 100
    # Label solely by observed first times; ordering and truth labels are not handed to tracker.
    resident,newcomer = sorted(whales,key=lambda w:int(w['first']))
    assert int(resident['first'])==30 < int(newcomer['first']) and int(newcomer['first'])>=90
    for w,truth in ((resident,ta),(newcomer,tb)):
        assigned=clicks['second'][clicks['whale']==int(w['whale'])]
        np.testing.assert_array_equal(assigned,truth.astype('f4'))
    mr = {int(i['minute']):float(i['bearing']) for i in mins if i['whale']==resident['whale'] and int(i['clicks'])>0}
    ma = {int(i['minute']):float(i['bearing']) for i in mins if i['whale']==newcomer['whale'] and int(i['clicks'])>0}
    assert all(x==80. for x in ma.values()) and mr[0] == 20
    # Exported interpolated directional window medians only, no replanting. Descriptive paired checks, not animal estimates.
    m = int(newcomer['first'])//60
    gaps = [abs((mr[m+j]-ma[m]+180)%360-180) for j in range(-2,3)]
    before,middle,after = gaps[1:4]
    return dict(tracks=2, first=int(newcomer['first']), clicks_per_track=[int(w['clicks']) for w in (resident,newcomer)],
                minute_degrees=[mr[i] for i in sorted(mr)], g5=gaps, parent=round(2*middle-before-after,5),
                separated=round((after-gaps[4])-(gaps[0]-before),5),
                steady_slope=round((mr[8]-mr[6])/2,5))
def main():
    unplanted=fixture(0.)
    baseline=summary(unplanted)
    assert baseline['parent']==baseline['separated']==baseline['steady_slope']==0
    records={'null':baseline}
    pre = unplanted[:,0] < onset
    for slope in (2.,-2.):
        x=fixture(slope)
        assert np.array_equal(unplanted[pre],x[pre])
        assert np.array_equal(np.delete(unplanted, [2,3,4], 1),np.delete(x,[2,3,4],1))
        assert not np.array_equal(x,unplanted)
        q=summary(x)
        assert q['steady_slope'] == slope and q['separated'] == slope and q['parent']*slope>0, q
        assert q['first']==baseline['first'] and q['clicks_per_track']==baseline['clicks_per_track']
        records['persistent_%+g'%slope] = q
    low=unplanted.copy();low[:,1]=5
    assert summary(low) == {'tracks':0} # real tracker must reject these; truth cannot rescue.
    twin=fixture(0.,np.arange(onset+.75,dur,1.))
    intermediate=listen.whales(twin,cal,dur)
    final,_,_,_=producer(twin)
    assert len(intermediate)==2 and len(final)==1
    print(json.dumps({'pin':'9da3b0fdc72d731b9937a58a6850235c36b1ea31','versions':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'numba':numba.__version__,'llvmlite':llvmlite.__version__},'plant_onset_s':onset,'first_new_source_click_s':float(tb[0]),'same_ici_constant_lag_control':{'direction_tracks':len(intermediate),'final_tracks':len(final)},'low_snr_tracks':0,'control':records},indent=2))
if __name__ == '__main__': main()
