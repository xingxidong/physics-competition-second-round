from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=B/'reviews/ch28-nuclear-20261024/source_audit.json';old=json.loads(prior.read_text())
modules={p.name:sha(p)for p in (R/'previous/sample/xes-second-round/chapters').glob('ch28*.tex')if p.name!='ch28.tex'}
for n,h in modules.items():assert sha(B/'chapters'/n)==h,n
mapping=[
 dict(id='28.1',topic='黑体辐射与光子统计模型',files=['ch28-radiation.tex'],questions=['e01','p01','p02']),
 dict(id='28.2',topic='光电、康普顿与反冲',files=['ch28-radiation.tex','ch28-compton.tex'],questions=['e02','e03','e15','e16','e17','p03','p10','p33','p34','p35','p36','p37','p38']),
 dict(id='28.3',topic='原子能级、光谱与跃迁',files=['ch28-atom.tex'],questions=['e04','e05','p04','p05']),
 dict(id='28.4',topic='物质波与概率解释',files=['ch28-waves.tex'],questions=['e06','e07','e08','p06','p07','p09','p13']),
 dict(id='28.5',topic='核反应、衰变与计数',files=['ch28-nuclear.tex'],questions=['e11','e12','e13','e14']+['p'+str(n)for n in range(25,33)]),
 dict(id='28.6',topic='一维束缚态与量子模型边界',files=['ch28-waves.tex','ch28-semiclassical.tex'],questions=['e07','e08','e09','e10','p08','p11','p12','p16','p23','p24'])]
content=json.loads((R/'content_checks.json').read_text());ids={x['question']for x in content['coverage']}
for item in mapping:
    assert all((B/'chapters'/n).exists()for n in item['files'])
    assert set(item['questions'])<=ids,item
    item['status']='reviewed'
record=dict(status='reviewed',source_tex_sha256=content['source_tex_sha256'],
    inherited_source_review=dict(path=str(prior.relative_to(B)),sha256=sha(prior),unchanged_modules_sha256=modules,
        retained='保留原两页理论、7道原题全部小问及两组原图；12份既有模块字节未改。插入康普顿理论后图号顺延，图标签和题号保留，交叉引用重新编译。'),
    chapter_scope='按原规划第28章六个专题逐项完成；不把此结论扩大为全书151专题验收。',
    planned_coverage=mapping,
    first_round=dict(path=old['first_round']['path'],sha256=old['first_round']['sha256'],
        scope='ch32光子与康普顿推导和原子核部分先修对照；新增不同模型与反推检验，不复用其原例数字。'),
    local_reference=old['local_reference'],external_primary_sources=old['external_primary_sources']+[
      dict(url='https://ocw.mit.edu/courses/8-13-14-experimental-physics-i-ii-junior-lab-fall-2016-spring-2017/43652cf253d866830b472ac58a1e1df6_MIT8_13-14F16-S17exp1.pdf',
        use='自由电子康普顿能量、反冲与谱边界的物理图景；公式由质量壳和分量守恒独立推导。'),
      dict(url='https://arxiv.org/pdf/2405.00343',use='逆康普顿和反冲参数的条件交叉核对；精确迎面公式另由实验室系质量壳独立验证。'),
      dict(url='https://physics.nist.gov/cuu/pdf/all.pdf',use='普通与约化康普顿波长的定义；题目数值统一按题给常数计算。')],
    new_questions=dict(examples=['e15','e16','e17'],practices=['p33','p34','p35','p36','p37','p38'],status='independently_authored_and_checked'),
    physical_points_reviewed=['电子初静止及自由条件不能省略；能量差是动能而非电子总能量。',
      '普通波长含h，角波数含hbar，避免2pi错误。',
      '零角度无反冲时电子方向无定义，不能直接套除零的角度式。',
      '单次沉积边缘与全能峰区分，运动学不能确定角度计数概率。',
      '多次碰撞逐次应用关系；同一最终方向不代表零能量损失。',
      '逆康普顿4gamma2是有条件近似，不令电子末能量强行不变。'],
    unresolved_findings=[])
assert sha(W/record['first_round']['path'])==record['first_round']['sha256']
(R/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Chapter 28: all six planned topics mapped; twelve previous modules unchanged.')
