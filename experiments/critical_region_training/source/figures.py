from common import *
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
 assert (R/'METHOD_DECISION.json').exists();R.joinpath('figures').mkdir(exist_ok=True);m=pd.read_csv(R/'METRICS_MACRO.csv');s=pd.read_csv(R/'METRICS_MACRO_SEED.csv');p=pd.read_csv(R/'METRICS_PLATE_SEED.csv');models=['N2','N2-C','N3','N3-C'];colors={'N2':'#9467bd','N2-C':'#9467bd','N3':'#8c564b','N3-C':'#8c564b'};markers={'N2':'s','N2-C':'s','N3':'^','N3-C':'^'}
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
 fig,axs=plt.subplots(1,3,figsize=(9,3.8));conditions=['FULL','X50','X43']
 for ax,metric,ylabel,factor in zip(axs,['L2','High95_IoU','Q99_missed_fraction'],['Normalized L2','High95 IoU','FE Q99 area missed (%)'],[1,1,100]):
  for i,model in enumerate(models):
   off=(i-1.5)*.16;means=[]
   for k,c in enumerate(conditions):
    a=m[(m.model==model)&(m.cohort=='STANDARD')&(m.condition==c)].iloc[0];means.append(a[metric]*factor);b=s[(s.model==model)&(s.cohort=='STANDARD')&(s.condition==c)].sort_values('seed')
    for j,(_,row) in enumerate(b.iterrows()):ax.scatter(k+off+(j-.5)*.035,row[metric]*factor,c=colors[model],marker='.',s=10,alpha=.5,zorder=2)
   ax.scatter(np.arange(3)+off,means,facecolors=colors[model] if model.endswith('-C') else 'white',edgecolors=colors[model],marker=markers[model],s=46,linewidths=1.2,label=model,zorder=3)
  ax.set_xticks(range(3),conditions);ax.set_ylabel(ylabel);ax.set_ylim(bottom=0);ax.grid(axis='y',color='.9',lw=.7);ax.set_axisbelow(True)
 axs[1].set_ylim(0,1);axs[2].set_ylim(0,102)
 for i,a in enumerate(axs):a.set_title('('+chr(97+i)+')',loc='left',fontweight='bold')
 handles,labels=axs[0].get_legend_handles_labels();fig.legend(handles,labels,ncol=4,loc='lower center',frameon=False,bbox_to_anchor=(.5,.0));fig.subplots_adjust(bottom=.22,left=.105,right=.98,wspace=.50,top=.91)
 for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_15_Representation_Loss_Factorial.'+ext),dpi=400,facecolor='white')
 plt.close(fig)
 # All five plates retained. Arrows indicate the fixed loss intervention, not a fitted Pareto frontier.
 fig,ax=plt.subplots(figsize=(6.5,4.3));pp=p[(p.cohort=='STANDARD')&(p.condition=='FULL')].groupby(['model','plate'])[['Q99_missed_fraction','Q99_FP_ref_ratio']].mean().reset_index()
 for plate in ['C','E','G','H','X']:
  old=pp[(pp.model=='N3')&(pp.plate==plate)].iloc[0];new=pp[(pp.model=='N3-C')&(pp.plate==plate)].iloc[0];ax.annotate('',xy=(new.Q99_FP_ref_ratio,100*new.Q99_missed_fraction),xytext=(old.Q99_FP_ref_ratio,100*old.Q99_missed_fraction),arrowprops={'arrowstyle':'->','color':'.5','lw':1});ax.scatter(old.Q99_FP_ref_ratio,100*old.Q99_missed_fraction,marker='^',facecolors='white',edgecolors=colors['N3'],s=42);ax.scatter(new.Q99_FP_ref_ratio,100*new.Q99_missed_fraction,marker='^',c=colors['N3-C'],s=42);ax.annotate(plate,(new.Q99_FP_ref_ratio,100*new.Q99_missed_fraction),xytext=(4,4),textcoords='offset points',fontsize=10)
 ax.scatter([],[],marker='^',facecolors='white',edgecolors=colors['N3'],label='N3, MSE');ax.scatter([],[],marker='^',c=colors['N3-C'],label='N3-C, critical loss');ax.set_xlabel('False-positive area / reference FE Q99 area');ax.set_ylabel('FE Q99 area missed (%)');ax.set_xlim(left=0);ax.set_ylim(0,105);ax.grid(color='.92',lw=.7);ax.set_axisbelow(True);ax.legend(frameon=False,loc='best');fig.subplots_adjust(left=.13,bottom=.2,right=.96,top=.95)
 for ext in ['png','pdf','svg']:fig.savefig(R/'figures'/('Figure_16_Plate_Tradeoffs.'+ext),dpi=400,facecolor='white')
 plt.close(fig);print('FIGURES_READY',flush=True)
if __name__=='__main__':main()
