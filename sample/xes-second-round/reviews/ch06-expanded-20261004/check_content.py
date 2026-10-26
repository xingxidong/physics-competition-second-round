from pathlib import Path
import re,json
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
t=(BOOK/'chapters/ch06-theory.tex').read_text();source=(HERE/'source/student.txt').read_text()
pages={int(n):v for n,v in re.findall(r'=== physical page (\d+) ===\n(.*?)(?=\n=== physical page|\Z)',source,re.S)}
# Remove repeated page headers; include prose and captions, count Han characters only.
han=lambda s:len(re.findall(r'[\u4e00-\u9fff]',s))
src=[pages[105]+pages[106],pages[107]+pages[108].split('6.3\n空间刚体运动*')[-1].split('我们来定义')[0], '我们来定义'+pages[108].split('我们来定义',1)[1]+pages[109]+pages[110]]
# Page108 starts with repeated heading; the actual second occurrence delimits section6.3.
q=pages[108];middle=q.split('6.3\n空间刚体运动*');src[1]=pages[107]+middle[1] if len(middle)>2 else pages[107]+q[:q.index('我们来定义')]
cur=[t.split('\\section{平面平行运动}')[0],t.split('\\section{平面平行运动}')[1].split('\\subsection{惯量计算、平行轴与纯滚动}')[0],t.split('\\section{空间刚体运动}')[1].split('\\subsection{从主轴分量到欧拉方程}')[0]]
vol=[{'module':name,'source_han':han(a),'current_han':han(b)} for name,a,b in zip(['刚体描述与动力学','平面平行运动','空间惯量张量与主轴'],src,cur)]
for x in vol:assert x['current_han']>=x['source_han'],x
# Source objects enumerated from reading source pages, not generated from draft headings.
rows=[
(105,'连续性、原子观念、刚体近似与相对论传播限制','连续介质观念'),
(105,'参考区域、密度积分与总质量','r2ch06:eq:001'),
(105,'物质映射、体积和质量元不变','r2ch06:eq:002'),
(105,'原图6.1：原点、两构形及对应质元','figRigidMap'),
(105,'质量几何、零级和一级矩、质心比值','零阶矩'),
(106,'二级矩、坐标依赖、动力学充分信息与高阶矩','高阶矩'),
(106,'三条正交固连基矢及角速度','r2ch06:eq:004'),
(106,'基点速度与两项转动加速度','r2ch06:eq:005'),
(106,'原图6.2：参考位矢、当前位矢与基点分解','figBasePoint'),
(106,'关于原点与质心的力矩','r2ch06:eq:006'),
(106,'六条动量、功率和角动量关系','r2ch06:eq:007'),
(106,'相对质心能量及角动量积分','r2ch06:eq:008'),
(107,'平面平行运动实例、定义、三自由度','平面平行运动。若'),
(107,'点改为轴、正向、被约束分量','平面内的角动量分量'),
(107,'惯量定义与二级矩对应','r2ch06:eq:009'),
(107,'定轴、固连轴、动轴及惯量变化','选轴时要区分'),
(107,'瞬心动能与质心分解','r2ch06:eq:010'),
(107,'动能交叉项为何消失及定点例外','交叉项'),
(107,'角动量z分量定义、脚注速度不替换','不能自行换成'),
(108,'瞬心角动量Iomega','ch06-practice.tex|L=I'),
(108,'轨道与自旋角动量','自旋角动量'),
(108,'三个动力学方程、改正重复x分量','r2ch06:eq:013'),
(108,'空间惯量作为线性映射','它是线性的'),
(108,'三个基角速度构建矩阵','三个角动量列向量'),
(109,'矩阵乘法与坐标变换','r2ch06:eq:016'),
(109,'张量与矩阵表示的区别','张量则表示映射本身'),
(109,'并矢不交换、分配律及点乘','并矢的次序不可交换'),
(109,'三重矢积、二级矩及非对角符号纠错','三重矢积的展开'),
(109,'惯量张量对称性','实对称矩阵'),
(110,'轴惯量、主轴存在及主惯量','r2ch06:eq:018'),
(110,'主轴系角动量各分量','主轴是惯量张量的特征方向')]
files={p.name:p.read_text() for p in (BOOK/'chapters').glob('ch06*.tex')};objects=[]
for page,description,anchor in rows:
 scope=files
 if '|' in anchor:
  filename,anchor=anchor.split('|');scope={filename:files[filename]}
 loc=[{'file':'chapters/'+n,'line':s[:s.index(anchor)].count('\n')+1} for n,s in scope.items() if anchor in s]
 assert loc,(page,description,anchor)
 objects.append({'physical_page':page,'description':description,'locations':loc,'review':'manual_comparison_and_script_location_check'})
for i,page in [(1,44),(2,44),(3,45),(4,46),(5,46),(6,47)]:
 anchor=f'r2ch06:pr:{i:03}';s=files['ch06-practice.tex'];assert anchor in s
 objects.append({'physical_page':page,'description':f'原配套练习{i}全部小问；其详解另列','locations':[{'file':'chapters/ch06-practice.tex','line':s[:s.index(anchor)].count('\n')+1}]})
combined='\n'.join(files.values());assert '\\includegraphics' not in combined
assert len(re.findall(r'\\begin\{examplebox\}',combined))==6
assert len(re.findall(r'\\begin\{practicebox\}',combined))==10
assert len(re.findall(r'\\begin\{solution\}',combined))==16
assert not any(ord(c)<32 and c not in '\n\r\t' for c in combined)
result={'status':'passed','volume':vol,'source_objects':objects,'source_figures':[{'source':'student105','target':'r2ch06:fig:001'},{'source':'student106','target':'r2ch06:fig:002'},{'source':'practice45','target':'r2ch06:fig:005'},{'source':'practice46','target':'r2ch06:fig:006'},{'source':'practice47','target':'r2ch06:fig:008'}],'blank_practice_page':48,'counts':{'examples':6,'practices':10,'solutions':16}}
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(vol)
