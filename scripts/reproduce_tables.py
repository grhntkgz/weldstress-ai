"""Regenerate all13 manuscript tables from primary evaluated records; refuse numeric mismatches."""
import argparse,re,json,csv
import pandas as pd,numpy as np
from common import *
def frame(rel):return pd.read_csv(ROOT/rel,keep_default_na=False)
def one(df,**kw):
 for k,v in kw.items():df=df[df[k].astype(str)==str(v)]
 if len(df)!=1:raise ValueError('Table source match '+str(kw)+' -> '+str(len(df)))
 return df.iloc[0]
def main():
 p=argparse.ArgumentParser();p.add_argument('--results-dir',type=Path,default=ROOT/'results/reproduced');p.add_argument('--output-dir',type=Path);p.add_argument('--table',type=int,choices=range(1,14));a=p.parse_args();out=a.output_dir or a.results_dir/'tables';out.mkdir(exist_ok=True,parents=True)
 status=json.loads((a.results_dir/'REPRODUCTION_STATUS.json').read_text());assert status['status']=='PASS'
 macro=pd.read_csv(a.results_dir/'MACRO_METRICS.csv',keep_default_na=False);seeds=pd.read_csv(a.results_dir/'SEED_METRICS.csv',keep_default_na=False);plates=pd.read_csv(a.results_dir/'PLATE_SEED_METRICS.csv',keep_default_na=False);mesh=pd.read_csv(a.results_dir/'MESH_CONSISTENCY.csv',keep_default_na=False)
 for f in [macro,seeds,plates]:
  for k in ['L2','MAE_MPa','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']:f[k]=pd.to_numeric(f[k],errors='coerce')
 obs=frame('results/reference/observation/FIELD_METRICS_MACRO.csv');obsseed=frame('results/reference/observation/FIELD_METRICS_MACRO_SEED.csv');coverage=frame('results/reference/ORIGINAL_WINDOW_COVERAGE.csv');rank=frame('results/reference/geometry_controls/THRESHOLD_ROBUSTNESS_MACRO.csv');common=frame('results/reference/geometry_controls/REFERENCE_THRESHOLD_MACRO.csv');g0=frame('results/reference/geometry_controls/G0_COLLAR_MACRO.csv');g1=frame('results/reference/geometry_controls/G1_GEOMETRY_MACRO.csv');threshold=frame('results/reference/observation/COMMON_THRESHOLD_MACRO.csv');criteria=frame('results/reference/critical/PREDECLARED_CRITERIA.csv')
 extra=frame('results/reference/historical/SOURCE_LEVEL_METRICS.csv');xcols=['L2','high95_IoU','false_negative_area_mm2','absolute_max_error_MPa','absolute_Q95_error_MPa'];extra[xcols]=extra[xcols].apply(pd.to_numeric);extra=extra.groupby(['model','condition','seed','plate'])[xcols].mean().groupby(['model','condition','seed']).mean().groupby(['model','condition']).mean()
 pp=plates[plates.experiment=='canonical'].groupby(['model','condition','plate'])[['L2','High95_IoU']].mean();checks=[]
 def value(number,row,col):
  model=row[0];condition=row[1] if len(row)>1 else '';mapping={'Constant':'B0_CONSTANT','Ridge':'B1_GEOMETRY_RIDGE','XGBoost':'B2_GEOMETRY_XGBOOST'}
  if number==1:
   z=mesh[mesh.source_id.str.startswith(model+'-')].iloc[0];return z[['L2','worst_regional_L2','High95_IoU','coverage'][col-1]]
  if number==2:
   window={'Left':'LEFT','Centre':'HEIGHT_CENTER','Right':'RIGHT','FULL':'FULL'}[condition];policy='REUSED' if window=='FULL' else 'NATIVE'
   if col in [2,3]:return one(obsseed,cohort='CONTROLLED',model=model,window=window,policy=policy,seed=[20261021,20261022][col-2]).L2
   return one(obs,cohort='CONTROLLED',model=model,window=window,policy=policy if col==4 else 'ORACLE_ABC').L2
  if number==3:
   z=coverage[coverage.condition==model];return [len(z),int(sum(z.proxy_class=='ALL_HEIGHT_PROXY_VISIBLE')),int(sum(z.proxy_class=='PARTIAL_HEIGHT_PROXY_VISIBLE')),int(sum(~z.proxy_class.isin(['ALL_HEIGHT_PROXY_VISIBLE','PARTIAL_HEIGHT_PROXY_VISIBLE'])))][col-1]
  if number==4:return one(macro,experiment='canonical',model=mapping.get(model,model),condition=condition)[['L2','MAE_MPa','High95_IoU'][col-2]]
  if number==5:return one(seeds,experiment='canonical',model=model,seed=row[1],condition=row[2])[['L2','MAE_MPa','High95_IoU'][col-3]]
  if number==6:
   cond=['FULL','X50','X43'][col-1];return pp.loc[('N3',cond,model),'High95_IoU']-pp.loc[('N2',cond,model),'High95_IoU']
  if number==7:
   x=extra.loc[('N2',model)];y=extra.loc[('N3',model)];key=xcols[col-1];return y[key]-x[key] if col==2 else 100*(y[key]/x[key]-1)
  if number==8:
   nn,cond=[('N2','FULL'),('N3','FULL'),('N2','X43'),('N3','X43')][col-1];return pp.loc[(nn,cond,model),'L2']
  if number==9:
   budget=float(condition)/100
   if col<5:return one(rank,model=['N1','N2','N3'][col-2],condition=model,scheme='RANK_BUDGET',budget=budget).IoU
   return one(common,model='N3',condition=model,scheme='REFERENCE_THRESHOLD_DIAGNOSTIC_ONLY',budget=budget).IoU-one(common,model='N2',condition=model,scheme='REFERENCE_THRESHOLD_DIAGNOSTIC_ONLY',budget=budget).IoU
  if number==10:
   budget=float(model)/100
   if col in [2,3]:return one(rank,model=['N2','N3'][col-2],condition='FULL',scheme='RANK_BUDGET',budget=budget).IoU
   f=g1 if col==1 else g0;return one(f,condition='FULL',budget=budget).IoU
  if number==11:
   z=one(threshold,cohort='HISTORICAL',model=model,window=condition,threshold='FE_CORE_Q99');return [float(z.recall),100*float(z.missed_fraction),float(z.FP_area_mm2)][col-2]
  if number==12:
   z=one(macro,experiment='critical' if model.endswith('-C') else 'canonical',model=model,condition=condition);return [z.L2,z.MAE_MPa,z.High95_IoU,100*z.Q99_missed_fraction,z.Q99_FP_ref_ratio][col-2]
  if number==13:
   cm={'Q99 miss':'Q99_missed_fraction','High95 IoU':'High95_IoU','Q99 FP/ref':'Q99_FP_ref_ratio','X43/FULL L2':'L2_observation_ratio','L2':'L2'};condition=condition.replace('X43/FULL','X43_over_FULL');z=one(criteria,seed=model,condition=condition,criterion=cm[row[2]]);return z[['candidate','limit'][col-3]]
  raise ValueError((number,row,col))
 starts={1:1,2:2,3:1,4:2,5:3,6:1,7:1,8:1,9:2,10:1,11:2,12:2,13:3};ends={3:5,13:5}
 for number in ([a.table] if a.table else range(1,14)):
  with (ROOT/'tables/reference'/f'Table_{number:02d}.csv').open(encoding='utf-8-sig',newline='') as f:source=list(csv.reader(f))
  result=[source[0]]
  for row in source[1:]:
   new=list(row)
   for col in range(starts[number],ends.get(number,len(row))):
    cell=row[col]
    if cell in ['—','–','-','']:continue
    try:old=float(cell)
    except ValueError:continue
    v=float(value(number,row,col));digits=len(cell.split('.')[1]) if '.' in cell else 0;tolerance=.5*10**(-digits)+2e-9;ok=abs(v-old)<=tolerance;checks.append(dict(Table=number,Row_Key='|'.join(row[:starts[number]]),Column=col,Source_Value=v,Manuscript_Value=old,Tolerance=tolerance,Status='VERIFIED' if ok else 'DISCREPANCY'))
    if not ok:raise ValueError('Table value differs '+str(checks[-1]))
    new[col]=format(v,('+' if cell.startswith('+') else '')+'.'+str(digits)+'f')
   result.append(new)
  with (out/f'Table_{number:02d}.csv').open('w',encoding='utf-8',newline='') as f:csv.writer(f).writerows(result)
 write_csv(out/'TABLE_NUMERICAL_CHECKS.csv',checks);(out/'TABLE_REPRODUCTION_STATUS.json').write_text(json.dumps(dict(status='PASS',tables=1 if a.table else 13,numeric_checks=len(checks)),indent=2));print('TABLE_REPRODUCTION_PASS',len(checks),'numeric cells')
if __name__=='__main__':main()
