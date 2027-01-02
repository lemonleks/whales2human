"""Local catalogue only. No pilot inputs or review writes."""
import base64, csv, io, json, sys, tempfile, threading
from pathlib import Path
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
import coda_echo
import coda_context
import local_encounter

import echo_rule
import show

LOCK = threading.Lock()
ROWS = {}
FILES = {}
EXCERPTS, ARCHIVE, PAUSES, LEADS = {}, {}, {}, {}
SOUNDS=FILES
ALL_ROWS=ROWS
AUDIO=FILES
BY_RECORD={}
BY_SOUND={}
def record_key(r):
    return (r['place'],r['recorder'],r['recording'] or r['id'],r['channel'],r['date'] if not r['utc'] else '')

def register(rows,files):
    ROWS.update(rows)
    FILES.update(files)
    for key,row in ROWS.items():
        BY_RECORD.setdefault(record_key(row),[]).append(key)
        if key in FILES and 'altered copy' not in row['note']:
            BY_SOUND.setdefault((FILES[key],row['channel']),[]).append((key,np.fromstring(row['click_times_s'],sep=' ')))

def reports():
    return [dict(source='README.md',body=(HERE/'README.md').read_text())]

DOMINICA_CUTS=set()
def location_label(r):
    if r['place']!='Watkins archive':return r['place']
    notes=r['note'].lower().partition('tape notes:')[2]
    return 'Dominica' if r['recording'] in DOMINICA_CUTS or 'dominica' in notes else 'Location unknown'


def catalogue(leads=False):
    from coda_rank import priority
    estimates,short={},{}
    fields=('id','trust','place','recording','start_s','clicks','rhythm','reason','utc','date')
    return json.dumps([[r[k] for k in fields]+(estimates.get(uid,[None,None])
                      if uid in FILES and 'altered copy' not in r['note'] else [None,None])
                      +[r.get(k,'') for k in ('frame_status','caller_label','frame_signal',
                                               'overlap_audit','whale','tag_wearer','unit','mixed_clicks')]+[location_label(r),uid in ARCHIVE,r.get('station') or getattr(ARCHIVE.get(uid),'station',''),uid in FILES and uid in short]
                      +(['pair' if r['lead']['count']==2 else 'wide' if r['lead']['method']=='Wide search + audio' else 'raw' if r['lead']['method']=='Raw audio' else 'table'] if leads else [None])+[priority(r)]
                      for uid,r in (LEADS if leads else ROWS).items()]).encode()


def evidence(x, sr, t):
    d, peaks, ratio = echo_rule.level(x,sr)
    indices = (t*1000*ratio).astype(int)
    hits = echo_rule.flags(d,peaks,indices)
    # 2 ms bins after each mark. Stop at the end of the real sound.
    traces = []
    edges = (np.arange(0,702,2)*ratio).astype(int)
    for k in indices:
        span = d[k:]
        traces.append([round(float(span[a:b].max()),1) for a,b in zip(edges,edges[1:]) if b<=len(span)])
    return dict(hits=[[int(i),round(delay/ratio,1)] for i,delay in hits[0]],
                controls=sum(bool(v) for k,v in hits.items() if k), traces=traces)


def release_context(uid):
    """Separate, playable excerpts only. Release order supplies no timeline."""
    row=ROWS.get(uid)
    if not row or not row['date'] or uid not in FILES:return []
    def number(r):
        name=r['recording']
        return int(name[5:]) if name.startswith('dswp_') and name[5:].isdigit() else None
    if number(row) is None:return []
    clips=sorted((number(r),key) for key,r in ROWS.items()
                 if key in FILES and number(r) is not None and r['date']==row['date']
                 and r['recorder']==row['recorder'] and r['place']==row['place']
                 and not r['copy_of'] and not r['sound_hold'])
    if (number(row),uid) not in clips:return []
    i=clips.index((number(row),uid))
    left=max(0,min(i-2,len(clips)-5))
    items=[]
    for n,key in clips[left:left+5]:
        try:
            seconds=sf.info(FILES[key]).duration
        except (RuntimeError,OSError):
            continue
        if .05<=seconds<=60:
            items.append(dict(id=key,number=n,duration=seconds,caller=ROWS[key]['whale']))
    return items


