from common import *
import numpy as np,pandas as pd,math
def quant(v,w,q=.95):
 ix=np.argsort(v,kind='stable');return float(np.interp(q,np.cumsum(w[ix])/w.sum(),v[ix]))
def measure(p,y,w,full99):
 e=p-y;ref95=y>=quant(y,w);pred95=p>=quant(p,w);rr=y>=full99;pp=p>=full99;tp=float(w[rr&pp].sum());fn=float(w[rr&~pp].sum());fp=float(w[~rr&pp].sum());ra=tp+fn;pa=tp+fp
 a={'L2':float(np.sqrt(w@(e*e)/(w@(y*y)))),'MAE_MPa':float(w@abs(e)/w.sum()),'bias_MPa':float(w@e/w.sum()),'High95_IoU':float(w[ref95&pred95].sum()/w[ref95|pred95].sum()),'Q95_absolute_error_MPa':abs(quant(p,w)-quant(y,w)),'peak_absolute_error_MPa':abs(float(p.max()-y.max())),'Q99_recall':tp/ra if ra else np.nan,'Q99_missed_fraction':fn/ra if ra else np.nan,'Q99_FP_ref_ratio':fp/ra if ra else np.nan,'Q99_FN_mm2':fn,'Q99_FP_mm2':fp,'Q99_reference_mm2':ra,'Q99_predicted_mm2':pa,'area_mm2':float(w.sum())}
 for threshold in [100,125,150,200]:
  r=y>=threshold;z=p>=threshold;ra=float(w[r].sum());fn=float(w[r&~z].sum());a[f'ABS{threshold}_missed_fraction']=fn/ra if ra else np.nan;a[f'ABS{threshold}_FP_mm2']=float(w[~r&z].sum());a[f'ABS{threshold}_reference_mm2']=ra
 return a
def aggregate(df,keys,stem):
 nums=[c for c in df.select_dtypes(include=[np.number]).columns if c not in keys and c not in ['seed','points']];plate=df.groupby(keys+['seed','plate'],dropna=False)[nums].mean().reset_index();seed=plate.groupby(keys+['seed'],dropna=False)[nums].mean().reset_index();macro=seed.groupby(keys,dropna=False)[nums].mean().reset_index();plate.to_csv(R/(stem+'_PLATE_SEED.csv'),index=False);seed.to_csv(R/(stem+'_MACRO_SEED.csv'),index=False);macro.to_csv(R/(stem+'_MACRO.csv'),index=False);return plate,seed,macro
