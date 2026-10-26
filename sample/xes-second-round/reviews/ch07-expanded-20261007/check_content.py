from pathlib import Path
import re,json
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
source=(HERE/'source/student.txt').read_text()
han=lambda text:len(re.findall(r'[\u4e00-\u9fff]',text))
a=next(re.finditer(r'^\s*7\.2\s+弹性棒',source,re.M)).start()
b=next(re.finditer(r'^\s*7\.3\s+弹性波',source,re.M)).start()
modules=[]
for name,src,filename in [
 ('弹性体的物理描述',source[:a],'ch07-description-detail.tex'),
 ('棒、弦、膜及三维弹性体',source[a:b],'ch07-models-detail.tex'),
 ('波动方程、偏振、体波及声速',source[b:],'ch07-waves-detail.tex')]:
    text=(BOOK/'chapters'/filename).read_text()
    current=han(re.sub(r'(?m)^%.*$','',text))
    original=han(src)
    assert current>=original,(name,current,original)
    modules.append(dict(module=name,source_han=original,current_han=current,
                        scope='对应原模块的正文；补充章节、例题和习题均不计入'))
files={p.name:p.read_text() for p in (BOOK/'chapters').glob('ch07*.tex')}
# This page/object list was enumerated by viewing all 16 original page images.
rows=[
(111,'弹性、黏性、塑性和历史相关响应','弹性是材料'),
(111,'材料运动映射与位移泰勒展开','r2ch07:eq:001'),
(111,'位移梯度作为三维线性映射','位移梯度'),
(111,'小刚体转动与反对称矩阵','r2ch07:eq:002'),
(112,'矩阵对称—反对称分解及应变定义','r2ch07:eq:003'),
(112,'三个正应变和三个工程剪应变','r2ch07:eq:004'),
(112,'拉伸棒及轴向、斜向微元原图7.1','r2ch07:fig:001'),
(112,'正应变长度比、剪应变角度定义','工程剪应变'),
(112,'应力须同时指定点与切面','四面体'),
(113,'面向量到面力的映射及应力矩阵','r2ch07:eq:005'),
(113,'应力对称性、正剪应力与压强量纲','r2ch07:eq:006'),
(113,'法向与切向面力原图7.2','r2ch07:fig:002'),
(113,'一般弹性常数81、36、21及各向同性2','81'),
(113,'各向同性拉梅本构关系','r2ch07:eq:007'),
(114,'三个正应力与工程剪应力的分量式','r2ch07:eq:008'),
(114,'剪变模量与横向胡克定律','厚度为'),
(114,'静水压力、体积压缩和参考预应力','大气压力'),
(114,'自由侧面的单轴拉伸及泊松收缩','单轴拉伸的条件'),
(114,'杨氏模量、泊松比、体弹性模量关系','r2ch07:eq:009'),
(114,'剪切、体变、拉伸原图7.3','r2ch07:fig:003'),
(115,'微元伸长、纵向内力和形变建模','r2ch07:eq:010'),
(115,'棒位移—应变—受力原图7.4','r2ch07:fig:004'),
(115,'微元牛顿定律、棒纵振动波速','r2ch07:eq:011'),
(116,'棒动能、势能与局域密度','r2ch07:eq:012'),
(116,'张紧弦三维切线、两个横分量','单位切矢量'),
(116,'张力矢量差与横振动波速','r2ch07:eq:013'),
(117,'三维弦微元及偏振方向原图7.5','r2ch07:fig:005'),
(117,'弦弧长增量及恒预张力势能','r2ch07:eq:014'),
(117,'膜曲面法向、切向及边界线力叉积','外侧膜对内侧膜'),
(117,'格林公式把边界力化为面内恢复力','格林公式'),
(118,'膜波动方程与能量面密度','r2ch07:eq:015'),
(118,'膜面积展开、张力能量','r2ch07:eq:016'),
(118,'膜、闭合边界及法向原图7.6','r2ch07:fig:006'),
(118,'三维内力、高斯定理与牛顿定律','高斯定理'),
(118,'完整纳维—柯西分量和矢量形式','r2ch07:eq:017'),
(119,'矢量恒等式与双点乘能量密度','r2ch07:eq:018'),
(119,'偏微分方程类型、叠加和通特解原则','线性齐次方程'),
(119,'二阶常系数波动方程','r2ch07:eq:019'),
(119,'分离变量的常数与两向行波基','分离变量法'),
(120,'傅里叶叠加和无色散限制','傅里叶'),
(120,'特征变量与达朗贝尔任意波形通解','r2ch07:eq:020'),
(120,'弦双分量偏振、圆偏振及相位','相差'),
(121,'膜平面波波矢、方向、频率和振幅','r2ch07:eq:021'),
(121,'亥姆霍兹分解的无散、无旋条件','r2ch07:eq:022'),
(121,'横波方程、波速与两个偏振','r2ch07:eq:023'),
(121,'纵波化简及纵向偏振','r2ch07:eq:024'),
(122,'体纵波与细棒纵波、体模量之别','不能仍用'),
(122,'P、S到时与地球内部界面、模式转换','古登堡'),
(122,'液气体的剪切刚度及纵向声速','静态剪变模量'),
(122,'绝热压缩、理想气体密度与声速','r2ch07:eq:025'),
(122,'牛顿等温结果与拉普拉斯修正','牛顿早期'),
]
objects=[]
for page,description,anchor in rows:
    locations=[dict(file='chapters/'+name,line=text[:text.index(anchor)].count('\n')+1)
               for name,text in files.items() if anchor in text]
    assert locations,(page,description,anchor)
    objects.append(dict(source='student',physical_page=page,description=description,
                        locations=locations,review='原页图像逐页目视比对，脚本仅核验落点'))
