"""Manual source-object mapping, bound to the exact editable manuscript."""
from pathlib import Path
import json,hashlib,re
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
primary=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
assert sha(primary)=='7d47436e2942ee0a77afb18a8ea9abf4fa3d6e22831466ce6b19935b0fd9251c'
theory=[
 [133,'复波矢、相位面与振幅面、真空正交条件及波导横向驻波','ch26-waves.tex','complex,guide','保留 k·k 而非共轭模；TE允许单个零指标，TM双正；补足边界条件'],
 [134,'波导截止、比尔—朗伯—布格定律、介质麦克斯韦方程','ch26-waves.tex','guide,cutoff,beer','保留四个平面波分量解释；消光区分散射与吸收；统一B和H的SI量纲'],
 [135,'有电导率的复介电常数、复折射率实虚部及非均匀波','ch26-waves.tex','complex','更正平方根二倍因子及量纲；限定两实向量平行时才直接以n和κ表模'],
 [136,'历史、电子常数、有效质量、回复力、阻尼与动态极化率','ch26-oscillator.tex','history,osc','保留历史与两人物信息；电子质量更正为10^-31kg；γ=mΓ，不混用量纲'],
 [137,'P=Np、介电响应、ωp、实虚部、近共振线型与参数测量','ch26-oscillator.tex','dispersion,linewidth','更正静态分母为ω0²；区分色散型实部、对称损耗峰及半高全宽/半宽'],
 [138,'水的多带光谱、不同极化机制、多振子求和与塞尔迈耶关系','ch26-oscillator.tex','water,mechanisms','保留双轴水谱和三个微观机制图；明确水图是定性重绘；修正频段绝对对应和取向弛豫的概念'],
 [139,'塞尔迈耶到柯西的开方展开；偶极辐射、电子自力与矩形外力','ch26-oscillator.tex,ch26-radiation.tex','cauchy,dipole,preacc','保留四阶项及逐段通解；以一般F0,T取代未标单位的±0.5脉冲'],
 [140,'失控、时间尺度、辐射能量全导数、ω³阻尼与周期辐射功率','ch26-radiation.tex','preacc,dipole','原T≪τ方向错误，改Tvar≫τ；并列无提前/无未来失控选择，增加降阶适用性'],
 [141,'经典电子半径、散射截面、三频区与任意驱动下的振子能量','ch26-radiation.tex,ch26-spectrum.tex','dipole,spectral','保留高能外推数量级与经典限制；修正实振动能量中相位分量的A²+B²'],
 [142,'频率叠加、帕塞瓦尔、各向同性谱密度、窄线积分、经典均分与紫外灾难','ch26-spectrum.tex','spectral','明确功率谱归一化，不把连续傅里叶幅直接当随机谱；修正RJ角频率幂次及系数']]
figures=[
 dict(source='11.1 矩形波导照片，物理133页',target='guide',information='保留矩形开口、长轴、宽a高b，改为可编辑透视结构图'),
 dict(source='11.2 爱因斯坦与洛伦兹照片，物理136页',target='history',information='保留左爱因斯坦右洛伦兹的身份关系，以人物示意和贡献文字表达，非照片复制'),
 dict(source='11.3 两幅复介电函数曲线，物理137页',target='dispersion,linewidth',information='实部、虚部、共振带和半高全宽均保留，函数计算数据可再生'),
 dict(source='11.4 水可见—红外双轴光谱，物理138页',target='water',information='保留可见窗口、约3/6微米及长波吸收、双纵轴和色散转折；手动坐标定性重绘，不作测量数据交付'),
 dict(source='11.5 频率响应与三个微观小图，物理138页',target='mechanisms',information='保留取向/离子/电子三个机制及阶梯实部和损耗示意，纠正频带解释'),
 dict(source='第7题黑球与平行光束，物理216页',target='p18q,p18s',information='保留全部质量半径强度信息，解图补偏轴材料点轨迹及螺距')]
