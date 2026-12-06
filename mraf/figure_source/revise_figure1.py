"""Revised methodological overview from unchanged saved geometry/FE; no simulation."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from pathlib import Path
import json,hashlib,shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Line3DCollection
D=Path(__file__).resolve().parent;A=D.parent;OLD=A/'18_manuscript_development';F=D/'Publication_Quality_Figures';F.mkdir(exist_ok=True)
inputs={}
def use(p):p=Path(p);inputs[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest();return p
def load(p):return np.load(use(p))
def read(p):return json.loads(use(p).read_text(encoding='utf-8-sig'))
oldindex=read(OLD/'Publication_Quality_Figures/FIGURE_INDEX.json')['figures'];entries=[]
for e in oldindex:
 if e['number']==1:continue
 for ext in ('png','pdf','svg'):
  p=OLD/'Publication_Quality_Figures'/(e['stem']+'.'+ext);shutil.copyfile(use(p),F/p.name)
 entries.append(e)
geo=load('E:/welding/outputs/WeldStressAI_PlateHeldOutAI_PhaseR8E13/02_geometry/C02-V1-S355-AW.npz')
field=load('E:/welding/_mrglB_exec/C02/M2/SITE0_N010/SIGNED_FE_RESPONSE_FIELDS.npz')
binding=next(x for x in read(A/'11_region_agnostic_design/REUSABLE_NATIVE_REFERENCE_BINDINGS.json')['bindings'] if x['source'].startswith('C02-') and x['level']=='M2')
mesh=load(binding['mesh'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'axes.labelsize':9,'axes.titlesize':9.5,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
fig=plt.figure(figsize=(7.2,6.15))
def image(ax,xy,v,title,cmap,units,vmin=None,vmax=None):
 ux=np.unique(xy[:,0]);uy=np.unique(xy[:,1]);order=np.lexsort((xy[:,1],xy[:,0]));assert len(ux)*len(uy)==len(xy)
 im=ax.imshow(v[order].reshape(len(ux),len(uy)).T,origin='lower',extent=[ux.min(),ux.max(),uy.min(),uy.max()],aspect='auto',cmap=cmap,interpolation='nearest',vmin=vmin,vmax=vmax)
 ax.set_title(title,loc='left');ax.set_xlabel('X (mm)');ax.set_ylabel('Y (mm)');ax.tick_params(labelsize=8.5)
 cb=fig.colorbar(im,ax=ax,fraction=.055,pad=.045);cb.set_label(units,fontsize=8.5);cb.ax.tick_params(labelsize=8)
ax=fig.add_axes([.08,.69,.23,.245]);image(ax,geo['xyz'][:,:2],geo['xyz'][:,2],'(a) Processed measured front','viridis','Z (mm)')
q=field['baseline_measured_xyz'];ax.add_patch(Rectangle(q[:,:2].min(0),np.ptp(q[:,0]),np.ptp(q[:,1]),fill=False,ls='--',ec='black',lw=.8))
ax=fig.add_axes([.385,.69,.23,.245],projection='3d');x=mesh['xyz'];t=mesh['tet10'];idx=np.arange(0,len(t),max(1,len(t)//350));corn=t[idx,:4];edges=np.array([[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]])
segments=x[corn[:,edges]].reshape(-1,2,3);lc=Line3DCollection(segments,colors='#4D6D85',linewidths=.22,alpha=.35);lc.set_rasterized(True);ax.add_collection3d(lc)
ii=np.arange(0,len(x),max(1,len(x)//2000));ax.scatter(x[ii,0],x[ii,1],x[ii,2],c=x[ii,2],cmap='viridis',s=.5,rasterized=True)
ax.set_xlim(x[:,0].min(),x[:,0].max());ax.set_ylim(x[:,1].min(),x[:,1].max());ax.set_zlim(x[:,2].min(),x[:,2].max());ax.set_title('(b) Native quadratic volume',loc='left');ax.view_init(22,-60);ax.set_box_aspect([1.5,1,.65]);ax.set_xlabel('');ax.set_ylabel('');ax.set_zlabel('');ax.tick_params(labelsize=8,pad=0)
ax.text2D(.02,-.10,'X, Y, Z: mm\nRear and BVP: assumed',transform=ax.transAxes,fontsize=8.5)
ax=fig.add_axes([.72,.69,.20,.245]);image(ax,q[:,:2],field['baseline_T2_MPa'],'(c) Saved FE reference','viridis','T2 (MPa)',0,160)
flow=fig.add_axes([.07,.35,.87,.235]);flow.axis('off');flow.set_xlim(-.025,1.025);flow.set_ylim(-.15,1.15)
flow.text(.5,1.08,'Controlled comparisons at the same material-point queries',ha='center',fontsize=10,weight='bold')
for y,left,right in [(.56,'Observation-only change\nSame FE geometry and loading','Prediction drift and accuracy\nNative / F111 descriptors'),(.06,'Physical geometric change\nPaired FE reference at each mesh','Signed FE / predicted response\nNative / fixed context IDs')]:
 for x0,text in [(.00,left),(.56,right)]:
  flow.add_patch(FancyBboxPatch((x0,y),.44,.33,boxstyle='round,pad=.015',fc='#F0F4F7',ec='#7D91A0',lw=.8));flow.text(x0+.22,y+.165,text,ha='center',va='center',fontsize=9)
 flow.add_patch(FancyArrowPatch((.46,y+.165),(.54,y+.165),arrowstyle='-|>',mutation_scale=12,lw=1,color='#405A6B'))
flow.annotate('',xy=(.5,-.11),xytext=(.5,.04),arrowprops=dict(arrowstyle='-|>',lw=1,color='#405A6B'))
dim=fig.add_axes([.07,.045,.87,.245]);dim.axis('off');dim.set_xlim(-.025,1.025);dim.set_ylim(-.02,1.12);dim.text(.5,1.02,'MRAF: six separate assessments, no aggregate score',ha='center',fontsize=10,weight='bold')
labels=['D1  Geometric\nfidelity','D2  Stress prediction\naccuracy','D3  Mechanical relevance\nranking','D4  Quantitative\nadaptability','D5  Observation\nrobustness','D6  Critical-region\nreliability']
for i,s in enumerate(labels):
 col=i%3;row=i//3;x0=col*.34;y=.54-row*.46
 dim.add_patch(FancyBboxPatch((x0,y),.30,.30,boxstyle='round,pad=.012',fc='#F6F6F6',ec='#7D91A0',lw=.8));dim.text(x0+.15,y+.15,s,ha='center',va='center',fontsize=8.8)
stem='Figure_01_Methodology_and_MRAF'
for ext in ('png','pdf','svg'):fig.savefig(F/(stem+'.'+ext),dpi=450,facecolor='white')
plt.close(fig)
entries.insert(0,dict(number=1,stem=stem,PNG_SHA256=hashlib.sha256((F/(stem+'.png')).read_bytes()).hexdigest(),new_methodological_overview=True))
(F/'FIGURE_INDEX.json').write_text(json.dumps(dict(figures=entries,source_inputs_SHA256=inputs,unchanged_figures=[2,3,4,5,6],no_new_scientific_results=True),indent=2),encoding='utf-8')
print(json.dumps(dict(status='REVISED_FIGURE1_AND_UNCHANGED_OTHER_FIVE_READY',inputs=len(inputs),figures=6,formats=18)))