def scene(uid, wide, detail=None, archive=False,channel=None):
    r = ALL_ROWS[uid]
    result = {k:r[k] for k in ('recorder','note','check','terms','channel','rhythm_how','depth_m','local_time','reason')}
    if detail is None and r['recording'].startswith('dswp_'):result['excerpts']=release_context(uid)
    if uid in EXCERPTS:result['counterpart']=EXCERPTS[uid]
    if uid in LEADS:result['lead']=r['lead']
    result['research']={k:r.get(k,'') for k in (
        'level','frame_status','annotated_role','annotated_name','caller_warning','row_warning','caller_label','frame_signal','pair_evidence','partner_id',
        'frame_audio','overlap_audit','whale','unit','tag_wearer','diving','finder',
        'finder_version','click_source','sources','score','score_what','possible_duplicate_of')}
    partner=ALL_ROWS.get(r.get('partner_id'))
    if partner and partner['recording']==r['recording'] and uid in SOUNDS:
        result['partnerTimes']=np.fromstring(partner['click_times_s'],sep=' ').tolist()
    t = np.fromstring(r['click_times_s'],sep=' ')
    result['times'] = t.tolist()
    if uid not in SOUNDS:
        if not archive or uid not in ARCHIVE:return result
        result.update(reason='',archive=True)
    with sf.SoundFile(AUDIO[uid]) as f:
        sr = f.samplerate
        channel=int(r['channel']) if channel is None else int(channel)
        if not 0<=channel<f.channels:raise ValueError('unknown microphone')
        result.update(channel=str(channel),channels=f.channels,native=getattr(f,'native',sr))
        if t[0]<0 or t[-1]>=f.frames/sr:
            return dict(result,reason='Marks outside local audio')
        start = max(0,int((t[0]-5)*sr))
        f.seek(start)
        x = f.read(int((t[-1]+5)*sr)-start,dtype='float32',always_2d=True)[:,channel]
    t -= start/sr
    duration = min(len(x)/sr, (8 if wide else 3.8) + t[-1]-t[0])
    a = max(0,int(min((t[0]+t[-1]-duration)/2,len(x)/sr-duration)*sr))
    y = x[a:a+round(duration*sr)]
    if detail is not None:
        # Only allow magnifying within this catalogue excerpt.
        offset,span=detail
        if not 0<=offset<len(y)/sr or not .075<=span<=4:
            return None
        span=min(span,len(y)/sr-offset)
        if span<.075:
            return None
        return detail_image(x,sr,a/sr+offset,span,2180,600)
    with tempfile.TemporaryDirectory() as tmp:
        pic = Path(tmp)/'scene.webp'
        show.picture(x,sr,a/sr,len(y)/sr,pic,lo=500,per_second=180,scale=2,quality=88,axes=False)
        result['picture'] = base64.b64encode(pic.read_bytes()).decode()
    wav = io.BytesIO()
    sf.write(wav,y/max(float(abs(y).max()),1e-9)*.95,sr,format='WAV',subtype='PCM_16')
    result.update(start=(start+a)/sr, duration=len(y)/sr, sr=sr,
                  audio=base64.b64encode(wav.getvalue()).decode())
    result['wave']=[round(float(b.max()),4) for b in np.array_split(abs(y)/max(float(abs(y).max()),1e-9),900)]
    if 'altered copy' not in r['note']:
        import click_variation
        result['variation']=click_variation.measure(x,sr,t)
        result['head']=coda_echo.head(x,sr,t,r)
        result['delay']=coda_echo.delay(x,sr,t)
        data=surroundings(uid)
        if data:
            result['context']=coda_context.summarize(data,result['head'])
        left = max(0,int((t[0]-3)*sr))
        result['echo'] = evidence(x[left:int((t[-1]+3)*sr)],sr,t-left/sr)
    return result


def surroundings(uid):
    r=ALL_ROWS[uid]
    if uid not in SOUNDS or 'altered copy' in r['note']:return
    path=SOUNDS[uid]
    t=np.fromstring(r['click_times_s'],sep=' ')
    center=(t[0]+t[-1])/2
    nearby=tuple((key,tuple(times-center)) for key,times in BY_SOUND[(path,r['channel'])]
                 if key!=uid and len(times)>=3 and
                 (t[0]-30<=times[0]<=times[-1]<t[0]-.035 or t[-1]+.035<times[0]<=times[-1]<=t[-1]+30))
    return coda_context.context(path,int(r['channel']),r['click_times_s'],
        r['recording'].startswith(('dep03_s3_','dep03_s6_')),path.stat().st_mtime_ns,nearby)


