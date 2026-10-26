"""Print the one-use chapter eight binding patch from a fresh inventory."""
from pathlib import Path
import json,difflib,re
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='08')
qfig={f'ex:{i:03}':r'\FullEight'+name+'Q' for i,name in enumerate(['Unsteady','Bucket','Venturi','Plate','Ball','Elbow'],1)}
sfig={f'pr:{i:03}':r'\FullEight'+name+'S' for i,name in [(4,'Funnel'),(5,'Ray'),(7,'Linear'),(8,'Tank'),(9,'Capillary'),(10,'Moving'),(11,'Sprinkler'),(12,'Drain')]}
notes={
 'ex:001':'题图的箭头只属于固定时刻，解答图在同一个点比较直线与抛物线；直线给当前方向，曲线则累积了此前随时间改变的速度。',
 'ex:002':r'题图的水平面确定体积，解答图中的旋转后液面确定压强边界；平均深度要用圆环面积 $2\pi r\,\dd r$ 加权，不能对直径剖面作线平均。',
 'ex:003':'题图把同高静压孔和迎流皮托口分开，解答图的两根引压管也连接在同一管轴高度；两重液界面的高度差经过轻液柱修正后才是静压差。',
 'ex:004':'题图规定上下板的速度，解答图画出净流量为零时的一个真实剖面；负向箭头与正向箭头的面积积分相消，并不要求每一层静止。',
 'ex:005':'题图中的释放点对应 $t=0$，解答受力图则适用于下沉中的一般时刻；向上的阻力随速率增长，直到与重力减浮力平衡。',
 'ex:006':'题图规定俯视下的两个流向，解答图圈出管内水；入口压力与壁面力一同进入水的动量方程，再反向才得到水对管的力。',
 'pr:001':'题图给平衡液柱长度，解答图给内端向气柱内侧的位移；同一 $x_i$ 同时降低自由面并缩短气柱，因此重力恢复项与共同气压项必须同时计入。',
 'pr:002':r'题图给两侧角速度，解答右图用相同半径比画出 $\omega(r)$；由同一圆柱面上的切应力乘面积和力臂，得到不随半径改变的传递力矩。',
 'pr:003':'题图的左端开口 $A$ 对应外部停滞点，解答图的每个箭头表示内外压差；相互对称的面元抵消水平分量，却叠加竖直分量。',
 'pr:004':'题图中的半高水面仍有原半径的一半，解答曲线以这两个水面为端点；截面积按 $h^2$ 缩小而流量只按 $h^{1/2}$ 减小，故下降越来越快。',
 'pr:005':'题图区分水深剖面与水平传播路径，解答图在路径上的 $P$ 点分解波矢；沿岸分量保持不变，朝岸分量增大，使波包逐渐折向浅水区。',
 'pr:006':'题图定义第一段相对竖直方向的偏角，解答图在合质心处画出重力；管内水与管壁的质心位置相同，质量却必须相加后再计算重力矩。',
 'pr:007':'题图的局部映射在解答图中拆成伸缩与刚体转动；速度梯度的对称部分决定形变率，反对称部分决定转动，二者不能用总速度梯度混算耗散。',
 'pr:008':'题图的液面坡向来自向左下的有效重力，解答图把两端压力画成三角形；两壁受水推力的反作用之差，正好提供整团水向右的加速度。',
 'pr:009':'题图标明液面到入口的 $h$ 和入口到出口的 $l$，解答图取向下管轴；入口压强降与管内重力合成总水头 $h+l$，不可漏掉后者。',
 'pr:010':'题图的速度均对地定义，解答图另画随板运动的控制体；撞击质量取决于相对速度 $U-V$，每单位质量的动量变化仍由绝对进出速度相减。',
 'pr:011':'题图的两个喷口向逆转向喷水，解答图只放大右喷口的速度合成；另一喷口的绝对速度方向反转，但力臂也反转，因此两个角动量通量同号。',
 'pr:012':'题图的轮廓是待求边界，解答图才画保留自由面速度后的结果；横向尺度取出口等效半径，故底部截面积趋于 $a$，没有再缩成零。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):
 if item['label']:return item['label'].split('r2ch08:')[1]
 number=re.findall(r'\\subsection\*\{练8\.(\d+)',texts[B/item['file']][:item['start']])[-1]
 return f'pr:{int(number):03}'
for q in row['questions']:
 p=B/q['file'];t=texts[p];i=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));depth=1;j=i+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullEightBindNextFigure{full:c08:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}')
 prefix='\n\\FullEightBindNextFigure{full:c08:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c08:q:'+k+'}与解答图~\\ref{full:c08:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((pos,prefix))
p=B/'chapters/ch08.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch08.tex':
  t=t.replace(r'\input{chapters/ch08-extra-diagrams.tex}',r'\input{chapters/ch08-extra-diagrams.tex}'+'\n'+r'\input{chapters/ch08-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullEightOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
