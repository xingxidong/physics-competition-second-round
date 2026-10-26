from pathlib import Path
import subprocess,concurrent.futures,sys,json
R=Path(__file__).resolve().parent
def check(key):
 p=R/key/'check_physics.py';r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
 (R/key/'closing-physics.log').write_text(r.stdout+r.stderr)
 row={'chapter':key,'passed':r.returncode==0}
 print(key,'physics PASSED'if row['passed']else'physics FAILED',flush=True)
 return row
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(check,['26','27','28','H1','H2','H3','H4','H5','H6']))
 r=subprocess.run([sys.executable,str(R/'check_26_h6_added_math.py')],capture_output=True,text=True)
 (R/'26-h6-added-math-closing.log').write_text(r.stdout+r.stderr)
 rows.append({'chapter':'added','passed':r.returncode==0});print('added',r.returncode,flush=True)
 (R/'closing-26-h6-checks.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 if not all(x['passed']for x in rows):sys.exit(1)
