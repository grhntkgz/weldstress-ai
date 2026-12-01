import unittest,sys,json,subprocess
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
from common import rows,quantile,compare_metric,sha
from localization_contract import budget
from download_artifacts import safe_target
class ReproductionContracts(unittest.TestCase):
 def test_weighted_interpolated_quantile(self):
  self.assertEqual(quantile(np.array([0.,10.,20.]),np.array([1.,2.,1.]),.75),10.)
 def test_stable_rank_tie_ids(self):
  ids=np.array([20,10,40,30]);mask,_=budget(np.ones(4),np.ones(4),ids,.5);self.assertEqual(set(ids[mask]),{10,20})
 def test_constant_high95_is_inclusive_degenerate_mask(self):
  y=np.arange(1.,21.);w=np.ones(20);p=np.full(20,10.);m=compare_metric(p,y,w,quantile(y,w,.99));self.assertAlmostEqual(m['High95_IoU'],.1)
 def test_safe_zip_paths(self):
  for name in ['../escape','/absolute','C:/escape','x\\..\\escape']:
   with self.assertRaises(ValueError):safe_target(ROOT/'data/_test',name)
  self.assertTrue(safe_target(ROOT/'data/_test','a/b.npz').is_relative_to(ROOT/'data/_test'))
 def test_closed_experiment_inventory(self):
  p=rows(ROOT/'reproducibility/PREDICTION_INDEX.csv');self.assertEqual(Counter(r['experiment'] for r in p),dict(canonical=299,descriptor_substitution=832,fixed_width=468,critical=312));self.assertEqual(len({r['source_id'] for r in p}),13)
  c=rows(ROOT/'reproducibility/CHECKPOINT_INDEX.csv');self.assertEqual(Counter(r['model'] for r in c),{'N1':10,'N2':10,'N3':10,'N2-C':10,'N3-C':10,'XGBoost':5})
 def test_all_figure_source_bytes(self):
  idx=rows(ROOT/'reproducibility/FIGURE_REPRODUCTION_INDEX.csv');self.assertEqual([int(r['Figure']) for r in idx],list(range(1,20)))
  for r in idx:self.assertEqual(sha(ROOT/r['reference_png']),r['SHA256'])
 def test_all_table_source_bytes(self):
  idx=rows(ROOT/'reproducibility/TABLE_REPRODUCTION_INDEX.csv');self.assertEqual([int(r['Table']) for r in idx],list(range(1,14)))
  for r in idx:self.assertEqual(sha(ROOT/r['reference_csv']),r['SHA256'])
 def test_plan_never_computes(self):
  r=subprocess.run([sys.executable,str(ROOT/'scripts/run_full_pipeline.py'),'--plan'],capture_output=True,text=True,check=True);p=json.loads(r.stdout);self.assertEqual(p['status'],'PLAN_ONLY_NO_EXECUTION');self.assertEqual(len(p['stages']),12)
if __name__=='__main__':unittest.main()
