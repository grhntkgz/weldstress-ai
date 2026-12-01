from study import *
import numpy as np,pandas as pd,math
def quant(x,w,q):
 k=np.argsort(x,kind='stable');return float(np.interp(q,np.cumsum(w[k])/w.sum(),x[k]))
def score(p,y,w):
 e=p-y;return {'L2':float(np.sqrt(w@(e*e)/(w@(y*y)))),'MAE_MPa':float(w@abs(e)/w.sum()),'bias_MPa':float(w@e/w.sum()),'peak_prediction_MPa':float(p.max()),'peak_reference_MPa':float(y.max()),'Q95_prediction_MPa':quant(p,w,.95),'Q95_reference_MPa':quant(y,w,.95),'area_mm2':float(w.sum())}
def threshold(p,y,w,t):
 ref=y>=t;pred=p>=t;tp=float(w[ref&pred].sum());fn=float(w[ref&~pred].sum());fp=float(w[~ref&pred].sum());ra=tp+fn;pa=tp+fp;union=tp+fn+fp
 return {'threshold_MPa':t,'IoU':tp/union if union else np.nan,'precision':tp/pa if pa else np.nan,'recall':tp/ra if ra else np.nan,'missed_fraction':fn/ra if ra else np.nan,'FN_area_mm2':fn,'FP_area_mm2':fp,'reference_area_mm2':ra,'predicted_area_mm2':pa,'TP_area_mm2':tp,'evaluated_area_mm2':float(w.sum()),'reference_positive':ra>0}
def aggregate(df,keys,name):
 numeric=[x for x in df.select_dtypes(include=[np.number]).columns if x not in keys and x not in ['seed','query_points']]
 plate=df.groupby(keys+['seed','plate'],dropna=False)[numeric].mean().reset_index();plate.to_csv(R/(name+'_PLATE_SEED.csv'),index=False)
 byseed=plate.groupby(keys+['seed'],dropna=False)[numeric].mean().reset_index();byseed.to_csv(R/(name+'_MACRO_SEED.csv'),index=False)
 macro=byseed.groupby(keys,dropna=False)[numeric].mean().reset_index();macro.to_csv(R/(name+'_MACRO.csv'),index=False)
 counts=df.groupby(keys+['seed'],dropna=False).agg(sources=('source_id','nunique'),plates=('plate','nunique')).reset_index();counts.to_csv(R/(name+'_COVERAGE_COUNTS.csv'),index=False)
 return macro,plate
