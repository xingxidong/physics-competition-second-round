from pathlib import Path
import re,json,importlib.util

HERE=Path(__file__).resolve().parent
BOOK=HERE.parents[1]
CH=BOOK/'chapters'
spec=importlib.util.spec_from_file_location('new',HERE/'new_problems.py');new=importlib.util.module_from_spec(spec);spec.loader.exec_module(new)
old=(HERE/'baseline/ch01-theory.tex').read_text()
intro,core=old.split(r'\section{质点运动的描述}',1)
points,rigid=core.split(r'\section{刚体运动与参考系变换}',1)
rigid,contact=rigid.split(r'\section{接触、纯滚动与几何约束}',1)
coords,polar=points.split(r'\subsection{极坐标与活动标架}',1)
polar,pursuit=polar.split(r'\subsection{追逐曲线}',1)
pursuit,natural=pursuit.split(r'\subsection{自然坐标与曲率}',1)
# Keep the pursuit solution diagram adjacent to its velocity decomposition.
pursuit=pursuit.replace(r'\figPursuitFour','')
pursuit=pursuit.replace(r'\begin{solution}',r'\begin{solution}'+'\n'+r'\figPursuitFour',1)
guide=r'''
\begin{definitionbox}{本章怎样学}
先修：一轮第1—4章。先复习矢量、微积分和基本运动，再依次处理坐标、参考系、约束与轨迹。
每道题先写“观察谁、相对谁、什么量保持不变”，再求导。A层训练巩固方法，B层训练连接条件，C层训练处理较复杂的几何与复合运动。
正文的矩阵、挠率与一般曲面接触推导可在第一次阅读时跳过；遇到空间螺旋轴、滚锥等C层题再回看。
章末先列题目，再列提示与详解。时空与场的背景放在最后，作为拓展阅读。
\end{definitionbox}
\begin{definitionbox}{先修自检}
能否区分矢量速度与速率？能否对 $f(x(t),t)=0$ 连续求导？能否把初值写入积分结果？
若其中一项不熟悉，先做A层训练，并返回一轮数学工具章复习相应方法。
\end{definitionbox}
'''
theory=guide+r'\section{坐标选择与轨迹反求}'+coords+r'\rOneExampleA'+'\n'+r'\rOneExampleB'+'\n'
theory+=r'\section{活动标架、自然坐标与曲率}'+'\n'+r'\subsection{极坐标与活动标架}'+polar+r'\subsection{自然坐标与曲率}'+natural+'\n'+r'\rOneExampleC'+'\n'
theory+=r'\section{平动与转动参考系}'+rigid+'\n'+r'\rOneExampleD'+'\n'+r'\rOneExampleE'+'\n'
theory+=r'\section{杆、绳与接触约束}'+contact+'\n'+r'\rOneExampleF'+'\n'+r'\rOneExampleG'+'\n'+r'\rOneExampleH'+'\n'
theory+=r'\section{追逐与可达区域}'+'\n'+r'\rOneExampleI'+'\n'+r'\subsection{对称追逐}'+pursuit+'\n'
# Preserve all previous labeled exposition, including the background, at new locations.
(CH/'ch01-theory.tex').write_text(theory.replace(r'\clearpage',''))
intro=intro.replace(r'\section{时空、物质与参考系}',r'\section{拓展阅读：时空、物质与参考系}',1)
(CH/'ch01-background.tex').write_text(intro)

