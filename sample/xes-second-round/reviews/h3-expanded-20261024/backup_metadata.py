from pathlib import Path
import shutil
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
prev=R/'previous';prev.mkdir(exist_ok=True)
for src,name in [(W/'README.md','root-README.md'),(B/'README.md','project-README.md'),(W/'output/pdf/二轮/审阅样章/README.md','output-README.md'),(B/'chapter_status.json','chapter_status.json')]:
 dst=prev/name
 assert not dst.exists(),'refuse to replace baseline'
 shutil.copy2(src,dst)
print('Scoped documentation and status baselines saved.')

