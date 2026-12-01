from pathlib import Path
import json,csv,hashlib,numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1];O=R.parent;C=O/'WeldStressAI_CriticalAware_Method_20261130';B=O/'WeldStressAI_ControlledObservation_20261130';E=O/'WeldStressAI_FinalResearch_PhaseR8E16';rows=lambda p:list(csv.DictReader(Path(p).open(encoding='utf-8-sig')))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def quant(v,w,q):
 k=np.argsort(v,kind='stable');return float(np.interp(q,np.cumsum(w[k])/w.sum(),v[k]))
def metric(p,y,w):
 e=p-y;h=y>=quant(y,w,.95);hp=p>=quant(p,w,.95);q=quant(y,w,.99);z=y>=q;zp=p>=q
 return dict(L2=float(np.sqrt(np.sum(w*e**2)/np.sum(w*y**2))),MAE_MPa=float(np.sum(w*abs(e))/sum(w)),High95_IoU=float(w[h&hp].sum()/w[h|hp].sum()),Q99_missed_fraction=float(w[z&~zp].sum()/w[z].sum()),Q99_FP_ref_ratio=float(w[~z&zp].sum()/w[z].sum()))
sources={a['source_id']:a for a in rows(B/'SOURCE_REGISTRY.csv')};cache={}
for sid,s in sources.items():
 g=np.load(s['geometry_path']);t=np.load(s['target_path']);cache[sid]=(g['source_ids'],t['T2_MPa'],t['area'],g['xyz']);assert len(g['xyz'])==68457
out=[];hashes=[]
base=[a for a in rows(E/'MODEL_PREDICTION_REGISTRY.csv') if a['condition']=='FULL' and a['model'] in ['N1','N2','N3','B2_GEOMETRY_XGBOOST']]
new=[a for a in rows(C/'PREDICTION_REGISTRY.csv') if a['cohort']=='STANDARD' and a['condition']=='FULL']
for a in base+new:
 sid=a['source_id'];z=np.load(a['path']);assert sha(a['path'])==a['SHA256'];ids,y,w,x=cache[sid];ix=np.searchsorted(ids,z['source_ids']);assert np.array_equal(ids[ix],z['source_ids']) and np.array_equal(x[ix],z['xyz']);m=metric(z['pred_MPa'],y[ix],w[ix]);out.append(dict(model=a['model'],seed=int(a['seed']) if a['seed']!='NA' else 0,plate=sid[0],source_id=sid,**m));hashes.append(dict(path=a['path'],SHA256=a['SHA256']))
df=pd.DataFrame(out);macro=df.groupby(['model','seed','plate']).mean(numeric_only=True).groupby(['model','seed']).mean().groupby('model').mean();macro.to_csv(R/'evidence/INDEPENDENT_FULL_REAGGREGATION.csv');df.to_csv(R/'evidence/INDEPENDENT_FULL_SOURCE_METRICS.csv',index=False)
control=[]
for a in rows(B/'PREDICTIONS.csv'):
 if a['model']!='N1' or (a['window']!='FULL' and a['window']!='LEFT'):continue
 z=np.load(a['path']);assert sha(a['path'])==a['SHA256'];sid=a['source_id'];ids,y,w,x=cache[sid];ix=np.searchsorted(ids,z['source_ids']);assert len(ix)==17955 and np.array_equal(ids[ix],z['source_ids']) and np.array_equal(x[ix],z['xyz']);e=z['pred_MPa']-y[ix];control.append(dict(window=a['window'],policy=a['policy'],seed=int(a['seed']) if a['seed']!='NA' else 0,plate=sid[0],source_id=sid,L2=float(np.sqrt(np.sum(w[ix]*e**2)/np.sum(w[ix]*y[ix]**2)))))
ct=pd.DataFrame(control).groupby(['window','policy','seed','plate']).mean(numeric_only=True).groupby(['window','policy','seed']).mean().groupby(['window','policy']).mean();ct.to_csv(R/'evidence/INDEPENDENT_CONTROLLED_REAGGREGATION.csv')
fe=rows(O/'WeldStressAI_PlateHeldOutAI_PhaseR8E13/QUALIFIED13_SOURCE_REGISTRY.csv');assert len(fe)==13
# The per-specimen native qualification packages are the evidence for the cohort registry.
for a in fe:
 p=Path(a['package_path'])/'NUMERICAL_QUALIFICATION.json' if a['package_path'] else (Path(a['release_workspace'])/'13_numerical_qualification/QUALIFICATION_DECISION.json' if a['source_id'].startswith('C02') else Path(a['release_workspace'])/'cases'/a['source_id']/'13_numerical_qualification/QUALIFICATION_DECISION.json')
 assert p.exists(),p
 if p.exists():
  q=json.loads(p.read_text());assert q['qualified'];assert abs(q['whole']['normalized_L2']-float(a['T2_L2']))<1e-12
  assert abs(q['high95']['high95_area_IoU']-float(a['T2_high95_IoU']))<1e-12
