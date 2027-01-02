"""Make an entirely fictional group-level example without any input data."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import custodian as c


def block(key, start, build, mode, **kwargs):
    return dict(kind=key,condition=mode,
                versions={k:f"v{j:04d}" for j,k in enumerate(c.VERSIONS[key].split(),1)},
                attest={k:True for k in c.ASSURE[key].split()},
                groups=[dict(group=start+i,**build(i)) for i in range(16)],**kwargs)


def p3(i):
    # Rows = A, columns = B. The last row/column contains abstentions.
    return dict(present=[[30+i,4,0],[6,10,1],[0,2,2]],
                absent=[[2,6,0],[4,38+i,1],[0,2,2]])


def p4(i):
    return dict(single=24+i, multiple=5, empty=1, inside=27+i,
                position_m=[8,6+i,5,3,2,0],
                direction_deg=[3,8+i,7,5,1,0],
                clock_ms=[0,5,13+i,6,3,2,1], order=[20+i,1,9])


def p5(i):
    retained = 5+i
    n = 3*retained
    k = 2*retained
    return dict(candidates=retained+10,synced=retained+8,assigned=retained+7,
                covered=retained+6,quiet=retained+4,early_triples=3,early_windows=4,
                surface_lost=1,retained=retained,n_all=n,n_sound=k,
                dives_all=retained+2,dives_sound=retained,
                sse_0_all=round(n*(0.23+i*.001),6),sse_1_all=round(n*0.215,6),
                sse_1_sound=round(k*0.22,6),sse_2_sound=round(k*(.21-i*.002),6))


def fixture():
    return dict(schema=c.VERSION,purpose="synthetic",attest={k:True for k in c.COMMON.split()},
                studies=[block("P3",100,p3,"overlap",truth="insertion"),
                         block("P4",200,p4,"buoy",with_order=True,clock_mode="utc"),
                         block("P5",300,p5,"primary",flow_only=False)])


def flow_fixture():
    doc = fixture()
    b = doc["studies"][2]
    doc["studies"] = [b]
    b["flow_only"] = True
    b["attest"] = {"paired_tags":True,"verified_quiet":True}
    b["versions"] = {k:b["versions"][k] for k in ("protocol","clock","attribution")}
    b["groups"] = [{k:v for k,v in x.items() if k=="group" or k in c.P5COUNTS[:9]} for x in b["groups"]]
    return doc


if __name__=="__main__":
    if len(sys.argv)!=2 and not (len(sys.argv)==3 and sys.argv[2]=="--flow"):
        sys.exit("Usage: python3 -I -B make_example.py NEW_SYNTHETIC_FILE.json [--flow]")
    with open(sys.argv[1],"x",encoding="utf-8",newline="\n") as f:
        f.write(json.dumps(flow_fixture() if len(sys.argv)==3 else fixture(),indent=2,sort_keys=True)+"\n")
