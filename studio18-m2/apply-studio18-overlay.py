"""Create a NEW Windows package from the exact original archive and reviewed source package.
Never modifies the original ZIP. The resulting archive is not a signed installer or Windows-tested.
Usage: python apply-studio18-overlay.py original.zip source-patched.zip output.zip
"""
import hashlib,json,sys,zipfile,tempfile,subprocess
from pathlib import Path,PurePosixPath
ORIGINAL_SHA='51f01df452073681925640e3f24e13e6773621c7da3ec2ecba5e0ad152c1bbcf'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unpack(z,d,pattern=None):
 with zipfile.ZipFile(z) as f:
  for n in f.namelist():
   p=PurePosixPath(n)
   if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe ZIP path')
   if pattern and not n.startswith(pattern):continue
   if not n.endswith('/'):
    dest=d.joinpath(*p.parts);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(f.read(n))
if len(sys.argv)!=4:raise SystemExit(__doc__)
original,source,output=map(lambda x:Path(x).resolve(),sys.argv[1:])
assert sha(original)==ORIGINAL_SHA,'Not the verified Studio 18 original'
if output.exists():raise FileExistsError('Use a new output ZIP')
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);unpack(original,root);app=root/'Doi7-Studio/app';html=app/'Avalon-17.html'
 old=root/'original.html';old.write_bytes(html.read_bytes())
 unpack(source,root,'Doi7-Studio/app/')
 subprocess.run([sys.executable,'-X','utf8',str(app/'checks/rebuild_snapshot.py'),str(html),str(old)],check=True,cwd=app)  # C4: Windows defaults to cp1252 without UTF-8 mode
 meta=json.loads((app/'checks/production.json').read_text())
 meta.update(gameSHA256=sha(html),baseSHA256=sha(app/'checks/base.cjs'))
 (app/'checks/production.json').write_text(json.dumps(meta,indent=2)+'\n')
 full=root/'Doi7-Studio';inventory={str(p.relative_to(full)).replace('\\','/'):sha(p) for p in full.rglob('*') if p.is_file() and p!=app/'inventory.json'}
 (app/'inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n')
 with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
  for p in full.rglob('*'):
   if p.is_file():f.write(p,p.relative_to(root))
 print('New archive:',output.name,output.stat().st_size,sha(output),'files',len(inventory))
