"""Unchanged archived bounded-study metric functions; no model/solver imports."""
import numpy as np

def norm(x,w):return float(np.sqrt(np.dot(w,x*x)))

def avg(x,w):return float(np.average(x,weights=w))

def corr(x,y,w):
 x=x-avg(x,w);y=y-avg(y,w);den=norm(x,w)*norm(y,w);return None if den<1e-30 else float(np.dot(w,x*y)/den)

def qtile(x,w,q):
 ix=np.argsort(x);return float(np.interp(q,np.cumsum(w[ix])/w.sum(),x[ix]))

def absolute(x,target,w,masks,base):
 h=masks['High95'];qq=masks['Q99'];threshold=qtile(base,w,.95);high=x>=threshold;union=w[h|high].sum()
 return dict(L2=norm(x-target,w)/norm(target,w),MAE_MPa=avg(abs(x-target),w),High95_MAE_MPa=avg(abs(x[h]-target[h]),w[h]),High95_fixed_threshold_IoU=float(w[h&high].sum()/union) if union else None,Q99_missed_fraction=float(w[qq&~high].sum()/w[qq].sum()),pred_top5_vs_original_High95_IoU=float(w[h&(x>=qtile(x,w,.95))].sum()/w[h|(x>=qtile(x,w,.95))].sum()))

def response(dm,df,w,mask,soft,u):
 nf=norm(df,w);nm=norm(dm,w);err=norm(dm-df,w);sw=w[mask];signed=float(sw[np.sign(dm[mask])==np.sign(df[mask])].sum()/sw.sum()) if sw.sum() else None;den=nf-u
 return dict(response_L2=err/nf,response_MAE_MPa=avg(abs(dm-df),w),FE_response_RMS_MPa=nf/np.sqrt(w.sum()),predicted_response_RMS_MPa=nm/np.sqrt(w.sum()),magnitude_ratio=nm/nf,magnitude_relative_error=abs(nm/nf-1),signed_mean_FE_MPa=avg(df,w),signed_mean_predicted_MPa=avg(dm,w),spatial_correlation=corr(dm,df,w),signed_agreement=signed,resolved_signed_area_fraction=float(sw.sum()/w.sum()),numerical_FE_screen_norm=u,paired_software_screen_MPa=soft,L2_lower_screen=max(0,err-u-soft*np.sqrt(w.sum()))/(nf+u),L2_upper_screen=(err+u+soft*np.sqrt(w.sum()))/den if den>0 else None)

# Canonical FE99 guard: exact assignment expressions from the preserved erratum.
def original_q99_guard(x,base,w,m):
    threshold=qtile(base,w,.99)
    miss=float(w[m&(x<threshold)].sum()/w[m].sum())
    return dict(Q99_original_threshold_missed_fraction=miss,Q99_original_FE_threshold_MPa=threshold)
