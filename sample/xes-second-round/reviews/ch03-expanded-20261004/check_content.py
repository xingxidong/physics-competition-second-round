from pathlib import Path
import re,json,hashlib
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
text=(HERE/'source/student-body.txt').read_text();bounds=[0,10225,16332,20721,22643,len(text)]
parts=['constraint','force','statics','virtual','analytical'];theory=(BOOK/'chapters/ch03-theory.tex').read_text()
sections=re.split(r'\\section\{',theory)[1:];assert len(sections)==5
han=lambda s:len(re.findall('[\u4e00-\u9fff]',re.sub(r'%[^\n]*','',s)))
volume=[]
for i,part in enumerate(parts):
 src=han(text[bounds[i]:bounds[i+1]]);now=han(sections[i])+han((BOOK/f'chapters/ch03-{part}-detail.tex').read_text())
 assert now>=src,(part,src,now)
 volume.append(dict(module=part,source_han=src,current_theory_han=now,ratio=round(now/src,3)))
alltex='\n'.join(p.read_text() for p in sorted((BOOK/'chapters').glob('ch03*.tex')))
labels=set(re.findall(r'\\label\{([^}]+)\}',alltex));inventory=[]
for name in ['autumn-student-ch03','autumn-practice-ch03']:
 d=json.loads((BOOK/f'reviews/source_inventory/{name}.json').read_text())
 for page in d['pages']:
  for obj in page['objects']:
   assert obj['target_id'] in labels,obj
   inventory.append(dict(source=name,page=page['physical_page'],id=obj['id'],type=obj['object_type'],target=obj['target_id']))
assert alltex.count(r'\begin{solution}')==23
assert r'\includegraphics' not in alltex
assert len(re.findall(r'\\label\{r2ch03:pr:',alltex))==18
assert len(re.findall(r'\\label\{r2ch03:ex:',alltex))==5
before=json.loads((HERE/'before.json').read_text())
pat=r'\\begin\{practicebox\}\{[^\n]+\}\n(.*?)\\label\{(r2ch03:pr:\d+)\}'
def questions(s):return {label:re.sub(r'\s+','',body) for body,label in re.findall(pat,s,re.S)}
a=questions(before['ch03-practice.tex']['text']);b=questions((BOOK/'chapters/ch03-practice.tex').read_text());assert a.keys()==b.keys()
changed=[x for x in a if a[x]!=b[x]];assert changed==['r2ch03:pr:015'],changed
result=dict(status='passed',scope='原学生资料物理47—72页、习题物理22—35页（末页及部分习题页为空白）。源页联系表全部检查；台账只检验落点存在，不以标签存在代替内容审阅。',volume_method='五个理论模块逐项计汉字；导言计入第一模块，排除例题、训练和解答，排除TeX注释。文字量是下限检查，并非语义等价证明。',volume=volume,source_inventory_objects=len(inventory),source_figures=sum(x['type']=='figure' for x in inventory),solutions=23,examples=5,practices=18,all_diagrams_vector=True,questions_unchanged=17,question_corrections={'r2ch03:pr:015':'修正右壁势能参数为x-l-ut，并补明F的定义与u>0，使阱宽确为l+ut。'},inventory=inventory)
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in result.items() if k not in ['inventory']})
