from common import *
def main():
 expected={}
 for r in rows(E14/'OBSERVATION_WINDOW_COORDINATES.csv'):expected[r['geometry_path']]=r['geometry_SHA256']
 for r in rows(E16/'07_feature_implementation/FEATURE_REGISTRY.csv'):expected[r['base_features_path']]=r['SHA256']
 for root in [E15,E16]:
  for r in read(root/'REPRODUCIBILITY_MANIFEST.json')['files']:
   if r['path'].endswith(('CORE.npz','ANCHORS.json')):expected[str(root/r['path'])]=r['SHA256']
 rec=[]
 for p,e in expected.items():
  a=sha(p);assert a==e,p;rec.append(dict(path=p,SHA256=a,passed=True))
 table(R/'HISTORICAL_FEATURE_INPUT_CHECK.csv',rec);save(R/'FEATURE_INPUT_INTEGRITY.json',dict(UTC=now(),checked=len(rec),passed=True,scope='Original130croppedviews,143uniqueN3basefeaturefiles,13corefiles and13anchorfiles'))
 print('HISTORICAL_FEATURES_VERIFIED',len(rec),flush=True)
if __name__=='__main__':main()
