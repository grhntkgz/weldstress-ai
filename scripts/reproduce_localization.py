"""Independently reproduce retained matched-area and common-threshold localization controls."""
import argparse,json
import pandas as pd,numpy as np
from common import *
from localization_contract import budget,localization

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-root',type=Path,default=ROOT/'data/artifacts');ap.add_argument('--historical-root',type=Path);ap.add_argument('--output-dir',type=Path,default=ROOT/'results/reproduced');a=ap.parse_args();a.output_dir.mkdir(exist_ok=True,parents=True);ranks=[];commons=[];geo=[];cache={}
 reg=[r for r in rows(ROOT/'reproducibility/PREDICTION_INDEX.csv') if r['experiment']=='canonical']
 for i,r in enumerate(reg):
  p,y,w,x,_,idx=field(r,a.data_root,a.historical_root);g=evaluation(r['source_id'],str(a.data_root));ids=g['source_ids'][idx];key=r['source_id'];meta={k:r[k] for k in ['model','source_id','plate','seed','condition']}
  if key not in cache:
   z=np.load(a.data_root/'geometry_controls'/(key+'.npz'),allow_pickle=False);assert np.array_equal(z['source_ids'],g['source_ids']);cache[key]=(z['score'][idx],g['region'][idx]);score,labels=cache[key]
   for frac in [.01,.05,.1]:
    ref,_=budget(y,w,ids,frac);pred,_=budget(score,w,ids,frac)
    for model,mask in [('G0_EXISTING_COLLAR_MASK',labels==2),('G1_GEOMETRY_TRANSITION_RANKING',pred)]:geo.append(dict(source_id=key,plate=key[0],model=model,condition='FULL',seed='GEOMETRY',budget=frac,scheme='RANK_BUDGET_REFERENCE',**localization(ref,mask,w,x)))
  for frac in [.01,.05,.1]:
   ref,_=budget(y,w,ids,frac);pred,_=budget(p,w,ids,frac);ranks.append(dict(**meta,budget=frac,scheme='RANK_BUDGET',**localization(ref,pred,w,x)));threshold=quantile(y,w,1-frac);commons.append(dict(**meta,budget=frac,scheme='REFERENCE_THRESHOLD_DIAGNOSTIC_ONLY',**localization(y>=threshold,p>=threshold,w,x)))
  ranks.append(dict(**meta,budget=.05,scheme='HISTORICAL_HIGH95',**localization(y>=quantile(y,w,.95),p>=quantile(p,w,.95),w,x)))
  if (i+1)%50==0:print('Localization fields',i+1,'/',len(reg),flush=True)
 write_csv(a.output_dir/'RECOMPUTED_RANK_LOCALIZATION.csv',ranks);write_csv(a.output_dir/'RECOMPUTED_COMMON_LOCALIZATION.csv',commons);write_csv(a.output_dir/'RECOMPUTED_GEOMETRY_LOCALIZATION.csv',geo);checks=[]
 for fname,actual in [('THRESHOLD_ROBUSTNESS_SOURCE.csv',ranks),('REFERENCE_THRESHOLD_DIAGNOSTICS.csv',commons),('G0_COLLAR_BASELINE_RESULTS.csv',[g for g in geo if g['model'].startswith('G0')]),('G1_GEOMETRY_RANKING_RESULTS.csv',[g for g in geo if g['model'].startswith('G1')])]:
  def key(r):return (r['model'],r['source_id'],str(r['seed']) if str(r['seed']).isdigit() else 'FIXED',r['condition'],r['scheme'],round(float(r['budget']),6))
  index={key(v):v for v in actual};reference=rows(ROOT/'results/reference/geometry_controls'/fname)
  for r in reference:
   v=index[key(r)]
   for metric in ['IoU','recall','precision','FN_mm2','FP_mm2','reference_area_mm2','predicted_area_mm2']:
    try:expected=float(r[metric])
    except (ValueError,TypeError):continue
    if not np.isfinite(expected):continue
    delta=abs(float(v[metric])-expected);checks.append(dict(source=fname,key='|'.join(map(str,key(r))),metric=metric,expected=expected,recomputed=float(v[metric]),absolute_difference=delta,status='VERIFIED' if delta<=1e-8 else 'DISCREPANCY'))
 write_csv(a.output_dir/'LOCALIZATION_INTEGRITY_AUDIT.csv',checks);bad=[r for r in checks if r['status']!='VERIFIED'];report=dict(status='PASS' if not bad else 'FAIL',canonical_fields=len(reg),rank_rows=len(ranks),common_rows=len(commons),geometry_rows=len(geo),checks=len(checks),failures=len(bad),new_predictions=False,new_training=False,new_FEA=False);(a.output_dir/'LOCALIZATION_REPRODUCTION_STATUS.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
 if bad:raise SystemExit(1)
if __name__=='__main__':main()
