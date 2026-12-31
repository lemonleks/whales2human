"""Cross-check manuscript counts against the closed, synthetic decision archive."""
from pathlib import Path
import numpy as np
import csv
from collections import Counter
import json
p = Path(__file__).resolve().parent
def table(file):
    return list(csv.DictReader((p/file).read_text(encoding="ascii").splitlines()))
with np.load(p/'test.npz',allow_pickle=False) as data:
    y = data['labels']
    clocks = data['times']
    gaps = data['missing']
    owners = data['owners']
    margin = data['margin']
    true = data['truth']
    assert data['methods'].tolist()==['D2','B4.25']
    assert json.loads(str(data['hashes']))==json.loads((p/'selection.txt').read_text())['hashes']
if (p/'d2-counts.txt').exists():
    assert table("test-counts.txt")[:24]==table("d2-counts.txt")
    assert all(r in table("test-rates.txt") for r in table("d2-rates.txt"))
assert (p/"test-counts.txt").read_bytes()==(p/"test-independent.txt").read_bytes()
for m in range(2):
    a=y[m]
    c=a[:,:,2:6]
    print('full, negative, swap, omissions, background, edges',int((c>=0).sum()),int((c<0).sum()),
          int((a[:,:,26:]>=0).sum()),int((a[:,:,6:26]>=0).sum()),int((a[:,:,0]>=0).sum()),int((a[:,:,1]>=0).sum()))
    assert np.array_equal(a==-2,gaps[m]>0)
    print('complete P5 categories at lag4-202', Counter(map(tuple,a[:,5,4:6].tolist())))
ref=[]
for m in range(2):
    right = (y[m,:,:,2:6] == np.arange(4))
    a,b = np.diff(clocks[m,:,:,2:6]),np.diff(true)
    for i in range(4):
        for j in range(4):
            right &= ((a[...,i] <= a[...,j])==(b[...,i]<=b[...,j]))
    print('individual, paired',int(right.sum()),int((right[...,::2]&right[...,1::2]).sum()))
    ref.append(right[...,::2]&right[...,1::2])
base,new=ref
print("lost/gained",int((base & ~new).sum()), int((new & ~base).sum()))
for parity in range(2):
    print("by level",parity,[int(x[parity::2].sum(0).min()) for x in ref])
z=[int(np.delete(new,i,axis=0).sum(0).min()-np.delete(base,i,axis=0).sum(0).min())*100/399 for i in range(400)]
print("leave one",min(z),max(z))
slots=gaps[1,:,5,16:26]
print("P5 missing returns, slot matches, infinite",int((slots>0).sum()),int((slots==np.tile(np.arange(1,6),2)).sum()),
      int(np.isinf(margin[1,:,5,16:26][slots>0]).sum()))
print("P5 complete partials",int((gaps[1,:,5,4:6]>0).sum()))
print("P5 complete partial by order", [Counter(map(int,x)) for x in gaps[1,:,5,4:6].T])
mask=(y[1]!=-1)
for t,h in zip(clocks[1][mask], owners[1][mask]):
    peaks=[i for i in list(t)+list(h) if i>0]
    assert len(set(peaks))==len(peaks)
print("checked assignments",len(clocks[1][mask]))
