"""Write evidence of the completed manual review and the current delivery indexes."""
from pathlib import Path
import json, hashlib, math, re, shutil

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
WS = BOOK.parents[1]
OUT = WS / 'output/pdf/二轮/审阅样章'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
pdf = read(HERE/'pdf_checks.json')['artifacts']
before = read(HERE/'before.json')
titles = {c['number']: c['title'] for c in read(BOOK/'book.json')['chapters']}
rel = lambda p: p.relative_to(BOOK).as_posix()
snapshot = HERE/'previous/chapter_status.json'
if not snapshot.exists():
    shutil.copy2(BOOK/'chapter_status.json', snapshot)

# Only the current contact sheets and specifically viewed enlargements are bound.
# Old render files from prior pagination are not included.
details = {10:[37,46],11:[9],12:[17],13:[19],14:[],15:[46],16:[5,6,33],17:[],18:[19,21],19:[10,24]}
enlarged_figures = {11:[22],12:[4],16:[1]}
evidence = {}
chapters = {}
for n in range(10,20):
    render = HERE/f'ch{n}/render'
    tags = [f'chapter-{n}-sample',f'chapter-{n}-training-sample']
    files = []
    for tag in tags:
        files += [render/f'{tag}-contact-{i:02d}.jpg' for i in range(1, math.ceil(pdf[tag]['pages']/9)+1)]
    files += [render/f'figures-contact-{i:02d}.jpg' for i in range(1,math.ceil(pdf[tags[0]]['figures']/8)+1)]
    files += [render/f'chapter-{n}-sample-detail-{p:02d}.png' for p in details[n]]
    files += [render/f'figure-{p:02d}.png' for p in enlarged_figures.get(n,[])]
    evidence.update({rel(p):sha(p) for p in files})
    chapters[str(n)] = dict(status='passed',lecture_pages=pdf[tags[0]]['pages'],training_pages=pdf[tags[1]]['pages'],figures=pdf[tags[0]]['figures'],high_resolution_pages=details[n],high_resolution_figures=enlarged_figures.get(n,[]),unresolved_findings=[])
visual = dict(status='passed',reviewed_on='2026-10-13',method='两版全部页面图集目视检查；含详解版全部编号图的图示图集检查；关键公式和修改图放大检查。最后文字、分页调整引起变化的80页再次检查，第16章最终p_F标签调整另行复核。',total_pages=419,total_figures=276,artifact_sha256={k:v['pdf_sha256'] for k,v in pdf.items()},chapters=chapters,evidence_sha256=evidence,limits='整页与图示图集用于检查总体布局及图文关系，未宣称每一页均以高倍率逐字检查。高倍率复核范围单列；物理与文本检查另有记录。',unresolved_findings=[])
(HERE/'visual_review.json').write_text(json.dumps(visual,ensure_ascii=False,indent=2)+'\n')

def table(numbers):
    s='| 章节 | 含详解讲义 | 无解答训练册 | 例题 / 训练 / 详解 | 编号图 |\n|---|---|---|---:|---:|\n'
    for n in numbers:
        tags=[f'chapter-{n}-sample',f'chapter-{n}-training-sample']
        links=[f'[{pdf[tag]["pages"]}页]({WS/before[str(n)]["artifacts"][tag]["path"]})' for tag in tags]
        c=before[str(n)]['counts']
        s+=f'| 第{n}章 {titles[n]} | {links[0]} | {links[1]} | {c["examples"]} / {c["practices"]} / {c["solutions"]} | {c["figures"]} |\n'
    return s

report=f'[修订与检查记录]({HERE/"README.md"})'
index=OUT/'第10—19章修订交付清单.md'
index.write_text('# 第10—19章修订交付清单\n\n2026-10-13：最近十章已完成本轮内容、推导、语言与版面修订。每章提供含详解讲义和同源无解答训练册。\n\n'+table(range(10,20))+'\n合计20份PDF、419页；保留91道例题、193道训练题、284份详解及276幅编号图。719项既有复算与68项新增核验通过，全部页面和图示完成目视检查。\n\n已清除14处“记账、账本、账目”等表达，统一使用物理术语。补齐学习入口、训练顺序及必要的数学衔接，并修正物理条件、量纲和方向问题。\n\n'+report+'。修订前版本及检查证据保留在编审目录。\n\n当前为审阅样章，二轮全书尚未正式发布。\n')
(OUT/'第15—19章交付清单.md').write_text('# 第15—19章交付清单\n\n2026-10-13更新：本页已同步最近十章质量修订后的文件；完整范围见'+f'[第10—19章清单]({index})。\n\n'+table(range(15,20))+'\n合计10份PDF、196页，45例、92练、137份详解、117幅编号图。本轮重跑222项既有复算并新增44项核验。\n\n'+report+'。当前为审阅样章，二轮全书未正式发布。\n')

