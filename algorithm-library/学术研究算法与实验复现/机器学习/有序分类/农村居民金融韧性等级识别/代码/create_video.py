from pathlib import Path
import runpy,os
root=Path(__file__).resolve().parent
os.chdir(root)
runpy.run_path(str(root/'pipeline.py'),run_name='__main__')