for i,page in [(1,49),(2,49),(3,50),(4,50),(5,51),(6,52)]:
    anchor=f'r2ch07:pr:{i:03}';text=files['ch07-practice.tex'];assert anchor in text
    objects.append(dict(source='practice',physical_page=page,
       description=f'配套原练习{i}；题干和模型条件完整，详解另列',
       locations=[dict(file='chapters/ch07-practice.tex',line=text[:text.index(anchor)].count('\n')+1)]))
source_figures=[
 dict(source='student',physical_page=p,target=f'r2ch07:fig:{i:03}')
 for p,i in [(112,1),(113,2),(114,3),(115,4),(117,5),(118,6)]]
source_figures.extend(dict(source='practice',physical_page=p,target=f'r2ch07:fig:{i:03}')
                      for p,i in [(49,8),(49,9),(50,11),(51,12),(52,13)])
combined='\n'.join(files.values())
assert r'\includegraphics' not in combined
counts={key:len(re.findall(r'\\begin\{'+env+r'\}',combined))
        for key,env in [('examples','examplebox'),('practices','practicebox'),('solutions','solution')]}
assert counts==dict(examples=6,practices=12,solutions=18),counts
assert not any(ord(ch)<32 and ch not in '\n\r\t' for ch in combined)
assert set(o['physical_page'] for o in objects if o['source']=='student')==set(range(111,123))
assert set(o['physical_page'] for o in objects if o['source']=='practice')==set(range(49,53))
result=dict(status='passed',modules=modules,source_objects=objects,
            source_figures=source_figures,source_teaching_pages=16,excluded_pages=[],
            counts=counts,
            model_corrections=['音叉驱动两种机械边界分别处理',
                              '连续零原长整绳与两根独立弹簧区分',
                              '粘滑周期明确整体阈值和重置规则',
                              '鼓膜候选函数残差不是位置相关色散',
                              '点质量不额外加固定支架边界',
                              '纳维—柯西完整横向导数、偏振分量及应力符号纠正'])
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(modules);print(counts,'source figures',len(source_figures))