nums=dict(specimens=13,parent_groups=5,shared_queries=17955,core_queries=34200,parameters=7228,seeds=[20261021,20261022],epochs=80,new_fits=20,new_fields=312,control_FULL=float(ct.loc[('FULL','REUSED'),'L2']),control_LEFT=float(ct.loc[('LEFT','NATIVE'),'L2']),control_SUBSTITUTION=float(ct.loc[('LEFT','ORACLE_ABC'),'L2']),FE_L2_min=min(float(a['T2_L2']) for a in fe),FE_L2_max=max(float(a['T2_L2']) for a in fe),FE_regional_max=max(float(a['T2_worst_regional_L2']) for a in fe),FE_IoU_min=min(float(a['T2_high95_IoU']) for a in fe),FE_qualified=sum(float(a['T2_L2'])<=.02 and float(a['T2_worst_regional_L2'])<=.03 and float(a['T2_high95_IoU'])>=.8 and float(a['mapping_coverage'])>=.99 for a in fe),FULL=macro.to_dict(orient='index'),decision=json.loads((C/'METHOD_DECISION.json').read_text()))
audit=[]
def check(name,value,reported,precision,source,method):
 tolerance=.5*10**(-precision)+1e-12;passed=abs(value-reported)<=tolerance;audit.append(dict(Check_ID=f'N{len(audit)+1:03}',Quantity=name,Recomputed_Value=value,Reported_Value=reported,Tolerance=tolerance,Source_File=str(source),Verification_Method=method,Status='VERIFIED' if passed else 'DISCREPANCY'));assert passed,(name,value,reported)
for key,val in [('control_FULL',.1232),('control_LEFT',.3997),('control_SUBSTITUTION',.1200)]:check(key,nums[key],val,4,B/'PREDICTIONS.csv','Recomputed from saved prediction arrays,FEtargets,T0 weights; source then equal plate then seed')
for model,l2,iou in [('N1',.1391,.6498),('N2',.1740,.5479),('N3',.1849,.6011),('B2_GEOMETRY_XGBOOST',.2570,.3316)]:
 check(model+'_FULL_L2',nums['FULL'][model]['L2'],l2,4,E/'MODEL_PREDICTION_REGISTRY.csv','Independent existing-field scalar recomputation and reaggregation');check(model+'_FULL_IoU',nums['FULL'][model]['High95_IoU'],iou,4,E/'MODEL_PREDICTION_REGISTRY.csv','Original independent weightedQ95 masks')
for model,miss in [('N3',96.01),('N3-C',62.16)]:check(model+'_Q99_miss_percent',100*nums['FULL'][model]['Q99_missed_fraction'],miss,2,C/'PREDICTION_REGISTRY.csv','Independent common-FE Q99 mask on original whole cores')
for key,val in [('FE_L2_min',.001721),('FE_L2_max',.006699),('FE_regional_max',.010349),('FE_IoU_min',.953628)]:check(key,nums[key],val,6,O/'WeldStressAI_PlateHeldOutAI_PhaseR8E13/QUALIFIED13_SOURCE_REGISTRY.csv','Cohort registry against available per-specimen native qualification records')
for model in ['N2','N3','N2-C','N3-C']:
 saved=pd.read_csv(C/'METRICS_MACRO.csv');s=saved[(saved.model==model)&(saved.cohort=='STANDARD')&(saved.condition=='FULL')].iloc[0]
 for k in ['L2','MAE_MPa','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']:check(model+'_'+k,nums['FULL'][model][k],float(s[k]),9,C/'METRICS_MACRO.csv','Independent saved-field recomputation vs archived aggregate')
for name,v,expected in [('specimens',13,len(sources)),('parent_groups',5,len({s[0] for s in sources})),('FE_qualified',nums['FE_qualified'],13),('new_fits',len(list((C/'training').glob('*/COMPLETED.json'))),20),('new_fields',len(rows(C/'PREDICTION_REGISTRY.csv')),312),('joint_rule_passed_comparisons',sum(a['passed'].lower()=='true' for a in rows(C/'PREDECLARED_CRITERIA.csv')),16)]:check(name,v,expected,0,C/'PREDECLARED_CRITERIA.csv','Exact count of original records')
with (R/'NUMERICAL_INTEGRITY_AUDIT.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=audit[0]);w.writeheader();w.writerows(audit)
(R/'evidence/VERIFIED_NUMBERS.json').write_text(json.dumps(nums,indent=2),encoding='utf-8');(R/'evidence/SCALAR_INPUT_HASHES.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8');print('PRIMARY_NUMBERS_VERIFIED',len(audit),'checks',len(out),'whole_core_fields',len(control),'controlled_fields')
