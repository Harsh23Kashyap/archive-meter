"""Exact archive-size laws and budget decisions under declared source rules."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import comb,lcm
import json,hashlib,time,sys
sys.set_int_max_str_digits(1000000)
ROOT=Path(__file__).resolve().parents[1]
def enc(x):return f'{x.numerator}/{x.denominator}'
def kernel(theta,n0,b,t,k,rule):
    p=theta/(theta+(n0+t if rule=='round-index' else n0+b));slots=k if rule=='implementation' else 1
    return [F(comb(slots,j))*p**j*(1-p)**(slots-j) for j in range(slots+1)]
def distribution(theta,n0,T,k,rule):
    state=[F(1)];history=[F(0)]
    for t in range(T):
        step=k if rule=='implementation' else 1;next_state=[F(0)]*(len(state)+step)
        for b,weight in enumerate(state):
            for j,prob in enumerate(kernel(theta,n0,b,t,k,rule)):next_state[b+j]+=weight*prob
        state=next_state;assert sum(state)==1;history.append(sum(b*p for b,p in enumerate(state)))
    D=lcm(*(p.denominator for p in state));return {'denominator':str(D),'numerators':[str(p.numerator*(D//p.denominator)) for p in state],'mean':enc(history[-1]),'second_moment':enc(sum(b*b*p for b,p in enumerate(state))),'mean_path':[float(v) for v in history]}
def masses(d):return [F(int(v),int(d['denominator'])) for v in d['numerators']]
def tail(d,cap):return sum(masses(d)[cap+1:],F(0))
def main():
    started=time.monotonic();inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text())
    for name,key in [('inputs.json','input_sha256'),('PROTOCOL.md','protocol_sha256')]:assert hashlib.sha256((ROOT/'study'/name).read_bytes()).hexdigest()==seal[key]
    cases=[];lookup={}
    for n0,T,k,theta in product(inp['initial_archive'],inp['rounds'],inp['slots'],inp['theta']):
        laws={rule:distribution(F(theta),n0,T,k,rule) for rule in inp['rules']}
        for d in laws.values():d['tails']={str(cap):enc(tail(d,cap)) for cap in inp['caps']}
        if k==1:assert laws['paper']==laws['implementation']
        c={'id':len(cases)+1,'initial_archive':n0,'rounds':T,'slots':k,'theta':theta,'laws':laws};cases.append(c);lookup[n0,T,k,theta]=c
    decisions=[]
    for n0,T,k,cap,alpha in product(inp['initial_archive'],inp['rounds'],inp['slots'],inp['caps'],inp['alpha']):
        cand=[lookup[n0,T,k,theta] for theta in inp['theta']];mean_ok=[c for c in cand if F(c['laws']['implementation']['mean'])<=cap];risk_ok=[c for c in cand if F(c['laws']['implementation']['tails'][str(cap)])<=F(alpha)]
        def record(cs):
            if not cs:return None
            c=max(cs,key=lambda c:F(c['theta']));d=c['laws']['implementation'];return {'case_id':c['id'],'theta':c['theta'],'mean':d['mean'],'overrun_probability':d['tails'][str(cap)]}
        decisions.append({'id':len(decisions)+1,'initial_archive':n0,'rounds':T,'slots':k,'cap':cap,'alpha':alpha,'mean_choice':record(mean_ok),'risk_choice':record(risk_ok)})
    summary={'configurations':len(cases),'laws':len(cases)*3,'K3_tail4_implementation_greater':sum(F(c['laws']['implementation']['tails']['4'])>F(c['laws']['paper']['tails']['4']) for c in cases if c['slots']==3),'K1_equal_laws':sum(c['slots']==1 and c['laws']['paper']==c['laws']['implementation'] for c in cases),'decision_contexts':len(decisions),'mean_choice_overruns_risk':sum(d['mean_choice'] is not None and F(d['mean_choice']['overrun_probability'])>F(d['alpha']) for d in decisions),'risk_choice_overruns_risk':sum(d['risk_choice'] is not None and F(d['risk_choice']['overrun_probability'])>F(d['alpha']) for d in decisions),'mean_null':sum(d['mean_choice'] is None for d in decisions),'risk_null':sum(d['risk_choice'] is None for d in decisions),'choice_disagreement':sum(d['mean_choice']!=d['risk_choice'] for d in decisions)}
    controls=[]
    for n0,theta,k in product(inp['initial_archive'],inp['theta'],inp['slots']):
        for rule in inp['rules']:
            zero=distribution(F(theta),n0,0,k,rule);assert masses(zero)==[F(1)];controls.append('zero-horizon')
            fixed=distribution(F(0),n0,3,k,rule);assert masses(fixed)[0]==1 and sum(masses(fixed)[1:])==0;controls.append('zero-theta')
    for theta,k in product(inp['theta'],inp['slots']):
        for rule in ['paper','implementation']:
            empty=distribution(F(theta),0,1,k,rule);expected=k if rule=='implementation' else 1;assert masses(empty)[expected]==1;controls.append('empty-first-round')
    out={'schema':'archive-meter-results-v1','input_sha256':seal['input_sha256'],'protocol_sha256':seal['protocol_sha256'],'source_commit':inp['source_commit'],'cases':cases,'decisions':decisions,'summary':summary,'auxiliary_controls':{'count':len(controls),'zero_horizon':controls.count('zero-horizon'),'zero_theta':controls.count('zero-theta'),'empty_first_round':controls.count('empty-first-round')}}
    raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode();(ROOT/'results/study.json').write_bytes(raw);print(json.dumps({'seconds':time.monotonic()-started,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'summary':summary}))
if __name__=='__main__':main()