src=(HERE/'baseline/ch01-practice.tex').read_text()
pattern=r'\\begin\{practicebox\}\{([^\n]+)\}\n(.*?)\\begin\{solution\}(.*?)\\end\{solution\}\s*\\end\{practicebox\}'
matches=list(re.finditer(pattern,src,re.S));assert len(matches)==14
hints=[
'先由直角坐标求极坐标；用距离平方的导数判断远离，不直接对根式反复求导。',
'以飞行时间平方为未知量，判别式确定可达区域；最后将水平投影面积换算成坡面面积。',
'线性方程用积分因子；第二问分别以时间和位置为自变量，注意初值。',
'用同一椭圆参数求位置导数，再分别由面积速度或极角速度确定参数变化率。',
'先求极坐标曲率；尖点需考察极限，而不是直接约去零因子后套普通点定义。',
'对以中间时刻为基准的两个位移式相加，消去瞬时速度。',
'将相对速度投影到视线方向及垂直视线方向，用半角变量积分时间。',
'先求轮I的平移与转动，再由接触母线求圆锥相对角速度；角加速度必须对绝对方向求导。',
'由两组点速度差求同一个角速度；轴上的速度与角速度平行。',
'区分当前速度为零的材料点和不断更换材料身份的几何瞬心。',
'先用切线几何表示端点位置，再比较两接触材料点沿杆的速度分量。',
'把相切写成圆心到杆的有向法向距离恒为半径，对该关系求导两次。',
'将绳端写成切点位置加直绳段；绳长约束会消去两个切向变化项。',
'在随摇杆转动的标架中写位置；二次求导时保留滑动与转动耦合项。']
oldp={}
essential={2:'figSlopeRange',8:'figConeRolling',11:'figRodCylinder',12:'figTangentRod',13:'figInvolute',14:'figRocker'}
for i,m in enumerate(matches,1):
    title,stem,sol=m.groups();key=f'o{i:02d}'
    if i in essential:
        macro='\\'+essential[i]
        assert macro in sol
        sol=sol.replace(macro,'',1);stem+='\n'+macro+'\n'
    if i==2:stem=stem.replace('倾角为 $\\alpha$',r'倾角满足 $0\leq\alpha<\pi/2$')
    if i==3:stem+=r'各参数 $k,\tau,\beta$ 为正，$\lambda\geq0$，$g>0$。本题把运动方程作为已知条件，不要求建立火箭动力学模型。'
    if i==8:
        stem=stem.replace('求图示 $O,A,C$ 共线瞬间点 $B$ 的绝对加速度。',r'在图示 $O,A,C$ 共线瞬间，取 $\uvec y$ 沿 $AC$、$\uvec z$ 向上，$\uvec x\times\uvec y=\uvec z$；$B$ 位于 $A$ 正上方且 $AB=r$，曲柄角速度为 $\omega_0\uvec z$，$D$ 相对轮I沿 $+\uvec x$ 运动。求 $B$ 的绝对加速度，并讨论相对滚向反转时的结果。')
    if i==9:stem=stem.replace('某刚体在给定时刻有',r'所有位置坐标以米计，速度分量以米每秒计。某刚体在给定时刻有')
    if i==10:stem=stem.replace('刚体速度瞬心 $C$ 和空间速度瞬心 $C\'$',r'此刻落在瞬心位置的刚体材料点 $C$ 和由瞬心位置随时间形成的几何点 $C\prime$') if False else stem
    if i==12:stem=stem.replace('图示瞬间杆与水平线夹角',r'图示瞬间 $O,C,O_1$ 沿水平线依次共线，$C$ 为圆心，$D$ 位于杆过 $O_1$ 的右下方延长线上。杆与水平线夹角')
    if i==12:sol=sol.replace('$C,O,O_1$ 此刻共线', '$O,C,O_1$ 此刻沿水平线依次共线')
    if i==13:stem=stem.replace('光滑卵形柱面',r'固定的光滑凸卵形柱面').replace('给质点初速度后',r'运动限制在水平面内，重力由支持力平衡，初速度垂直绷紧的绳段。给质点初速度后')
    if i==14:stem=stem.replace('图示瞬间摇杆竖直',r'套筒 $AC$ 始终与摇杆垂直，图示 $A$ 在 $C$ 右方。图示瞬间摇杆竖直')
    if i==6:sol+=r'''
\rTwoOneFig{\draw[vector](0,0)--(3,0)node[midway,below]{$\overrightarrow{AB}$};
\draw[vector](3,0)--(3,2.25)node[midway,right]{$\overrightarrow{BC}$};
\node[below left]at(0,0){$A$};\node[below right]at(3,0){$B$};\node[above right]at(3,2.25){$C$};
\begin{scope}[xshift=6cm]\draw[component](0,0)--(-2,0)node[midway,below]{$-\overrightarrow{AB}$};
\draw[component](-2,0)--(-2,1.5);\draw[vector](0,0)--(-2,1.5)node[above]{$\vect a\Delta t^2$};\end{scope}
}{等时位移之差给加速度方向；右图将两段位移按同一比例缩放。}
'''
    if i==7:sol+=r'''
\rTwoOneFig{\draw[axis](-.2,0)--(3.7,0)node[right]{$x$};\draw[axis](0,-.2)--(0,2.8)node[above]{$y$};
\draw[curve,domain=0:1,samples=80]plot({3*\x*\x},{3*(2/3-\x+\x*\x*\x/3)});
\node[below]at(3,0){$(L,0)$};\node[left]at(0,2){相遇};
\draw[vector](0,0)--(0,1.3)node[left]{$u$};\node[align=left]at(5,1.5){示例：$v=2u$\\横纵使用同一长度尺度};
}{目标沿竖直线运动，追踪者沿曲线逐渐转向；不能用初始连线方向代替持续追踪。}
'''
    if i==9:sol+=r'''
\rTwoOneFig{\begin{scope}[x={(.8cm,0cm)},y={(-.45cm,-.3cm)},z={(0cm,.8cm)}]
\draw[axis](0,0,0)--(3,0,0)node[right]{$x$};\draw[axis](0,0,0)--(0,2.5,0)node[left]{$y$};\draw[axis](0,0,0)--(0,0,3.5)node[above]{$z$};
\draw[curve](-.333,1.667,-.5)--(1.667,-.333,3.5);
\draw[guide](0,0,0)--(.167,1.167,.5);\node[right]at(.167,1.167,.5){$\vect r_0$};
\draw[vector](.167,1.167,.5)--(1.167,.167,2.5)node[right]{$\vect\omega$};
\end{scope}}{螺旋轴与角速度平行；轴上速度沿 $-\vect\omega$，不等于零。}
'''
    if i==9:
        start=sol.index(r'\rTwoOneFig{')
        sol=sol[start:]+'\n'+sol[:start]
    if i==4:stem+=r'''
\rTwoOneFig{\draw[axis](-3.3,0)--(3.5,0)node[right]{$x$};\draw[axis](0,-1.7)--(0,2)node[above]{$y$};
\draw[curve](0,0)ellipse(3 and 1.5);\coordinate(P)at(1.5,1.299);\node[point,label=above right:$P$]at(P){};
\node[point,label=below:{$F(c,0)$}]at(2.598,0){};\draw[guide](0,0)--(P);\draw[guide](2.598,0)--(P);
\node[below left]at(0,0){$O$};}{同一椭圆上，绕中心和绕焦点的极角不是参数 $u$，三者须区分。}
'''
    oldp[key]=dict(key=key,level='C' if i in [2,7,8,9] else 'A' if i==6 else 'B',title=title,stem=stem,hint=hints[i-1],solution=sol,source=f'EXISTING:r2ch01:pr:{i:03d}; preserved label; source ledger retained')

