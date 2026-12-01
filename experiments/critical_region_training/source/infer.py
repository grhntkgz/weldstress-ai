from common import *
import numpy as np,torch
from features import parts,support
from model_e3 import build
from inference_access import install_strict_inference_guard
def local_features(g,xy):
 x=g['xyz'];nb=g['neighbors'];normal=g['normal'].copy();normal[normal[:,2]<0]*=-1;f=np.zeros((len(x),19),dtype='f4');dist=np.sum((x[:,:2]-xy)**2,axis=1);near=np.flatnonzero(abs(dist-dist.min())<=1e-12);i=near[np.argmin(g['source_ids'][near])];anchor=np.r_[xy,x[i,2]]
 f[:,:3]=((x-anchor)/60).astype('f4');f[:,3:6]=normal;f[:,6:9]=(np.ptp(x[nb],axis=1)/60).astype('f4');f[:,9]=1;f[:,13]=(x[:,2]-x[nb,2].mean(1)).astype('f4');f[:,14]=np.linalg.norm(normal-normal[nb].mean(1),axis=1).astype('f4');f[:,15]=np.log1p(g['area']).astype('f4');f[:,16:18]=np.std(normal[nb,:2],axis=1).astype('f4');f[:,18]=(np.std(x[nb,2],axis=1)/60).astype('f4');return f
def main():
 verify();assert read(R/'TRAINING_COMPLETED.json')['fits']==20;assert read(R/'FEATURE_INPUT_INTEGRITY.json')['passed'];torch.set_num_threads(2);torch.use_deterministic_algorithms(True);guard(infer=True);install_strict_inference_guard();sr=rows(R/'SOURCE_REGISTRY.csv');folds=rows(R/'FROZEN_SPLITS.csv');registry=[];modelcache={};wrows=rows(OBS/'WINDOWS.csv')
 for s in sr:
  gate();sid=s['source_id'];core=support(sid);q=core['query_original_rows'];fold=next(r['fold'] for r in folds if r['source_id']==sid and r['role']=='heldout');shared=dict(np.load(OBS/'geometry'/sid/'QUERIES.npz'));anchor=read(E16/'07_feature_implementation'/sid/'ANCHORS.json')
  for rep,label in [('GLOBAL','N2-C'),('LOCAL','N3-C')]:
   for seed in [20261021,20261022]:
    key=(rep,fold,seed);rec=read(R/'training'/f'{rep}_{fold}_{seed}'/'COMPLETED.json');assert sha(rec['checkpoint'])==rec['SHA256']
    if key not in modelcache:
     ck=torch.load(rec['checkpoint'],map_location='cpu',weights_only=False);assert sid in ck['heldout_sources'];net=build('S1','cpu');net.load_state_dict(ck['state_dict']);net.eval();modelcache[key]=net
    net=modelcache[key]
    for cohort,condition in [('STANDARD','FULL'),('STANDARD','X50'),('STANDARD','X43'),('MATCHED43','LEFT'),('MATCHED43','HEIGHT_CENTER'),('MATCHED43','RIGHT')]:
     path=R/'predictions'/f'{label}_{seed}_{sid}_{cohort}_{condition}.npz';receipt=path.with_suffix('.json')
     if receipt.exists():r=read(receipt);assert sha(path)==r['SHA256'];registry.append(r);continue
     tq=q if cohort=='STANDARD' else shared['q'];ids=core['source_ids'] if cohort=='STANDARD' else shared['source_ids'];xyz=core['xyz'] if cohort=='STANDARD' else shared['xyz'];pred=np.empty(len(tq));seen=np.zeros(len(tq),dtype='i1')
     if cohort=='STANDARD':pp=parts(rep,sid,tq,condition)
     else:
      wr=next(r for r in wrows if r['source_id']==sid and r['window']==condition);assert sha(wr['path'])==wr['SHA256'];g=dict(np.load(wr['path']));mapped=np.searchsorted(g['source_ids'],ids);assert np.array_equal(g['source_ids'][mapped],ids);pp=[]
      for tile in np.unique(shared['tile_id']):
       loc=np.flatnonzero(shared['tile_id']==tile);v=g.copy()
       if rep=='LOCAL':v['features']=local_features(g,np.array(anchor['FULL_'+str(int(tile))]['XYZ_mm'][:2]))
       pp.append((loc,v,mapped[loc]))
     with torch.inference_mode():
      for loc,g,ix in pp:
       for j in range(0,len(loc),512):ll=loc[j:j+512];pred[ll]=net(g,ix[j:j+512]).numpy()*100;seen[ll]+=1
     assert np.isfinite(pred).all() and (seen==1).all();path.parent.mkdir(exist_ok=True);np.savez_compressed(path,source_ids=ids,xyz=xyz,pred_MPa=pred,query_original_rows=tq);r=dict(model=label,representation=rep,seed=seed,fold=fold,source_id=sid,plate=s['plate'],cohort=cohort,condition=condition,points=len(ids),path=str(path),SHA256=sha(path),checkpoint=rec['checkpoint'],checkpoint_SHA256=rec['SHA256']);save(receipt,r);registry.append(r)
    print('INFERRED',label,seed,sid,'fields',len(registry),flush=True)
 table(R/'PREDICTION_REGISTRY.csv',registry);assert len(registry)==312;save(R/'INFERENCE_COMPLETED.json',dict(UTC=now(),new_fields=len(registry),standard=156,matched43=156,stress_target_access=False,optimizer_steps=0));print('INFERENCE_COMPLETE',len(registry),flush=True)
if __name__=='__main__':main()
