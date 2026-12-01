"""Data-based redraw recipes. Original manuscript PNGs remain the exact reference assets."""
from pathlib import Path
import json,csv
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch
from common import ROOT,evaluation,rows,field,quantile
C={'N1':'#d62728','N2':'#9467bd','N3':'#8c564b','N2-C':'#9467bd','N3-C':'#8c564b','B0_CONSTANT':'#1f77b4','B1_GEOMETRY_RIDGE':'#ff7f0e','B2_GEOMETRY_XGBOOST':'#2ca02c'}
def frame(rel):return pd.read_csv(ROOT/rel,keep_default_na=False)
def subset(df,**kw):
 for k,v in kw.items():df=df[df[k].astype(str)==str(v)]
 return df

def redraw(number,data_root,results):
 plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
 ev=lambda sid:evaluation(sid,str(data_root));tri=lambda sid:np.load(Path(data_root)/'surfaces'/(sid+'.npz'))['triangles']
 def surface(ax,sid,v,**kwargs):
  g=ev(sid);im=ax.tripcolor(g['xyz'][:,0],g['xyz'][:,1],tri(sid),v,shading='gouraud',rasterized=True,**kwargs);ax.set_aspect('equal');ax.set_xlabel('X (mm)');ax.set_ylabel('Y (mm)');return im
 if number==2:
  sid='G07-V1-S355-AW';g=ev(sid);k=g['core']&g['common'];x=g['xyz'][k];w=g['area'][k];m1=g['M1'][k];m2=g['M2'][k];fig,aa=plt.subplots(2,3,figsize=(10,6));lo=min(m1.min(),m2.min());hi=max(m1.max(),m2.max())
  for ax,v,title in zip(aa.flat[:3],[m1,m2,abs(m1-m2)],['M1 T2','M2 T2','Absolute difference']):im=ax.scatter(x[:,0],x[:,1],c=v,s=.6,rasterized=True,vmin=0 if title=='Absolute difference' else lo,vmax=None if title=='Absolute difference' else hi);ax.set_aspect('equal');ax.set_title(title);fig.colorbar(im,ax=ax,label='MPa')
  for v,label in [(m1,'M1'),(m2,'M2')]:s=np.argsort(v,kind='stable');aa[1,0].plot(v[s],np.cumsum(w[s])/w.sum(),label=label)
  aa[1,0].legend();aa[1,0].set(xlabel='T2 (MPa)',ylabel='Cumulative area fraction');h1=m1>=quantile(m1,w,.95);h2=m2>=quantile(m2,w,.95)
  for mask,label,color in [(h1&~h2,'M1 only','orange'),(h2&~h1,'M2 only','blue'),(h1&h2,'Intersection','purple')]:aa[1,1].scatter(x[mask,0],x[mask,1],s=.8,label=label,c=color,rasterized=True)
  aa[1,1].set_aspect('equal');aa[1,1].legend(fontsize=7);aa[1,2].axis('off');v=pd.read_csv(results/'MESH_CONSISTENCY.csv');r=v[v.source_id==sid].iloc[0];aa[1,2].table(cellText=[['L2','<=0.020',f'{r.L2:.6f}'],['Regional L2','<=0.030',f'{r.worst_regional_L2:.6f}'],['High95 IoU','>=0.800',f'{r.High95_IoU:.6f}'],['Coverage','>=0.990',f'{r.coverage:.6f}']],colLabels=['Measure','Gate','G07'],loc='center');return fig
 if number==3:
  df=pd.read_csv(results/'MESH_CONSISTENCY.csv');fig,aa=plt.subplots(1,2,figsize=(8,4));i=np.arange(len(df));aa[0].scatter(df.L2,i,label='Whole field');aa[0].scatter(df.worst_regional_L2,i,marker='s',label='Worst region');aa[0].axvline(.02,ls='--',c='k');aa[0].axvline(.03,ls=':',c='k');aa[0].legend();aa[1].scatter(df.High95_IoU,i);aa[1].axvline(.8,ls='--',c='k')
  for ax in aa:ax.set_yticks(i,df.source_id.str.split('-').str[0])
  aa[0].set_xlabel('M1–M2 normalized L2');aa[1].set_xlabel('M1–M2 High95 IoU');return fig
 if number==4:
  sid='G07-V1-S355-AW';g=ev(sid);x=g['xyz'];cov=frame('results/reference/ORIGINAL_WINDOW_COVERAGE.csv');fig,aa=plt.subplots(2,2,figsize=(8,6));corex=x[g['core'],0];start=corex.min()
  for ax,tile in zip(aa.flat,[None,0,2,4]):
   im=surface(ax,sid,x[:,2],cmap='cividis');tiles=range(5) if tile is None else [tile]
   if tile is not None:
    r=subset(cov,source_id=sid,condition='X43',tile=tile).iloc[0];lo=float(r.actual_X_min_mm);hi=float(r.actual_X_max_mm)
    for a,b in [(x[:,0].min(),lo),(hi,x[:,0].max())]:ax.add_patch(Rectangle((a,x[:,1].min()),b-a,np.ptp(x[:,1]),color='.88',zorder=3))
   for t in tiles:
    lo=start+8*t;hi=min(lo+8,corex.max());ax.add_patch(Rectangle((lo,x[g['core'],1].min()),hi-lo,np.ptp(x[g['core'],1]),fill=False,ls='--',ec='white',zorder=4))
   ax.set_title('FULL' if tile is None else 'X43 tile '+str(tile))
  fig.colorbar(im,ax=list(aa.flat),label='Measured Z (mm)',shrink=.6);return fig
 if number==5:
  fig,ax=plt.subplots(figsize=(9,3));ax.set_axis_off();ax.set(xlim=(0,1),ylim=(0,1))
  boxes=[(.01,.35,.13,.3,'19 geometry\nchannels'),(.20,.35,.15,.3,'Shared encoder\nwidth24'),(.43,.63,.23,.3,'3 ×16 neighbors\nlocal attention'),(.43,.08,.23,.3,'4096 visible points\nmean context'),(.73,.35,.13,.3,'Fusion\nLayerNorm'),(.92,.35,.07,.3,'T2')]
  for x,y,w,h,label in boxes:ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.005',fc='#f3f6f8',ec='#647684'));ax.text(x+w/2,y+h/2,label,ha='center',va='center')
  for p,q in [((.14,.5),(.20,.5)),((.35,.56),(.43,.76)),((.35,.44),(.43,.23)),((.66,.76),(.73,.56)),((.66,.23),(.73,.44)),((.86,.5),(.92,.5))]:ax.annotate('',q,p,arrowprops={'arrowstyle':'->'})
  return fig
 if number==8:
  cells=['F000','F100','F010','F001','F110','F101','F011','F111'];v=np.array([[int(c[j]) for c in cells] for j in [1,2,3]]);fig,ax=plt.subplots(figsize=(8,2.7));ax.imshow(v,cmap='Blues',vmin=0,vmax=1,aspect='auto');ax.set_xticks(range(8),cells);ax.set_yticks(range(3),['A centering','B spans','C normals'])
  for i in range(3):
   for j in range(8):ax.text(j,i,str(v[i,j]),ha='center',va='center',color='white' if v[i,j] else 'black')
  return fig
 if number==9:
  sid='G07-V1-S355-AW';g=ev(sid);x=g['xyz'];win=frame('results/reference/observation/WINDOWS.csv');r=subset(win,source_id=sid,window='LEFT').iloc[0];q=np.load(Path(data_root)/'fixed_width/geometry'/sid/'QUERIES.npz')['xyz'];m=pd.read_csv(results/'MACRO_METRICS.csv',keep_default_na=False);fig,aa=plt.subplots(1,3,figsize=(10,4))
  for j,ax in enumerate(aa):
   im=surface(ax,sid,x[:,2],cmap='cividis')
   if j:ax.add_patch(Rectangle((float(r.X_max_mm),x[:,1].min()),x[:,0].max()-float(r.X_max_mm),np.ptp(x[:,1]),fc='.9',zorder=3))
   ax.add_patch(Rectangle(q[:,:2].min(0),np.ptp(q[:,0]),np.ptp(q[:,1]),fill=False,ec='#bd4d14',ls='--',zorder=4));w,pol=[('FULL','REUSED'),('LEFT','NATIVE'),('LEFT','ORACLE_ABC')][j];val=subset(m,experiment='fixed_width',model='N1',condition=w,policy=pol).iloc[0].L2;ax.set_title(['FULL','Restricted, native','Same support, FULL-ABC'][j]);ax.text(.5,-.45,f'L2 = {float(val):.4f}',transform=ax.transAxes,ha='center')
  fig.subplots_adjust(bottom=.3);return fig
 if number==10:
  m=frame('results/reference/observation/FIELD_METRICS_MACRO.csv');t=frame('results/reference/observation/COMMON_THRESHOLD_MACRO.csv');fig,aa=plt.subplots(1,2,figsize=(9,4))
  for j,model in enumerate(['N1','N2','N3']):
   for policy,offset,filled in [('NATIVE',-.06,True),('ORACLE_ABC',.06,False)]:
    if model=='N3' and policy=='ORACLE_ABC':continue
    xx=[];yy=[]
    for k,w in enumerate(['FULL','LEFT','HEIGHT_CENTER','RIGHT']):
     z=subset(m,cohort='CONTROLLED',model=model,window=w,policy='REUSED' if w=='FULL' else policy)
     if not len(z) or (w=='FULL' and not filled):continue
     xx.append(k+(j-1)*.18+offset);yy.append(float(z.iloc[0].L2))
    aa[0].scatter(xx,yy,c=C[model] if filled else 'white',edgecolors=C[model],marker=['o','s','^'][j],label=model+' '+policy)
   for k,w in enumerate(['FULL','X50','X43']):z=subset(t,cohort='HISTORICAL',model=model,window=w,threshold='FE_CORE_Q99').iloc[0];aa[1].scatter(k+(j-1)*.16,100*float(z.missed_fraction),c=C[model])
  aa[0].set_xticks(range(4),['FULL','Left','Center','Right']);aa[0].set_ylabel('Normalized L2 on shared queries');aa[1].set_xticks(range(3),['FULL','X50','X43']);aa[1].set_ylabel('Whole-core FEQ99 area missed (%)');aa[1].set_ylim(0,102);aa[0].legend(fontsize=6);return fig
 if number==11:
  f=frame('results/reference/factorial/EQUAL_PLATE_EFFECTS.csv');fig,aa=plt.subplots(1,2,figsize=(9,3.5))
  for j,(model,cond) in enumerate([('N1','X43'),('N1','X50'),('N2','X43'),('N2','X50')]):
   z=subset(f,model=model,condition=cond);z=z.set_index('effect').loc[['A','B','C']]
   for ax,k in zip(aa,['L2','high95_IoU']):ax.scatter(np.arange(3)+(j-1.5)*.10,z[k].astype(float),c=C[model],marker='o' if cond=='X43' else 'D',label=model+' '+cond)
  for ax,k in zip(aa,['Normalized L2','High95 IoU']):ax.axhline(0,c='.5',lw=.8);ax.set_xticks(range(3),['A','B','C']);ax.set_ylabel('Main-effect contrast in '+k)
  aa[0].legend(fontsize=7,ncol=2);return fig
 if number==12:
  df=pd.read_csv(results/'MACRO_METRICS.csv',keep_default_na=False);fig,aa=plt.subplots(1,2,figsize=(9,3.5))
  for model in ['B0_CONSTANT','B1_GEOMETRY_RIDGE','B2_GEOMETRY_XGBOOST','N1','N2','N3']:
   xx=[];v=[[],[]]
   for i,cond in enumerate(['FULL','X50','X43']):
    z=subset(df,experiment='canonical',model=model,condition=cond)
    if len(z):xx.append(i);v[0].append(float(z.iloc[0].L2));v[1].append(float(z.iloc[0].High95_IoU))
   for ax,yy in zip(aa,v):ax.plot(xx,yy,'o-' if len(xx)>1 else 'o',c=C[model],label=model)
  for ax,label in zip(aa,['Area-weighted normalized L2','High95 IoU']):ax.set_xticks(range(3),['FULL','X50','X43']);ax.set_ylabel(label)
  aa[1].set_ylim(0,1);aa[0].legend(fontsize=6,ncol=2);return fig
 if number==13:
  registry=rows(ROOT/'reproducibility/PREDICTION_INDEX.csv');fig,aa=plt.subplots(4,3,figsize=(9,9));seed='20261021'
  for block,sid in enumerate(['G07-V1-S355-AW','X23-V1-S355-AW']):
   vals=[];g=ev(sid);y=g['M2'][g['core']&g['common']];x=g['xyz'][g['core']&g['common']];vals.append(y)
   for model in ['N2','N3']:
    r=next(a for a in registry if a['experiment']=='canonical' and a['model']==model and a['source_id']==sid and a['seed']==seed and a['condition']=='FULL');p,_,_,xx,_,_=field(r,data_root);assert np.array_equal(x,xx);vals.append(p)
   lo=min(v.min() for v in vals);hi=max(v.max() for v in vals)
   for j,v in enumerate(vals):ax=aa[2*block,j];im=ax.scatter(x[:,0],x[:,1],c=v,s=.5,vmin=lo,vmax=hi,rasterized=True);ax.set_title(sid.split('-')[0]+' '+['FE T2','N2','N3'][j]);ax.set_aspect('equal');fig.colorbar(im,ax=ax,label='MPa')
   err=max(abs(vals[1]-y).max(),abs(vals[2]-y).max())
   for j,p in enumerate(vals[1:]):ax=aa[2*block+1,j];im=ax.scatter(x[:,0],x[:,1],c=p-y,s=.5,cmap='coolwarm',vmin=-err,vmax=err,rasterized=True);ax.set_aspect('equal');fig.colorbar(im,ax=ax,label='Error (MPa)')
   aa[2*block+1,2].axis('off')
  return fig
 if number==14:
  fig,aa=plt.subplots(3,2,figsize=(8,8));sr=rows(ROOT/'results/reference/observation/SOURCE_REGISTRY.csv')
  for i,sid in enumerate(['G07-V1-S355-AW','X10-V1-S355-AW','X23-V1-S355-AW']):
   g=ev(sid);x=g['xyz'];datum=json.loads(next(a['datum_json'] for a in sr if a['source_id']==sid));rel=(x-np.array([datum['origin_X_mm'],datum['origin_Y_mm'],datum['intercept_Z_mm']]))@np.array(datum['plane_normal']);im=surface(aa[i,0],sid,rel);fig.colorbar(im,ax=aa[i,0],label='Normal relief (mm)');k=g['core']&g['common'];v=g['M2'][k];xx=x[k];im=aa[i,1].scatter(xx[:,0],xx[:,1],c=v,s=.6,rasterized=True);high=v>=quantile(v,g['area'][k],.95);aa[i,1].scatter(xx[high,0],xx[high,1],c='magenta',s=.8,rasterized=True);aa[i,1].set_aspect('equal');aa[i,0].set_title(sid);fig.colorbar(im,ax=aa[i,1],label='T2 (MPa)')
  return fig
 if number==15:
  rank=frame('results/reference/geometry_controls/THRESHOLD_ROBUSTNESS_MACRO_SEED.csv');common=frame('results/reference/geometry_controls/REFERENCE_THRESHOLD_MACRO_SEED.csv');fig,aa=plt.subplots(2,3,figsize=(9,5))
  for i,cond in enumerate(['FULL','X50','X43']):
   for model in ['N1','N2','N3']:
    for ax,df,scheme in [(aa[0,i],rank,'RANK_BUDGET'),(aa[1,i],common,'REFERENCE_THRESHOLD_DIAGNOSTIC_ONLY')]:
     z=subset(df,model=model,condition=cond,scheme=scheme).copy();z['IoU']=z.IoU.astype(float);z['budget']=z.budget.astype(float);m=z.groupby('budget').IoU.mean();ax.plot(m.index*100,m.values,'o-',c=C[model],label=model);ax.scatter(z.budget*100,z.IoU,c=C[model],s=8,alpha=.5);ax.set_ylim(0,.8);ax.set_title(cond+(' rank budget' if ax is aa[0,i] else ' common FE threshold'));ax.set_xlabel('Reference area (%)');ax.set_ylabel('Area IoU')
  aa[0,0].legend(fontsize=7);return fig
 if number==16:
  rank=frame('results/reference/geometry_controls/THRESHOLD_ROBUSTNESS_MACRO.csv');g0=frame('results/reference/geometry_controls/G0_COLLAR_MACRO.csv');g1=frame('results/reference/geometry_controls/G1_GEOMETRY_MACRO.csv');plate=frame('results/reference/geometry_controls/NEURAL_VERSUS_GEOMETRY_PLATE.csv');fig,aa=plt.subplots(1,2,figsize=(9,4))
  for model in ['N1','N2','N3']:
   z=subset(rank,model=model,condition='FULL',scheme='RANK_BUDGET').sort_values('budget');aa[0].plot(z.budget.astype(float)*100,z.IoU.astype(float),'o-',label=model,c=C[model])
  for df,name in [(g0,'G0 unequal area'),(g1,'G1 matched area')]:z=subset(df,condition='FULL').sort_values('budget');aa[0].plot(z.budget.astype(float)*100,z.IoU.astype(float),'o--',label=name)
  aa[0].legend(fontsize=6);aa[0].set(xlabel='Reference area (%)',ylabel='FULL rank IoU')
  for j,b in enumerate([.01,.05,.1]):
   z=subset(plate,model='N3',condition='FULL',geometry_model='G1_GEOMETRY_TRANSITION_RANKING',budget=b).set_index('plate').loc[['C','E','G','H','X']];aa[1].bar(np.arange(5)+(j-1)*.24,z.delta_IoU.astype(float),width=.23,label=str(int(b*100))+'%')
  aa[1].set_xticks(range(5),['C','E','G','H','X']);aa[1].set_ylabel('FULL N3 minus G1 area IoU');aa[1].legend();return fig
 if number in [17,18]:
  df=frame('results/reference/critical/METRICS_MACRO.csv');seeds=frame('results/reference/critical/METRICS_MACRO_SEED.csv');cols=['L2','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio'];labels=['Normalized L2','High95 IoU','FE Q99 area missed (%)','FP / reference FE Q99 area'];count=4 if number==17 else 3;fig,aa=plt.subplots(2,2,figsize=(8,6)) if count==4 else plt.subplots(1,3,figsize=(10,3.7));axes=list(np.asarray(aa).flat)
  for ax,col,label,factor in zip(axes,cols[:count],labels[:count],[1,1,100,1]):
   for j,model in enumerate(['N2','N2-C','N3','N3-C']):
    yy=[]
    for i,cond in enumerate(['FULL','X50','X43']):
     z=subset(df,model=model,cohort='STANDARD',condition=cond).iloc[0];yy.append(float(z[col])*factor)
     zz=subset(seeds,model=model,cohort='STANDARD',condition=cond)
     ax.scatter(np.full(len(zz),i+(j-1.5)*.14),zz[col].astype(float)*factor,c=C[model],s=6,alpha=.5)
    ax.scatter(np.arange(3)+(j-1.5)*.14,yy,facecolors=C[model] if model.endswith('-C') else 'white',edgecolors=C[model],marker='s' if model.startswith('N2') else '^',s=35,label=model)
   ax.set_xticks(range(3),['FULL','X50','X43']);ax.set_ylabel(label);ax.set_ylim(bottom=0);ax.grid(axis='y',c='.9')
   if col=='High95_IoU':ax.set_ylim(0,1)
  axes[0].legend(fontsize=7);return fig
 if number==19:
  df=frame('results/reference/critical/METRICS_PLATE_SEED.csv');df=subset(df,cohort='STANDARD',condition='FULL');cols=['Q99_missed_fraction','Q99_FP_ref_ratio'];df[cols]=df[cols].apply(pd.to_numeric);df=df.groupby(['model','plate'])[cols].mean();fig,ax=plt.subplots(figsize=(7,4.5))
  for plate in ['C','E','G','H','X']:
   a=df.loc[('N3',plate)];b=df.loc[('N3-C',plate)];p=(a.Q99_FP_ref_ratio,100*a.Q99_missed_fraction);q=(b.Q99_FP_ref_ratio,100*b.Q99_missed_fraction);ax.annotate('',q,p,arrowprops={'arrowstyle':'->','color':'.5'});ax.scatter(*p,marker='^',facecolors='white',edgecolors=C['N3']);ax.scatter(*q,marker='^',c=C['N3']);ax.annotate(plate,q,xytext=(4,4),textcoords='offset points')
  ax.set(xlabel='False-positive / reference FE Q99 area',ylabel='FE Q99 area missed (%)',xlim=(0,None),ylim=(0,105));return fig
 raise NotImplementedError('Exact saved raster is the declared source for figure '+str(number))
