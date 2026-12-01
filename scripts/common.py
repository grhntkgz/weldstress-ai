"""Portable saved-artifact access; no solver, training, or inference side effects."""
from pathlib import Path
from functools import lru_cache
import os,csv,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def rows(path):
 with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write_csv(path,data):
 data=list(data);path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]) if data else ['empty']);w.writeheader();w.writerows(data)
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def resolve(rel,data_root,historical_root=None):
 historical_root=historical_root or os.environ.get('WELDSTRESS_HISTORICAL_ROOT')
 rel=Path(rel)
 if rel.is_absolute() or '..' in rel.parts or ':' in str(rel):raise ValueError('Artifact path must be relative')
 p=Path(data_root)/rel
 if p.exists():return p
 if historical_root and rel.parts and rel.parts[0]=='outputs':
  p=Path(historical_root).joinpath(*rel.parts[1:])
  if p.exists():return p
 raise FileNotFoundError(str(p)+'; run scripts/download_artifacts.py')
def quantile(v,w,q):
 k=np.argsort(v,kind='stable');return float(np.interp(q,np.cumsum(w[k])/w.sum(),v[k]))
def compare_metric(p,y,w,q99):
 error=p-y;hy=y>=quantile(y,w,.95);hp=p>=quantile(p,w,.95);r=y>=q99;s=p>=q99;ra=float(w[r].sum())
 return dict(L2=float(np.sqrt(np.sum(w*error**2)/np.sum(w*y**2))),MAE_MPa=float(np.sum(w*abs(error))/w.sum()),High95_IoU=float(w[hy&hp].sum()/w[hy|hp].sum()),Q99_missed_fraction=float(w[r&~s].sum()/ra) if ra else np.nan,Q99_FP_ref_ratio=float(w[~r&s].sum()/ra) if ra else np.nan)
@lru_cache(maxsize=13)
def evaluation(sid,data_root):
 with np.load(Path(data_root)/'evaluation'/(sid+'.npz'),allow_pickle=False) as z:return {k:z[k] for k in z.files}
def field(rec,data_root,historical_root=None):
 path=resolve(rec['path'],data_root,historical_root)
 if sha(path)!=rec['SHA256']:raise ValueError('SHA256 differs: '+rec['path'])
 g=evaluation(rec['source_id'],str(data_root))
 with np.load(path,allow_pickle=False) as a:
  ids=a['source_ids'];idx=np.searchsorted(g['source_ids'],ids)
  if not np.array_equal(g['source_ids'][idx],ids) or not np.array_equal(a['xyz'],g['xyz'][idx]):raise ValueError('Original point correspondence differs')
  keep=g['core'][idx]&g['common'][idx];idx=idx[keep];p=a['pred_MPa'][keep]
 if not np.isfinite(p).all():raise ValueError('Nonfinite saved predictions')
 core=g['core']&g['common'];q99=quantile(g['M2'][core],g['area'][core],.99)
 return p,g['M2'][idx],g['area'][idx],g['xyz'][idx],q99,idx
