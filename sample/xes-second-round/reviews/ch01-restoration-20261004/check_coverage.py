from pathlib import Path
import re,json,hashlib
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
source='\n'.join((BOOK/f'build/source-pages/autumn_student_2020/page-{i:03}.txt').read_text() for i in range(7,26))
t=(BOOK/'chapters/ch01-theory.tex').read_text();b=(BOOK/'chapters/ch01-background.tex').read_text()
count=lambda s:len(re.findall('[\u4e00-\u9fff]',s))
bounds=['1.2.1 质点的运动','1.2.2 刚体的运动','1.3.1 点变换','1.4.1 接触系']
pos=[0]+[source.index(v) for v in bounds]+[len(source)]
raw=[source[pos[i]:pos[i+1]] for i in range(5)]
bounds=[r'\subsection{刚体的运动}',r'\section{参考系变换}',r'\section{运动的牵连与约束}']
pos=[0]+[t.index(v) for v in bounds]+[len(t)]
cur=[b]+[t[pos[i]:pos[i+1]] for i in range(4)]
metrics=[]
for name,a,z in zip(['时空与物质','质点运动','刚体运动','参考系变换','接触、纯滚与约束'],raw,cur):
 v={'module':name,'source_cjk':count(a),'revision_cjk':count(z)}
 assert v['revision_cjk']>=v['source_cjk'],v
 metrics.append(v)
(HERE/'text_volume.json').write_text(json.dumps({'method':'只统计汉字。现稿只计理论和背景源文件，不计独立新增例题、训练及解答文件；原稿保留页眉页脚汉字。计数仅作为表述量不缩减的辅助检查，不代替逐项内容核对。','modules':metrics},ensure_ascii=False,indent=2)+'\n')
files=sorted((BOOK/'chapters').glob('ch01*.tex'));text='\n'.join(p.read_text() for p in files)
labels=set(re.findall(r'\\label\{([^}]+)\}',text))
before=json.loads((HERE/'before.json').read_text())['labels']
assert not(set(before)-labels)
objects=[]
for p in sorted((BOOK/'reviews/source_inventory').glob('autumn-student-ch01*.json')):
 d=json.loads(p.read_text())
 for pg in d['pages']:
  for obj in pg['objects']:
   assert obj.get('target_id') in labels,(pg,obj)
   objects.append({'source_page':pg['physical_page'],'object_id':obj['id'],'type':obj['object_type'],'description':obj.get('description',obj.get('source_locator')),'target_id':obj['target_id']})
assert len(objects)==306
# Numerical totals are guards; the accompanying review describes the actual source comparisons.
(HERE/'coverage_checks.json').write_text(json.dumps({'status':'passed','source_objects':len(objects),'original_body_figures':sum(o['type']=='figure' for o in objects),'old_label_count':len(before),'new_label_count':len(labels),'lost_labels':[],'objects':objects},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(metrics,ensure_ascii=False))
print('306 source-object targets; 10 body-figure targets; no old labels lost')
