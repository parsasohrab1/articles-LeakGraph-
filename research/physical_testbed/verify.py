import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);m=json.loads(Path(__file__).with_name('manifest.json').read_text());count=0
for item in m['files']:
 p=root/item['filename']
 if not p.exists():continue
 with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
 if p.stat().st_size!=item['bytes'] or digest!=item['sha256']:raise SystemExit('checksum mismatch: '+p.name)
 print('verified',p.name);count+=1
if not count:raise SystemExit('no authorized source files found')
