"""Download public release assets, verify SHA256, and restore safely to a configured root."""
import argparse,json,urllib.request,urllib.error,time,zipfile,shutil
from pathlib import Path,PurePosixPath
from common import ROOT,rows,sha

def safe_target(root,name):
 part=PurePosixPath(name)
 if part.is_absolute() or '..' in part.parts or any(':' in p or '\\' in p for p in part.parts):raise ValueError('Unsafe ZIP member '+name)
 target=(root/Path(*part.parts)).resolve()
 if not target.is_relative_to(root.resolve()):raise ValueError('Archive traversal')
 return target

def main():
 p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,default=ROOT/'data/artifacts');p.add_argument('--downloads',type=Path,default=ROOT/'data/downloads');p.add_argument('--full',action='store_true',help='Also restore native FE and original historical workflow archives; may require tens of GB');p.add_argument('--verify-only',action='store_true');a=p.parse_args();index=json.loads((ROOT/'reproducibility/ASSET_INDEX.json').read_text());required={r['asset'] for r in rows(ROOT/'reproducibility/PREDICTION_INDEX.csv')}|{r['asset'] for r in rows(ROOT/'reproducibility/CHECKPOINT_INDEX.csv')}
 assets=index['new_assets']+[r for r in index['legacy_assets'] if a.full or r['name'] in required];a.downloads.mkdir(exist_ok=True,parents=True);a.data_root.mkdir(exist_ok=True,parents=True);receipt=[]
 for r in assets:
  dest=a.downloads/r['name']
  if dest.exists() and (dest.stat().st_size!=r['bytes'] or sha(dest)!=r['SHA256']):raise ValueError('Differing cached archive; preserve and inspect: '+str(dest))
  if not dest.exists():
   if a.verify_only:raise FileNotFoundError(dest)
   part=dest.with_suffix(dest.suffix+'.part')
   for attempt in range(3):
    try:
     req=urllib.request.Request(r['url'],headers={'User-Agent':'WeldStressAI-Reproduction/1.0'})
     with urllib.request.urlopen(req,timeout=90) as response,part.open('wb') as f:shutil.copyfileobj(response,f,4*1024**2)
     if part.stat().st_size!=r['bytes'] or sha(part)!=r['SHA256']:raise ValueError('Downloaded archive hash differs')
     part.replace(dest);break
    except Exception:
     if attempt==2:raise
     time.sleep(2*(attempt+1))
  if not a.verify_only:
   with zipfile.ZipFile(dest) as z:
    for m in z.infolist():
     target=safe_target(a.data_root,m.filename)
     if m.is_dir():target.mkdir(exist_ok=True,parents=True);continue
     if (m.external_attr>>16)&0o170000==0o120000:raise ValueError('Archive symlink rejected')
     if target.exists():
      import hashlib
      h=hashlib.sha256()
      with z.open(m) as f:
       for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
      if sha(target)!=h.hexdigest():raise ValueError('Refusing differing-file overwrite '+str(target))
      continue
     target.parent.mkdir(exist_ok=True,parents=True)
     with z.open(m) as src,target.open('xb') as dst:shutil.copyfileobj(src,dst,4*1024**2)
  receipt.append(dict(name=r['name'],bytes=r['bytes'],SHA256=r['SHA256'],status='VERIFIED'));print('Verified',r['name'],flush=True)
 (a.downloads/'DOWNLOAD_VERIFICATION.json').write_text(json.dumps(dict(status='PASS',assets=receipt,restored=not a.verify_only),indent=2))
if __name__=='__main__':main()
