"""Publication figures from saved geometry, FE, prediction and verified metric files only."""
import os,sys
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import json,csv,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,FancyBboxPatch
from matplotlib.lines import Line2D

D=Path(__file__).resolve().parent;A=D.parent;R=A.parent;C=R/'12_continuation'
OUT=D/'publication_figures';OUT.mkdir(exist_ok=True)
G=Path('E:/welding/outputs/WeldStressAI_PlateHeldOutAI_PhaseR8E13/02_geometry')
N=Path('E:/welding/_mrglB_exec');M=A/'13_bounded_mrgl/evaluation_float64'
inputs={};plotted=[];records=[]
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
 'pdf.fonttype':42,'svg.fonttype':'none','axes.titlesize':10,'axes.labelsize':9,'legend.fontsize':8})
COL={'PointNet':'#0072B2','EdgeConv':'#D55E00','SurfacePT':'#8E5BB7','N1':'#D55E00','N2':'#0072B2','N3':'#6A8B37'}

def use(p):
 p=Path(p);inputs[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest();return p
def load(p):return np.load(use(p))
def rows(p):
 with use(p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def read(p):return json.loads(use(p).read_text(encoding='utf-8-sig'))
def save(fig,num,name,desc):
 if '--repair16' in sys.argv and num not in (1,6):plt.close(fig);return
 fig.savefig(OUT/f'Figure_{num}_{name}.png',dpi=450,facecolor='white')
 for ext in ('pdf','svg'):fig.savefig(OUT/f'Figure_{num}_{name}.{ext}',facecolor='white')
 records.append(dict(number=num,stem=f'Figure_{num}_{name}',description=desc,width_inches=fig.get_figwidth(),height_inches=fig.get_figheight(),dpi=450))
 plt.close(fig)
def field(s,site):return load(N/s/'M2'/f'SITE{site}_N010/SIGNED_FE_RESPONSE_FIELDS.npz')
protocol=read(A/'11_region_agnostic_design/FROZEN_REGION_AGNOSTIC_PROTOCOL_V1.json')
def centre(s,site):return np.array(next(x['centre_mm'] for x in protocol['active_fields'] if x['source'].startswith(s+'-') and x['level']=='M2' and x['site']==site))
def image(ax,xy,v,title,cmap='coolwarm',vmin=None,vmax=None,cbar=True,label='Signed change in T2 (MPa)'):
 ux=np.unique(xy[:,0]);uy=np.unique(xy[:,1]);assert len(ux)*len(uy)==len(xy)
 order=np.lexsort((xy[:,1],xy[:,0]));arr=np.ma.array(v)[order].reshape(len(ux),len(uy)).T
 im=ax.imshow(arr,origin='lower',extent=[ux.min(),ux.max(),uy.min(),uy.max()],aspect='auto',interpolation='nearest',cmap=cmap,vmin=vmin,vmax=vmax)
 ax.set_title(title,loc='left',pad=6);ax.set_xlabel('X (mm)');ax.set_ylabel('Y (mm)')
 if cbar:
  short='ΔT2 (MPa)' if 'T2' in label else ('ΔZ (mm)' if 'ΔZ' in label else 'Z (mm)')
  cb=ax.figure.colorbar(im,ax=ax,pad=.03,fraction=.045);cb.set_label(short,fontsize=9);cb.ax.tick_params(labelsize=8.5)
 return im
def critical(ax,s,xy):
 mask=load(A/f'12_region_agnostic_execution/presolve/{s}-V1-S355-AW_FROZEN_CRITICAL_MASKS.npz')['High95']
 ux=np.unique(xy[:,0]);uy=np.unique(xy[:,1]);order=np.lexsort((xy[:,1],xy[:,0]));ax.contour(ux,uy,mask[order].reshape(len(ux),len(uy)).T,levels=[.5],colors='black',linewidths=.7)

# 1. Actual measured front and native volume, plus explicitly conceptual assessment dimensions.
geo=load(G/'C02-V1-S355-AW.npz');f=field('C02',0)
b=next(x for x in read(A/'11_region_agnostic_design/REUSABLE_NATIVE_REFERENCE_BINDINGS.json')['bindings'] if x['source'].startswith('C02-') and x['level']=='M2')
mesh=load(b['mesh'])
fig=plt.figure(figsize=(7.6,5.8));gs=fig.add_gridspec(2,3,height_ratios=[1.45,1],hspace=.60,wspace=.60)
ax=fig.add_subplot(gs[0,0]);image(ax,geo['xyz'][:,:2],geo['xyz'][:,2],'(a) Provided scan-derived front','viridis',label='Provided surface Z (mm)')
q=f['baseline_measured_xyz'];ax.add_patch(Rectangle(q[:,:2].min(0),np.ptp(q[:,0]),np.ptp(q[:,1]),fill=False,ls='--',ec='black',lw=.9))
ax=fig.add_subplot(gs[0,1],projection='3d');x=mesh['xyz'];ii=np.arange(0,len(x),max(1,len(x)//8000));ax.scatter(x[ii,0],x[ii,1],x[ii,2],s=.2,c=x[ii,2],cmap='viridis',rasterized=True)
ax.set_title('(b) Native volume',loc='left');ax.set_xlabel('X (mm)',labelpad=-2,fontsize=9);ax.set_ylabel('Y (mm)',labelpad=-2,fontsize=9);ax.set_zlabel('');ax.tick_params(labelsize=8.5,pad=0);ax.set_box_aspect([1.5,1,.6]);ax.view_init(23,-63)
ax.text2D(-.02,-.25,'All axes: mm\nRear / ports: assumed',transform=ax.transAxes,fontsize=9)
ax=fig.add_subplot(gs[0,2]);delta=f['current_measured_xyz'][:,2]-f['baseline_measured_xyz'][:,2]
image(ax,q[:,:2],delta,'(c) Realized ΔZ','viridis',-.10,.00002,label='Material-point ΔZ (mm)');c=centre('C02',0);ax.add_patch(Circle(c,4,fill=False,color='white',lw=.8))
labels=['Geometric\nfidelity','Stress prediction\naccuracy','Mechanical\nrelevance ranking','Quantitative\nmechanical\nadaptability','Observation\nrobustness','Critical-region\nreliability']
boxes=[fig.add_subplot(gs[1,j]) for j in range(3)]
for ax in boxes:ax.axis('off')
for i,label in enumerate(labels):
 ax=boxes[i//2]
 # Each of three cells holds two boxes; diagrams carry no numerical evidence.
 y=.67 if i%2==0 else .15
 ax.add_patch(FancyBboxPatch((.02,y-.10),.96,.34,boxstyle='round,pad=.01',fc='#F0F4F7',ec='#64829A',lw=.8))
 ax.text(.50,y+.07,f'{i+1}. '+label,ha='center',va='center',fontsize=9)
fig.text(.5,.035,'MRAF: proposed application-specific assessment; schematic dimensions below actual geometry panels.',ha='center',fontsize=8)
fig.subplots_adjust(left=.075,right=.90,top=.92,bottom=.12,wspace=.85)
save(fig,1,'MRAF_and_Measured_Geometry','Actual processed scan and native-volume vertices; actual physical source change; conceptual MRAF six dimensions.')
if '--figure1-only' in sys.argv:sys.exit(0)

# 2. Actual signed FE maps and all six numerical response magnitudes.
met=rows(A/'12_region_agnostic_execution/results/ALL24_STRESS_RESPONSE_METRICS.csv');cr=rows(A/'12_region_agnostic_execution/results/ALL48_CRITICAL_REGION_CHANGES.csv')
fig=plt.figure(figsize=(7.6,5.8));gs=fig.add_gridspec(2,2,height_ratios=[1,1.05],hspace=.53,wspace=.44)
for j,site in enumerate([0,2]):
 z=field('G08',site);ax=fig.add_subplot(gs[0,j]);image(ax,z['baseline_measured_xyz'][:,:2],z['delta_primary_MPa'],f'({"ab"[j]}) G08, site {site}',vmin=-7.5,vmax=7.5);critical(ax,'G08',z['baseline_measured_xyz'][:,:2]);ax.add_patch(Circle(centre('G08',site),4,fill=False,color='white',lw=.8))
ax=fig.add_subplot(gs[1,:]);labs=[]
for i,(s,site) in enumerate([(s,j) for s in ['C02','X10','G08'] for j in [0,2]]):
 whole=next(r for r in met if r['source'].startswith(s+'-') and r['level']=='M2' and r['case']==f'SITE{site}_N010' and r['regularization']=='primary')
 high=next(r for r in cr if r['source'].startswith(s+'-') and r['level']=='M2' and r['case']==f'SITE{site}_N010' and r['regularization']=='primary' and r['original_region']=='High95')
 for off,r,key,col,lab in [(-.16,whole,'response_RMS_MPa','#0072B2','Whole P2'),(.16,high,'response_RMS_MPa','#D55E00','Original High95')]:
  v=float(r[key]);ax.bar(i+off,v,.29,color=col,label=lab if i==0 else None);plotted.append(dict(figure=2,panel='c',source=s,site=site,metric=lab,value=v))
 labs.append(s+f' / {site}')
ax.set_xticks(range(6),labs);ax.set_yscale('log');ax.set_ylim(.001,2);ax.set_ylabel('Response RMS (MPa)');ax.set_title('(c) Similar global response can conceal critical-region differences',loc='left');ax.grid(axis='y',alpha=.2);ax.legend(frameon=False,ncol=2,loc='upper left')
fig.subplots_adjust(left=.09,right=.90,bottom=.09,top=.94,wspace=.75)
save(fig,2,'Qualified_FE_Responses','Primary material-patch T2, actual saved G08 fields and six-case RMS; black outlines original High95.')

# 3. All fine-mesh genuine architecture seed/context cases; no feature-variant relabelling.
r=rows(A/'08_synthesis/ALL96_ABSOLUTE_RESPONSE_ERRORS.csv');rr=[x for x in r if x['block']=='GENUINE_ARCHITECTURES' and x['level']=='h0.05']
models=['PA_PointNet_regression','PA_EdgeConv_static_multiscale','PA_SurfacePT'];names=['PointNet-derived','Static EdgeConv','SurfacePT'];seeds=['20261021','20261022'];policies=['NATIVE_RECOMPUTED_CONTEXT_IDS','PAIRED_BASELINE_CONTEXT_SOURCE_IDS_WITH_CURRENT_PHYSICAL_VALUES']
fig,axs=plt.subplots(2,2,figsize=(7.6,5.8));offset=[-.21,-.07,.07,.21]
for row,case in enumerate(['TRANSITION_N010','FAR_N010']):
 for col,key in enumerate(['response_normalized_L2','response_error_RMS_MPa']):
  ax=axs[row,col]
  for i,m in enumerate(models):
   for p,policy in enumerate(policies):
    for k,seed in enumerate(seeds):
     v=next(x for x in rr if x['model']==m and x['case']==case and x['context_policy']==policy and x['seed']==seed)
     ax.scatter(i+offset[p*2+k],float(v[key]),color=['#0072B2','#D55E00'][p],marker=['o','^'][k],s=25,zorder=3)
     plotted.append(dict(figure=3,panel=f'{row}{col}',model=m,policy=policy,seed=seed,case=case,metric=key,value=float(v[key])))
  ax.set_xticks(range(3),['PointNet-\nderived','Static\nEdgeConv','SurfacePT'],fontsize=9);ax.set_xlim(-.5,2.5);ax.set_yscale('log');ax.grid(axis='y',alpha=.2)
  ax.set_title(f'({"abcd"[row*2+col]}) '+('Transition' if row==0 else 'Far parent metal'),loc='left')
  if col==0:
   ax.axhline(.2,c='.3',ls='--',lw=.8);ax.axhline(1,c='.5',ls=':',lw=.8);ax.set_ylim(.15,200);ax.set_ylabel('Response-normalized L2')
  else:
   fe=float(next(x for x in rr if x['case']==case)['FE_response_RMS_MPa']);ax.axhline(fe,c='.5',ls=':',lw=.8);ax.set_ylim(.006,1.2);ax.set_ylabel('Response-error RMS (MPa)');ax.text(.02,.94,f'FE response {fe:.5f} MPa',transform=ax.transAxes,va='top',fontsize=8)
handles=[Line2D([],[],ls='',marker=['o','^'][k],color=['#0072B2','#D55E00'][p],label=f'{"Native" if p==0 else "Fixed IDs, current values"}; seed {k+1}') for p in range(2) for k in range(2)]
fig.legend(handles=handles,ncol=2,loc='upper center',bbox_to_anchor=(.5,1.00),frameon=False)
fig.subplots_adjust(left=.09,right=.97,bottom=.10,top=.84,hspace=.58,wspace=.48)
save(fig,3,'Architecture_and_Context','All genuine-architecture fine-mesh cases, two seeds, native/fixed contexts; dashed .20 guard, dotted zero-response reference/FE RMS.')

# 4. Progressive crops and actual adverse critical cases, all seeds retained.
obs=rows(C/'06_peripheral_digital_cropping/COMPLETE_CASE_METRICS.csv')
fig,axs=plt.subplots(2,2,figsize=(7.6,5.8))
for j,s in enumerate(['C02','X10']):
 sr=[x for x in obs if x['source_id'].startswith(s+'-')];ax=axs[0,j]
 for model,cell,ls in [('N1','F000','-'),('N1','F111','--'),('N2','F000','-'),('N2','F111','--'),('N3','F000',':')]:
  q=[x for x in sr if x['model']==model and x['cell']==cell];xx=sorted(set(float(x['removed_percent']) for x in q));means=[];lo=[];hi=[]
  for v in xx:
   yy=[float(x['drift_percent']) for x in q if float(x['removed_percent'])==v];means.append(np.mean(yy));lo.append(min(yy));hi.append(max(yy))
  ax.plot(xx,means,ls=ls,marker='o' if cell=='F000' else '^',ms=3,lw=1,c=COL[model],label=model+('/native' if cell=='F000' else '/F111'))
  ax.fill_between(xx,lo,hi,color=COL[model],alpha=.08)
 ax.set_title(f'({"ab"[j]}) {s}: observation drift',loc='left');ax.set_xlabel('Removed visible area (%)');ax.set_ylabel('FE-normalized drift (%)');ax.set_ylim(0,18);ax.grid(alpha=.2)
 if j==1:ax.legend(fontsize=8.5,ncol=2,frameon=False,loc='upper left')
 ax=axs[1,j]
 for i,model in enumerate(['N1','N2']):
  for k,seed in enumerate(seeds):
   q=[x for x in sr if x['model']==model and x['seed']==seed];maximum=max(float(x['removed_fraction']) for x in q);z=[x for x in q if float(x['removed_fraction'])==maximum]
   native=next(x for x in z if x['cell']=='F000');full=next(x for x in z if x['cell']=='F111');yy=[float(x['original_High95_MAE_MPa']) for x in [native,full]];off=(k-.5)*.15
   ax.plot([i+off-.10,i+off+.10],yy,c=COL[model],lw=.8);ax.scatter(i+off-.10,yy[0],c=COL[model],marker='o',s=24);ax.scatter(i+off+.10,yy[1],c=COL[model],marker='^',s=27)
 ax.set_xticks([0,1],['N1','N2']);ax.set_xlim(-.5,1.5);ax.set_ylabel('Original High95 MAE (MPa)');ax.set_title(f'({"cd"[j]}) {s}: maximum crop, both seeds',loc='left');ax.grid(axis='y',alpha=.2)
fig.legend(handles=[Line2D([],[],ls='',marker='o',c='.3',label='Native'),Line2D([],[],ls='',marker='^',c='.3',label='F111 (privileged)')],loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,.0),fontsize=9)
fig.subplots_adjust(left=.09,right=.97,bottom=.14,top=.94,wspace=.40,hspace=.58)
save(fig,4,'Observation_and_Critical_Reliability','Progressive crop descriptive seed means/ranges and seedwise maximum-crop critical MAE: circles native, triangles privileged F111.')

# 5. Bounded model results with actual FE and saved prediction difference fields.
resp=rows(M/'results_final/ALL156_RESPONSE_METRICS.csv');ordinary=rows(M/'results_final/ALL90_ORDINARY_STRESS_METRICS.csv')
fig,axs=plt.subplots(2,2,figsize=(7.6,5.8));names=['B0','B1','B2','B3','B4','POSITION_ONLY','TRANSLATED_TEMPLATE'];disp=['B0','B1','B2','B3','B4','XYZ','Template*']
ax=axs[0,0]
for j,site in enumerate([0,2]):
 for i,name in enumerate(names):
  v=next(x for x in resp if x['source'].startswith('X10-') and x['site']==str(site) and x['name']==name and x['regularization']=='primary' and (x['policy']=='NATIVE_CURRENT' or name=='TRANSLATED_TEMPLATE'))
  ax.scatter(i+(j-.5)*.24,float(v['response_L2']),s=26,c=['#0072B2','#D55E00'][j],marker=['o','^'][j],label=f'Site {site}' if i==0 else None)
ax.axhline(.2,c='.3',ls='--',lw=.8);ax.set_xticks(range(7),disp,rotation=35,ha='right',fontsize=8.5);ax.set_ylabel('Response-normalized L2');ax.set_title('(a) X10 response errors',loc='left');ax.legend(frameon=False,fontsize=9)
ax=axs[0,1]
for i,name in enumerate(names[:5]):
 v=next(x for x in ordinary if x['source'].startswith('X10-') and x['name']==name and x['case']=='FULL')
 ax.scatter(float(v['L2']),float(v['High95_MAE_MPa']),s=35,c=plt.cm.tab10(i));ax.annotate(name,(float(v['L2']),float(v['High95_MAE_MPa'])),xytext=(4,2),textcoords='offset points',fontsize=8)
ax.set_xlabel('Ordinary whole-field L2');ax.set_ylabel('Original High95 MAE (MPa)');ax.set_title('(b) Global / critical accuracy',loc='left');ax.grid(alpha=.2);ax.margins(.20)
fe=field('X10',0);p=load(M/'predictions/X10-V1-S355-AW/B3__SITE0__NATIVE_CURRENT.npz');p0=load(M/'predictions/X10-V1-S355-AW/B3__FULL__NATIVE_CURRENT.npz');assert np.array_equal(p['source_ids'],fe['source_ids']) and np.array_equal(p0['source_ids'],fe['source_ids'])
for j,(v,title) in enumerate([(fe['delta_primary_MPa'],'(c) Saved FE response'),(p['pred_MPa']-p0['pred_MPa'],'(d) B3 saved prediction response')]):
 image(axs[1,j],fe['baseline_measured_xyz'][:,:2],v,title,vmin=-9,vmax=9);critical(axs[1,j],'X10',fe['baseline_measured_xyz'][:,:2])
fig.subplots_adjust(left=.09,right=.90,bottom=.09,top=.94,wspace=.75,hspace=.70)
save(fig,5,'Learning_and_Global_Critical_Tradeoff','One-seed bounded test; actual saved prediction differences, not FE-label display. Template* has incomplete historical domain; see Figure6.')

# 6. Historical template-domain diagnostic, no new template fit/interpolation.
target=field('G08',2);train=field('C02',0);derived=load(A/'14_geometry_specific_design/DERIVED_RESIDUAL_FIELDS.npz')
key='G08-V1-S355-AW/SITE2__FROM__C02-V1-S355-AW/SITE0__primary';ix=np.flatnonzero(derived['comparison_keys']==key);assert len(ix)==1
res=derived['residual_MPa'][ix[0]];d=target['delta_primary_MPa'];template=d-res;xy=target['baseline_measured_xyz'][:,:2];mapped=xy-centre('G08',2)+centre('C02',0)
inside=((mapped>=train['baseline_measured_xyz'][:,:2].min(0))&(mapped<=train['baseline_measured_xyz'][:,:2].max(0))).all(1)
tr=rows(A/'14_geometry_specific_design/ALL240_TEMPLATE_RESIDUAL_METRICS.csv');check=next(x for x in tr if x['target_source'].startswith('G08-') and x['target_site']=='2' and x['template_source'].startswith('C02-') and x['template_site']=='0' and x['regularization']=='primary' and x['region']=='FULL_P2')
assert abs(np.sum(target['original_T0'][inside])/np.sum(target['original_T0'])-float(check['template_valid_domain_T0_fraction']))<1e-10
fig=plt.figure(figsize=(7.6,5.6));gs=fig.add_gridspec(2,3,height_ratios=[1,1.0],hspace=.59,wspace=.55)
for j,(v,title) in enumerate([(d,'(a) FE response'),(np.ma.masked_where(~inside,template),'(b) Template'),(np.ma.masked_where(~inside,res),'(c) Residual')]):
 ax=fig.add_subplot(gs[0,j]);im=image(ax,xy,v,title,vmin=-7.5,vmax=7.5,cbar=False,label='Signed T2 (MPa)')
 if j>0:ax.set_ylabel('')
 if j>0:
  ux=np.unique(xy[:,0]);uy=np.unique(xy[:,1]);ord=np.lexsort((xy[:,1],xy[:,0]));ax.contourf(ux,uy,(~inside)[ord].reshape(len(ux),len(uy)).T,levels=[.5,1.5],colors=['#D9D9D9'],hatches=['////'],alpha=.6)
cax=fig.add_axes([.16,.505,.70,.022]);cb=fig.colorbar(im,cax=cax,orientation='horizontal');cb.ax.tick_params(labelsize=9);cax.text(1.02,.4,'ΔT2\n(MPa)',transform=cax.transAxes,fontsize=9,va='center')
ax=fig.add_subplot(gs[1,:2]);
for i,s in enumerate(['C02','X10','G08']):
 vals=[float(x['residual_over_response']) for x in tr if x['cross_source']=='True' and x['regularization']=='primary' and x['region']=='LOCAL_ANALYTIC_R4' and x['target_source'].startswith(s+'-')]
 ax.scatter(i+np.linspace(-.16,.16,len(vals)),vals,s=22,color=['#0072B2','#D55E00','#6A8B37'][i])
ax.set_xticks(range(3),['C02','X10','G08']);ax.set_ylabel('Covered local residual / response');ax.set_title('(d) Resolved residuals on fully covered R4 patches',loc='left');ax.set_ylim(0,.55);ax.grid(axis='y',alpha=.2)
ax=fig.add_subplot(gs[1,2]);ax.axis('off');ax.text(0,.98,'(e) Identifiability limits',weight='bold',fontsize=9,va='top');ax.text(0,.80,'Six interventions\nSource + XY: 1 residual df\n+ XY interaction: 0 df\n\nHistorical template gaps\ncan dominate critical error.\n\n0.60 mm amendment:\n3 unsupported queries;\nbranch terminated.',fontsize=8,va='top',linespacing=1.45)
fig.subplots_adjust(left=.09,right=.96,bottom=.09,top=.93)
save(fig,6,'Templates_and_Identifiability','Saved FE and residual fields; hatched unavailable historical support is not physical zero. Covered local residuals are not geometry-specific causal evidence.')

if '--repair16' in sys.argv:print('FIGURES1_AND6_LAYOUT_REPAIRED');sys.exit(0)
(OUT/'FIGURE_SOURCE_MANIFEST.json').write_text(json.dumps(dict(inputs_SHA256=inputs,figures=records,new_FE=0,new_model_inference=0,new_training=0,new_geometry=0,display_only_operations='Point/node display subsets, regular-grid nearest pixel plotting, subtraction of saved fields, descriptive seed summaries; no model or solver.'),indent=2),encoding='utf-8')
(OUT/'PLOTTED_VALUES.json').write_text(json.dumps(plotted,indent=2),encoding='utf-8')
print(json.dumps(dict(status='SIX_FIGURES_COMPLETE',figures=records,input_files=len(inputs))))
