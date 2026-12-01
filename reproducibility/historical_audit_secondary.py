from pathlib import Path
import csv,json,numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1];O=R.parent;E=O/'WeldStressAI_FinalResearch_PhaseR8E16';B=O/'WeldStressAI_ControlledObservation_20261130';C=O/'WeldStressAI_CriticalAware_Method_20261130'
audit=[a for a in csv.DictReader((R/'NUMERICAL_INTEGRITY_AUDIT.csv').open(encoding='utf-8-sig')) if int(a['Check_ID'][1:])<=43]
def check(name,value,reported,tol,source,method):
 passed=abs(float(value)-float(reported))<=tol
 audit.append(dict(Check_ID=f'N{len(audit)+1:03}',Quantity=name,Recomputed_Value=value,Reported_Value=reported,Tolerance=tol,Source_File=str(source),Verification_Method=method,Status='VERIFIED' if passed else 'DISCREPANCY'))
 assert passed,(name,value,reported)
f=pd.read_csv(E/'04_feature_mechanisms/FACTORIAL_METRIC_MEANS.csv');effects=pd.read_csv(E/'04_feature_mechanisms/EQUAL_PLATE_EFFECTS.csv')
for _,a in effects.iterrows():
 if a['effect'] not in ['A','B','C']:continue
 j='ABC'.index(a['effect']);cells=f[(f.model==a.model)&(f.condition==a.condition)];assert len(cells)==8
 for metric in ['L2','high95_IoU']:
  v=sum((1 if r['cell'][j+1]=='1' else -1)*r[metric] for _,r in cells.iterrows())/4
  check(f'{a.model}_{a.condition}_{a["effect"]}_{metric}',v,a[metric],1e-12,E/'04_feature_mechanisms/FACTORIAL_METRIC_MEANS.csv','Independent 1-minus-0 contrast averaged over four other-group combinations')
check('N1_X43_B_main_effect',effects[(effects.model=='N1')&(effects.condition=='X43')&(effects.effect=='B')].iloc[0].L2,-.1298113,5e-8,E/'04_feature_mechanisms/EQUAL_PLATE_EFFECTS.csv','Rounded text vs primary factorial contrast')
check('N1_X43_F111',f[(f.model=='N1')&(f.condition=='X43')&(f.cell=='F111')].iloc[0].L2,.1393,5e-5,E/'04_feature_mechanisms/FACTORIAL_METRIC_MEANS.csv','Original eight-cell output')
# Primary per-source evaluation outputs reaggregated without averaging predictions.
s=pd.read_csv(C/'SOURCE_METRICS.csv');s=s[s.cohort=='STANDARD'];cols=['L2','MAE_MPa','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']
ag=s.groupby(['model','condition','seed','plate'])[cols].mean().groupby(['model','condition','seed']).mean().groupby(['model','condition']).mean();saved=pd.read_csv(C/'METRICS_MACRO.csv')
for (model,condition),r in ag.iterrows():
 target=saved[(saved.model==model)&(saved.condition==condition)&(saved.cohort=='STANDARD')].iloc[0]
 for col in cols:check(model+'_'+condition+'_'+col+'_source_reaggregation',r[col],target[col],1e-10,C/'SOURCE_METRICS.csv','Source to plate to separately scored seed to macro; archived primary evaluation scalars')
