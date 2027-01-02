"""Check nominal coverage across both T-5521 double starts."""
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from runpy import run_path

audit = run_path(str(Path(__file__).with_name('audit.py')))
half = timedelta(minutes=30)


def check(site, start):
    base = f'sanctsound/audio/{site.lower()}/sanctsound_{site.lower()}_02/audio/'
    rows = audit['inventory'](base, False)
    digest = sha256(''.join(k+' '+g+'\n' for k, g in rows).encode()).hexdigest()
    assert [p.split()[2] for p in audit['pins'] if p.startswith(site+' ')] == [digest]
    meta = audit['read'](audit['root']+base.removesuffix('audio/')+
                         f'metadata/SanctSound_{site}_02.json')
    assert sha256(meta).hexdigest() == next(p.split()[1] for p in audit['pins']
                                            if p.startswith(site+' '))
    times = sorted((datetime.strptime('20'+k.split('_')[-1][:-5], '%Y%m%d%H%M%S'), k, g)
                   for k, g in rows)
    bins = [[r for r in times if start+i*half <= r[0] < start+(i+1)*half]
            for i in (-1, 0, 1)]
    assert list(map(len, bins)) == [1, 2, 1]
    window = sum(bins, [])
    headers = sha256()
    for label, (t, key, generation), (following, _, _) in zip(
            ('previous', 'A', 'B'), window[:-1], window[1:], strict=True):
        data = audit['read'](audit['root']+key+'?generation='+generation, True)
        assert len(data) == 42 and data[:4] == b'fLaC'
        assert data[4] & 127 == 0 and int.from_bytes(data[5:8], 'big') == 34
        headers.update(data)
        word = int.from_bytes(data[18:26], 'big')
        assert word >> 36 == (48000 << 8) + 15
        samples = word & ((1 << 36)-1)
        assert samples > 0
        step = int((following-t).total_seconds())
        assert step > 1
        residual = step-samples/48000
        print(site, label, t, following.time(), data[18:26].hex(), samples, step,
              f'{residual:+.6f}')
        if label == 'A':
            change = max(0, samples/(step+1)-48000, 48000-samples/(step-1))
            print('compatible', abs(residual) <= 1, 'minimum change %', 100*change/48000)
    expected = {
        'PM02': 'd408b9705b8f5272b11c91404dd8b727a5f32fa96c9b54c45db90661b2b19c37',
        'PM01': 'f801e385060243740a80932391d95e956cf99cf4eaf13de50064cbe414e893e7',
    }
    assert headers.hexdigest() == expected[site]
    print(site, headers.hexdigest())


check('PM02', datetime(2021, 3, 18, 2))
check('PM01', datetime(2021, 4, 1, 11, 30))
