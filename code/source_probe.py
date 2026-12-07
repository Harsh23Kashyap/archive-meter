"""Exercise only the reviewed upstream creation branch with local stubs."""
from pathlib import Path
from fractions import Fraction
from itertools import product
from types import SimpleNamespace
from typing import List
import ast,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def probe():
    source=(ROOT/'code/vendor_choose_subagent_tools.py').read_text();node=ast.parse(source);function=next(n for n in node.body if isinstance(n,ast.FunctionDef));assert function.name=='choose_subagent_tools'
    env={'List':List,'Tool':object,'print':lambda *args,**kwargs:None}
    exec(compile(ast.Module(body=[function],type_ignores=[]),'reviewed-isolated-branch','exec'),env)
    class Archive:
        def __init__(self,n):self.tools=[SimpleNamespace(name=f'existing{i}',n=1) for i in range(n)]
        def __len__(self):return len(self.tools)
        def add_tool(self,t):self.tools.append(t)
        def sample(self,k,rng):return [t for t in self.tools if t.n>0][:k]
    class Generator:
        def __init__(self):self.count=0
        def generate_new_tool(self,**kw):self.count+=1;return SimpleNamespace(name=f'new{self.count}',n=0)
    class Stream:
        def __init__(self,values):self.values=iter(values);self.calls=0
        def random(self):self.calls+=1;return float(next(self.values))
    x=json.loads((ROOT/'study/inputs.json').read_text());records=[]
    for n,theta,k in product(x['source_probe_initial'],x['theta'],x['slots']):
        theta=Fraction(theta)
        for values in product(map(Fraction,x['source_probe_uniforms']),repeat=k):
            a=Archive(n);g=Generator();rng=Stream(values);fake=SimpleNamespace(new_tool_theta=float(theta),subagent_archive=a,subagent_generator=g,subagent_tool_count=k,rng=rng,warmup_iterations=0)
            chosen=env['choose_subagent_tools'](fake,1);expected=sum(v<theta/(theta+n) for v in values);assert g.count==len(a)-n==expected and rng.calls==k
            records.append([n,str(theta),k,[str(v) for v in values],g.count])
    assert len(records)==2080
    return {'status':'passed','calls':len(records),'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'scope':'Original reviewed function only; stub generation always succeeds; warmup disabled; no full engine, model/API or harness run','records':records}
if __name__=='__main__':
    result=probe();(ROOT/'analysis/source-branch-probes.json').write_text(json.dumps(result,indent=2)+'\n');print('Passed',result['calls'],'isolated source calls')
