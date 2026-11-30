from pathlib import Path
import os
from pipeline import preview,read_config
os.chdir(Path(__file__).resolve().parent)
preview(read_config('algorithm.json'))
