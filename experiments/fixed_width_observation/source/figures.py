from study import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd,numpy as np
def main():
 R.joinpath('figures').mkdir(exist_ok=True)
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
 m=pd.read_csv(R/'FIELD_METRICS_MACRO.csv');t=pd.read_csv(R/'COMMON_THRESHOLD_MACRO.csv');colors={'N1':'#d62728','N2':'#9467bd','N3':'#8c564b'};shapes={'N1':'o','N2':'s','N3':'^'}
 fig,ax=plt.subplots(1,2,figsize=(9,3.7));order=['FULL','LEFT','HEIGHT_CENTER','RIGHT']
 for j,model in enumerate(colors):
  for policy,off,filled in [('NATIVE',-.07,True),('ORACLE_ABC',.07,False)]:
   if model=='N3' and policy=='ORACLE_ABC':continue
   mm=m[(m.cohort=='CONTROLLED')&(m.model==model)]
   xx=[];yy=[]
   for k,w in enumerate(order):
    z=mm[(mm.window==w)&(mm.policy==('REUSED' if w=='FULL' else policy))]
    if not len(z) or (w=='FULL' and policy=='ORACLE_ABC'):continue
    xx.append(k+(j-1)*.18+off);yy.append(z.iloc[0].L2)
   ax[0].scatter(xx,yy,c=colors[model] if filled else 'white',edgecolors=colors[model],marker=shapes[model],s=35,linewidths=1.2,label=model+(' native' if filled else ' FULL-ABC diagnostic'))
  mm=t[(t.cohort=='HISTORICAL')&(t.model==model)&(t.threshold=='FE_CORE_Q99')]
  for k,w in enumerate(['FULL','X50','X43']):
   z=mm[mm.window==w].iloc[0];ax[1].scatter(k+(j-1)*.16,100*z.missed_fraction,c=colors[model],marker=shapes[model],s=35)
 ax[0].set_xticks(range(4),['FULL','Left','HEIGHT centre','Right']);ax[0].set_ylabel('Normalized L2 on shared query points');ax[0].set_xlabel('FULL reference and 43 mm window placements');ax[0].set_ylim(bottom=0)
 ax[1].set_xticks(range(3),['FULL','X50','X43']);ax[1].set_ylim(0,102);ax[1].set_ylabel('Missed reference area above FE Q99 (%)');ax[1].set_xlabel('Original whole-core observation conditions')
 for i,a in enumerate(ax):a.set_title('('+chr(97+i)+')',loc='left',fontweight='bold');a.grid(axis='y',color='.9',linewidth=.6);a.set_axisbelow(True)
 handles,labels=ax[0].get_legend_handles_labels();fig.legend(handles,labels,ncol=3,loc='lower center',bbox_to_anchor=(.5,-.01),frameon=False,fontsize=8);fig.subplots_adjust(bottom=.31,wspace=.32,left=.08,right=.98,top=.91)
 for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_14_Controlled_Observation_And_Misses.'+ext),dpi=400,facecolor='white')
 plt.close(fig)
 sid='G07-V1-S355-AW';sr,_=registries();r=next(x for x in sr if x['source_id']==sid);g=np.load(r['geometry_path']);x=g['xyz'];q=np.load(R/'geometry'/sid/'QUERIES.npz')['q'];ws=pd.read_csv(R/'WINDOWS.csv');ws=ws[ws.source_id==sid]
 fig,axs=plt.subplots(3,1,figsize=(7,6.6),sharex=True,sharey=True)
 for a,name,label in zip(axs,['LEFT','HEIGHT_CENTER','RIGHT'],['Left','HEIGHT centre','Right']):
  w=ws[ws.window==name].iloc[0];v=np.load(w.path);a.tripcolor(x[:,0],x[:,1],g['triangles'],facecolors=np.ones(len(g['triangles'])),cmap=matplotlib.colors.ListedColormap(['.85']),rasterized=True);im=a.tripcolor(v['xyz'][:,0],v['xyz'][:,1],v['triangles'],v['xyz'][:,2],cmap='viridis',vmin=x[:,2].min(),vmax=x[:,2].max(),rasterized=True)
  a.axvline(w.X_min_mm,c='k',lw=.9);a.axvline(w.X_max_mm,c='k',lw=.9);a.add_patch(Rectangle((x[q,0].min(),x[q,1].min()),np.ptp(x[q,0]),np.ptp(x[q,1]),facecolor='none',edgecolor='#e66101',hatch='///',linewidth=.6));a.set_aspect('equal');a.set_title(label+f' — retained HEIGHT area {w.HEIGHT_visible_area_fraction*100:.1f}%',loc='left',fontsize=9);a.set_ylabel('Y (mm)')
 axs[-1].set_xlabel('Canonical X (mm)');fig.subplots_adjust(right=.81,hspace=.4,bottom=.09,top=.95);cax=fig.add_axes([.85,.2,.018,.6]);fig.colorbar(im,cax=cax,label='Original measured Z (mm)')
 for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_S2_Matched_Window_Geometry.'+ext),dpi=400,facecolor='white')
 plt.close(fig)
 print('FIGURES_READY')
if __name__=='__main__':main()
