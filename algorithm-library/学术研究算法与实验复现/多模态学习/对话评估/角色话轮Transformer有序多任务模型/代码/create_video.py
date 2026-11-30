from pathlib import Path
import os,runpy
os.chdir(Path(__file__).resolve().parent)
runpy.run_path('pipeline.py',run_name='__main__')
