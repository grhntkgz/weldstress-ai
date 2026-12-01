from pathlib import Path
import json,csv,numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R=Path(__file__).resolve().parents[1];O=R.parent;B=O/'WeldStressAI_ControlledObservation_20261130';C=O/'WeldStressAI_CriticalAware_Method_20261130';rows=lambda p:list(csv.DictReader(p.open(encoding='utf-8-sig')))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
a=next(x for x in rows(B/'SOURCE_REGISTRY.csv') if x['source_id']=='G07-V1-S355-AW');g=np.load(a['geometry_path']);x=g['xyz'];q=np.load(B/'geometry/G07-V1-S355-AW/QUERIES.npz')['xyz'];w=next(x for x in rows(B/'WINDOWS.csv') if x['source_id']=='G07-V1-S355-AW' and x['window']=='LEFT');lims=(float(w['X_min_mm']),float(w['X_max_mm']));n=json.loads((R/'evidence/VERIFIED_NUMBERS.json').read_text());fig,axes=plt.subplots(1,3,figsize=(9.0,4.2))
for j,ax in enumerate(axes):
 cm=ax.tripcolor(x[:,0],x[:,1],g['triangles'],x[:,2],cmap='cividis',shading='gouraud',rasterized=True,vmin=x[:,2].min(),vmax=x[:,2].max())
 if j:
  ax.add_patch(Rectangle((lims[1],x[:,1].min()),x[:,0].max()-lims[1],np.ptp(x[:,1]),facecolor='.91',edgecolor='none',zorder=3))
 ax.add_patch(Rectangle((q[:,0].min(),q[:,1].min()),np.ptp(q[:,0]),np.ptp(q[:,1]),facecolor='none',edgecolor='#c75013',ls='--',lw=1.3,zorder=4))
 ax.set_aspect('equal');ax.set_xlabel('X (mm)');ax.set_ylabel('Y (mm)' if j==0 else '');ax.set_xlim(x[:,0].min(),x[:,0].max());ax.set_ylim(x[:,1].min(),x[:,1].max());ax.tick_params(labelsize=9)
 ax.set_title(['(a) FULL','(b) Restricted, native','(c) Same restricted support'][j],fontsize=10,fontweight='bold',pad=8)
 ax.text(.5,-.38,['FULL descriptors','Recomputed descriptors','FULL-derived A, B and C'][j],ha='center',va='top',transform=ax.transAxes,fontsize=9)
 ax.text(.5,-.59,'L2 = '+[f"{n['control_FULL']:.4f}",f"{n['control_LEFT']:.4f}",f"{n['control_SUBSTITUTION']:.4f}"][j],ha='center',va='top',transform=ax.transAxes,fontweight='bold',fontsize=11)
fig.text(.5,.96,'Fixed N1 checkpoint, query coordinates, FE references and T0 evaluation weights',ha='center',fontsize=10)
fig.text(.5,.14,'Dashed outline: identical shared-query support (17,955 points per specimen)',ha='center',fontsize=9,color='#9a3c0b')
fig.text(.5,.075,'Geometry illustration: G07. L2 values: equal-plate, two-seed means across all 13 specimens.',ha='center',fontsize=8.5)
fig.text(.5,.025,'Grey: excluded surface. Panel (c) is a privileged diagnostic, using the same visible mesh as (b).',ha='center',fontsize=8.5)
cbax=fig.add_axes([.39,.865,.22,.02]);cb=fig.colorbar(cm,cax=cbax,orientation='horizontal');cb.ax.tick_params(labelsize=7,pad=1);cb.set_label('Measured Z (mm)',fontsize=8,labelpad=1)
fig.subplots_adjust(left=.075,right=.985,bottom=.40,top=.83,wspace=.30)
for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_4_Controlled_Representation.'+ext),dpi=400,facecolor='white')
plt.close(fig)
# Four jointly relevant outcomes from existing results; no new fields or thresholds.
m=pd.read_csv(C/'METRICS_MACRO.csv');ss=pd.read_csv(C/'METRICS_MACRO_SEED.csv');fig,axs=plt.subplots(2,2,figsize=(7.8,5.4));models=['N2','N2-C','N3','N3-C'];colors=['#9467bd','#9467bd','#8c564b','#8c564b'];markers=['s','s','^','^'];conditions=['FULL','X50','X43']
for ax,k,label,factor in zip(axs.flat,['L2','High95_IoU','Q99_missed_fraction','Q99_FP_ref_ratio'],['Normalized L2','High95 IoU','FE Q99 area missed (%)','False-positive area / FE Q99 area'],[1,1,100,1]):
 for j,model in enumerate(models):
  off=(j-1.5)*.14;vals=[]
  for i,c in enumerate(conditions):
   row=m[(m.model==model)&(m.cohort=='STANDARD')&(m.condition==c)].iloc[0];vals.append(row[k]*factor)
   for sj,(_,z) in enumerate(ss[(ss.model==model)&(ss.cohort=='STANDARD')&(ss.condition==c)].sort_values('seed').iterrows()):ax.scatter(i+off+(sj-.5)*.025,z[k]*factor,c=colors[j],marker='.',s=9,alpha=.5)
  ax.scatter(np.arange(3)+off,vals,facecolors=colors[j] if model.endswith('-C') else 'white',edgecolors=colors[j],marker=markers[j],s=40,label=model,zorder=3)
 ax.set_xticks(range(3),conditions);ax.set_ylabel(label,fontsize=9.5);ax.set_ylim(bottom=0);ax.grid(axis='y',color='.9');ax.set_axisbelow(True);ax.tick_params(labelsize=9)
axs[0,1].set_ylim(0,1);axs[1,0].set_ylim(0,102)
for j,ax in enumerate(axs.flat):ax.set_title('('+chr(97+j)+')',loc='left',fontweight='bold')
h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,ncol=4,loc='lower center',frameon=False);fig.subplots_adjust(left=.12,right=.97,top=.94,bottom=.12,wspace=.40,hspace=.50)
for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_8_Critical_Loss_Tradeoffs.'+ext),dpi=400,facecolor='white')
plt.close(fig);print('TWO_SCIENTIFIC_FIGURES_EXPORTED_FROM_VERIFIED_EXISTING_RESULTS')
