from pathlib import Path
import os,sys,json,csv,hashlib,time,shutil,datetime,argparse
R=Path(__file__).resolve().parents[1];O=R.parent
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
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)),encoding='utf-8')
def table(p,x):
 x=list(x);p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(x[0]) if x else ['status']);w.writeheader();w.writerows(x)
def gate():
 import psutil
 assert psutil.virtual_memory().available>3*1024**3,'RAM reserve below3GiB'
 assert shutil.disk_usage('E:/').free>20*1024**3
def registries():
 sr=rows(O/'WeldStressAI_ManuscriptRobustness_R2_1/R2_1_SOURCE_REGISTRY.csv')
 pr=rows(O/'WeldStressAI_FinalResearch_PhaseR8E16/MODEL_PREDICTION_REGISTRY.csv')
 return sr,pr
def prepare():
 import numpy as np
 from geometry_e13 import single_geometry
 assert not (R/'PROTOCOL.json').exists(),'Preserve sealed protocol'
 protocol={'sealed_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PROSPECTIVELY_FIXED_EXTENSION_OF_HISTORICALLY_EXPOSED_BENCHMARK_NOT_NEW_BLIND_VALIDATION','width_mm':43,'placement':['LEFT','HEIGHT_CENTER','RIGHT'],'no_boundary_clipping':True,'shared_queries':'Original valid core intersected with all three windows with >3mm X margin; original tile assignments and T0 unchanged','models':['N1','N2','N3'],'seeds':[20261021,20261022],'checkpoints':'existing finalepoch80 LOPO; no selection, retraining or adaptation','descriptor_control':'N1/N2 ABC columns[0,1,2,6,7,8,18,16,17] replaced with FULL features at identical visible vertices; same context IDs; privileged diagnostic only','thresholds':['FE_CORE_Q95','FE_CORE_Q99',100,125,150,200],'high95_definition':'Original area-weighted np.interp quantile over whole original core, >= threshold, never rethreshold subset','aggregation':'Source within plate, equal five plates, seeds scored separately then averaged; no pointwise significance','hypotheses':'Paired position/support sensitivity at fixed width and queries; contribution of ABC supplied descriptors; misses at common absolute numerical thresholds','no_new_FE':True,'no_training':True,'geometry_label':'Retrospective 0.5mm HEIGHT relief proxy, not validated physical toe','triplet_gate':'For FULL-Y contiguous windows containing all HEIGHT requires W>=HEIGHT X span; excluding all HEIGHT requires W<=larger outer parent gap. If span>gap, a common-width all/none experiment is infeasible inside measured scan.'}
 save(R/'PROTOCOL.json',protocol)
 sr,pr=registries();table(R/'SOURCE_REGISTRY.csv',sr)
 cp={}
 for p in pr:
  if p['model'] in ['N1','N2','N3'] and p['condition']=='FULL':
   key=(p['model'],p['fold'],p['seed']);cp[key]={'model':key[0],'fold':key[1],'seed':key[2],'path':p['checkpoint'],'SHA256':p['checkpoint_SHA256']}
 for p in cp.values():assert sha(p['path'])==p['SHA256'];p['verified']=True
 table(R/'CHECKPOINTS.csv',cp.values());feas=[];windows=[];inputs=[]
 for r in sr:
  gate();sid=r['source_id'];g=dict(np.load(r['geometry_path']));s=dict(np.load(r['E15_core_path']));x=g['xyz'];datum=readstr=json.loads(r['datum_json']);n=np.array(datum['plane_normal']);rel=(x-np.array([datum['origin_X_mm'],datum['origin_Y_mm'],datum['intercept_Z_mm']]))@n;h=rel>=.5
  # Independent check of the previously fixed geometry proxy, not stress-derived selection.
  assert np.array_equal(h,s['region']==1) if len(s['region'])==len(x) else True
  xmin,xmax=x[:,0].min(),x[:,0].max();hl,hr=x[h,0].min(),x[h,0].max();span=hr-hl;gap=max(hl-xmin,xmax-hr)
  starts=[xmin,float(np.clip((hl+hr)/2-21.5,xmin,xmax-43)),xmax-43]
  grid=np.unique(x[:,0]);assert len(grid)==1201 and np.max(abs(np.diff(grid)-.05))<2e-5
  first=[0,int(np.clip(np.argmin(abs(grid-starts[1])),0,len(grid)-861)),len(grid)-861]
  starts=[float(grid[i]) for i in first];ends=[float(grid[i+860]) for i in first]
  assert all(abs(b-a-43)<2e-5 for a,b in zip(starts,ends))
  q=s['query_original_rows'];common=(x[q,0]>max(starts)+3+1e-7)&(x[q,0]<min(ends)-3-1e-7);q=q[common];assert len(q)>1000
  folder=R/'geometry'/sid;folder.mkdir(exist_ok=True,parents=True)
  np.savez_compressed(folder/'QUERIES.npz',q=q,source_ids=g['source_ids'][q],xyz=x[q],area=g['area'][q],tile_id=s['tile_id'][common])
  yy=np.unique(x[:,1]);left=np.array([x[h&(x[:,1]==y),0].min() if np.any(h&(x[:,1]==y)) else np.nan for y in yy]);right=np.array([x[h&(x[:,1]==y),0].max() if np.any(h&(x[:,1]==y)) else np.nan for y in yy]);good=np.isfinite(left)&np.isfinite(right)
  feas.append(dict(source_id=sid,plate=r['plate'],HEIGHT_X_span_mm=span,largest_HEIGHT_free_outer_gap_mm=gap,common_width_complete_and_none_feasible=bool(span<=gap),shared_query_points=len(q),shared_query_area_mm2=float(g['area'][q].sum()),historically_exposed=True))
  for name,lo,hi in zip(['LEFT','HEIGHT_CENTER','RIGHT'],starts,ends):
   visible=(x[:,0]>=lo)&(x[:,0]<=hi);idx=np.flatnonzero(visible);assert len(np.unique(x[idx,0]))==861;inv=np.full(len(x),-1,dtype='i8');inv[idx]=np.arange(len(idx));tri=inv[g['triangles'][visible[g['triangles']].all(1)]];v=single_geometry(x[idx],tri,g['source_ids'][idx]);path=folder/(name+'.npz');np.savez(path,**v)
   leftf=float(np.mean((left[good]>=lo)&(left[good]<=hi)));rightf=float(np.mean((right[good]>=lo)&(right[good]<=hi)))
   windows.append(dict(source_id=sid,plate=r['plate'],window=name,nominal_width_mm=43,actual_width_mm=float(np.ptp(v['xyz'][:,0])),X_min_mm=float(lo),X_max_mm=float(hi),shared_queries=len(q),minimum_query_X_margin_mm=float(np.minimum(x[q,0]-v['xyz'][:,0].min(),v['xyz'][:,0].max()-x[q,0]).min()),HEIGHT_visible_area_fraction=float(g['area'][h&visible].sum()/g['area'][h].sum()),left_proxy_row_coverage=leftf,right_proxy_row_coverage=rightf,visible_points=len(idx),context_points=len(v['context']),context_unique=len(np.unique(v['context'])),path=str(path),SHA256=sha(path)))
  for name in ['geometry_path','E15_core_path']:inputs.append(dict(source_id=sid,role=name,path=r[name],SHA256=sha(r[name])))
  print('PREPARED',sid,len(q),'triplet_feasible',span<=gap,flush=True)
 table(R/'WINDOWS.csv',windows);table(R/'GEOMETRIC_FEASIBILITY.csv',feas);table(R/'GEOMETRY_INPUT_HASHES.csv',inputs)
 save(R/'PREPARED.json',dict(sources=len(sr),windows=len(windows),checkpoints=len(cp),protocol_SHA256=sha(R/'PROTOCOL.json'),window_registry_SHA256=sha(R/'WINDOWS.csv')))
