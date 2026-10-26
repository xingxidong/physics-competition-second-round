"""Run only after the assistant has actually inspected the final page and figure atlases."""
from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
data=json.loads((H/'pdf_checks.json').read_text());artifacts={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for tag,x in data.items():
 assert not x['errors'] and sha(B/'build'/tag/'main.pdf')==x['pdf_sha256']
 artifacts[tag]=dict(pdf_sha256=x['pdf_sha256'],reviewed_page_range_inclusive=[1,x['pages']],reviewed_figure_range_inclusive=[1,x['figure_count']])
record=dict(status='reviewed',reviewer='assistant',method='逐页查看最终整页图集，逐图查看编号图集，放大核查水谱双轴与对数横轴、恢复力箭头、60度散射方向、平方热谱、球面边界与螺旋螺距。',artifacts=artifacts,
 corrected_findings=['恢复力箭头移离电子质量标签','水谱对数轴改用直接数值刻度','散射题图角度改成题设60度','例题单边谱改标S_Ex','有限频带题重画平方规律与积分面积','撤去驱动的解图改用机械振幅和机械能图例','球面边界增加r和ϑ辅助图','柯西图截距统一A-1','自然光极坐标图保持等比例','黑球M,R标签与说明错开'],unresolved_findings=[])
(H/'visual_review.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Final PDF visual inspection recorded:',sum(x['pages'] for x in data.values()),'pages,',sum(x['figure_count'] for x in data.values()),'figure appearances.')