allp={**oldp,**{x['key']:x for x in new.PROBLEMS}}
order=[f'n{i:02d}' for i in range(1,7)]+['o06']+['o01','o03','o04','o05','o10','o11','o12','o13','o14']+[f'n{i:02d}' for i in range(7,11)]+['o02','o07','o08','o09']
assert len(order)==24 and len(set(order))==24
questions=[r'\section{分层训练}\label{r2ch01:sec:practice-motion}\label{r2ch01:sec:practice-frames}',r'先独立完成题目。A层巩固方法，B层侧重综合，C层为提高选做。\ifdefined\rOneExercisesOnly 本册不含解答，可配合本章讲义核对。\else 提示与详解在全部题目之后。\fi']
answers=[r'\clearpage\section{提示与详解}']
last=None;ledger=[]
for i,key in enumerate(order,1):
    p=allp[key]; label=(re.search(r'\\label\{([^}]+)\}',p['stem']).group(1) if key.startswith('o') else 'r2ch01:pr:'+key)
    if p['level']!=last:
        last=p['level'];questions += ['\\subsection{'+{'A':'A层：方法巩固','B':'B层：复赛综合','C':'C层：决赛衔接'}[last]+'}']
    q=(('\\label{'+label+'}\n') if key.startswith('n') else '')+p['stem']
    questions+=['\\begin{practicebox}{'+p['title']+'}',q,r'\end{practicebox}']
    answers+=['\\subsection*{练~\\ref{'+label+'}\\quad '+p['title']+'}',r'\noindent\textbf{提示：}'+p['hint'],r'\begin{solution}',p['solution'],r'\end{solution}']
    ledger.append({'new_number':i,'label':label,'key':key,'level':p['level'],'title':p['title'],'source':p['source'],'solution':'ch01-solutions.tex','questions':'ch01-practice.tex'})
(CH/'ch01-practice.tex').write_text('\n\n'.join(questions)+'\n')
(CH/'ch01-solutions.tex').write_text('\n\n'.join(answers)+'\n')
(HERE/'problem_ledger.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
(CH/'ch01.tex').write_text(r'''\chapter[运动学：坐标、参考系与约束]{运动学：坐标、参考系与约束}
\label{r2ch01:chapter}
\input{chapters/ch01-diagrams.tex}
\input{chapters/ch01-sample-figures.tex}
\input{chapters/ch01-sample-examples.tex}
\tcbset{lines before break=9}
\ifdefined\rOneExercisesOnly
\begingroup
\input{chapters/ch01-training-layout.tex}
\input{chapters/ch01-practice.tex}
\endgroup
\else
\input{chapters/ch01-theory.tex}
\begingroup
\input{chapters/ch01-training-layout.tex}
\input{chapters/ch01-practice.tex}
\endgroup
\input{chapters/ch01-solutions.tex}
\input{chapters/ch01-background.tex}
\fi
\tcbset{lines before break=2}
''')
print('Assembled 10 examples and 24 exercises; all 14 old labels preserved.')
