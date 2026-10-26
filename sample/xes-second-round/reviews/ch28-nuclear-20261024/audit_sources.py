from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=B/'reviews/ch28-expanded-20261024/source_audit.json'
base=json.loads(old.read_text())
kept={n:h for n,h in base['source_tex_sha256'].items()if n!='ch28.tex'}
for n,h in kept.items():assert sha(B/'chapters'/n)==h,n
assert sha(W/base['primary']['path'])==base['primary']['sha256']
first=W/'sample/xes-original/restructured-complete/generated/chapters/ch32.tex'
atlas=next((W/'参考资料/物理学大题典').glob('物理学大题典 4*.pdf'))
record=dict(status='reviewed',source_tex_sha256={p.name:sha(p)for p in sorted((B/'chapters').glob('ch28*.tex'))},
 inherited_source_review=dict(path=str(old.relative_to(B)),sha256=sha(old),
    retention='原2页理论、7题全部小问、2组原图的八份模块原字节保留；只在入口追加28.9节。',
    unchanged_module_sha256=kept),
 plan=dict(path='planning/01_全书目录与编写任务.md',sha256=sha(B/'planning/01_全书目录与编写任务.md'),
    implemented_topic='28.5 核反应、衰变与计数；排入现稿第28.9节，保留既有节号和图题编号。',
    remaining_coverage_note='有28章审阅样章不等于151个规划专题全部验收。本次未另扩写规划28.2的完整康普顿散射专题，后续须单独对照。'),
 first_round=dict(path=str(first.relative_to(W)),sha256=sha(first),
    scope='核结合能、Q值、衰变方式、指数衰变及两级链；作为先修和符号对照。',
    teaching_increment='二轮重新由不变量、源项方程和概率模型展开，增加分支、精确阈能、有限计数窗、本底时间分配、死时间、有限核数及混合核素；不直接复印一轮例题。'),
 local_reference=dict(path=str(atlas.relative_to(W)),sha256=sha(atlas),
    viewed_physical_pages=[360,361,554,555],printed_pages=[331,332,525,526],
    decisions=[dict(candidate='10.1—10.2',decision='屏蔽散射和形状因子超出本节计数主题，未选用；此前Rutherford散射保留。'),
       dict(candidate='16.4—16.6',decision='核对探测涨落与泊松计数的区别；以有限N记录问题自编练28.31，明确二项到泊松的条件。'),
       dict(candidate='16.7',decision='对照有限数据和计数误差的区分；本节采用独立本底与最优测时自编例28.14，不照抄吸收片题。')],
    image_sha256={str(p.relative_to(R)):sha(p)for p in sorted((R/'source').glob('*.png'))}),
 external_primary_sources=[
    dict(url='https://ocw.mit.edu/courses/22-02-introduction-to-applied-nuclear-physics-spring-2012/8cd6e1d623eef63986356cb30c2a0387_MIT22_02S12_lec_ch3.pdf',
        use='衰变能量、反冲、衰变定律和分支概念交叉核对；本节公式另作独立推导。'),
    dict(url='https://ocw.mit.edu/courses/22-01-introduction-to-nuclear-engineering-and-ionizing-radiation-fall-2016/8744a97aa9529f1e7f2bab7b8e0c3cc9_MIT22_01F16_ProblemSet4.pdf',
        use='衰变链用产生与损失方程、测量须含统计不确定度的教学要求；不采用其原题数据或实验任务。'),
    dict(url='https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=917522',
        use='不可延长死时间的平均率关系和高率下输出不再服从泊松统计的限制。'),
    dict(url='https://web.mit.edu/22.02/www/classnotes/NucPhys-lect-1.pdf',
        use='核素记号和核质量/能量的单位；不采用历史核素数目等易变数据。')],
 newly_authored_questions=dict(examples=['e11','e12','e13','e14'],practices=['p25','p26','p27','p28','p29','p30','p31','p32'],
    originality='按本节教学目标自编的理想模型和数据；物理关系经独立核验，不冒充原二轮资料的原题。'),
 corrections_and_limits=['核质量、原子质量和电子结合能修正分开；beta通道按相应子核取质量差。',
    '阈值处末态在实验室系共同运动；放能反应不使用负运动学阈能。',
    '分支链母核消失率用总常数，子核源项才乘分支比。',
    '有限窗先积分，独立本底误差传播用方差相加。',
    '死时间修正先分别恢复两次总率，再减本底；不把修正输出自动当泊松样本。',
    '固定有限N严格为二项分布，Poisson是有条件近似。'],
 unresolved_findings=[])
(R/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Source audit passed: prior eight modules retained; planned nuclear topic mapped.')
