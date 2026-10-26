from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parent;B=R.parents[1]
for script in ['build_h6.py','check_content.py','check_physics.py','audit_sources.py','check_pdf.py','package_sources.py','check_bundle.py']:
    subprocess.run([sys.executable,str(R/script)],cwd=B,check=True)
print('H6 final source, physics, PDF and portable ZIP checks completed.',flush=True)
