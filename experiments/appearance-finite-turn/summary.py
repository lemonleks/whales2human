#!/usr/bin/env python3
"""Summarize costs of the frozen fixed panel; no inferential statistics."""
import collections,csv,json,pathlib,statistics,sys
p=pathlib.Path(sys.argv[1]);q=list(csv.DictReader((p/'pairs.csv').open()));s=[json.loads(l) for l in (p/'scenes.jsonl').open()]
C=collections.Counter
assert len(q)==400 and len(s)==440

def stat(x,k):
    v=[float(r[k]) for r in x if r.get(k,'')!='']
    return '%.4f / %.4f / %.4f'%(min(v),statistics.median(v),max(v)) if v else '-'
def nval(x,k):return [float(r[k]) for r in x if r.get(k,'')!='']
def nsum(x,k):return sum(nval(x,k))
print('Scene counts:',C(r['context'] for r in s));print('Pair status:',C(r['status'] for r in q));print('Parent status:',C(r['parent_status'] for r in q))
print('Scene matches:',C((r['context'],*[(r['matches'][j]['status'] if j in r['matches'] else '-') for j in ('R','N','C')]) for r in s))
print('Ranges below: min / median / max. No confidence intervals: fixed synthetic cases.')
print('Full common knot coverage',sum(r['knots_common']==r['knots_expected'] for r in q),'of 400; minute',sum(r['minutes_common']==r['minutes_expected'] for r in q),'of 400')
for ctx in ('clean','noisy','gap','nearby'):
    print('\n#',ctx)
    scenes=[r for r in s if r['context']==ctx]
    for src in ('R','N','C'):
        v=[r['matches'][src] for r in scenes if src in r['matches']]
        if v:
            print('Scene source',src,'matched',sum(r['status']=='matched' for r in v),'/',len(v),'best-candidate precision (including rejected)',stat(v,'precision'),'best-candidate recall (including rejected)',stat(v,'recall'),'best-candidate scheduled recall (including rejected)',stat(v,'scheduled_recall'))
    x=[r for r in q if r['context']==ctx and r['kind']=='ramp']
    print('Ramp slopes knots',stat(x,'knots_ramp_slope'),'minutes',stat(x,'minutes_ramp_slope'),'O/S',stat(x,'original_signed'),stat(x,'separated_signed'))
    print('Ramp within .25 of ideal separated',sum(abs(float(r['separated_signed'])-float(r['separated_ideal']))<=.25+1e-10 for r in x),'/',len(x))
    print('D,n,knot peak(knot ideal), minute peak(minute ideal), half hits K/M, K/M loss>=.25, max pre-onset K/M, O/S')
    for kind in ('20','30','60','120'):
        x=[r for r in q if r['context']==ctx and r['kind']==kind]
        print(kind,len(x),stat(x,'knots_peak'),f"({stat(x,'knots_ideal_common')})",stat(x,'minutes_peak'),f"({stat(x,'minutes_ideal_common')})",f"{nsum(x,'knots_half_hit'):.0f}/{nsum(x,'minutes_half_hit'):.0f}",f"{nsum(x,'knots_material'):.0f}/{nsum(x,'minutes_material'):.0f}",f"{max(nval(x,'knots_preabs')):.4f}/{max(nval(x,'minutes_preabs')):.4f}",stat(x,'original_signed'),stat(x,'separated_signed'))
    y=[r for r in q if r['context']==ctx]
    print('t0→N assigned track center offsets',C(float(r['first_N_plant'])-float(r['t0']) for r in y))
    print('N first surviving click→assigned center offsets',C(round(float(r['first_N_plant'])-float(r['first_N_physical_click']),3) for r in y))
print('\n# Clean-specific checks')
finite=[r for r in q if r['context']=='clean' and r['kind']!='ramp'];ramp=[r for r in q if r['context']=='clean' and r['kind']=='ramp']
print('Positive controls:',sum(abs(float(r['separated_signed'])-float(r['separated_ideal']))<=.25+1e-10 and abs(float(r['knots_ramp_slope'])-2)<=.25 and abs(float(r['minutes_ramp_slope'])-2)<=.25 for r in ramp),'/',len(ramp))
print('Clean maximal continuous knot median discrepancy',max(nval(finite,'clean_continuous_oracle_error')),'deg; maximal discrete',max(nval(finite,'clean_discrete_oracle_error')),'deg')
for stage in ('knots','minutes'):
    print('Clean D20/30/60/120 n lost half peak vs point sampler',stage,[(k,sum(float(r[f'{stage}_ideal_common'])>=1-1e-10 and float(r[f'{stage}_peak'])<1-1e-10 for r in finite if r['kind']==k)) for k in ('20','30','60','120')])
for r in finite:
    if int(r['t0'])==195 and r['kind']=='30':print('key counterexample',r['id'],r['knots_ideal_common'],r['knots_peak'],r['minutes_ideal_common'],r['minutes_peak'])
print('No biological trials, no empirical detection efficiency or prevalence. All transfer values subtract paired same-noise null using known sign.')