def main():
 verify();assert read(R/'INFERENCE_COMPLETED.json')['new_fields']==312;source={r['source_id']:r for r in rows(R/'SOURCE_REGISTRY.csv')};new=rows(R/'PREDICTION_REGISTRY.csv');base=[r for r in rows(E16/'MODEL_PREDICTION_REGISTRY.csv') if r['model'] in ['N2','N3']];oldmatched=[r for r in rows(OBS/'PREDICTIONS.csv') if r['model'] in ['N2','N3'] and r['policy']=='NATIVE'];records=[]
 for r in base:records.append(dict(r,cohort='STANDARD',representation='GLOBAL' if r['model']=='N2' else 'LOCAL',loss='MSE'))
 for r in oldmatched:records.append(dict(r,cohort='MATCHED43',condition=r['window'],representation='GLOBAL' if r['model']=='N2' else 'LOCAL',loss='MSE'))
 for r in new:records.append(dict(r,loss='CRITICAL'))
 out=[];ind=[];hashes=[];arrays={}
 for rec in records:
  sid=rec['source_id'];r=source[sid];z=np.load(rec['path']);assert sha(rec['path'])==rec['SHA256'];hashes.append(dict(path=rec['path'],SHA256=rec['SHA256']));g=np.load(r['geometry_path']);t=np.load(r['target_path']);ids=z['source_ids'];ix=np.searchsorted(g['source_ids'],ids);assert np.array_equal(g['source_ids'][ix],ids) and np.array_equal(z['xyz'],g['xyz'][ix]);p=z['pred_MPa'];y=t['T2_MPa'][ix];w=t['area'][ix];assert np.isfinite(p).all();core=t['core']&t['valid'];q99=quant(t['T2_MPa'][core],t['area'][core],.99);model=rec['model'];seed=int(rec['seed']);cohort=rec['cohort'];condition=rec['condition'];meta=dict(model=model,representation=rec['representation'],loss=rec['loss'],source_id=sid,plate=sid[0],seed=seed,cohort=cohort,condition=condition,points=len(ids));a=measure(p,y,w,q99)
  if cohort=='MATCHED43':a['High95_IoU']=np.nan
  out.append(dict(meta,**a));arrays[(model,seed,sid,cohort,condition)]=(ids,p,y,w)
  if cohort=='STANDARD' and condition=='FULL' and rec['loss']=='CRITICAL' and sid in ['C02-V1-S355-AW','E21-V1-S355-AW','G07-V1-S355-AW','H12-V1-S355-AW','X10-V1-S355-AW']:
   sw=math.fsum(map(float,w));mae=math.fsum(float(ai)*abs(float(pi)-float(yi)) for ai,pi,yi in zip(w,p,y))/sw;l2=math.sqrt(math.fsum(float(ai)*(float(pi)-float(yi))**2 for ai,pi,yi in zip(w,p,y))/math.fsum(float(ai)*float(yi)**2 for ai,yi in zip(w,y)));fn=math.fsum(float(ai) for ai,pi,yi in zip(w,p,y) if yi>=q99 and pi<q99);assert abs(mae-a['MAE_MPa'])<1e-10 and abs(l2-a['L2'])<1e-10 and abs(fn-a['Q99_FN_mm2'])<1e-9;ind.append(dict(meta,MAE_difference=mae-a['MAE_MPa'],L2_difference=l2-a['L2'],FN_difference_mm2=fn-a['Q99_FN_mm2'],passed=True))
 # FULL matched-query metrics are subsets of full-core saved predictions, never fresh labels as predictions.
 for model in ['N2','N3','N2-C','N3-C']:
  for seed in [20261021,20261022]:
   for sid,r in source.items():
    ids,p,y,w=arrays[(model,seed,sid,'STANDARD','FULL')];shared=np.load(OBS/'geometry'/sid/'QUERIES.npz')['source_ids'];ix=np.searchsorted(ids,shared);assert np.array_equal(ids[ix],shared);meta=dict(model=model,representation='GLOBAL' if model.startswith('N2') else 'LOCAL',loss='CRITICAL' if model.endswith('-C') else 'MSE',source_id=sid,plate=sid[0],seed=seed,cohort='MATCHED43',condition='FULL',points=len(ix));q99=quant(y,w,.99);a=measure(p[ix],y[ix],w[ix],q99);a['High95_IoU']=np.nan;out.append(dict(meta,**a));arrays[(model,seed,sid,'MATCHED43','FULL')]=(ids[ix],p[ix],y[ix],w[ix])
 df=pd.DataFrame(out);df.to_csv(R/'SOURCE_METRICS.csv',index=False);table(R/'INDEPENDENT_SCALAR_CHECKS.csv',ind);table(R/'SCORED_FIELD_HASHES.csv',hashes);plate,seed,macro=aggregate(df,['model','representation','loss','cohort','condition'],'METRICS')
 counts=df.groupby(['model','cohort','condition','seed']).agg(sources=('source_id','nunique'),plates=('plate','nunique'),Q99_nonempty=('Q99_reference_mm2',lambda s:sum(s>0)),ABS150_nonempty=('ABS150_reference_mm2',lambda s:sum(s>0))).reset_index();counts.to_csv(R/'METRIC_DENOMINATORS.csv',index=False)
 drift=[]
 for model in ['N2','N3','N2-C','N3-C']:
  for ss in [20261021,20261022]:
   for sid in source:
    for cohort,conditions in [('STANDARD',['X50','X43']),('MATCHED43',['LEFT','HEIGHT_CENTER','RIGHT'])]:
     ids,p,y,w=arrays[(model,ss,sid,cohort,'FULL')]
     for c in conditions:
      ii,pp,_,_=arrays[(model,ss,sid,cohort,c)];assert np.array_equal(ids,ii);drift.append(dict(model=model,seed=ss,source_id=sid,plate=sid[0],cohort=cohort,condition=c,prediction_drift_L2=float(np.sqrt(w@((pp-p)**2)/(w@(y*y))))))
 dr=pd.DataFrame(drift);dr.to_csv(R/'OBSERVATION_DRIFT_SOURCE.csv',index=False);aggregate(dr,['model','cohort','condition'],'OBSERVATION_DRIFT')
 # Evaluate predeclared candidate; no switching to best result or averaging away seed failures.
 rules=[]
 for ss in [20261021,20261022]:
  for c in ['FULL','X50','X43']:
   b=seed[(seed.model=='N3')&(seed.seed==ss)&(seed.cohort=='STANDARD')&(seed.condition==c)].iloc[0];n=seed[(seed.model=='N3-C')&(seed.seed==ss)&(seed.cohort=='STANDARD')&(seed.condition==c)].iloc[0]
   for label,val,limit,passed in [('L2',n.L2,1.05*b.L2,n.L2<=1.05*b.L2),('Q99_missed_fraction',n.Q99_missed_fraction,.8*b.Q99_missed_fraction,n.Q99_missed_fraction<=.8*b.Q99_missed_fraction),('High95_IoU',n.High95_IoU,b.High95_IoU-.02,n.High95_IoU>=b.High95_IoU-.02),('Q99_FP_ref_ratio',n.Q99_FP_ref_ratio,b.Q99_FP_ref_ratio+.25,n.Q99_FP_ref_ratio<=b.Q99_FP_ref_ratio+.25)]:rules.append(dict(seed=ss,condition=c,criterion=label,candidate=float(val),limit=float(limit),passed=bool(passed)))
  def ratio(model):
   v=seed[(seed.model==model)&(seed.seed==ss)&(seed.cohort=='STANDARD')].set_index('condition');return float(v.loc['X43','L2']/v.loc['FULL','L2'])
  n=ratio('N3-C');lim=ratio('N3')+.05;rules.append(dict(seed=ss,condition='X43_over_FULL',criterion='L2_observation_ratio',candidate=n,limit=lim,passed=n<=lim))
 table(R/'PREDECLARED_CRITERIA.csv',rules)
 contrasts=[]
 for cohort in ['STANDARD','MATCHED43']:
  conditions=['FULL','X50','X43'] if cohort=='STANDARD' else ['FULL','LEFT','HEIGHT_CENTER','RIGHT']
  for c in conditions:
   for metric in (['L2','MAE_MPa','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio'] if cohort=='STANDARD' else ['L2','MAE_MPa']):
    z=plate[(plate.cohort==cohort)&(plate.condition==c)].pivot_table(index=['seed','plate'],columns='model',values=metric)
    for name,difference in [('loss_with_GLOBAL',z['N2-C']-z['N2']),('loss_with_LOCAL',z['N3-C']-z['N3']),('LOCAL_minus_GLOBAL_with_MSE',z['N3']-z['N2']),('LOCAL_minus_GLOBAL_with_CRITICAL',z['N3-C']-z['N2-C']),('factorial_interaction',(z['N3-C']-z['N3'])-(z['N2-C']-z['N2']))]:
     vals=difference.groupby('plate').mean().dropna().to_numpy();rng=np.random.default_rng(20261130);bs=vals[rng.integers(0,len(vals),size=(5000,len(vals)))].mean(1) if len(vals) else np.array([np.nan]);contrasts.append(dict(cohort=cohort,condition=c,metric=metric,contrast=name,plates=len(vals),mean_delta=float(np.mean(vals)) if len(vals) else np.nan,exploratory_plate_CI025=float(np.quantile(bs,.025)),exploratory_plate_CI975=float(np.quantile(bs,.975))))
 table(R/'FACTORIAL_CONTRASTS.csv',contrasts)
 decision={'UTC':now(),'candidate':'N3-C','joint_rule_passed':all(r['passed'] for r in rules),'criteria_passed':sum(r['passed'] for r in rules),'criteria_total':len(rules),'decision':'SUPPORTED_WITHIN_EXPLORATORY_BENCHMARK' if all(r['passed'] for r in rules) else 'JOINT_IMPROVEMENT_NOT_SUPPORTED','no_posthoc_model_switch':True,'independent_generalization_validation':False,'physical_stress_validation':False,'new_fits':20,'new_prediction_fields':312,'source_metrics':len(df),'independent_scalar_cases':len(ind),'no_ANSYS':True}
 save(R/'METHOD_DECISION.json',decision);print(json.dumps(decision),flush=True)
if __name__=='__main__':main()
