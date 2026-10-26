"""Record the assistant's completed visual inspection, never infer it from OCR."""
from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
data=json.loads((H/'pdf_checks.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
artifacts={}
for tag,pages,nf in [('chapter-25-sample',40,91),('chapter-25-training-sample',10,24)]:
    p=B/'build'/tag/'main.pdf';x=data[tag]
    assert x['pages']==pages and x['figure_count']==nf and not x['errors'] and sha(p)==x['pdf_sha256']
    artifacts[tag]=dict(pdf_sha256=sha(p),reviewed_page_range_inclusive=[1,pages],reviewed_figure_range_inclusive=[1,nf])
record=dict(status='reviewed',reviewer='assistant',method='逐页查看最终整页图集，逐图查看编号图集；放大核查相量、双缝、谱线分辨、泊松圆盘、孔径平移与六屏F边界。',
    artifacts=artifacts,corrected_findings=['连续相量文字移开实轴','逐带螺旋终点说明移开曲线','分辨例题绘出两谱线峰距','双缝题改为精确两缝','圆孔第一暗环与箭头一致','平面波照明不画成有限点源','阶梯相位题焦面坐标统一Y','布拉格d尺寸箭头不标光程方程','孔径位移的解图标焦面q相位','不透明盘用以原点为中心的单位相量圆','六屏F保留外侧遮挡','避免理论末检查框单独占页'],unresolved_findings=[])
(H/'visual_review.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Visual review recorded for 50 final pages and 115 numbered figure appearances.')
