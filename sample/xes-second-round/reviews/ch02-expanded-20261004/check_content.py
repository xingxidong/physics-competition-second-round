from pathlib import Path
import json,re,hashlib
import fitz
HERE=Path(__file__).resolve().parent; BOOK=HERE.parents[1]; ROOT=BOOK.parents[1]
source=ROOT/'参考资料/学而思资料/二轮/2020秋季高二物理竞赛学生版讲义.pdf'
with fitz.open(source) as doc:
 text='\n'.join(doc[i].get_text(clip=fitz.Rect(0,55,doc[i].rect.width,doc[i].rect.height-38)) for i in range(26,46))
(HERE/'source/student-body.txt').write_text(text)
headings=['牛顿定律','动量定律','角动量定律','能量定律','位力定律*','碰撞问题']
bounds=[text.index(f'2.{i}\n{h}') for i,h in enumerate(headings,1)]+[len(text)]
theory=(BOOK/'chapters/ch02-theory.tex').read_text()
sections=re.split(r'\\section\{',theory)[1:];assert len(sections)==6
han=lambda s:len(re.findall('[\u4e00-\u9fff]',re.sub(r'%[^\n]*','',s)))
vol=[]
for i,chunk in enumerate(sections):
 a=han(text[bounds[i]:bounds[i+1]]);b=han(chunk);assert b>=a,(headings[i],a,b)
 vol.append(dict(module=headings[i],source_chinese_characters=a,current_theory_chinese_characters=b,ratio=round(b/a,3)))
alltex='\n'.join(p.read_text() for p in sorted((BOOK/'chapters').glob('ch02*.tex')))
labels=set(re.findall(r'\\label\{([^}]+)\}',alltex));inventory=[]
for name in ['autumn-student-ch02-newton','autumn-student-ch02-momentum-energy','autumn-student-ch02-virial-collision','autumn-practice-ch02']:
 d=json.loads((BOOK/f'reviews/source_inventory/{name}.json').read_text())
 for page in d['pages']:
  for obj in page['objects']:
   assert obj['target_id'] in labels,obj
   inventory.append(dict(source=name,page=page['physical_page'],id=obj['id'],type=obj['object_type'],target=obj['target_id']))
before=json.loads((HERE/'before.json').read_text());old=before['ch02-theory.tex']['text']
# Existing theory remains in order; only expanded paragraphs and macro calls were inserted.
oldparas=[p.strip() for p in re.split(r'\n\s*\n',old) if p.strip()]
missing=[p for p in oldparas if p not in theory];assert not missing,missing
pattern=r'\\begin\{practicebox\}\{[^\n]+\}\n(.*?)\\label\{(r2ch02:pr:\d+)\}'
def questions(s):return {label:re.sub(r'\s+','',body) for body,label in re.findall(pattern,s,re.S)}
a=questions(before['ch02-practice.tex']['text']);b=questions((BOOK/'chapters/ch02-practice.tex').read_text());assert len(a)==21 and a==b
assert alltex.count(r'\begin{solution}')==27
assert r'\includegraphics' not in alltex
result=dict(status='passed',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scope='学生资料物理27—46页；既有独立台账包括习题物理9—21页。本次保留原理论段落及21道题干，扩写讲解并增加例题。',volume_method='仅数各理论模块汉字，排除页眉页脚及LaTeX注释。新增例题、习题、解答均不计入理论文字量；此项是篇幅底线检查，不代替逐段内容审阅。',volume=vol,source_inventory_objects=len(inventory),source_figures=sum(x['type'] in ('figure','numbered_figure') for x in inventory),original_theory_paragraphs_retained=len(oldparas),question_statements_unchanged=len(a),solutions=27,all_diagrams_vector=True,inventory=inventory)
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in result.items() if k not in ['inventory','scope','volume_method']})
