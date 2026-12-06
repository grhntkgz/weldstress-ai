"""Validate a common-identity NPZ and apply the archived metric definitions only."""
import argparse,json
from pathlib import Path
import numpy as np
from verified_metrics import absolute,response,norm,original_q99_guard

def assess(path):
 with np.load(path,allow_pickle=False) as z:a={k:z[k] for k in z.files}
 required=['source_ids','original_T0','baseline_FE_MPa','baseline_prediction_MPa','High95','Q99','regularization']
 if any(k not in a for k in required):raise ValueError('Missing required arrays: '+str([k for k in required if k not in a]))
 ids=a['source_ids'];n=len(ids)
 if ids.ndim!=1 or len(np.unique(ids))!=n or n==0:raise ValueError('Material identities must be nonempty, unique and one-dimensional')
 for k in ['original_T0','baseline_FE_MPa','baseline_prediction_MPa']:
  if a[k].shape!=(n,) or not np.isfinite(a[k]).all():raise ValueError('Invalid shape or nonfinite array: '+k)
 w=a['original_T0']
 if np.any(w<=0) or norm(a['baseline_FE_MPa'],w)==0:raise ValueError('Positive areas and nonzero reference required')
 for k in ['High95','Q99']:
  if a[k].shape!=(n,) or a[k].dtype.kind!='b' or not a[k].any():raise ValueError('Nonempty original boolean mask required: '+k)
 reg=str(a['regularization'].item())
 if reg not in ['primary_material_T2','secondary_current_distance_T2']:raise ValueError('Declare the original T2 definition; no implicit target conversion is provided')
 result=dict(regularization=reg,query_count=n,absolute=absolute(a['baseline_prediction_MPa'],a['baseline_FE_MPa'],w,a,a['baseline_FE_MPa']),scope='Saved fields only; correspondence and geometry certificates must be supplied separately. No aggregate MRAF pass.',not_assessed=['D1 geometric fidelity','D3 eligible paired ranking','D5 observation robustness','D6 comparative noninferiority'])
 # Retain the early diagnostic distinctly; the final guard uses the original FE99 threshold.
 result['absolute']['Q99_missed_fraction_FE95_legacy_diagnostic']=result['absolute'].pop('Q99_missed_fraction')
 result['absolute'].update(original_q99_guard(a['baseline_prediction_MPa'],a['baseline_FE_MPa'],w,a['Q99']))
 if 'delta_FE_MPa' in a or 'delta_prediction_MPa' in a:
  for k in ['delta_FE_MPa','delta_prediction_MPa','resolved_sign_mask','FE_screen_norm','software_screen_MPa']:
   if k not in a:raise ValueError('Incomplete response inputs: '+k)
  for k in ['delta_FE_MPa','delta_prediction_MPa']:
   if a[k].shape!=(n,) or not np.isfinite(a[k]).all():raise ValueError('Invalid response: '+k)
  if a['resolved_sign_mask'].shape!=(n,) or a['resolved_sign_mask'].dtype.kind!='b':raise ValueError('Resolved sign mask must be the original boolean screen')
  u=float(a['FE_screen_norm']);soft=float(a['software_screen_MPa'])
  if not np.isfinite([u,soft]).all() or min(u,soft)<0 or norm(a['delta_FE_MPa'],w)==0:raise ValueError('Invalid screens or zero response')
  result['response']=response(a['delta_prediction_MPa'],a['delta_FE_MPa'],w,a['resolved_sign_mask'],soft,u)
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
 result=assess(args.input);args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8');print('Saved-field assessment written:',args.output)
