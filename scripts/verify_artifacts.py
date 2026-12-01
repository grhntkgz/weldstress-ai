"""Verify repository payloads and release-member byte integrity without model execution."""
import argparse,json
from common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path);p.add_argument('--historical-root',type=Path);p.add_argument('--output',type=Path,default=ROOT/'results/reproduced/ARTIFACT_VERIFICATION.json');a=p.parse_args();manifest=rows(ROOT/'reproducibility/MANIFEST_SHA256.csv');n=0;skipped=0
 for r in manifest:
  if r['scope']=='repository':path=ROOT/r['path']
  elif a.data_root:
   try:path=resolve(r['path'],a.data_root,a.historical_root)
   except FileNotFoundError:
    if r['verification_status'].startswith('LEGACY_'):skipped+=1;continue
    raise
  else:skipped+=1;continue
  if path.stat().st_size!=int(r['bytes']) or sha(path)!=r['SHA256']:raise ValueError('Artifact integrity mismatch: '+r['path'])
  n+=1
 a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(dict(status='PASS',verified=n,not_requested_or_unrestored=skipped,scope='Repository and present configured artifact members; unrequested legacy native files are explicitly counted, not claimed verified'),indent=2));print('ARTIFACT_HASH_PASS',n,'UNRESTORED',skipped)
if __name__=='__main__':main()
