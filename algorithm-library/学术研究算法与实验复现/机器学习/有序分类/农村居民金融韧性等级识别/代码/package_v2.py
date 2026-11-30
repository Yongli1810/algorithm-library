from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
# Preserve reference media, original frozen tracks and the first-version frozen track.
baseline=json.loads((ROOT/'work/template-original/manifest.json').read_text(encoding='utf8'))
preserved=[]
changed={'algorithm.json','create_video.py','visuals_v2.py','preview.py','requirements.txt'}
for name,value in baseline.items():
 if name.startswith('previews/') or name in changed:continue
 assert (ROOT/name).is_file(),f'Missing template asset {name}'
 assert digest(ROOT/name)==value,f'Template reference asset changed: {name}'
 preserved.append(name)
prior=ROOT/'work/previous-version-audio';prior_info=json.loads((prior/'frozen.json').read_text(encoding='utf8'))
for name,value in prior_info['sha256'].items():assert digest(prior/name)==value
info=json.loads((ROOT/'work/v2-production/audio/frozen.json').read_text(encoding='utf8'))
cfg=json.loads((ROOT/'algorithm.json').read_text(encoding='utf8'))
lines=[]
for i,(c,t) in enumerate(zip(cfg['chapters'],info['chapters']),1):
 seconds=int(t['start']);lines.append(f'{seconds//60:02}:{seconds%60:02}  {i:02}  {c["title"]}')
(ROOT/'outputs/chapters.txt').write_text('\n'.join(lines),encoding='utf8')
(ROOT/'work/v2-production/preservation.json').write_text(json.dumps({'template_reference_files_verified':preserved,'first_version_frozen_audio':'SHA256 PASS'},ensure_ascii=False,indent=2),encoding='utf8')
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and not any(s in p.parts for s in ['__pycache__','.venv','.git']) and p!=ROOT/'manifest.json')
manifest={p.relative_to(ROOT).as_posix():digest(p) for p in files}
(ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
archive=ROOT.parent/'交付包_农村居民金融韧性等级识别_V2图解版.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in [*files,ROOT/'manifest.json']:z.write(p,ROOT.name+'/'+p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,value in manifest.items():assert hashlib.sha256(z.read(ROOT.name+'/'+name)).hexdigest()==value
result={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':digest(archive),'manifest_files':len(manifest),'zip_and_hashes':'PASS','preserved_template_files':len(preserved)}
(ROOT.parent/'V2交付包_SHA256.txt').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False,indent=2))