coverage=pd.read_csv(R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv')
for cond,entire,part,lo,hi in [('X50',30,35,39,49.95),('X43',16,49,35.5,42.95)]:
 t=coverage[coverage.condition==cond]
 check(cond+'_windows',len(t),65,0,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Original 13-by-five tile inventory in unchanged historical supplement')
 check(cond+'_entire_HEIGHT',sum(t.proxy_class=='ALL_HEIGHT_PROXY_VISIBLE'),entire,0,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Count exact original proxy labels')
 check(cond+'_partial_HEIGHT',sum(t.proxy_class=='PARTIAL_HEIGHT_PROXY_VISIBLE'),part,0,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Count exact original proxy labels')
 check(cond+'_width_min',t.effective_width_mm.min(),lo,2e-5,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Original clipping coordinates')
 check(cond+'_width_max',t.effective_width_mm.max(),hi,2e-5,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Original clipping coordinates')
 check(cond+'_queries_all_visible',int(t.all_query_points_visible.all()),1,0,R/'evidence/ORIGINAL_WINDOW_COVERAGE.csv','Original retained-query membership check')
g=pd.read_csv(B/'GEOMETRIC_FEASIBILITY.csv')
for col,fun,value in [('HEIGHT_X_span_mm','min',29.25),('HEIGHT_X_span_mm','max',34.30),('largest_HEIGHT_free_outer_gap_mm','min',14.7),('largest_HEIGHT_free_outer_gap_mm','max',18.85)]:check(col+'_'+fun,getattr(g[col],fun)(),value,2e-5,B/'GEOMETRIC_FEASIBILITY.csv','Existing source-wise geometric inventory')
check('shared_query_points_all_sources',int((g.shared_query_points==17955).all()),1,0,B/'GEOMETRIC_FEASIBILITY.csv','All thirteen source counts')
split=pd.read_csv(E/'FROZEN_LOPO_SPLITS.csv');check('LOPO_folds',split.fold.nunique(),5,0,E/'FROZEN_LOPO_SPLITS.csv','Frozen membership registry')
for fold,t in split.groupby('fold'):
 tr=set(t[t.role=='train'].plate);te=set(t[t.role=='heldout'].plate);check(fold+'_plate_overlap',len(tr&te),0,0,E/'FROZEN_LOPO_SPLITS.csv','Original fold membership disjointness');assert len(tr)==4 and len(te)==1
# Compare every Table 2 metric directly with source-level archived evaluations.
raw=pd.read_csv(E/'SOURCE_LEVEL_METRICS.csv');raw['seed']=raw['seed'].fillna('DETERMINISTIC').astype(str)
a=raw.groupby(['model','condition','seed','plate'])[['L2','MAE_MPa','high95_IoU']].mean().groupby(['model','condition','seed']).mean().groupby(['model','condition']).mean()
doc=json.loads((R/'evidence/FINAL_DOCUMENT_AUDIT.json').read_text(encoding='utf-8'));table=next(r['value'] for r in doc['checks'] if r['check']=='original_table_1_all_cells')
modelnames={'Constant':'B0_CONSTANT','Ridge':'B1_GEOMETRY_RIDGE','XGBoost':'B2_GEOMETRY_XGBOOST'}
for row in table[1:]:
 model,condition=row[:2];v=a.loc[(modelnames.get(model,model),condition)]
 for k,col in enumerate(['L2','MAE_MPa','high95_IoU'],start=2):check('Table2_'+model+'_'+condition+'_'+col,v[col],float(row[k]),.00005+1e-12,E/'SOURCE_LEVEL_METRICS.csv','Original evaluation source metrics independently source-plate-seed aggregated vs unchanged table cell')
protocol=json.loads((C/'PROTOCOL.json').read_text());arch=json.loads((E/'N3_ARCHITECTURE_AND_TRAINING.json').read_text())
for key,value in [('parameters',7228),('epochs',80),('queries_per_source_epoch',512),('context_samples',4096)]:check('training_contract_'+key,protocol[key],value,0,C/'PROTOCOL.json','Frozen experiment protocol; architecture cross-check')
check('model_feature_channels',arch['features'],19,0,E/'N3_ARCHITECTURE_AND_TRAINING.json','Executed architecture contract')
check('initialization_seeds',int(protocol['seeds']==[20261021,20261022]),1,0,C/'PROTOCOL.json','Both recorded initialization seeds retained')
with (R/'NUMERICAL_INTEGRITY_AUDIT.csv').open('w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,fieldnames=audit[0]);w.writeheader();w.writerows(audit)
print('TOTAL_VERIFIED',len(audit))


