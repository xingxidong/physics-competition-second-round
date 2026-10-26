from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];A=B/'advanced'
paths=sorted(A.glob('h4*.tex'));src={p.name:p.read_text()for p in paths}
alltext='\n'.join(src.values());errors=[]
examples=[p for p in paths if re.fullmatch('h4-e[0-9]{2}.tex',p.name)]
practices=[p for p in paths if re.fullmatch('h4-p[0-9]{2}.tex',p.name)]
for p in examples+practices:
    s=p.read_text();ident=p.stem[-3:]
    for suffix in ['q','s']:
        if r'\Efig{'+ident+suffix not in s:errors.append(p.name+' missing '+suffix)
        if r'\ref{h4:fig:'+ident+suffix not in s:errors.append(p.name+' missing reference '+suffix)
    if s.count(r'\begin{solution}')!=1:errors.append(p.name+' solution count')
    body=s.split(r'\begin{solution}')[1].split(r'\end{solution}')[0]
    if len(re.sub(r'\s+','',body))<300:errors.append(p.name+' incomplete solution')
for word in ['账','帐','帳','TODO','课上描述','自旋odal']:
    if word in alltext:errors.append('forbidden '+word)
ids=re.findall(r'\\Efig\{([^}]+)\}',alltext)
if len(ids)!=len(set(ids)):errors.append('duplicate figure IDs')
if len(examples)!=15 or len(practices)!=12:errors.append('wrong problem count')
levels={x:sum('}{'+x+'｜' in p.read_text()for p in practices)for x in 'ABC'}
# Match practicebox title, including environment argument.
levels={x:sum(r'\begin{practicebox}{'+x+'｜' in p.read_text()for p in practices)for x in 'ABC'}
report=dict(status='passed'if not errors else'failed',source_files=len(paths),examples=len(examples),practices=len(practices),solutions=alltext.count(r'\begin{solution}'),figures=len(ids),training_figures=12,levels=levels,figure_ids=ids,source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in paths},errors=errors)
(R/'content_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in report.items()if k not in ['figure_ids','source_tex_sha256']})
assert not errors



