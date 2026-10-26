from pathlib import Path
import importlib.util,unittest,json
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
spec=importlib.util.spec_from_file_location('ch03',BOOK/'tests/test_ch03_physics.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(mod.StaticsRegressions))
result=dict(status='passed' if run.wasSuccessful() else 'failed',tests=run.testsRun,errors=len(run.errors),failures=len(run.failures),scope='当前构建几何、15杆桁架完整节点矩阵、圆锥完整三维接触几何与二/四阶势能、车的分支冲量和第二阶段牛顿方程、例题约束反力和稳定性、滚环动能、滑动ODE积分、三体允许区、三球杆系动能、原子耦合等。',limits=['这些回归不等于穷尽所有题目所有模型。','练3.3原模型诊断已补为两个明确问题，新数值结论另见revision_checks.json。','练3.6给出法向冲量非负的同时接触分支；其他几何的离地/再碰撞不提供同一滑停公式。','练3.7单位长度支持力只在明确的均匀导向理想化下给定。','练3.9绷紧模型要求v0^2>=2gR；松弛段不套用绷紧解。'])
(HERE/'ch03_regressions.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
assert run.wasSuccessful()