def main():
 assert read(R/'INFERENCE_COMPLETED.json')['new_fields']==390
 sr,pr=registries();spec={r['source_id']:r for r in sr};metrics=[];tr=[];checks=[];hashes=[]
 cohorts=[('HISTORICAL',p) for p in pr if p['model'] in ['N1','N2','N3']]+[('CONTROLLED',p) for p in rows(R/'PREDICTIONS.csv')]
 assert sum(c=='HISTORICAL' for c,p in cohorts)==234
 for kind,p in cohorts:
  sid=p['source_id'];r=spec[sid];path=p['path'];assert sha(path)==p['SHA256'];hashes.append({'path':path,'SHA256':p['SHA256']});g=np.load(r['geometry_path']);t=np.load(r['target_path']);z=np.load(path);ids=z['source_ids'];idx=np.searchsorted(g['source_ids'],ids);assert np.array_equal(g['source_ids'][idx],ids);assert np.array_equal(g['xyz'][idx],z['xyz']);y=t['T2_MPa'][idx];w=t['area'][idx];pred=z['pred_MPa'];core=t['core']&t['valid'];assert np.array_equal(w,g['area'][idx]);assert np.isfinite(pred).all()
  thresholds={'FE_CORE_Q95':quant(t['T2_MPa'][core],t['area'][core],.95),'FE_CORE_Q99':quant(t['T2_MPa'][core],t['area'][core],.99)};thresholds.update({f'ABS_{v}':float(v) for v in [100,125,150,200]})
  meta=dict(cohort=kind,model=p['model'],seed=int(p['seed']),source_id=sid,plate=r['plate'],window=p.get('window',p.get('condition')),policy=p.get('policy','S0'),query_points=len(ids))
  metrics.append(dict(meta,**score(pred,y,w)))
  for label,value in thresholds.items():tr.append(dict(meta,threshold=label,**threshold(pred,y,w,value)))
  if kind=='CONTROLLED' and sid in ['C02-V1-S355-AW','E21-V1-S355-AW','G07-V1-S355-AW','H12-V1-S355-AW','X10-V1-S355-AW'] and p['window']=='HEIGHT_CENTER' and p['policy']=='NATIVE':
   sw=math.fsum(map(float,w));mae=math.fsum(float(a)*abs(float(b)-float(c)) for a,b,c in zip(w,pred,y))/sw;l2=math.sqrt(math.fsum(float(a)*(float(b)-float(c))**2 for a,b,c in zip(w,pred,y))/math.fsum(float(a)*float(c)**2 for a,c in zip(w,y)));s=metrics[-1];assert abs(mae-s['MAE_MPa'])<1e-10 and abs(l2-s['L2'])<1e-10
   value=thresholds['FE_CORE_Q99'];fn=math.fsum(float(a) for a,b,c in zip(w,pred,y) if float(c)>=value and float(b)<value);n=threshold(pred,y,w,value);assert abs(fn-n['FN_area_mm2'])<1e-9;checks.append(dict(meta,MAE_difference=mae-s['MAE_MPa'],L2_difference=l2-s['L2'],FN_area_difference=fn-n['FN_area_mm2'],passed=True))
 m=pd.DataFrame(metrics);th=pd.DataFrame(tr);m.to_csv(R/'FIELD_METRICS_SOURCE.csv',index=False);th.to_csv(R/'COMMON_THRESHOLD_SOURCE.csv',index=False);table(R/'INDEPENDENT_METRIC_CHECKS.csv',checks);table(R/'SCORED_FIELD_HASHES.csv',hashes)
 keys=['cohort','model','window','policy'];macro,plate=aggregate(m,keys,'FIELD_METRICS');tm,tp=aggregate(th,keys+['threshold'],'COMMON_THRESHOLD')
 # Explicit nonempty-reference counts: a missing positive region is not zero recall.
 th.groupby(keys+['threshold']).agg(source_seed_cases=('source_id','size'),positive_reference_cases=('reference_positive','sum')).reset_index().to_csv(R/'THRESHOLD_NONEMPTY_COUNTS.csv',index=False)
 c=m[m.cohort=='CONTROLLED'];base=c[c.window=='FULL'][['model','seed','source_id','L2','MAE_MPa']].rename(columns={'L2':'FULL_L2','MAE_MPa':'FULL_MAE_MPa'});paired=c.merge(base,on=['model','seed','source_id'],validate='many_to_one');paired['delta_L2']=paired.L2-paired.FULL_L2;paired['delta_MAE_MPa']=paired.MAE_MPa-paired.FULL_MAE_MPa;paired.to_csv(R/'PAIRED_WINDOW_SOURCE.csv',index=False);pm,pp=aggregate(paired,keys,'PAIRED_WINDOW')
 # Paired width-preserving end-window contrast, averaged over seeds within each plate.
 contrasts=[]
 for model in ['N1','N2','N3']:
  for policy in ['NATIVE']+(['ORACLE_ABC'] if model!='N3' else []):
   dd=pp[(pp.model==model)&(pp.policy==policy)];center=dd[dd.window=='HEIGHT_CENTER'].set_index(['seed','plate'])
   for name in ['LEFT','RIGHT']:
    end=dd[dd.window==name].set_index(['seed','plate']);delta=(end[['L2','MAE_MPa']]-center[['L2','MAE_MPa']]).groupby('plate').mean();rng=np.random.default_rng(20261130);draw=rng.integers(0,len(delta),size=(5000,len(delta)))
    for metric in ['L2','MAE_MPa']:
     vals=delta[metric].to_numpy();boots=vals[draw].mean(1);contrasts.append(dict(model=model,policy=policy,contrast=name+'_minus_HEIGHT_CENTER',metric=metric,plates=len(vals),mean_delta=float(vals.mean()),bootstrap_plate_CI025=float(np.quantile(boots,.025)),bootstrap_plate_CI975=float(np.quantile(boots,.975)),interpretation='Exploratory five-plate resampling, not population coverage or fresh confirmation'))
 table(R/'PAIRED_PLATE_CONTRASTS.csv',contrasts)
 inv=O/'WeldStressAI_IndependentValidation_PhaseR8/R8_CANDIDATE_REGISTRY.csv';old=read(O/'WeldStressAI_IndependentValidation_PhaseR8/R8_FINAL_COUNTS.json');cand=rows(inv);eligible=[r for r in cand if r['eligible'].lower()=='true'];assert len(cand)==279 and len(eligible)==0
 save(R/'INDEPENDENT_VALIDATION_STATUS.json',{'status':'NOT_EXECUTED_NO_COMPATIBLE_UNSEEN_QUALIFIED_GROUP','all_13_current_sources_in_previously_examined_5_parent_groups':True,'archival_documentary_groups_audited':len(cand),'archival_groups_without_identified_prior_exposure':old['groups_without_identified_cohort_exposure'],'eligible_unseen_groups_under_recorded_scope':len(eligible),'candidate_registry':str(inv),'candidate_registry_SHA256':sha(inv),'fresh_blind_validation_claim':False,'new_external_discovery':[{'source':'https://zenodo.org/records/23591479','status':'CT volumes; requires new surface-extraction qualification and compatible mechanical reference, not a ready matched19mm butt-surface test'},{'source':'https://data.mendeley.com/datasets/58wtyyby7j/1','status':'Thin-walled laser T-joints; joint class and thickness differ from frozen standardized butt-weld task'},{'source':'https://zenodo.org/records/20286285','status':'DIC strain videos; no ready original measured surface plus compatible qualified T2 target'}],'external_files_downloaded':0,'new_ANSYS_solves':0})
 f=pd.read_csv(R/'GEOMETRIC_FEASIBILITY.csv');assert not f.common_width_complete_and_none_feasible.any()
 save(R/'RESULTS_COMPLETED.json',dict(field_rows=len(m),threshold_rows=len(th),independent_source_checks=len(checks),models=3,seeds=2,plates=5,all_none_matchedwidth_triplets_feasible=0,new_blind_validation=False))
 print('SCORED',len(m),len(th),'independent_checks',len(checks),flush=True)
if __name__=='__main__':main()
