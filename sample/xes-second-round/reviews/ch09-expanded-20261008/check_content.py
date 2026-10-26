from pathlib import Path
import re,json,hashlib
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
han=lambda t:len(re.findall('[\u4e00-\u9fff]',t))
cache=BOOK/'build/source-pages/winter_second_stage'
src={n:(cache/f'page-{n:03}.txt').read_text() for n in range(6,23)}
i=src[7].index('\n1.2 ”热力学第一定律\n')
modules=[]
for name,original,target in [
 ('热平衡及第零定律',src[6]+src[7][:i],'ch09-equilibrium.tex'),
 ('第一定律、内能、功、热量、耗散',src[7][i:]+''.join(src[n] for n in range(8,11)),'ch09-first-law.tex'),
 ('理想气体定义、物态方程、混合与过程',''.join(src[n] for n in range(11,19)),'ch09-ideal-gas.tex'),
 ('开放系统、大气、流管能量与欧拉方程',''.join(src[n] for n in range(19,23)),'ch09-open-system.tex')]:
 current=(BOOK/'chapters'/target).read_text();assert han(current)>=han(original)
 modules.append(dict(module=name,source_ocr_han=han(original),current_han=han(current),target='chapters/'+target,
   method='原扫描页逐页阅读；汉字数以既有OCR辅助统计（非原件精确字数），不以字数单独判定还原。新增装置章节、例题及训练均不计入对应模块字数。'))
rows=[
(6,'平衡态、定常态、微观涨落与宏观统计','临界点附近'),
(6,'热、力学、化学平衡及非均匀平衡','化学势'),
(6,'输运、理想气体平动温度和热接触','r2ch09:eq:temperature'),
(6,'历史热质说、第零定律及温度比较','热质说'),
(7,'温标与第二定律、统计解释','热力学温标'),
(7,'状态量与过程量、不同功正号约定','r2ch09:eq:firstlaw'),
(7,'准静态与非准静态、物态方程与路径','过程方程'),
(7,'可逆性与耗散的附加要求','准静态不自动'),
(8,'平动、转动、振动、键能及静能','振动模式'),
(8,'能量零点、有效自由度与量子冻结','能量零点'),
(8,'保守势能的两种记账、恒外压势及焓','H=U+pV'),
(9,'广义力坐标功表、图1.1有向面积','figHeatWork'),
(9,'非准静态体积功需实际边界压力','p_b'),
(9,'热传递的统计图像、传导对流辐射','有限热导'),
(9,'等温可逆传热的极限模型','理想模型令温差'),
(10,'图1.2搅拌与耗散、非弹性碰撞','figHeatStirrer'),
(10,'图1.3胞格、生物条纹及耗散结构','figHeatPatterns'),
(11,'理想气体体积与作用能近似、保留碰撞','仍保留短程碰撞'),
(11,'速率分布、间距及图1.4碰撞柱','figHeatCollision'),
(11,'相对速度sqrt2因子、自由程与碰撞时间','r2ch09:eq:meanfreepath'),
(12,'尺度条件、压强自由程与连续介质界限','克努森数'),
(12,'能量均分、有效能量自由度、摩尔与R','r2ch09:eq:gasinternal'),
(12,'图1.5立体角、方向概率与速度分布','figHeatAngles'),
(13,'强度广延量、壁面冲量完整积分','r2ch09:eq:pressure'),
(13,'内外压强概念与稀薄气体界限','内部任意小面'),
(13,'物态关系各形式、摩尔质量和密度','r2ch09:eq:state'),
(14,'小孔泻流、1/4因子、自由程孔径条件','r2ch09:eq:effusion'),
(14,'混合组分、摩尔分数、道尔顿分压','r2ch09:eq:mixture'),
(14,'平均摩尔质量及摩尔热容的权重','r2ch09:eq:mixturecv'),
(15,'图1.6四过程、等容等压等温热功','figHeatFourProcesses'),
(15,'压强系数、膨胀系数、压缩系数和模量','r2ch09:eq:response'),
(16,'可逆绝热三式、热容与gamma、响应导数','r2ch09:eq:adiabatic'),
(16,'多方过程完整指数范围、热容表与路径导数','r2ch09:eq:polytrope'),
(17,'图1.7自由膨胀虚线参照及零功','figHeatFreeExpansion'),
(17,'图1.8恒外载两态、活塞动能、平台极限','r2ch09:eq:constantload'),
(18,'图1.9节流、流率和流动功导出焓守恒','figHeatThrottle'),
(19,'气团与控制体、强度场、开放系统特点','r2ch09:eq:steadyenergy'),
(19,'图1.10大气、静力方程、温度递减率','r2ch09:eq:lapsepressure'),
(19,'干绝热递减与气团微扰稳定性','r2ch09:eq:drylapse'),
(20,'中性气柱交换的焓及重力势能证明','中性大气还可以'),
(20,'湿气凝结潜热、对流层与高层边界','湿空气'),
(20,'图1.11流管及可压缩总能量','figHeatFlowTube'),
(21,'停滞焓、停滞温度与停滞压强','停滞焓'),
(21,'图1.12截面积变化、四未知量三守恒关系','figHeatNozzle'),
(21,'欧拉方程、随体导数及定常质元加速度','随体'),
(22,'控制体全表面压力、管壁轴向作用','侧壁压力'),
(22,'面积-流速-压强-温度三微分及Ma边界','r2ch09:eq:areamach'),
]
files={p.name:p.read_text() for p in (BOOK/'chapters').glob('ch09*.tex')};combined='\n'.join(files.values())
objects=[]
for page,description,anchor in rows:
 hits=[dict(file='chapters/'+name,line=t[:t.index(anchor)].count('\n')+1) for name,t in files.items() if anchor in t]
 assert hits,(description,anchor)
 objects.append(dict(source_id='winter_second_stage',physical_page=page,printed_page=page-1,description=description,locations=hits,review='逐原扫描页目视核对；自动脚本仅核对文本落点'))