# Retain older dated review narratives as historical evidence; update the live table.
bookreadme=BOOK/'README.md';s=bookreadme.read_text()
heading='## 2026-10-13：第10—19章质量修订'
if heading not in s:
    pos=s.index('## ')
    s=s[:pos]+heading+'\n\n已完成最近十章的内容、推导、语言和图文复核，20份PDF共419页。787项复算及定点核验通过；清除14处不合适的比喻，并明确物理条件和符号。当前文件见[交付清单](../../output/pdf/二轮/审阅样章/第10—19章修订交付清单.md)，范围与证据见[本轮记录](reviews/ch10-19-quality-review-20261013/README.md)。下方较早记录保留当时版本信息。\n\n'+s[pos:]
for n in range(10,20):
    s=re.sub(r'^\| 第'+str(n)+r'章 [^|]+\|[^\n]+$',f'| 第{n}章 {titles[n]} | {pdf[f"chapter-{n}-sample"]["pages"]} | {pdf[f"chapter-{n}-training-sample"]["pages"]} | 审阅样章 |',s,flags=re.M)
s=s.replace('当前版本与指纹见[质量回修记录]','该次版本与指纹见[质量回修记录]')
bookreadme.write_text(s)

outreadme=OUT/'README.md';s=outreadme.read_text()
history=HERE/'previous/output-README.md'
if not history.exists():history.write_text(s)
# Replace the outdated 11–19 sections with one unambiguous current index.
oldstart=s.index('| 章节 | 讲义页数 | 编号图数 | 训练版页数 | 例题/训练 |')
oldend=s.index('## 第14章 静电场（2026-10-12）')
older=s[oldstart:oldend]
outreadme.write_text('# 二轮审阅样章\n\n最新修订：'+f'[第10—19章，20份PDF、419页]({index})。'+report+'。\n\n第1—19章已有审阅样章，各章当前页数见'+f'[工程进度]({BOOK/"README.md"})。第20—28章尚待编写，全书未正式发布。\n\n'+table(range(10,20))+'\n## 较早的第1—6章记录\n\n以下记录保留当时版本信息，当前进度以工程表为准。\n\n'+older)

rootreadme=WS/'README.md';s=rootreadme.read_text();h='## 二轮最近十章质量修订（2026-10-13）'
if h not in s:
    rootreadme.write_text(s+'\n'+h+'\n\n第10—19章已完成内容、推导、语言和版面修订，20份当前审阅PDF共419页，保留91例、193练、284解和276图。719项既有复算与68项新增核验通过，14处不合适的比喻已清除。文件见[十章交付清单](output/pdf/二轮/审阅样章/第10—19章修订交付清单.md)，依据见[本轮记录](sample/xes-second-round/reviews/ch10-19-quality-review-20261013/README.md)。较早记录保留其当时版本；全书仍未正式发布。\n')

p=BOOK/'planning/README.md';s=p.read_text();line='| [06_讲义语言规范.md](06_讲义语言规范.md) | 2026-10-13用户要求：使用直接、规范的物理术语，避免记账类比喻 |\n'
if '06_讲义语言规范.md' not in s:
    at=s.index('| [专题覆盖表.csv]');p.write_text(s[:at]+line+s[at:])

f=HERE/'findings.md';s=f.read_text().replace('（进行中）','（已完成）').replace('图示待最终PDF逐页复核。','两版页面与图示已完成最终PDF复核。')
s='\n'.join(line for line in s.splitlines() if not line.startswith('下一步：'))+'\n\n最终验收：787项复算与定点核验通过；20份PDF、419页、276幅图完成检查。清除14处不合适的比喻。当前版本、范围和证据见README.md及delivery_checks.json。\n'
f.write_text(s)
(HERE/'CURRENT.md').write_text('# 当前进度\n\n第10—19章本轮修订与验证已完成，20份PDF共419页，交付结果以delivery_checks.json为准。内容、数学、结构与视觉记录均绑定当前文件；详见README.md。\n\n此前源稿和PDF保存在previous/。全书仍为not_ready，本轮为审阅样章修订。\n')
print('Review evidence and indexes prepared.')
