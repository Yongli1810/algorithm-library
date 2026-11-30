from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text(encoding='utf8'))
bad=[]
for name,expected in manifest.items():
    p=root/name
    if not p.is_file():bad.append(name+' MISSING');continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    if h.hexdigest()!=expected:bad.append(name+' CHANGED')
if bad:raise SystemExit('\n'.join(bad))
print(f'PASS: {len(manifest)} files verified')
