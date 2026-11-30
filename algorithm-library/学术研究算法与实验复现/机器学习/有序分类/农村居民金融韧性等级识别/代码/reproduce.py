from pathlib import Path
import os,sys,runpy
root=Path(__file__).resolve().parent;os.chdir(root)
(root/'outputs').mkdir(exist_ok=True)
runpy.run_path('work/street_female_teacher_video.py' if '--female' in sys.argv else 'work/street_aligned_video.py',run_name='__main__')