figures=[dict(original_figure=f'1.{n}',physical_page=p,target=f'r2ch09:fig:{n+1:03}',mode='TikZ矢量重绘，照片以机制或形态示意图重绘') for n,p in enumerate([9,10,10,11,13,15,17,17,18,19,20,21],1)]
counts={k:combined.count('\\begin{'+env+'}') for k,env in [('examples','examplebox'),('practices','practicebox'),('solutions','solution')]}
assert counts==dict(examples=8,practices=16,solutions=24)
labels=re.findall(r'\\label\{(r2ch09:[^}]+)\}',combined);assert len(labels)==len(set(labels))
assert '\\includegraphics' not in combined
assert not re.search('原题出处|改编说明|秋季|春季|寒假|学而思',combined)
secondary=[dict(book='物理学大题典 5 热学 热力学统计物理 第二版',problem=q,physical_pages=pp,printed_pages=[p-40 for p in pp],target=t,use=u) for q,pp,t,u in [
 ('1.24',[54,55],'r2ch09:ex:003','恒力突然压缩；补最终耗散位置与无干摩擦条件，独立复算'),
 ('1.27',[56,57],'r2ch09:ex:002','绝热双室单侧加热；补整体/子系统互检与隔板绝热边界'),
 ('1.25、1.35',[55,56,64,65],'r2ch09:ex:006 / r2ch09:pr:014','气体冲入绝热刚性罐；扩展为非空罐与两极限'),
 ('1.34',[63,64],'r2ch09:pr:008','真空侧压缩弹簧；题意取已核对的printed24完整装置，独立推导'),
 ('1.38',[67],'r2ch09:pr:015','小活塞气体弹性；补压力及热时间尺度、等温对比'),
 ('1.42',[69,70],'r2ch09:ex:008','黑体平行板辐射屏主题，独立核算两层屏与总热流'),
 ('1.43',[70],'r2ch09:pr:016','同心黑球辐射屏；明确形状因子、黑壳瞬时稳态、与平面屏比较'),
 ('1.23',[53,54],'r2ch09:pr:005','混合绝热压缩主题；改用公共温度下整体热容和gamma，纠正逐组分不同gamma引起不同温升的处理')]]
result=dict(status='passed',modules=modules,source_teaching_physical_pages=list(range(6,23)),source_printed_pages=list(range(5,22)),excluded_pages=[dict(physical_page=23,reason='原章末printed22空白页，无教学内容')],original_examples=0,original_practices=0,source_objects=objects,source_figures=figures,secondary_references=secondary,counts=counts,
 corrections=['准静态并非自动可逆','平衡可不均匀；宏观整体动能不计入温度','自由膨胀虚线不等于实际平衡路径','节流有进出口流动功，理想气体特例净抵消','碰撞时间与全部弛豫时间不等同，常压尺度取真实参数','均分仅适用于激发的经典二次项，热容可变用积分','混合气体共同温度使用整体gamma','压缩系数与体积模量互为倒数','一般环境中气团全程温度不必线性','高马赫数不自动破坏局部平衡，面积结论按亚/超声分支','耗散与耗散结构、光学泵浦不能等同'],
 style='按humanizer/humanizer-zh的中文技术讲义标准写作，保留定量推导；未做检测器测试，不声明AI检测百分比。',source_tex_sha256={n:hashlib.sha256(t.encode()).hexdigest() for n,t in files.items()})
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(modules);print(counts,'objects',len(objects),'original figure groups',len(figures))
