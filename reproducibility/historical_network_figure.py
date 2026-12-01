from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
r=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
fig,ax=plt.subplots(figsize=(8,2.7));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
def box(x,y,w,h,text):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008',facecolor='#f3f6f8',edgecolor='#647684',lw=1));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=9)
def arrow(a,b):ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','lw':1,'color':'#57626b'})
box(.015,.35,.13,.28,'19 geometry\nchannels');box(.21,.35,.15,.28,'Shared encoder\nwidth 24');box(.43,.60,.23,.27,'Local attention\n3 × 16 neighbors\nlearned scale weights');box(.43,.13,.23,.27,'4,096 visible points\nmean encoded context');box(.73,.35,.13,.28,'Fusion\nLayerNorm');box(.915,.35,.07,.28,'T2')
arrow((.145,.49),(.21,.49));arrow((.36,.52),(.43,.73));arrow((.36,.45),(.43,.27));arrow((.66,.73),(.73,.53));arrow((.66,.27),(.73,.45));arrow((.86,.49),(.915,.49))
ax.text(.5,.025,'7,228 parameters. No attention or pooling between evaluation queries.',ha='center',fontsize=9)
fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.04)
for ext in ['png','pdf','svg']:fig.savefig(r/'figures'/('Figure_3_Shared_Network.'+ext),dpi=400,facecolor='white')
