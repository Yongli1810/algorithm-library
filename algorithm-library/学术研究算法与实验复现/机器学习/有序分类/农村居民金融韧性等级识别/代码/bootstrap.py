from pathlib import Path
import shutil,imageio_ffmpeg,sys
root=Path(__file__).resolve().parent
p=root/'work/street-deps/imageio_ffmpeg/binaries';p.mkdir(parents=True,exist_ok=True)
ff=Path(imageio_ffmpeg.get_ffmpeg_exe());shutil.copy2(ff,p/ff.name)
for name in ('msyh.ttc','msyhbd.ttc'):
    if not Path('C:/Windows/Fonts',name).exists():raise SystemExit('Microsoft YaHei required: '+name)
print('Ready. Run: .venv/Scripts/python.exe reproduce.py')
