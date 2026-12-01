"""Explicit Level2 planner/preflight. No computation is launched unless --execute is provided."""
import argparse,json,subprocess,sys,os,shutil
from pathlib import Path
from common import ROOT
STAGES=[
 ('raw_data','Publisher DOI acquisition and source checksum/metadata registration','data/ORIGINAL_DATASET.json'),
 ('geometry','Measured-source preprocessing, original IDs/T0 and contextual geometry','source/WeldStressAI_PlateHeldOutAI_PhaseR8E13/src/prepare_e13.py'),
 ('native_FE','M1/M2 construction, SOLID187 native solution, recovery and mapping','source/WeldStressAI_V1_Expansion_PhaseR8E11R1/src/campaign_e11r1.py'),
 ('features','Historical/local features and frozen contexts','source/WeldStressAI_ContextRobustness_PhaseR8E14/src/prepare_contexts_e14.py'),
 ('N1_training','Frozen LOPO/seed original FULL training','source/WeldStressAI_PlateHeldOutAI_PhaseR8E13/src/train_e13.py'),
 ('N2_training','Frozen mixed-observation training','source/WeldStressAI_ContextRobustness_PhaseR8E14/src/train_e14.py'),
 ('N3_training','Frozen visible-local representation training','source/WeldStressAI_FinalResearch_PhaseR8E16/src/train_e16.py'),
 ('controlled_inference','Fixed-width frozen-checkpoint observation study','experiments/fixed_width_observation/source/study.py'),
 ('critical_training','Completed paired critical-loss protocol, unchanged parameters','experiments/critical_region_training/source/train.py'),
 ('critical_inference','Checkpoint prediction with heldout target access guard','experiments/critical_region_training/source/infer.py'),
 ('evaluation','Saved-field evaluation and source/plate/seed aggregation','scripts/reproduce_results.py'),
 ('figures_tables','Current manuscript numerical tables and figures','scripts/reproduce_tables.py')]
def main():
 p=argparse.ArgumentParser();mode=p.add_mutually_exclusive_group();mode.add_argument('--plan',action='store_true');mode.add_argument('--check',action='store_true');mode.add_argument('--execute',action='store_true');p.add_argument('--config',type=Path,default=ROOT/'reproducibility/FULL_PIPELINE.example.json');p.add_argument('--stage');a=p.parse_args()
 if not a.execute and not a.check:print(json.dumps(dict(status='PLAN_ONLY_NO_EXECUTION',stages=[dict(stage=k,purpose=v,source=path,source_present=(ROOT/path).exists()) for k,v,path in STAGES],limitations=['Native FE has multiple historical source stages; the catalog links its representative sequential controller','The original workspace/path/seal/CAD/license setup must be resolved in a fresh writable workspace','No training, inference or FE is performed by a plan']),indent=2));return
 cfg=json.loads(a.config.read_text(encoding='utf-8-sig'));workspace=Path(cfg['workspace']).expanduser().resolve();commands=cfg.get('commands',{});selected=[a.stage] if a.stage else [k for k,_,_ in STAGES];problems=[]
 if not workspace.exists():problems.append('Fresh configured workspace does not exist')
 if not cfg.get('historical_paths_and_seals_resolved'):problems.append('Historical path/seal dependencies are not confirmed resolved')
 if not cfg.get('scientific_protocol_unchanged'):problems.append('Original scientific contracts are not confirmed unchanged')
 if workspace==ROOT or workspace.is_relative_to(ROOT/'data/artifacts'):problems.append('Compute workspace must be separate from immutable repository/artifacts')
 for stage in selected:
  c=commands.get(stage)
  if not c or not isinstance(c.get('argv'),list) or not c.get('argv'):problems.append(stage+': explicit command is unconfigured');continue
  cwd=Path(c.get('cwd',workspace)).expanduser().resolve()
  if not cwd.is_relative_to(workspace):problems.append(stage+': cwd must be within configured fresh workspace')
 if 'native_FE' in selected and not Path(cfg.get('ansys_executable','')).is_file():problems.append('Licensed ANSYS executable is not configured')
 report=dict(status='READY_FOR_EXPLICIT_EXECUTION' if not problems else 'PREFLIGHT_BLOCKED',problems=problems,execution_requested=a.execute);print(json.dumps(report,indent=2))
 if problems:raise SystemExit(2)
 if a.execute:
  for stage in selected:
   c=commands[stage];subprocess.run(c['argv'],cwd=c.get('cwd',str(workspace)),check=True)
if __name__=='__main__':main()
