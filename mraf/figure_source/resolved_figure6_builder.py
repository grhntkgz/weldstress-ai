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
OUT=D/'Publication_Quality_Figures';OUT.mkdir(exist_ok=True)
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
 fig.savefig(OUT/f'Figure_{num:02d}_{name}.png',dpi=450,facecolor='white')
 for ext in ('pdf','svg'):fig.savefig(OUT/f'Figure_{num:02d}_{name}.{ext}',facecolor='white')
 records.append(dict(number=num,stem=f'Figure_{num:02d}_{name}',description=desc,width_inches=fig.get_figwidth(),height_inches=fig.get_figheight(),dpi=450))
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
ax=fig.add_subplot(gs[1,2]);ax.axis('off');ax.text(0,.98,'(e) Identifiability limits',weight='bold',fontsize=9,va='top');ax.text(0,.80,'Six interventions\nSource + XY: 1 residual df\n+ XY interaction: 0 df\n\nHistorical template gaps\ncan dominate critical error.\n\n0.60 mm domain:\n3 unsupported queries;\nincomplete support.',fontsize=8,va='top',linespacing=1.45)
fig.subplots_adjust(left=.09,right=.96,bottom=.09,top=.93)
save(fig,6,'Templates_and_Identifiability','Saved FE and residual fields; hatched unavailable historical support is not physical zero. Covered local residuals are not geometry-specific causal evidence.')

