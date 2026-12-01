from pathlib import Path
import os,sys,json,csv,hashlib,time,datetime,shutil
R=Path(__file__).resolve().parents[1];O=R.parent;E13=O/'WeldStressAI_PlateHeldOutAI_PhaseR8E13';E14=O/'WeldStressAI_ContextRobustness_PhaseR8E14';E15=O/'WeldStressAI_InferenceMechanisms_PhaseR8E15';E16=O/'WeldStressAI_FinalResearch_PhaseR8E16';OBS=O/'WeldStressAI_ControlledObservation_20261130'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='2'
for k in ['TMP','TEMP','MPLCONFIGDIR']:os.environ[k]=str(R/'tmp')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
def rows(p):return list(csv.DictReader(Path(p).open(encoding='utf-8-sig')))
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def save(p,x):
 p=Path(p);assert p.resolve().is_relative_to(R.resolve());p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)),encoding='utf-8');tmp.replace(p)
def table(p,rr):
 rr=list(rr);p=Path(p);assert p.resolve().is_relative_to(R.resolve());p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]) if rr else ['status']);w.writeheader();w.writerows(rr)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def gate():
 import psutil
 x={'UTC':now(),'RAM_available_GiB':psutil.virtual_memory().available/2**30,'RSS_GiB':psutil.Process().memory_info().rss/2**30,'E_free_GiB':shutil.disk_usage('E:/').free/2**30}
 assert x['RAM_available_GiB']>=3,'RAM_RESERVE';assert x['E_free_GiB']>=20,'DISK_RESERVE';return x
def verify():
 for f in read(R/'EXECUTION_SEAL.json')['files']:assert sha(R/f['path'])==f['SHA256'],f['path']
def guard(train=None,infer=False):
 allowed=set(train or [])
 def hook(event,args):
  if event in ['subprocess.Popen','os.system']:raise PermissionError('CHILD_EXECUTION_FORBIDDEN')
  if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
   p=str(args[0]).replace('\\','/').lower();mode=args[1] if len(args)>1 else None;fl=args[2] if len(args)>2 and isinstance(args[2],int) else 0;writing=(isinstance(mode,str) and any(c in mode for c in 'wax+')) or bool(fl&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
   if writing and p.startswith('e:/welding/') and not p.startswith(str(R).replace('\\','/').lower()+'/'):raise PermissionError('HISTORY_READ_ONLY')
   if not writing and ('/targets/' in p or '/numerical_qualification/' in p):
    if infer or not any(p.endswith('/'+s.lower()+'.npz') for s in allowed):raise PermissionError('HELDOUT_TARGET_ACCESS_FORBIDDEN')
   if not writing and p.endswith(('.rst','.db')):raise PermissionError('NATIVE_RESULT_ACCESS_FORBIDDEN')
   if train is not None and not writing and p.endswith(('.pt','.pth')) and not p.startswith(str(R).replace('\\','/').lower()+'/'):raise PermissionError('PRETRAINED_INITIALIZATION_FORBIDDEN')
 sys.addaudithook(hook)
