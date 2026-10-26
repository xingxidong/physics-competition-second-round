from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
old=H/'previous'/B.relative_to(W)/'chapters'
def norm(text):
    text=re.sub(r'\\AC(?:Ex|Pr)[QS]\{\d+\}','',text)
    text=re.sub(r'\\ChTwenty[A-Za-z]+','',text)
    return re.sub(r'\s+','',text)
report=[]
for file,env in [('ch20-examples.tex','examplebox'),('ch20-practice.tex','practicebox'),('ch20-examples.tex','solution'),('ch20-solutions.tex','solution')]:
    pattern=r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}'
    a=re.findall(pattern,(old/file).read_text(),re.S);b=re.findall(pattern,(B/'chapters'/file).read_text(),re.S)
    assert len(a)==len(b)
    for i,(x,y) in enumerate(zip(a,b),1):assert norm(x)==norm(y),(file,env,i)
    report.append(dict(file=file,environment=env,blocks=len(a),original_prose_and_math_retained=True))
unchanged21=[]
for p in old.glob('ch21*.tex'):
    if p.name not in ('ch21-rays.tex','ch21-examples.tex'):
        assert p.read_bytes()==(B/'chapters'/p.name).read_bytes(),p
        unchanged21.append(p.name)
for name in ('ch21-rays.tex','ch21-examples.tex'):
    source=(old/name).read_text();current=(B/'chapters'/name).read_text()
    equations=re.findall(r'\\\[(.*?)\\\]',source,re.S)
    for eq in equations:assert norm(eq) in norm(current),(name,eq[:25])
sources=[]
for n,folder in [(20,'ch20-expanded-20261013'),(21,'ch21-expanded-20261021')]:
    audit=B/'reviews'/folder/'source_audit.json';data=json.loads(audit.read_text());primary=data['primary'];path=W/primary['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==primary['sha256']
    sources.append(dict(chapter=n,source_audit=str(audit.relative_to(B)),audit_sha256=hashlib.sha256(audit.read_bytes()).hexdigest(),primary_pdf_unchanged=True))
out=dict(status='passed',chapter20_question_solution_retention=report,chapter21_unchanged_files=unchanged21,
    chapter21_previous_display_equations_retained=True,historical_source_mappings=sources,
    scope='本轮保留已完成的源页映射，核对源PDF指纹和本次编辑的保留范围；不把历史逐页审阅表述为本轮重新翻阅全部原件。')
(H/'source_retention.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Original questions and solutions retained; original source PDFs unchanged; only declared chapter21 passages changed.')
