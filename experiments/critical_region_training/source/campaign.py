from common import *
import subprocess
PY=O/'WeldScan_VisualAI_Segmentation_Phase5D/.venv/Scripts/python.exe'
def job(args,tag):
 verify();gate();log=R/'logs'/(tag+'.log');log.parent.mkdir(exist_ok=True);save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='RUNNING',stage=tag,log=str(log)))
 with log.open('a',encoding='utf-8') as f:
  p=subprocess.Popen([str(PY),'-B','-u',str(R/'src/train.py')]+args,stdout=f,stderr=subprocess.STDOUT,cwd=R);save(R/'ACTIVE_JOB.json',dict(UTC=now(),PID=p.pid,stage=tag,log=str(log)));rc=p.wait()
 if rc:save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='BLOCKED',stage=tag,returncode=rc,log=str(log)));raise RuntimeError('Fit failed; preserved log '+str(log))
def main():
 if not (R/'DRY_RUN.json').exists():job(['--rep','LOCAL','--dry'],'dry_run')
 assert read(R/'DRY_RUN.json')['optimizer_steps']==0
 for fold in ['F1','F2','F3','F4','F5']:
  for seed in [20261021,20261022]:
   for rep in ['GLOBAL','LOCAL']:
    done=R/'training'/f'{rep}_{fold}_{seed}'/'COMPLETED.json'
    if done.exists():assert sha(read(done)['checkpoint'])==read(done)['SHA256'];continue
    tag=f'{rep}_{fold}_{seed}';print('START',tag,now(),flush=True);job(['--rep',rep,'--fold',fold,'--seed',str(seed)],tag);assert done.exists();print('DONE',tag,read(done)['training_s'],flush=True)
 rec=[read(p) for p in (R/'training').glob('*/COMPLETED.json')];assert len(rec)==20;table(R/'TRAINING_REGISTRY.csv',rec);save(R/'TRAINING_COMPLETED.json',dict(UTC=now(),fits=len(rec),epochs_each=80,optimizer_steps=sum(r['steps'] for r in rec),heldout_scoring_started=False));save(R/'PIPELINE_STATE.json',dict(UTC=now(),status='TRAINING_COMPLETE_AWAITING_FROZEN_INFERENCE',fits=20));print('ALL20_TRAINED',flush=True)
if __name__=='__main__':main()
