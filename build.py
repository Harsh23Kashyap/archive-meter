from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;w=p/'website';d=json.loads((p/'results/study.json').read_text());rawsha=hashlib.sha256((p/'results/study.json').read_bytes()).hexdigest();folder=w/'cases';folder.mkdir(exist_ok=True);index={k:d[k] for k in ['input_sha256','protocol_sha256','source_commit','summary']};index.update(schema='archive-meter-browser-v1',scientific_raw_sha256=rawsha,cases=[],decisions=[])
for c in d['cases']:
 b=(json.dumps(c,sort_keys=True,separators=(',',':'))+'\n').encode();name=f'case-{c["id"]:03d}.json';(folder/name).write_bytes(b);index['cases'].append({k:c[k] for k in ['id','initial_archive','rounds','slots','theta']}|{'file':'cases/'+name,'sha256':hashlib.sha256(b).hexdigest()})
from fractions import Fraction as F
for row in d['decisions']:
 r={k:row[k] for k in ['id','initial_archive','rounds','slots','cap','alpha']}
 for key in ['mean_choice','risk_choice']:r[key]=None if row[key] is None else {'case_id':row[key]['case_id'],'theta':row[key]['theta']}
 r['mean_unsafe']=row['mean_choice'] is not None and F(row['mean_choice']['overrun_probability'])>F(row['alpha']);r['disagreement']=row['mean_choice']!=row['risk_choice'];index['decisions'].append(r)
(w/'study.json').write_text(json.dumps(index,separators=(',',':'))+'\n');raw=(p/'src/app.js').read_bytes();h=hashlib.sha256(raw).digest();name='app.'+h.hex()[:16]+'.js'
for f in w.glob('app.*.js'):f.unlink()
(w/name).write_bytes(raw);html=(w/'index.html').read_text();html=re.sub(r'<script src="app[^\"]*"[^>]*></script>',f'<script src="{name}" integrity="sha256-{base64.b64encode(h).decode()}" defer></script>',html);(w/'index.html').write_text(html)
(w/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Archive page not found</title><h1>That archive page does not exist.</h1><p><a href="/archive-meter/">Return to Archive Meter</a></p></html>');print(name,'lazy case files',len(d['cases']))
