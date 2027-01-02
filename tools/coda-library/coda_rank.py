"""Display-only review priority. No verdicts, key access or catalogue writes."""
# Separate from the blind review store. This is a listener suspicion only.
LISTENER_FLAGS = {}


def priority(row):
    times = [round(float(t)*1e6) for t in row['click_times_s'].split()]
    flags = []
    if row['id'] in LISTENER_FLAGS:
        flags.append(LISTENER_FLAGS[row['id']])
    if len(times)>=5 and all(abs((t-times[0]+10000)%20000-10000)<=2200 for t in times):
        flags.append('20 ms grid fit')
    gaps = [b-a for a,b in zip(times,times[1:])]
    if len(gaps)>=4 and max(gaps)-min(gaps)<=1000:
        flags.append('Nearly fixed beat')
    status = row.get('frame_status')
    if status in ('copy','possible_duplicate','review_mixed'):
        flags.append(status.replace('_',' '))
    if status=='rejected':
        return [0,'Rejected',['Prior rejection']]
    if row['trust']=='labelled':
        tier,label = 6,'Expert'
    elif row['trust']=='likely':
        tier,label = (5,'Likely · B') if row['level']=='B' else (4,'Likely · '+row['level'])
    elif row['trust']=='lead':
        lead=row['lead']
        tier,label = (3,'Repeated lead') if lead['count']>=3 else (2,'Tentative pair')
        if lead['control']*2>=len(times):
            flags.append('Shifted match ≥ half')
    else:
        tier,label = 1,'Weak'
    # Keep provenance dominant. Break ties among unreviewed excerpts only.
    lead = row.get('lead',{})
    tie = round(100*lead.get('sim',0))
    return [tier*1000-200*min(4,len(flags))+tie,label,flags]
