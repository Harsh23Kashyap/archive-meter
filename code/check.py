"""Backward exact event/moment checks independent of the forward binomial runner."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from functools import cache
import json,hashlib,sys,copy,time
from decimal import Decimal,localcontext
sys.set_int_max_str_digits(1000000)
ROOT=Path(__file__).resolve().parents[1]
def eqfrac(text,x):assert Q(text)==x
@cache
def branches(theta,n0,b,t,slots,rule):
    theta=Q(theta);p=theta/(theta+(n0+t if rule=='round-index' else n0+b));out={}
    for bits in product([0,1],repeat=slots):
        prob=Q(1)
        for bit in bits:prob*=p if bit else 1-p
        j=sum(bits);out[j]=out.get(j,Q(0))+prob
    assert sum(out.values())==1
    return tuple(out.items())
@cache
def backward(theta,n0,T,slots,rule):
    # Backward terminal values are final growth and its square, not forward masses.
    moments={b:(Q(b),Q(b*b)) for b in range(slots*T+1)}
    for t in range(T-1,-1,-1):
        prior={}
        for b in range(slots*t+1):
            pairs=[(p,moments[b+j]) for j,p in branches(theta,n0,b,t,slots,rule)];prior[b]=tuple(sum(p*m[v] for p,m in pairs) for v in [0,1])
        moments=prior
    tails={}
    for cap in [2,4,8,16]:
        # Above cap is absorbing for this event, reducing the state space.
        state={b:Q(b>cap) for b in range(cap+2)}
        for t in range(T-1,-1,-1):
            state={b:sum(p*state[min(cap+1,b+j)] for j,p in branches(theta,n0,b,t,slots,rule)) for b in range(cap+2)}
        tails[str(cap)]=state[0]
    return moments[0],tails

@cache
def pointwise(theta,n0,T,slots,rule):
    with localcontext() as ctx:
        ctx.prec=80
        state=[Decimal(1)]
        for t in range(T):
            nxt=[Decimal(0)]*(len(state)+slots)
            for b,m in enumerate(state):
                for j,p in branches(theta,n0,b,t,slots,rule):
                    nxt[b+j]+=m*Decimal(p.numerator)/Decimal(p.denominator)
            state=nxt
        return tuple(state)

def validate(d):
    inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text());assert d['input_sha256']==seal['input_sha256'] and d['protocol_sha256']==seal['protocol_sha256'];assert d['source_commit']==inp['source_commit']
    for name,key in [('inputs.json','input_sha256'),('PROTOCOL.md','protocol_sha256')]:assert hashlib.sha256((ROOT/'study'/name).read_bytes()).hexdigest()==seal[key]
    cohort=list(product(inp['initial_archive'],inp['rounds'],inp['slots'],inp['theta']));assert len(d['cases'])==len(cohort)==72
    lookup={};lawcount=masscount=tailcount=0
    for i,(c,(n0,T,k,theta)) in enumerate(zip(d['cases'],cohort),1):
        assert (c['id'],c['initial_archive'],c['rounds'],c['slots'],c['theta'])==(i,n0,T,k,theta);assert set(c['laws'])==set(inp['rules']);lookup[n0,T,k,theta]=c
        for rule,law in c['laws'].items():
            slots=k if rule=='implementation' else 1;D=int(law['denominator']);nums=list(map(int,law['numerators']));assert D>0 and len(nums)==slots*T+1 and min(nums)>=0 and sum(nums)==D,'probability mass';masscount+=len(nums)
            
            numeric=pointwise(theta,n0,T,slots,rule)
            with localcontext() as ctx:
                ctx.prec=80
                assert all(abs(Decimal(n)/Decimal(D)-v)<=Decimal('1e-70') for n,v in zip(nums,numeric)),'pointwise numeric law'
            mu=Q(sum(i*n for i,n in enumerate(nums)),D);m2=Q(sum(i*i*n for i,n in enumerate(nums)),D);eqfrac(law['mean'],mu);eqfrac(law['second_moment'],m2)
            expected,tails=backward(theta,n0,T,slots,rule);assert (mu,m2)==expected,'backward moments'
            for cap in inp['caps']:
                value=Q(sum(nums[cap+1:]),D);assert Q(law['tails'][str(cap)])==value==tails[str(cap)],'backward tail';tailcount+=1
            assert len(law['mean_path'])==T+1 and law['mean_path'][0]==0 and abs(law['mean_path'][-1]-float(mu))<1e-12;assert all(a<=b for a,b in zip(law['mean_path'],law['mean_path'][1:]));lawcount+=1
        if k==1:assert c['laws']['paper']==c['laws']['implementation']
    contexts=list(product(inp['initial_archive'],inp['rounds'],inp['slots'],inp['caps'],inp['alpha']));assert len(d['decisions'])==len(contexts)==216
    for i,(row,(n0,T,k,cap,alpha)) in enumerate(zip(d['decisions'],contexts),1):
        assert (row['id'],row['initial_archive'],row['rounds'],row['slots'],row['cap'],row['alpha'])==(i,n0,T,k,cap,alpha)
        for field,isrisk in [('mean_choice',False),('risk_choice',True)]:
            eligible=[]
            for theta in inp['theta']:
                case=lookup[n0,T,k,theta];law=case['laws']['implementation'];allowed=Q(law['tails'][str(cap)])<=Q(alpha) if isrisk else Q(law['mean'])<=cap
                if allowed:eligible.append(case)
            chosen=row[field]
            if not eligible:assert chosen is None,'null decision'
            else:
                case=sorted(eligible,key=lambda c:Q(c['theta']))[-1];law=case['laws']['implementation'];assert chosen=={'case_id':case['id'],'theta':case['theta'],'mean':law['mean'],'overrun_probability':law['tails'][str(cap)]},'chosen theta'
    cases=d['cases'];rows=d['decisions'];summary={'configurations':72,'laws':216,'K3_tail4_implementation_greater':sum(Q(c['laws']['implementation']['tails']['4'])>Q(c['laws']['paper']['tails']['4']) for c in cases if c['slots']==3),'K1_equal_laws':sum(c['slots']==1 for c in cases),'decision_contexts':216,'mean_choice_overruns_risk':sum(r['mean_choice'] is not None and Q(r['mean_choice']['overrun_probability'])>Q(r['alpha']) for r in rows),'risk_choice_overruns_risk':sum(r['risk_choice'] is not None and Q(r['risk_choice']['overrun_probability'])>Q(r['alpha']) for r in rows),'mean_null':sum(r['mean_choice'] is None for r in rows),'risk_null':sum(r['risk_choice'] is None for r in rows),'choice_disagreement':sum(r['mean_choice']!=r['risk_choice'] for r in rows)};assert d['summary']==summary,'summary'
    assert d['auxiliary_controls']=={'count':160,'zero_horizon':72,'zero_theta':72,'empty_first_round':16}
    return {'laws':lawcount,'probability_masses':masscount,'exact_backward_tails':tailcount,'exact_backward_moments':2*lawcount,'decision_contexts':216,'numerical_pointwise_precision_digits':80,'numerical_pointwise_absolute_tolerance':'1e-70'}
if __name__=='__main__':
    started=time.monotonic();raw=(ROOT/'results/study.json').read_bytes();d=json.loads(raw);coverage=validate(d);mutants={}
    for name in ['probability-mass','tail','chosen-theta','missing-configuration']:
        x=copy.deepcopy(d)
        if name=='probability-mass':x['cases'][0]['laws']['implementation']['numerators'][0]=str(int(x['cases'][0]['laws']['implementation']['numerators'][0])+1)
        elif name=='tail':x['cases'][0]['laws']['implementation']['tails']['4']='1/2'
        elif name=='chosen-theta':
            r=next(r for r in x['decisions'] if r['risk_choice']);r['risk_choice']['theta']='999/1'
        else:x['cases'].pop()
        try:validate(x)
        except AssertionError as e:mutants[name]={'rejected':True,'reason':str(e)}
        else:raise AssertionError('Surviving corruption '+name)
    out={'status':'passed','coverage':coverage,'corruptions':mutants,'seconds':time.monotonic()-started,'raw_sha256':hashlib.sha256(raw).hexdigest()};(ROOT/'analysis/validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