def neighbor(uid,index,group=False):
    data=surroundings(uid)
    if not data:return
    r=ALL_ROWS[uid]
    times=np.fromstring(r['click_times_s'],sep=' ')
    center=(times[0]+times[-1])/2
    duration=.65
    if group:
        groups=(data.get('voices') or {}).get('groups',[])
        if index==-1:
            at,end=times[0],times[-1]
        elif 0<=index<len(groups):
            item=groups[index]
            at,end=center+item['start'],center+item['end']
        else:return
        duration=min(16,end-at+.55)
    else:
        if not 0<=index<len(data['events']):return
        at=center+data['events'][index][0]
    with sf.SoundFile(SOUNDS[uid]) as f:
        sr=f.samplerate
        start=max(0,round((at-.25)*sr))
        f.seek(start)
        x=f.read(round(sr*duration),dtype='float32',always_2d=True)[:,int(r['channel'])]
    wav=io.BytesIO()
    sf.write(wav,x/max(float(abs(x).max()),1.e-9)*.95,sr,format='WAV',subtype='PCM_16')
    return wav.getvalue()


def encounter_data(uid,at=None,marks_only=False,channel=None):
    if uid not in ALL_ROWS:return
    row=ALL_ROWS[uid]
    gaps=PAUSES.get(row['recording'],[])
    result=local_encounter.build(uid,ALL_ROWS,{} if marks_only else AUDIO,BY_RECORD[record_key(row)],at,gaps,channel)
    result['breaks']=gaps
    return result


def clip_data(uid,offset,seconds,pad=False,channel=None):
    with sf.SoundFile(AUDIO[uid]) as f:
        sr=f.samplerate
        channel=int(ALL_ROWS[uid]['channel']) if channel is None else int(channel)
        if not 0<=channel<f.channels:return
        start=round(offset*sr);n=round(seconds*sr)
        if start<0 or start>=len(f) or n<=0 or (pad and start+n>len(f)+1):return
        margin=sr//2 if pad else 0
        left=max(0,start-margin)
        f.seek(left)
        x=np.zeros(n+2*margin if pad else min(n,len(f)-start),dtype='f4')
        dest=left-start+margin
        for i in range(dest,len(x),sr):
            a=f.read(min(sr,len(x)-i),dtype='float32',always_2d=True)
            if not len(a):break
            x[i:i+len(a)]=a[:,channel]
        return x,sr


def encounter_picture(uid,index,at=None,channel=None):
    if uid not in AUDIO:return
    groups=encounter_data(uid,at,channel=channel)['groups']
    if not 0<=index<len(groups):return
    times=groups[index]['times']
    center=(times[0]+times[-1])/2
    duration=ARCHIVE[uid].duration if uid in ARCHIVE else sf.info(SOUNDS[uid]).duration
    if center<1 or center+1>duration:return
    return encounter_view(uid,center-1,2,channel)


def detail_image(x,sr,start,seconds,width,height):
    # Focus clamps dt to one sample. More columns silently change the
    # padding fraction, shifting events away from the playback cursor.
    n=round(seconds*sr)
    cols=min(n,4096,max(256,int(width)))
    rows=min(900,max(160,int(height)))
    # The longest wave at 500 Hz has sigma 25.5 ms. Keep real context
    # for four sigma without computing half a second at sample resolution.
    pad=round(.105*sr)
    k=round(start*sr)
    left=max(0,k-pad)
    right=min(len(x),k+n+pad)
    y=x[left:right]
    if left>k-pad or right<k+n+pad:
        y=np.pad(y,(left-k+pad,k+n+pad-right))
    return show.render_seasound_webp(y,sr,pad/sr,n/sr,500,.485*sr,
        rows=rows,cols=cols,waves=show.seasound.WAVES,quality=98)


