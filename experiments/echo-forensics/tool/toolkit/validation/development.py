'''Local development replay. Requires the project caches and linked audio.'''
from pulses import root,here,fs,score
from collections import defaultdict,Counter
from pathlib import Path
import csv,tempfile
import numpy as np
import soundfile as sf
cache=root.parent/'cache'
mapping=dict(A='3M_ch4',B='3M_ch5',C='3M_ch6',E='3S_ch5',F='3S_ch6',G='10M_ch2',H='10M_ch3',I='10S_ch1',J='10S_ch5')
allrows=[];offsets=[]
for mic,channel in mapping.items():
    test=channel.startswith('3')
    table=cache/'ear'/f'{"new" if test else "prac"}_{mic}.txt'
    times=defaultdict(set);refs={}
    for line in table.read_text().splitlines():
        w=line.split()
        if not w: continue
        if w[0]=='whale': refs[mic+w[1]]=float(w[8]) if w[11]=='taken' else ''
        if w[0]=='clicks': times[mic+w[1]].update(map(float,w[3:]))
    files=sorted((cache/'echo5/autec').glob(channel+'_*.wav'),key=lambda p:int(p.stem.split('_')[-1].split('-')[0]))
    assert all(sf.info(p).samplerate==fs for p in files)
    sound=np.concatenate([sf.read(p,dtype='float32')[0] for p in files])
    groups={}
    for key,t in times.items():
        keep=[]
        for v in sorted(t):
            if not keep or v-keep[-1]>=.03: keep.append(v)
        groups[key]=keep
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'channel.wav'
        sf.write(path,sound,fs,subtype='FLOAT')
        allrows.extend(r+[refs[r[0]]] for r in score(path,groups))
print(len(allrows),Counter(r[3] for r in allrows))
with (here/'development.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow('id selected usable decision ensemble_ms envelope_ms odd_ms even_ms before_ms after_ms prior_ms'.split())
    w.writerows(allrows)
tags=[]
for r in csv.DictReader((root.parent/'coda-library/codas.csv').open()):
    if not (r['recording'].startswith('s07_') and r['tag_wearer'] and r['tag_wearer']==r['whale'] and r['click_times_s']):continue
    tags.extend(score(root.parent/r['sound'],{'call':list(map(float,r['click_times_s'].split()))}))
print(len(tags),Counter(r[3] for r in tags),max(r[1] for r in tags))
