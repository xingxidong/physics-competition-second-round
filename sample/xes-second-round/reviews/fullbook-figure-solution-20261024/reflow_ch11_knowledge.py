"""One-use patch: move explanatory derivations beside their parent arguments."""
from pathlib import Path
import difflib,re
R=Path(__file__).resolve().parent;B=R.parents[1];changes={}
p=B/'chapters/ch11-quantum.tex';old=p.read_text();t=old
marker=r'\subsection{模式计数与热容积分的复核}'
t,tail=t.split(marker);blocks=tail.strip().split('\n\n');assert len(blocks)==7
assert blocks[0].startswith('模式分解')and blocks[1].startswith('傅里叶逆')and blocks[2].startswith('单个模式')and blocks[3].startswith('低温积分')and blocks[4].startswith('群速度')and blocks[5].startswith('低温数据')and blocks[6].startswith('使用热容')
blocks[1]=blocks[1].replace('傅里叶逆变换的完整性可以通过任意局部位移检验：','傅里叶变换还明确给出了局部位移在各模式中的分布。').replace('另一个检验是所有原子','若所有原子').replace('用这两个极限可以迅速发现归一化、相位和零模式处理中的错误。','这两种位移分别涉及全部模式和仅有的零模式，展示了归一化、相位与整体平移在变换中的不同作用。')
anchor='无限链的对应逆变换还可以写成'
assert t.count(anchor)==1;t=t.replace(anchor,blocks[0]+'\n\n'+blocks[1]+'\n\n'+anchor)
anchor='谐模型没有声子间散射';assert t.count(anchor)==1;t=t.replace(anchor,blocks[4]+'\n\n'+anchor)
anchor='爱因斯坦模型把所有模式频率取为同一个';assert t.count(anchor)==1;t=t.replace(anchor,blocks[2]+'\n\n'+blocks[6]+'\n\n'+anchor)
anchor='低温时上限可延伸到无穷';assert t.count(anchor)==1;t=t.replace(anchor,blocks[3]+'\n\n'+anchor)
fit=r'实验中将 $C_m/T$ 对 $T^2$ 作图，两点之间的割线斜率等于 $\beta_D$，纵轴截距等于 $\gamma$。若横轴误取 $T$，关系实际是二次曲线，斜率随温度变化，便不能解释为同一个德拜系数。额外低能激发也会使这条图线弯曲，因此数据落在直线附近所支持的是相应温区内的两项近似，而非任意温度下的材料定律。每摩尔的计量对象仍须与德拜式中的原子数一致。'
t=t.rstrip()+'\n\n'+fit+'\n';changes[p]=(old,t)
def end_group(s,start):
 assert s[start]=='{';d=1;i=start+1
 while d:
  if s[i]in'{}'and s[i-1]!='\\':d+=1 if s[i]=='{'else -1
  i+=1
 return i
for name in ['ch11-diagrams.tex','ch11-examples.tex','ch11-solutions.tex']:
 p=B/'chapters'/name;old=p.read_text();t=old;replacements=[]
 for m in re.finditer(r'\\bookcaption\{',t):
  stop=end_group(t,m.end()-1);lab=re.match(r'\s*\\label\{([^}]+)\}',t[stop:])
  if lab:
   label=lab[1];guard=r'\ifcsname FullElevenLegacy'+label+r'\endcsname\else\label{'+label+r'}\expandafter\gdef\csname FullElevenLegacy'+label+r'\endcsname{1}\fi'
   replacements.append((m.start(),stop+lab.end(),t[m.start():stop-1]+guard+'}'))
 for a,b,new in reversed(replacements):t=t[:a]+new+t[b:]
 if name=='ch11-diagrams.tex':
  t=t.replace(r'\begin{center}\begin{minipage}{\linewidth}',r'\par\nobreak\smallskip\nobreak\noindent\begin{minipage}{\linewidth}').replace(r'\end{minipage}\end{center}',r'\end{minipage}\par\smallskip')
 changes[p]=(old,t)
print('*** Begin Patch')
for p,(old,new)in changes.items():
 if old==new:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(old.splitlines(),new.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
