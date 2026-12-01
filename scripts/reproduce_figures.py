"""Reproduce19 figures as exact saved PNGs, or redraw supported recipes from saved numerical results."""
import argparse,json,shutil,subprocess,sys
from common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--figure',type=int,choices=range(1,20));p.add_argument('--data-root',type=Path,default=ROOT/'data/artifacts');p.add_argument('--results-dir',type=Path,default=ROOT/'results/reproduced');p.add_argument('--output-dir',type=Path);p.add_argument('--redraw',action='store_true',help='Regenerate numerical charts; original executed-mesh composite and conceptual raster remain declared exact assets');a=p.parse_args();out=a.output_dir or a.results_dir/('figures_redrawn' if a.redraw else 'figures');out.mkdir(exist_ok=True,parents=True);report=[]
 for number in ([a.figure] if a.figure else range(1,20)):
  reference=ROOT/'figures/reference'/f'Figure_{number:02d}.png';dest=out/reference.name
  if not a.redraw or number in [1,6]:shutil.copy2(reference,dest);mode='EXACT_SAVED_ASSET_EXPORT'
  elif number==7:
   subprocess.run([sys.executable,str(ROOT/'figures/source/generate_feature_diagram.py'),'--data-root',str(a.data_root),'--output-dir',str(out/'feature_diagram')],check=True);src=out/'feature_diagram/01_Enhanced_Figure03/Fig03_Geometry_Representation_Observation_Context.png';shutil.copy2(src,dest);mode='REGENERATED_FROM_SAVED_GEOMETRY_AND_FEATURE_VALUES'
  else:
   from figure_recipes import redraw
   import matplotlib.pyplot as plt
   fig=redraw(number,a.data_root,a.results_dir)
   # Shared colorbars and fixed-position diagram axes are intentionally left unmodified.
   if number not in [4,5,9]:fig.tight_layout()
   for ext in ['png','pdf','svg']:fig.savefig(dest.with_suffix('.'+ext),dpi=400,facecolor='white')
   plt.close(fig);mode='REGENERATED_FROM_SAVED_NUMERICAL_RESULTS'
  if not a.redraw and sha(dest)!=sha(reference):raise ValueError('Figure source bytes differ')
  report.append(dict(figure=number,mode=mode,file=dest.name,SHA256=sha(dest)));print('Figure',number,mode,flush=True)
 (out/'FIGURE_REPRODUCTION_STATUS.json').write_text(json.dumps(dict(status='PASS',figures=report,original_manuscript_figures_changed=False),indent=2))
if __name__=='__main__':main()