def encounter_view(uid,offset,seconds,channel=None,width=2180,height=560):
    if uid not in AUDIO:return
    if not np.isfinite([offset,seconds]).all() or offset<0 or not .05<=seconds<=90:return
    clip=clip_data(uid,offset,seconds,True,channel)
    if not clip:return
    x,sr=clip
    return detail_image(x,sr,(sr//2)/sr,seconds,width,height)


def encounter_audio(uid,offset,seconds,channel=None):
    if uid not in AUDIO:return
    if not np.isfinite([offset,seconds]).all() or offset<0 or not .05<=seconds<=60:return
    clip=clip_data(uid,offset,seconds,False,channel)
    if not clip:return
    x,sr=clip
    wav=io.BytesIO()
    sf.write(wav,x/max(float(abs(x).max()),1.e-9)*.95,sr,format='WAV',subtype='PCM_16')
    return wav.getvalue()


def serve(s,path,q):
    if (s.client_address[0]!='127.0.0.1' or s.headers.get('Host') not in
        (f'localhost:{s.server.server_port}',f'127.0.0.1:{s.server.server_port}') or
        s.headers.get('Sec-Fetch-Site') not in (None,'none','same-origin')):
        return s.out(b'Forbidden','text/plain',403)
    if path=='/library/labels':
        import library_labels
        if library_labels.PATH is None:return s._send_json(None)
        import library_labels
        return s.out(json.dumps(library_labels.latest(ALL_ROWS)).encode(),'application/json')
    channel=None
    if 'ch' in q:channel=int(q['ch'])
    if path=='/library':
        return s.out((HERE/'library.html').read_bytes(),'text/html; charset=utf-8')
    if path in ('/library/ocean3d.js','/library/three.module.min.js'):
        return s.out((HERE/('ocean3d.js' if path.endswith('ocean3d.js') else 'node_modules/three/build/three.module.min.js')).read_bytes(),'application/javascript')
    if path=='/library/encounter.js':
        return s.out((HERE/'encounter.js').read_bytes(),'application/javascript')
    if path=='/library/encounter':
        try:
            with LOCK:
                result=encounter_data(q.get('id'),q.get('at'),q.get('marks')=='1',channel)
            return s.out(json.dumps(result,allow_nan=False,separators=(',',':')).encode(),'application/json')
        except (ValueError,TypeError,OSError):return s.out(b'null','application/json',400)
    if path=='/library/viewport.webp':
        try:
            with LOCK:
                data=encounter_view(q.get('id'),float(q['offset']),float(q['duration']),channel,
                                    int(q.get('width',2180)),int(q.get('height',560)))
            if data:return s.out(data,'image/webp')
        except (ValueError,KeyError):
            pass
        return s.out(b'Invalid viewport','text/plain',400)
    if path=='/library/encounter.webp':
        try:
            with LOCK:
                data=encounter_picture(q.get('id'),int(q['group']),q.get('at'),channel)
            if data:return s.out(data,'image/webp')
        except (ValueError,KeyError):
            pass
        return s.out(b'Invalid group','text/plain',400)
    if path=='/library/waveform':
        try:
            uid=q['id']
            pos,duration=float(q['offset']),float(q['duration'])
            if uid in AUDIO and np.isfinite(pos) and 0<=pos<1e8 and 0<duration<=3:
                clip=clip_data(uid,pos,duration,False,channel)
                if clip:
                    x,sr=clip
                    head=np.asarray([sr,round(pos*sr)],dtype='<f8')
                    return s.out(head.tobytes()+x.astype('<f4',copy=False).tobytes(),'application/octet-stream')
        except (ValueError,KeyError,RuntimeError):
            pass
        return s.out(b'Invalid waveform','text/plain',400)
    if path=='/library/encounter.wav':
        try:
            clip=encounter_audio(q.get('id'),float(q['offset']),float(q['duration']),channel)
            if clip:return s.out(clip,'audio/wav')
        except (ValueError,KeyError):
            pass
        return s.out(b'Invalid encounter window','text/plain',400)
    if path=='/library/context.js':
        return s.out((HERE/'context.js').read_bytes(),'application/javascript')
    if path=='/library/neighbor' and q.get('id') in SOUNDS:
        try:
            with LOCK:
                clip=neighbor(q['id'],int(q.get('group',q.get('event',''))),'group' in q)
            if clip:return s.out(clip,'audio/wav')
        except ValueError:
            pass
        return s.out(b'Unknown event','text/plain',404)
    if path=='/library/dem':
        return s.out(asset('coda-dem.json'),'application/json')
    if path=='/library/terrain.js':
        return s.out((HERE/'terrain.js').read_bytes(),'application/javascript')
    if path=='/library/land':
        return s.out(asset('coda-land.json'),'application/json',keep=True)
    if path=='/library/research':
        return s._send_json(reports())
    if path=='/library/index':
        return s.out(catalogue(q.get('hunt')=='1'),'application/json')
    if path=='/library/zoom' and q.get('id') in AUDIO:
        try:
            with LOCK:
                data=scene(q['id'],q.get('wide')=='1',(float(q['offset']),float(q['span'])),archive=True,channel=channel)
            if isinstance(data,bytes):
                return s.out(data,'image/webp')
        except (ValueError,KeyError):
            pass
        return s.out(b'Invalid window','text/plain',400)
    if path=='/library/scene' and q.get('id') in ALL_ROWS:
        uid=q['id']
        try:
            with LOCK:
                result=scene(uid,q.get('wide')=='1',archive=q.get('archive')=='1',channel=channel)
        except (OSError,RuntimeError,ValueError):
            if uid not in ARCHIVE:raise
            result=scene(uid,False)
            result['reason']='NOAA excerpt unavailable · click timings only'
        return s._send_json(result)
    return s.out(b'Unknown coda','text/plain',404)

assets = None

def asset(name):
    if assets and (assets/name).is_file():
        return (assets/name).read_bytes()
    return b'{}'
