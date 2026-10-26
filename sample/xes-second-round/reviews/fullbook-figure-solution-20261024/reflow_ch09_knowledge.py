"""Print a one-use patch moving explanatory paragraphs next to their derivations."""
from pathlib import Path
import difflib
B=Path(__file__).resolve().parent.parents[1];p=B/'chapters/ch09-ideal-gas.tex';old=p.read_text()
head=r'\subsection{粒子、路径和热量的三项核对}'
base,tail=old.split(head);parts=[x.strip()for x in tail.split('\n\n')if x.strip()];assert len(parts)==8
parts[0]=parts[0].replace('微观积分中的“比例”与“通量”要分开。','压强与粒子数通量的积分具有不同权重。')
parts[1]=parts[1].replace('小孔平均逸出能量也可检查到积分步骤。','小孔平均逸出能量可由速率矩直接算出。')
parts[2]=parts[2].replace('在混合题里，从分压求粒子数应先确认各气体是“各占初始一室”还是“已经共同占据一个体积”。','两种气体从分室到混合时，粒子数保持不变，占据的体积却改变了。')
parts[3]=parts[3].replace('判断路径热容的符号时，先计算 $\\Delta T$，再计算 $Q$。例如','路径热容的符号可以由能量分配解释：')
parts[5]=parts[5].replace('能量均分的计数也可以在双原子分子上核对。','双原子分子的热容变化来自实际参与储能的模式变化。')
insertions=[
 ('泻流条件要求',parts[0]+'\n\n'+parts[1]),
 (r'\subsection{常见过程与响应系数}',parts[2]),
 (r'\subsection{自由膨胀、恒外压变化和节流}',parts[3]),
 (r'\subsection{能量均分与热容的温度范围}',parts[4]),
 (r'\subsection{壁面碰撞、物态方程与小孔泻流}',parts[5]),
 (r'\subsection{多方过程与负的过程热容}',parts[6])]
for anchor,text in insertions:
 assert base.count(anchor)==1;base=base.replace(anchor,text+'\n\n'+anchor)
new=base.rstrip()+'\n\n'+parts[7]+'\n'
print('*** Begin Patch\n*** Update File: '+str(p))
for line in list(difflib.unified_diff(old.splitlines(),new.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