questions=[dict(source='物理215页第5题',target='练26.16',preserved='ρ=8.93e-2，0.4至9微米，常数项1.36e-4，斜率1.06e-18m²，忽略分子振子；补充mH使问题自足',result='ω0=2.1351e16s^-1，有效e/m=1.2842e11C/kg，不强行改成自由电子值'),dict(source='物理215页第6题',target='练26.17',preserved='单色自然光、均匀无耗非磁性球、R远小于波长、n、S；补内场准静态条件',result='球面边界推导α，求角分布/总截面/功率/偏振度'),dict(source='物理216页第7题及原图',target='练26.18',preserved='均匀黑球M,R，圆偏振平行激光I,λ，无重力，经典近似及螺距',result='质心直线，偏轴材料点定螺距非匀速螺旋，h=8π²R²/(5λ)；给经典力矩推导及时间窗')]
secondary=[dict(path='参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf',reviewed_physical_pages=[147,148],use='题2.65的有耗介质传播式核对复波数和振幅衰减尺度；不迁入整道雷达题'),dict(path='参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',reviewed_physical_pages=[272,273,274,275],use='吸收薄层方程、柯西式、正常/反常色散及散射概念；不迁入重复基础题')]
for x in secondary:x['sha256']=sha(W/x['path'])
one=W/'sample/xes-original/restructured-complete/generated/chapters'
dedup=[]
for i in [10,26,27,30,32]:
 p=one/f'ch{i:02d}.tex'
 if p.exists():dedup.append(dict(path=str(p.relative_to(W)),sha256=sha(p),decision='保留本章原有独立推导，基础波动/偏振/热谱只用于衔接，训练采用新任务；不因一轮出现过而删理论'))
primary_web=[dict(title='UT Austin: Thomson and Rayleigh scattering',urls=['https://farside.ph.utexas.edu/teaching/jk1/lectures/node107.html','https://farside.ph.utexas.edu/teaching/jk1/lectures/node108.html'],checked='散射截面、低频四次方及自然光角分布'),dict(title='University of Rochester: Radiation reaction II',urls=['https://www.pas.rochester.edu/~dmw/phy218/Lectures/Lect_70b.pdf'],checked='失控与提前加速的数学缺陷及自场含义'),dict(title='UT Austin: Planck Radiation Law',urls=['https://farside.ph.utexas.edu/teaching/sm1/Thermalhtml/node103.html'],checked='角频率RJ谱为kBTω²/(π²c³)，不是原章ω³表达式')]
tex={p.name:sha(p) for p in sorted((B/'chapters').glob('ch26*.tex'))}
assets={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch26').glob('*')) if p.is_file()}
source_cjk=sum(len(re.findall('[\u4e00-\u9fff]',(H/'source'/f'spring-{i}.txt').read_text())) for i in range(133,143))
new_cjk=sum(len(re.findall('[\u4e00-\u9fff]',(B/'chapters'/f'ch26-{s}.tex').read_text())) for s in ['waves','oscillator','radiation','spectrum'])
assert new_cjk>=source_cjk
for row in theory:
 for name in row[2].split(','):assert (B/'chapters'/name).is_file()
record=dict(status='reviewed',primary=dict(path=str(primary.relative_to(W)),sha256=sha(primary),theory_pages=list(range(133,143)),printed_theory_pages=list(range(129,139)),practice_pages=[215,216]),
 original_theory=theory,original_figures=figures,original_figure_objects=6,original_questions=3,original_question_mapping=questions,secondary=secondary,first_round_deduplication=dedup,external_primary_sources=primary_web,
 source_cjk_ocr=source_cjk,new_theory_cjk=new_cjk,retention_note='长度仅作辅助预警；以逐页知识、推导、脚注和图义的显式映射判定保留。所有模型限制在学生正文中说明，出处只在内部审计。',source_tex_sha256=tex,assets_sha256=assets,unresolved_findings=[])
(H/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Source audit bound: 10 theory pages, 6 original figure objects, all 3 original problems; theory prose',new_cjk,'CJK vs OCR',source_cjk)
