from pathlib import Path
import sys,os
from pipeline import preview,read_config
root=Path(__file__).resolve().parent
os.chdir(root)
preview(read_config(sys.argv[1] if len(sys.argv)>1 else 'algorithm.json'))
