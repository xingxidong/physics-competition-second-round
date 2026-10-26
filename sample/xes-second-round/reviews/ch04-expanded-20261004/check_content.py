from pathlib import Path
import re,json
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
src=(HERE/'source/student-body.txt').read_text();bounds=[0,3092,9383,24170,24181,len(src)]
theory=(BOOK/'chapters/ch04-theory.tex').read_text();sections=re.split(r'\\section\{',theory)[1:];assert len(sections)==5
han=lambda s:len(re.findall('[\u4e00-\u9fff]',re.sub(r'%[^\n]*','',s)))
vol=[]
for i,part in enumerate(['harmonic','damped','modes','nonlinear','lattice']):
 a=han(src[bounds[i]:bounds[i+1]]);b=han(sections[i])+han((BOOK/f'chapters/ch04-{part}-detail.tex').read_text());print(part,a,b)
 assert b>=a,(part,a,b)
 vol.append(dict(module=part,source_han=a,current_han=b,ratio=round(b/a,3)))
alltex='\n'.join(p.read_text() for p in (BOOK/'chapters').glob('ch04*.tex'))
labels=set(re.findall(r'\\label\{([^}]+)\}',alltex));inventory=[]
for name in ['autumn-student-ch04','autumn-practice-ch04']:
 d=json.loads((BOOK/f'reviews/source_inventory/{name}.json').read_text())
 for page in d['pages']:
  for obj in page['objects']:
   assert obj['target_id'] in labels,obj
   inventory.append(dict(source=name,page=page['physical_page'],id=obj['id'],type=obj['object_type'],target=obj['target_id']))
assert alltex.count(r'\begin{solution}')==19
assert len(re.findall(r'\\label\{r2ch04:pr:',alltex))==14
assert len(re.findall(r'\\label\{r2ch04:ex:',alltex))==5
assert r'\includegraphics' not in alltex
before=json.loads((HERE/'before.json').read_text())
pat=r'\\begin\{practicebox\}\{[^\n]+\}\n(.*?)\\label\{(r2ch04:pr:\d+)\}'
def questions(s):return {label:re.sub(r'\s+','',body) for body,label in re.findall(pat,s,re.S)}
a=questions(before['ch04-practice.tex']['text']);b=questions((BOOK/'chapters/ch04-practice.tex').read_text());assert a.keys()==b.keys();changes=[x for x in a if a[x]!=b[x]];assert changes==['r2ch04:pr:004']
result=dict(status='passed',source_scope='学生资料物理73—98页，习题物理36—39页',volume=vol,method='按五模块分别计汉字，排除例题、习题、解答和TeX注释。文字数量仅作下限检查，不代替语义及公式审核。',source_objects=len(inventory),source_figures=sum(x['type']=='figure' for x in inventory),examples=5,practices=14,solutions=19,all_diagrams_vector=True,source_questions_retained=6,question_clarifications={'4.4':'说明极值次数不计释放瞬间，防止先落地后求振动极值的矛盾。'},inventory=inventory)
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
