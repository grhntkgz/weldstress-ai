from common import *
import subprocess
PY=O/'WeldScan_VisualAI_Segmentation_Phase5D/.venv/Scripts/python.exe'
ENG=O/'WeldScan_MechanicalBenchmark_Phase5E/.venv/Scripts/python.exe'
def main():
 while not (R/'TRAINING_COMPLETED.json').exists():
  state=read(R/'PIPELINE_STATE.json') if (R/'PIPELINE_STATE.json').exists() else {}
  if state.get('status')=='BLOCKED':raise RuntimeError('Training blocked; no inference or scoring permitted')
  time.sleep(5)
 for a in read(R/'EVALUATION_SEAL.json')['files']:assert sha(R/a['path'])==a['SHA256'],a['path']
 for py,script,receipt in [(PY,'infer.py','INFERENCE_COMPLETED.json'),(ENG,'score.py','METHOD_DECISION.json'),(ENG,'audit_scores.py','SCORE_AUDIT_PASSED.json'),(ENG,'figures.py',None)]:
  if receipt and (R/receipt).exists():continue
  gate();stage=script[:-3];log=R/'logs'/(stage+'.log');save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='RUNNING',stage=stage,log=str(log)))
  with log.open('a',encoding='utf-8') as f:
   p=subprocess.Popen([str(py),'-B','-u',str(R/'src'/script)],stdout=f,stderr=subprocess.STDOUT,cwd=R);save(R/'ACTIVE_JOB.json',dict(UTC=now(),stage=stage,PID=p.pid,log=str(log)));rc=p.wait()
  if rc:save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='BLOCKED',stage=stage,log=str(log),returncode=rc));raise RuntimeError(script+' failed')
  print('POST_COMPLETE',script,now(),flush=True)
 save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='ANALYSIS_COMPLETE_AWAITING_MANUSCRIPT',stage='publication'));save(R/'POST_ANALYSIS_COMPLETED.json',dict(UTC=now(),passed=True));print('POST_ANALYSIS_COMPLETE',flush=True)
if __name__=='__main__':main()
