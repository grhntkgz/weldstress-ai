"""Recompute saved-field metrics and the manuscript's headline numerical checks."""
import argparse,json
import numpy as np,pandas as pd
from common import *
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--data-root',type=Path,default=Path(os.environ.get('WELDSTRESS_DATA_ROOT',ROOT/'data/artifacts')));parser.add_argument('--historical-root',type=Path);parser.add_argument('--output-dir',type=Path,default=ROOT/'results/reproduced');parser.add_argument('--skip-factorial',action='store_true',help='Quick headline check only; the complete verification includes all832 saved factorial fields');args=parser.parse_args();out=args.output_dir;out.mkdir(exist_ok=True,parents=True)
 registry=rows(ROOT/'reproducibility/PREDICTION_INDEX.csv');scores=[];checks=[]
 def check(name,value,expected,tolerance,source):
  passed=bool(abs(float(value)-float(expected))<=tolerance);checks.append(dict(Check_ID=f'V{len(checks)+1:04}',Quantity=name,Recomputed_Value=float(value),Expected_Value=float(expected),Tolerance=tolerance,Source_File=source,Status='VERIFIED' if passed else 'DISCREPANCY'))
 for i,r in enumerate(registry):
  if args.skip_factorial and r['experiment']=='descriptor_substitution':continue
  p,y,w,xyz,q99,idx=field(r,args.data_root,args.historical_root);m=compare_metric(p,y,w,q99)
  cohort='MATCHED43' if r['experiment']=='fixed_width' or (r['experiment']=='critical' and r['condition'] not in ['FULL','X50','X43']) else 'STANDARD'
  if cohort=='MATCHED43':m['High95_IoU']=np.nan
  scores.append(dict(**{k:r[k] for k in ['experiment','model','source_id','plate','seed','condition','policy','cell']},cohort=cohort,points=len(p),**m))
  if (i+1)%100==0:print('Scored',i+1,'/',len(registry),flush=True)
 df=pd.DataFrame(scores);df.to_csv(out/'RECOMPUTED_SOURCE_METRICS.csv',index=False);columns=['L2','MAE_MPa','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio']
 keys=['experiment','model','condition','policy','cell','cohort'];plate=df.groupby(keys+['seed','plate'],dropna=False)[columns].mean();seed=plate.groupby(keys+['seed'],dropna=False).mean();macro=seed.groupby(keys,dropna=False).mean();plate.to_csv(out/'PLATE_SEED_METRICS.csv');seed.to_csv(out/'SEED_METRICS.csv');macro.to_csv(out/'MACRO_METRICS.csv')
 def item(experiment,model,condition,policy=None,cell=None):
  a=macro.reset_index();a=a[(a.experiment==experiment)&(a.model==model)&(a.condition==condition)]
  if policy is not None:a=a[a.policy==policy]
  if cell is not None:a=a[a.cell==cell]
  if len(a)!=1:raise ValueError('Ambiguous aggregate '+str((experiment,model,condition,policy,cell)))
  return a.iloc[0]
 for model,condition,l2,iou in [('N1','FULL',.1391,.6498),('N1','X43',.3330,.5303),('N2','FULL',.1740,.5479),('N3','FULL',.1849,.6011)]:
  a=item('canonical',model,condition);check(model+'_'+condition+'_L2',a.L2,l2,5.01e-5,'Saved canonical arrays');check(model+'_'+condition+'_IoU',a.High95_IoU,iou,5.01e-5,'Saved canonical arrays')
 for model,condition,policy,expected in [('N1','FULL','REUSED',.1232),('N1','LEFT','NATIVE',.3997),('N1','LEFT','ORACLE_ABC',.1200)]:check('Matched_'+model+'_'+condition+'_'+policy,item('fixed_width',model,condition,policy).L2,expected,5.01e-5,'Saved matched-query arrays')
 a=item('critical','N3-C','FULL');check('N3-C_FULL_L2',a.L2,.1965,5.01e-5,'Saved critical arrays');check('N3-C_FULL_IoU',a.High95_IoU,.6387,5.01e-5,'Saved critical arrays');check('N3-C_Q99_miss_percent',100*a.Q99_missed_fraction,62.16,.00501,'Original whole-core FEQ99');check('N3_Q99_miss_percent',100*item('canonical','N3','FULL').Q99_missed_fraction,96.01,.00501,'Original whole-core FEQ99')
 # Compare every source evaluation scalar with independently recomputed fields.
 for experiment,reference,metric_names in [('canonical',ROOT/'results/reference/historical/SOURCE_LEVEL_METRICS.csv',{'L2':'L2','MAE_MPa':'MAE_MPa','high95_IoU':'High95_IoU'}),('descriptor_substitution',ROOT/'results/reference/historical/BLOCK_FACTORIAL_RESULTS.csv',{'L2':'L2','MAE_MPa':'MAE_MPa','high95_IoU':'High95_IoU'}),('critical',ROOT/'results/reference/critical/SOURCE_METRICS.csv',{'L2':'L2','MAE_MPa':'MAE_MPa','High95_IoU':'High95_IoU','Q99_missed_fraction':'Q99_missed_fraction','Q99_FP_ref_ratio':'Q99_FP_ref_ratio'})]:
  if args.skip_factorial and experiment=='descriptor_substitution':continue
  for r in rows(reference):
   if experiment=='critical' and r['model'] not in ['N2-C','N3-C']:continue
   if experiment=='critical' and r['cohort']=='MATCHED43' and r['condition']=='FULL':continue
   selected=df[(df.experiment==experiment)&(df.model==r['model'])&(df.source_id==r['source_id'])&(df.seed==str(r['seed']))&(df.condition==r['condition'])]
   if experiment=='descriptor_substitution':selected=selected[selected.cell==r['cell']]
   if len(selected)!=1:raise ValueError('Source-record match differs '+str((experiment,r['model'],r['source_id'],r['seed'],r['condition'])))
   a=selected.iloc[0]
   for old,new in metric_names.items():
    try:v=float(r[old])
    except (ValueError,TypeError):continue
    if np.isfinite(v):check(experiment+'_'+r['model']+'_'+r['source_id']+'_'+r['seed']+'_'+r['condition']+'_'+new,a[new],v,2e-9,str(reference.relative_to(ROOT)))
 # Independent M1/M2 original-ID evaluation; no native solver execution.
 mesh=[]
 for rec in rows(ROOT/'results/reference/QUALIFIED13_SOURCE_REGISTRY.csv'):
  sid=rec['source_id'];g=evaluation(sid,str(args.data_root));mask=g['core']&g['common'];w=g['area'][mask];y=g['M2'][mask];p=g['M1'][mask];m=compare_metric(p,y,w,quantile(y,w,.99));regional=[]
  for region in np.unique(g['region'][mask]):
   k=mask&(g['region']==region);regional.append(float(np.sqrt(np.sum(g['area'][k]*(g['M1'][k]-g['M2'][k])**2)/np.sum(g['area'][k]*g['M2'][k]**2))))
  v=dict(source_id=sid,L2=m['L2'],High95_IoU=m['High95_IoU'],worst_regional_L2=max(regional),coverage=float(g['area'][mask].sum()/g['area'][g['core']].sum()));mesh.append(v)
  for name,col in [('L2','T2_L2'),('High95_IoU','T2_high95_IoU'),('worst_regional_L2','T2_worst_regional_L2')]:check(sid+'_M1M2_'+name,v[name],rec[col],1e-10,'Original M1/M2 comparison arrays')
  v['qualified']=v['L2']<=.02 and v['worst_regional_L2']<=.03 and v['High95_IoU']>=.8 and v['coverage']>=.99
 write_csv(out/'MESH_CONSISTENCY.csv',mesh)
 for name,value,expected,tol in [('mesh_min_L2',min(a['L2'] for a in mesh),.001721,5.01e-7),('mesh_max_L2',max(a['L2'] for a in mesh),.006699,5.01e-7),('mesh_max_regional',max(a['worst_regional_L2'] for a in mesh),.010349,5.01e-7),('mesh_min_IoU',min(a['High95_IoU'] for a in mesh),.953628,5.01e-7),('qualified_FE',sum(a['qualified'] for a in mesh),13,0)]:check(name,value,expected,tol,'Independently recomputed two-mesh fields')
 criteria=rows(ROOT/'results/reference/critical/PREDECLARED_CRITERIA.csv');check('joint_rule_pass_count',sum(r['passed'].lower()=='true' for r in criteria),16,0,'Original predeclared criteria');check('joint_rule_total',len(criteria),26,0,'Original predeclared criteria')
 # Independently reconstruct the26 thresholds from seed aggregates.
 for r in criteria:
  s=seed.reset_index();model='N3-C';cond='X43' if r['criterion']=='L2_observation_ratio' else r['condition'];base=s[(s.experiment=='canonical')&(s.model=='N3')&(s.seed==r['seed'])&(s.condition==cond)].iloc[0];new=s[(s.experiment=='critical')&(s.model=='N3-C')&(s.seed==r['seed'])&(s.condition==cond)].iloc[0]
  if r['criterion']=='L2_observation_ratio':
   bn=s[(s.experiment=='canonical')&(s.model=='N3')&(s.seed==r['seed'])&(s.condition=='FULL')].iloc[0].L2;nn=s[(s.experiment=='critical')&(s.model=='N3-C')&(s.seed==r['seed'])&(s.condition=='FULL')].iloc[0].L2;candidate=new.L2/nn;limit=base.L2/bn+.05
  else:
   key=r['criterion'];candidate=new[key];limit={'L2':lambda:1.05*base.L2,'Q99_missed_fraction':lambda:.8*base.Q99_missed_fraction,'High95_IoU':lambda:base.High95_IoU-.02,'Q99_FP_ref_ratio':lambda:base.Q99_FP_ref_ratio+.25}[key]()
  check('criterion_candidate_'+r['seed']+'_'+r['condition']+'_'+r['criterion'],candidate,r['candidate'],1e-10,'Seed-field recomputation');check('criterion_limit_'+r['seed']+'_'+r['condition']+'_'+r['criterion'],limit,r['limit'],1e-10,'Seed-field recomputation')
 write_csv(out/'NUMERICAL_INTEGRITY_AUDIT.csv',checks);failed=[a for a in checks if a['Status']!='VERIFIED'];report=dict(status='PASS' if not failed else 'FAIL',saved_fields_scored=len(df),factorial_included=not args.skip_factorial,checks=len(checks),failures=len(failed),mesh_qualified=sum(a['qualified'] for a in mesh),new_training=False,new_inference=False,new_FEA=False)
 (out/'REPRODUCTION_STATUS.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
 if failed:raise SystemExit(1)
if __name__=='__main__':main()
