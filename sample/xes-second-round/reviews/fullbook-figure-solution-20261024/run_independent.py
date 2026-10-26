"""Run the current chapter checks and retain compact closing regression evidence."""
from pathlib import Path
import subprocess,sys,json,concurrent.futures
R=Path(__file__).resolve().parent
def run(p):
 result=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
 (R/(p.stem+'-closing.log')).write_text(result.stdout+result.stderr)
 row={'script':p.name,'passed':result.returncode==0,'last_output':result.stdout.splitlines()[-1:]}
 print(p.name,'PASSED'if row['passed']else'FAILED',flush=True)
 return row
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(run,sorted(R.glob('check_ch*.py'))))
 (R/'closing-independent-checks.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 if not all(r['passed']for r in rows):sys.exit(1)