def observable(g,xy):
 import numpy as np
 x=g['xyz'];nb=g['neighbors'];normal=g['normal'].copy();normal[normal[:,2]<0]*=-1
 f=np.zeros((len(x),19),dtype='f4');dist=np.sum((x[:,:2]-xy)**2,axis=1);near=np.flatnonzero(abs(dist-dist.min())<=1e-12);i=near[np.argmin(g['source_ids'][near])];anchor=np.r_[xy,x[i,2]]
 f[:,:3]=((x-anchor)/60).astype('f4');f[:,3:6]=normal;f[:,6:9]=(np.ptp(x[nb],axis=1)/60).astype('f4');f[:,9]=1;f[:,13]=(x[:,2]-x[nb,2].mean(1)).astype('f4');f[:,14]=np.linalg.norm(normal-normal[nb].mean(1),axis=1).astype('f4');f[:,15]=np.log1p(g['area']).astype('f4');f[:,16:18]=np.std(normal[nb,:2],axis=1).astype('f4');f[:,18]=(np.std(x[nb,2],axis=1)/60).astype('f4');return f
def infer():
 import numpy as np,torch
 from model_e3 import build
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True);seal=read(R/'PREPARED.json');assert sha(R/'PROTOCOL.json')==seal['protocol_SHA256'] and sha(R/'WINDOWS.csv')==seal['window_registry_SHA256']
 # Target access is prohibited in this process; scoring is a separate stage.
 def audit(event,args):
  if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
   name=str(args[0]).replace('\\','/').lower()
   if '/targets/' in name or '/numerical_qualification/' in name or name.endswith(('.rst','.db')):raise PermissionError('INFERENCE_TARGET_ACCESS_DENIED')
 sys.addaudithook(audit);sr,pr=registries();cp=rows(R/'CHECKPOINTS.csv');nets={};replay=[];out=[]
 for r in sr:
  gate();sid=r['source_id'];full=dict(np.load(r['geometry_path']));qq=dict(np.load(R/'geometry'/sid/'QUERIES.npz'));q=qq['q'];anchors=read(O/'WeldStressAI_FinalResearch_PhaseR8E16/07_feature_implementation'/sid/'ANCHORS.json');fold=next(x['fold'] for x in pr if x['source_id']==sid and x['model']=='N1');start=time.monotonic()
  for name in ['LEFT','HEIGHT_CENTER','RIGHT']:
   w=next(x for x in rows(R/'WINDOWS.csv') if x['source_id']==sid and x['window']==name);assert sha(w['path'])==w['SHA256'];g=dict(np.load(w['path']));mapped=np.searchsorted(g['source_ids'],qq['source_ids']);assert np.array_equal(g['source_ids'][mapped],qq['source_ids']);fullidx=np.searchsorted(full['source_ids'],g['source_ids']);baselinefeatures=g['features'].copy()
   for model in ['N1','N2','N3']:
    for seed in [20261021,20261022]:
     key=(model,fold,str(seed));rec=next(c for c in cp if (c['model'],c['fold'],c['seed'])==key);assert sha(rec['path'])==rec['SHA256']
     if key not in nets:
      ck=torch.load(rec['path'],map_location='cpu',weights_only=False);net=build('S1','cpu');net.load_state_dict(ck['state_dict']);net.eval();assert sid in ck['heldout_sources'];nets[key]=net
     net=nets[key]
     for policy in (['NATIVE','ORACLE_ABC'] if model!='N3' else ['NATIVE']):
      tag=f'{model}_{seed}_{sid}_{name}_{policy}';path=R/'predictions'/(tag+'.npz');receipt=path.with_suffix('.json')
      if receipt.exists():rr=read(receipt);assert sha(path)==rr['SHA256'];out.append(rr);continue
      pred=np.empty(len(q));g['features']=baselinefeatures.copy()
      if policy=='ORACLE_ABC':cols=[0,1,2,6,7,8,18,16,17];g['features'][:,cols]=full['features'][fullidx][:,cols]
      with torch.inference_mode():
       for tile in np.unique(qq['tile_id']):
        loc=np.flatnonzero(qq['tile_id']==tile)
        if model=='N3':g['features']=observable(g,np.array(anchors['FULL_'+str(int(tile))]['XYZ_mm'][:2]))
        for j in range(0,len(loc),512):ll=loc[j:j+512];pred[ll]=net(g,mapped[ll]).numpy()*100
      assert np.isfinite(pred).all();path.parent.mkdir(exist_ok=True);np.savez_compressed(path,pred_MPa=pred,source_ids=qq['source_ids'],xyz=qq['xyz'],q=q)
      rr=dict(model=model,fold=fold,seed=seed,source_id=sid,plate=r['plate'],window=name,policy=policy,path=str(path),SHA256=sha(path),checkpoint=rec['path'],checkpoint_SHA256=rec['SHA256'],query_points=len(q));save(receipt,rr);out.append(rr)
   print('INFERRED',sid,name,'fields',len(out),'seconds',round(time.monotonic()-start,1),flush=True)
  # Frozen FULL replay on256 scattered queries: software check, not an extra validation sample.
  loc=np.unique(np.linspace(0,len(q)-1,256).astype(int))
  for model in ['N1','N2','N3']:
   for seed in [20261021,20261022]:
    old=next(x for x in pr if x['model']==model and x['source_id']==sid and x['seed']==str(seed) and x['condition']=='FULL');assert sha(old['path'])==old['SHA256'];stored=np.load(old['path']);ix=np.searchsorted(stored['source_ids'],qq['source_ids']);assert np.array_equal(stored['source_ids'][ix],qq['source_ids']);expected=stored['pred_MPa'][ix];actual=np.empty(len(loc));g=full.copy();net=nets[(model,fold,str(seed))]
    with torch.inference_mode():
     for tile in np.unique(qq['tile_id'][loc]):
      li=np.flatnonzero(qq['tile_id'][loc]==tile);g['features']=observable(g,np.array(anchors['FULL_'+str(int(tile))]['XYZ_mm'][:2])) if model=='N3' else full['features'];actual[li]=net(g,q[loc[li]]).numpy()*100
    err=float(np.max(abs(actual-expected[loc])));assert err<1e-4,(model,sid,seed,err);replay.append(dict(source_id=sid,model=model,seed=seed,maximum_difference_MPa=err,passed=True))
    path=R/'predictions'/f'{model}_{seed}_{sid}_FULL_REUSED.npz';np.savez_compressed(path,pred_MPa=expected,source_ids=qq['source_ids'],xyz=qq['xyz'],q=q);out.append(dict(model=model,fold=fold,seed=seed,source_id=sid,plate=r['plate'],window='FULL',policy='REUSED',path=str(path),SHA256=sha(path),checkpoint=old['checkpoint'],checkpoint_SHA256=old['checkpoint_SHA256'],query_points=len(q)))
 table(R/'PREDICTIONS.csv',out);table(R/'FULL_REPLAY.csv',replay);save(R/'INFERENCE_COMPLETED.json',dict(fields=len(out),new_fields=sum(x['window']!='FULL' for x in out),reused_fields=sum(x['window']=='FULL' for x in out),replay_checks=len(replay),optimizer_steps=0,target_access=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','infer']);a=p.parse_args()
 if a.stage=='prepare':prepare()
 else:infer()
