from pathlib import Path
import subprocess,imageio_ffmpeg
root=Path(__file__).resolve().parent
ff=Path(imageio_ffmpeg.get_ffmpeg_exe())
if not ff.is_file():raise SystemExit('FFmpeg binary is missing')
subprocess.run([str(ff),'-version'],check=True,stdout=subprocess.DEVNULL)
for name in ('msyh.ttc','msyhbd.ttc'):
    if not Path('C:/Windows/Fonts',name).exists():raise SystemExit('Microsoft YaHei required: '+name)
print('Ready. Run: .venv/Scripts/python.exe create_video.py')
