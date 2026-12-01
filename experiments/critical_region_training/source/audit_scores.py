from common import *
import pandas as pd,numpy as np
def main():
 new=pd.read_csv(R/'SOURCE_METRICS.csv');assert len(new)==728 and not new.duplicated(['model','seed','source_id','cohort','condition']).any();old=pd.read_csv(E16/'SOURCE_LEVEL_METRICS.csv');threshold=pd.read_csv(O/'WeldStressAI_ManuscriptRobustness_R2_1/REFERENCE_THRESHOLD_DIAGNOSTICS.csv');checks=[]
 threshold['seed']=pd.to_numeric(threshold['seed'],errors='coerce')
 for _,r in new[(new.cohort=='STANDARD')&new.model.isin(['N2','N3'])].iterrows():
  match=old[(old.model==r.model)&(old.source_id==r.source_id)&(old.seed==r.seed)&(old.condition==r.condition)];assert len(match)==1;v=match.iloc[0]
  errors={a:abs(float(r[a])-float(v[b])) for a,b in [('L2','L2'),('MAE_MPa','MAE_MPa'),('High95_IoU','high95_IoU')]};assert max(errors.values())<1e-9
  mm=threshold[(threshold.model==r.model)&(threshold.source_id==r.source_id)&(threshold.seed==r.seed)&(threshold.condition==r.condition)&np.isclose(threshold.budget,.01)];assert len(mm)==1;z=mm.iloc[0];fn=abs(float(r.Q99_FN_mm2)-float(z.FN_mm2));fp=abs(float(r.Q99_FP_mm2)-float(z.FP_mm2));assert max(fn,fp)<1e-8
  checks.append(dict(model=r.model,seed=int(r.seed),source_id=r.source_id,condition=r.condition,L2_difference=errors['L2'],MAE_difference=errors['MAE_MPa'],High95_difference=errors['High95_IoU'],Q99_FN_difference_mm2=fn,Q99_FP_difference_mm2=fp,passed=True))
 assert len(checks)==156;table(R/'BASELINE_RESCORING_AUDIT.csv',checks)
 # Independent deterministic model/seed differences from source rows, not macro subtraction alone.
 d=new[new.cohort=='STANDARD'];pair=d.pivot_table(index=['seed','plate','source_id','condition'],columns='model',values=['L2','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']);deltas=[]
 for metric in ['L2','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']:
  dd=(pair[metric]['N3-C']-pair[metric]['N3']).reset_index(name='delta');g=dd.groupby(['seed','condition','plate']).delta.mean().groupby(['seed','condition']).mean()
  macro=pd.read_csv(R/'METRICS_MACRO_SEED.csv')
  for (seed,c),v in g.items():
   n=macro[(macro.model=='N3-C')&(macro.seed==seed)&(macro.cohort=='STANDARD')&(macro.condition==c)].iloc[0][metric];b=macro[(macro.model=='N3')&(macro.seed==seed)&(macro.cohort=='STANDARD')&(macro.condition==c)].iloc[0][metric];err=abs(float(v)-(float(n)-float(b)));assert err<1e-10;deltas.append(dict(seed=int(seed),condition=c,metric=metric,source_paired_mean_delta=float(v),macro_difference=float(n-b),difference=err,passed=True))
 table(R/'INDEPENDENT_AGGREGATION_AUDIT.csv',deltas);save(R/'SCORE_AUDIT_PASSED.json',dict(UTC=now(),baseline_cases=len(checks),independent_paired_aggregation_checks=len(deltas),passed=True,critical_scalar_cases=len(pd.read_csv(R/'INDEPENDENT_SCALAR_CHECKS.csv'))));print('SCORE_AUDIT_PASSED',len(checks),len(deltas),flush=True)
if __name__=='__main__':main()
