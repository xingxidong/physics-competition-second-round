from pathlib import Path
import json,hashlib,re
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
paths={'ATLAS':ROOT/'参考资料/物理学大题典/物理学大题典 1 力学 第二版 上册_14528811.pdf','CHENG':ROOT/'参考资料/程书/中学奥林匹克竞赛物理教程 力学篇 第二版 程稼夫.pdf'}
sources={k:dict(project_path=str(p.relative_to(ROOT)),sha256=sha(p)) for k,p in paths.items()}
sources['EXISTING']=dict(source_ledger='source_ledger.jsonl',previous_review='reviews/chapter-01.json',scope='继承既有第1章标签映射；旧验收哈希不适用于当前样章。')
old=[json.loads(x) for x in (BOOK/'source_ledger.jsonl').read_text().splitlines() if x.strip()]
problems=json.loads((HERE/'problem_ledger.json').read_text())
for p in problems:
 if p['key'].startswith('o'):
  p['existing_source_rows']=[r for r in old if r.get('target_id')==p['label']]
  assert p['existing_source_rows'],p['label']
 p['question_figure_policy']='必需的机构/几何图置于题干；其余按解题步骤绘制解图。'
examples=[
('水流不均匀时，怎样到达正对岸','EDITORIAL','对照一轮ch04:k07-2-82后改为线性剪切水流，恒船头条件，积分轨迹与最大上游偏移。'),
('从速度方向反求轨迹','EDITORIAL','已知速度场反求运动；与练1.1已知参数方程的训练输入不同。'),
('已知路程规律，求曲线上的加速度','ATLAS:1.2.3;physical33;printed24','从顶点加速度推广到任意位置，补弧长约束与基矢。'),
('定向拦截与相对速度','EDITORIAL','保留简单拦截模型作方法桥梁，新增允许转弯时的最短时间证明，与纯追踪比较。'),
('转动导槽中的匀速滑块','ATLAS:1.1.6;physical14;printed5','径向定速与切向速度正比半径；参数化并展开两份横向加速度。'),
('沿墙滑杆：为何要对约束求导两次','EDITORIAL','一轮滑杆侧重速度与点轨迹；此处端点匀速驱动，求加速度、角加速度及退化极限。'),
('斜绳提升：速度比会随几何改变','EDITORIAL','几何速度比连续求导，与练1.20的线性绳长约束比较。'),
('接地点静止，为什么仍有加速度','EDITORIAL','同时求加速纯滚时底点、顶点、几何接地点的速度和加速度。'),
('固定初速的可达边界','EDITORIAL','一轮ch03已讲自由包络；新增有限发射角的上下边界、切换点与可达高度区间。'),
('正方形顶点上的四质点追逐','EXISTING','保留既有例题，改为例1.10，标签不变。')]
exrows=[]
for i,(title,src,note) in enumerate(examples,1):
 label=f'r2ch01:ex:new{i:02}' if i<10 else 'r2ch01:ex:001'
 exrows.append(dict(number=i,title=title,label=label,source=src,selection_note=note,figure_origin='TikZ重新绘制'))
 if i==10:exrows[-1]['existing_source_rows']=[r for r in old if r.get('target_id')==label]
candidates=[
 dict(source='ATLAS',physical_pages=[14],printed_pages=[5],items=['1.1.6','1.1.7'],decision='采用：例1.5、练1.1'),
 dict(source='ATLAS',physical_pages=[32,33],printed_pages=[23,24],items=['1.2.2','1.2.3'],decision='采用：练1.18、例1.3'),
 dict(source='ATLAS',physical_pages=[39,40],printed_pages=[30,31],items=['1.3.1','1.3.2','1.3.3'],decision='采用1.3.1作练1.3；雨滴与单程飞机风速题未另占题额，避免同层重复'),
 dict(source='ATLAS',physical_pages=[41,42],printed_pages=[32,33],items=['1.3.4'],decision='采用练1.17，按风的平行/垂直分量独立重推并增加航向优化',inspection='41页原图完整查看；42页接续页在联系表查看，结论独立推导'),
 dict(source='CHENG',physical_pages=[44],printed_pages=[32],items=['练习2-11','练习2-12'],decision='采用2-12作练1.2；2-11圆周减速未另录，保留加速度方向诊断'),
 dict(source='CHENG',physical_pages=[78,79],printed_pages=[66,67],items=['例题2-4','例题2-5'],decision='采用2-4作练1.19并推广两长度；2-5碗内杆滑动暂缓，本章已有足量约束题')]
dump(HERE/'selection_ledger.json',dict(date='2026-10-03',scope='第1章样章；出处与改变说明仅供内部使用',sources=sources,candidates=candidates,examples=exrows,exercises=problems,coverage={'examples':10,'exercises':24,'levels':{'A':7,'B':13,'C':4}},first_round_comparison=dict(paths=['sample/xes-original/restructured-complete/generated/chapters/ch03.tex','sample/xes-original/restructured-complete/generated/chapters/ch04.tex'],policy='A层允许诊断性重现；B层同模型须补新约束、二阶求导、优化证明或边界分支。不是全书自动相似度结论。')))
# Preserve all existing labeled teaching objects across relocation to background/solutions.
oldtext='\n'.join((HERE/'baseline'/f).read_text() for f in ['ch01.tex','ch01-theory.tex','ch01-practice.tex'])+(BOOK/'chapters/ch01-diagrams.tex').read_text()
newtext='\n'.join(p.read_text() for p in (BOOK/'chapters').glob('ch01*.tex'))
oldlabels=set(re.findall(r'\\label\{([^}]+)\}',oldtext));newlabels=set(re.findall(r'\\label\{([^}]+)\}',newtext))
assert oldlabels<=newlabels,oldlabels-newlabels
dump(HERE/'label_preservation.json',dict(status='passed',old_label_count=len(oldlabels),new_label_count=len(newlabels),lost_labels=[],note='两个原训练分节标签作为合并后的分层训练节入口保留；原14题按A/B/C重排。标签保留检查不替代逐条正文内容审核。'))
print('ledger written; old labels retained:',len(oldlabels))
