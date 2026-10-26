from pathlib import Path
import re, json, sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256
texts={k:(BOOK/f'chapters/ch12-{k}.tex').read_text() for k in ['equilibrium','vapor','energy','clapeyron','real']}
rows={66:[
('热学、力学和化学三平衡','equilibrium','三种平衡条件'),
('从高化学势向低化学势转移','equilibrium','降低 $G$'),
('未饱和水汽的化学势','equilibrium','未饱和'),
('两相的五种摩尔量可以不同','equilibrium','数密度'),
('潜热、焓与内能及体积功','energy','u_2-u_1'),
('冰水和蒸气的物性粗略值','energy','600'),
('范德瓦尔斯总量式','real','a\\nu^2'),
('临界温度与非单调等温线','real','27Rb'),
('等面积选择共存端点','real','等面积法则'),
('熵差决定潜热','equilibrium','T(s_2-s_1)'),
('共存线克拉珀龙斜率','clapeyron','v_2-v_1'),
('原图实际势能及二次近似','real','36D')],
67:[
('蒸发使用水汽分压','vapor','p=p_d+p_v'),
('空气对液体压强的小修正','vapor','v_l\\Delta p'),
('饱和蒸气压的典型数量级','vapor','0.6'),
('不饱和、挥发和开放环境输运','vapor','扩散'),
('压力锅和密闭供热','vapor','近平衡'),
('相对湿度与雨天饱和条件','vapor','降雨'),
('露点和降温凝结','vapor','露点'),
('沸腾温度与外界压强','vapor','p_{\\rm ext}'),
('内部汽化和剧烈起泡的条件','vapor','成核点')]}
objects=[]
for page,items in rows.items():
 for n,(desc,module,marker) in enumerate(items,1):
  assert marker in texts[module],(page,desc,marker)
  objects.append(dict(id=f'winter:ch12:p{page:03}:o{n:02}',physical_page=page,printed_page=page-1,description=desc,target=f'chapters/ch12-{module}.tex',marker=marker,source_scan_viewed=True))
source='\n'.join((BOOK/f'build/source-pages/winter_second_stage/page-{n:03}.txt').read_text() for n in [66,67])
parts=re.split(r'4\.2\s*气液相变',source,maxsplit=1);assert len(parts)==2
count=lambda t:len(re.findall(r'[\u4e00-\u9fff]',t))
def exposition(t):
 t=re.sub(r'\\\[.*?\\\]|\\begin\{equation\}.*?\\end\{equation\}','',t,flags=re.S)
 return re.sub(r'\\(?:sub)?section\{[^}]*\}','',t)
counts={}
for name,src,modules in [('相平衡',parts[0],['equilibrium','energy']),('气液相变',parts[1],['vapor','clapeyron','real'])]:
 target=count('\n'.join(exposition(texts[k]) for k in modules));base=count(src);assert target>=base
 counts[name]=dict(source_ocr_han=base,target_exposition_han=target,target_modules=modules,status='not_reduced')
ex=(BOOK/'chapters/ch12-examples.tex').read_text();pr=(BOOK/'chapters/ch12-practice.tex').read_text();sol=(BOOK/'chapters/ch12-solutions.tex').read_text()
assert ex.count(r'\begin{examplebox}')==ex.count(r'\begin{solution}')==8
assert re.findall(r'r2ch12:ex:(\d+)',ex)==[f'{n:02}' for n in range(1,9)]
assert pr.count(r'\begin{practicebox}')==sol.count(r'\subsection*{练')==18
alltex='\n'.join(p.read_text() for p in BOOK.glob('chapters/ch12*.tex'))
assert not re.search(r'原题出处|改编说明|秋季|春季|寒假|学而思|\x00',alltex)
assert r'\includegraphics' not in alltex and r'\includepdf' not in alltex
# Figure labels use a parametrized wrapper; instantiate its third argument.
diagram=(BOOK/'chapters/ch12-diagrams.tex').read_text()
figlabels=['r2ch12:fig:'+m for m in re.findall(r'\}\{([a-z0-9]+)\}\}',diagram)]
labels=re.findall(r'\\label\{([^}#]+)\}',alltex)+figlabels
assert len(labels)==len(set(labels)),labels
assert set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}',alltex)).issubset(labels)
references=[
 dict(book='程书热光近代篇',number='2.5.2—2.5.7',physical_pages=[72,73,74,76,77,78,79],target='chapters/ch12-vapor.tex',scope='分压、饱和、凝结、湿度和露点；修正湿度量的定义'),
 dict(book='程书热光近代篇',number='例2.16',physical_pages=[76,77],target='r2ch12:ex:05',scope='选取高山外压和表压限压的子模型，使用明确常潜热方程'),
 dict(book='物理学大题典5',number='4.15',physical_pages=[167],target='r2ch12:ex:04',scope='压强对冰熔点的影响，保留符号与小变化条件'),
 dict(book='物理学大题典5',number='4.16(3)',physical_pages=[167,168],target='r2ch12:pr:14',scope='潜热沿共存线的导数，保留两相压强导数项'),
 dict(book='物理学大题典5',number='4.22',physical_pages=[171],target='r2ch12:ex:08',scope='两条蒸气压曲线交点与斜率；三种潜热统一由题设斜率确定'),
 dict(book='物理学大题典5',number='4.23、4.33',physical_pages=[171,172,180],target='r2ch12:pr:13',scope='氦低压沸点数据反求有效平均汽化热'),
 dict(book='物理学大题典5',number='4.34—4.35',physical_pages=[180,181],target='chapters/ch12-real.tex',scope='临界参数及等面积构造，补数值根和稳定性检查'),
 dict(book='物理学大题典5',number='4.48',physical_pages=[190,191],target='r2ch12:fig:tangent',scope='自由能公切线与两种平衡条件')]
result=dict(status='passed',counts=dict(examples=8,practices=18,solutions=26),source_objects=objects,
 source_figures=[dict(source_figure='4.1',physical_page=66,target_label='r2ch12:fig:001',source_scan_viewed=True,correction='原图标题范氏等温线与实际势能横纵轴不符；保留势阱与二次近似，改正图注，另绘宏观等温线')],
 secondary_references=references,module_text_counts=counts,
 corrections=['摩尔潜热与总热量、摩尔焓单位分开','压力锅保持受约束的力学平衡','开放环境蒸发使用分压、扩散和对流解释','雨天不能推断所有位置相对湿度均为100%','原图势能与宏观等温线分开'],
 excluded_pages=[dict(physical_page=68,reason='下一章统计物理起始，仅核对边界')],
 source_tex_sha256={p.name:sha256(p) for p in sorted(BOOK.glob('chapters/ch12*.tex'))},
 limits='中文计数仅辅助；原2教学页逐页目视。原势能图按原模型定性重绘，新增相图与公切线为结构示意；约化等温线及等面积图由明确方程绘制。')
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('passed',len(objects),'source objects;',counts)
