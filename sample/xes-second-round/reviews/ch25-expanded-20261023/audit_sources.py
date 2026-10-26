from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
primary=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
theory=[
 ('131 光栅单元与阵列因子','ch25-grating.tex','grating,array','保留完整乘积；澄清因子分离不要求a远小于d'),
 ('131 主极大位置、高度、宽度','ch25-grating.tex','peak','高度保留单缝包络，宽度区分单侧与全宽并含cos因子'),
 ('131 球面波环带dS/r正比dr','ch25-zones.tex','spherical','由球面几何完整推导，保留倾斜因子缓变前提'),
 ('131 半波带、分组与微元叠加','ch25-zones.tex','zones,discrete,phasorcircle','同时保留分组、连续相量和衰减权重图，解释奇偶截断极限'),
 ('132 波带片半径及多实虚焦点','ch25-zones.tex','plate','保留半径公式与非唯一焦点，补充色散、有限共轭和效率'),
 ('132 基尔霍夫标量积分','ch25-integral.tex','prop','保留传播距离、面元与倾斜因子，注明近似边界模型'),
 ('132 倾斜因子内积与余弦形式','ch25-integral.tex','prop','使用两方向余弦；共同法线与传播一侧明确'),
 ('132 焦面夫琅和费二维积分','ch25-integral.tex','lens','补全共同单位模相位并说明何时可略'),
 ('132 矩孔强度','ch25-apertures.tex','rect','保留面积标度与两个sinc平方，并定义入射强度'),
 ('132 圆孔第一暗环半角','ch25-apertures.tex','airy,rayleigh','保留1.22lambda/D并推导贝塞尔零点，区分半径直径')]
questions=[
 dict(page=213,question=1,target='练25.20',label='r2ch25:pr:20',parts=['6m望远镜','500nm','1.42e11 AU','2.5e11/3.6e11太阳质量','照片间隔估计'],handling='数据完整保留；补充相对圆轨道、共动观察者、横向投影及瑞利位移判据；另问条件缺失为何无真实最短时间'),
 dict(page=213,question=3,target='练25.22',label='r2ch25:pr:22',parts=list('ABCDEF'),handling='六屏全部逐一重绘和解答；F左下象限只开放1/2至1的四分之一环，内外均遮光，不能漏掉外侧遮挡'),
 dict(page=214,question=4,target='练25.21',label='r2ch25:pr:21',parts=['2N格，每格宽a','各格内部常n','相邻n差alpha*a','厚度d、透镜F、焦面Y','完整强度函数','关于焦点对称条件'],handling='所有条件及原小问保留，补充忽略振幅差和N为正整数，证明delta属于pi整数倍的充要条件，另分析包络不作整体平移')]
figures=[
 dict(page=131,original='10.1(a)',target=['spherical'],meaning='球面环带面积、路程r及dr关系'),
 dict(page=131,original='10.1(b)',target=['zones'],meaning='源、波带和观察点的整条路径与半波差'),
 dict(page=132,original='10.2(a)',target=['discrete'],meaning='交替整带振幅及缓变权重收敛'),
 dict(page=132,original='10.2(b)',target=['discrete','phasorcircle'],meaning='微元连续相位轨迹；保留权重缓变及常权重近似之区别'),
 *[dict(page=213,original='题3屏'+x,target=['p22q','p22s'],meaning='原透光区与复振幅') for x in 'ABCDEF'],
 dict(page=214,original='题4装置',target=['p21q','p21s'],meaning='阶梯介质、正常入射、透镜和焦面变量')]
secondary=[
 dict(path='参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf',pages_inspected=[149,150,151,152,153,154],printed_pages=[140,141,142,143,144,145],usage='第2.71题半缝附加pi相位的模型用于例25.3；重新设定数值并自行积分、定位极大，不把副参考整题计入原章保留题'),
 dict(path='参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',actual_author='崔宏滨',pages_inspected=[303,304,305],printed_pages=[291,292,293],usage='9.7节空间相干性：用以复核非相干源相加强度以及光源角宽对条纹和光谱分辨的影响；未移植题目。文件名中的程书为项目目录命名，非本书作者归属')]
for x in secondary:x['sha256']=sha(W/x['path'])
one=W/'sample/xes-original/restructured-complete/generated/chapters/ch30.tex'
record=dict(status='reviewed',primary=dict(path=str(primary.relative_to(W)),sha256=sha(primary),theory_pages=[131,132],printed_theory_pages=[127,128],practice_pages=[213,214]),
 original_theory=theory,original_questions=3,original_question_mapping=questions,original_figures=figures,original_figure_groups=4,original_subfigures=11,
 exclusions=[dict(page=213,question=2,reason='偏振题已在第24章练24.24保留，本章不重复收录'),dict(page=215,question=5,reason='色散归第26章'),dict(page=215,question=6,reason='各向异性归第26章'),dict(page=216,question=7,reason='辐射压归第26章'),dict(page=133,reason='已进入下一章物理光学')],
 secondary=secondary,first_round_duplicate_review=dict(path=str(one.relative_to(W)),sha256=sha(one),examined='第30章衍射、孔径分辨、光栅和布拉格理论及所有origexamplebox题干',findings='基础单缝、圆孔、斜入射与相机采样存在知识重叠；本章A层作为必要诊断保留基础计算，B/C层增加完整积分、缺级与包络、频带采样推导、有限共轭、原题六屏及相位对称充要证明。没有仅换名称移植一轮原题。'),
 official_checks=[dict(url='https://ocw.mit.edu/courses/2-71-optics-spring-2014/da64653098bef719b4537bb2d149c95d_MIT2_71S14_lec14_notes.pdf',purpose='传播核、近远场和透镜二次相位抵消'),dict(url='https://dlmf.nist.gov/10.21',purpose='贝塞尔零点定义，数值由独立高精度计算求得'),dict(url='https://xdb.lbl.gov/Section4/Sec_4-4.html',purpose='波带片多级、成像关系及开闭型一级效率')],
 corrections=['原稿全息照相范围描述撤回；未将其写入学生章稿','光栅因子分离条件、高度包络与全宽因子澄清','半波带常权重无限序列须有收敛极限说明','星系题条件不足，保留数据并显式补充观测模型','F屏放大核对发现还遮挡左下象限外侧，题干、TikZ及解答全部按原图订正；I/I_free=1/16','相位光栅对称条件为delta属于pi整数倍，非仅2pi整数倍'],
 source_tex_sha256={p.name:sha(p) for p in sorted((B/'chapters').glob('ch25*.tex'))},assets_sha256={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch25').glob('*')) if p.is_file()},unresolved_findings=[])
(H/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Original coverage audited: 2 theory pages, all 3 original questions, all 11 subfigures in 4 groups; F outer quadrant preserved.')
