from common import *
import numpy as np,torch,random,argparse,math
from model_e3 import build
from features import parts,view
def initial(model):return hashlib.sha256(b''.join(p.detach().numpy().tobytes() for p in model.state_dict().values())).hexdigest()
def critical_loss(pred,target,mask,rho):
 e=pred-target;h=mask.to(pred.dtype);return (e.square()+4*h*e.square()+4*h*torch.relu(-e).square()).mean()/(1+4*rho)
def run(rep,fold,seed,dry=False):
 verify();torch.set_num_threads(2);torch.use_deterministic_algorithms(True);rr=[a for a in rows(R/'FROZEN_SPLITS.csv') if a['fold']==fold];tr=[a['source_id'] for a in rr if a['role']=='train'];held=[a['source_id'] for a in rr if a['role']=='heldout'];assert len({s[0] for s in tr})==4 and not {s[0] for s in tr}&{s[0] for s in held};guard(train=tr);out=R/'training'/f'{rep}_{fold}_{seed}';out.mkdir(parents=True,exist_ok=True)
 if (out/'COMPLETED.json').exists():rec=read(out/'COMPLETED.json');assert sha(rec['checkpoint'])==rec['SHA256'];print('COMPLETED_REUSED',out.name,flush=True);return
 assert not (out/'STARTED.json').exists() or (out/'RECOVERY.pt').exists(),'A partial run needs a saved checkpoint'
 gate();torch.manual_seed(seed);np.random.seed(seed);random.seed(seed);rng=np.random.default_rng(seed);model=build('S1','cpu');assert sum(p.numel() for p in model.parameters())==7228
 old=(E14/'11_context_robust_training' if rep=='GLOBAL' else E16/'11_N3_training')/f'{fold}_s{seed}';baseline=read(old/'STARTED.json');assert initial(model)==baseline['initial_state_SHA256'];assert tr==baseline['train_sources'] and held==baseline['heldout_sources']
 opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.0001);sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,80,eta_min=1e-5);labels={sid:dict(np.load(E13/'01_dataset/targets'/(sid+'.npz'))) for sid in tr};thresholds={};start=time.monotonic();members=[];queries=[];history=[];steps=0;epoch0=0
 for sid,d in labels.items():
  ids=np.flatnonzero(d['core']&d['valid']);w=d['area'][ids];y=d['T2_MPa'][ids];k=np.argsort(y,kind='stable');threshold=float(np.interp(.95,np.cumsum(w[k])/w.sum(),y[k]));rho=float(w[y>=threshold].sum()/w.sum());thresholds[sid]={'Q95_MPa':threshold,'rho':rho}
 if dry:
  # Mathematical loss probe and target-access guard: no optimiser update.
  pred=torch.tensor([-2.,2.],requires_grad=True);tar=torch.zeros(2);loss=critical_loss(pred,tar,torch.ones(2,dtype=torch.bool),1.);assert abs(float(loss.detach())-5.6)<1e-6;loss.backward();assert np.allclose(pred.grad.numpy(),[-3.6,2.])
  sid=tr[0];d=labels[sid];q=np.flatnonzero(d['core']&d['valid'])[:32];predictions=torch.zeros(len(q))
  for loc,g,ix in parts(rep,sid,q,'X43'):predictions=predictions.index_copy(0,torch.as_tensor(loc),model(g,ix))
  target=torch.as_tensor(d['T2_MPa'][q]/100,dtype=torch.float32);h=torch.as_tensor(d['T2_MPa'][q]>=thresholds[sid]['Q95_MPa']);loss=critical_loss(predictions,target,h,thresholds[sid]['rho']);loss.backward();assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())
  denied=False
  try:open(E13/'01_dataset/targets'/(held[0]+'.npz'),'rb')
  except PermissionError:denied=True
  assert denied;save(R/'DRY_RUN.json',dict(passed=True,optimizer_steps=0,finite_gradients=True,heldout_target_open_denied=True,random_initial_state_matches_historical=True,resource=gate()));print('DRY_PASSED',flush=True);return
 if (out/'RECOVERY.pt').exists():
  ck=torch.load(out/'RECOVERY.pt',map_location='cpu',weights_only=False);assert ck['protocol']==sha(R/'EXECUTION_SEAL.json');model.load_state_dict(ck['state_dict']);opt.load_state_dict(ck['optimizer']);sched.load_state_dict(ck['scheduler']);rng.bit_generator.state=ck['rng'];torch.set_rng_state(ck['torch_rng']);epoch0=ck['epoch'];steps=ck['steps'];members=ck['members'];queries=ck['queries'];history=ck['history'];print('RESUMED',out.name,epoch0,flush=True)
 else:save(out/'STARTED.json',dict(UTC=now(),rep=rep,fold=fold,seed=seed,train_sources=tr,heldout_sources=held,initial_state_SHA256=initial(model),protocol_SHA256=sha(R/'EXECUTION_SEAL.json'),fresh_random_initialization=True,thresholds_training_only=thresholds))
 for epoch in range(epoch0,80):
  resource=gate();losses=[]
  for si in rng.permutation(len(tr)):
   sid=tr[si];d=labels[sid];ids=np.flatnonzero(d['core']&d['valid']);area=d['area'][ids];salt=int(hashlib.sha256(sid.encode()).hexdigest()[:8],16);q=np.random.default_rng(np.random.SeedSequence([seed,salt,epoch])).choice(ids,512,replace=True,p=area/area.sum());ctype=['FULL','X50','X43'][int(np.random.default_rng(np.random.SeedSequence([seed,salt,epoch,140014])).integers(0,3))];opt.zero_grad(set_to_none=True);prediction=torch.zeros(512)
   for loc,g,ix in parts(rep,sid,q,ctype):
    assert np.array_equal(g['source_ids'][ix],d['source_ids'][q[loc]]);prediction=prediction.index_copy(0,torch.as_tensor(loc,dtype=torch.int64),model(g,ix))
   target=torch.as_tensor(d['T2_MPa'][q]/100,dtype=torch.float32);mask=torch.as_tensor(d['T2_MPa'][q]>=thresholds[sid]['Q95_MPa']);weight=len(tr)/(4*sum(s[0]==sid[0] for s in tr));loss=critical_loss(prediction,target,mask,thresholds[sid]['rho'])*weight;assert torch.isfinite(loss);loss.backward();assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters());torch.nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();steps+=1;losses.append(float(loss.detach()));queries.append(d['source_ids'][q]);members.append(dict(epoch=epoch,source_id=sid,context=ctype,step=steps,high_query_count=int(mask.sum()),query_SHA256=hashlib.sha256(d['source_ids'][q].tobytes()).hexdigest()))
  sched.step();history.append(dict(epoch=epoch+1,loss=float(np.mean(losses)),elapsed_s=time.monotonic()-start,RSS_GiB=resource['RSS_GiB'],RAM_available_GiB=resource['RAM_available_GiB']));table(out/'HISTORY.csv',history)
  if (epoch+1)%10==0 or epoch==0:
   ck=dict(state_dict=model.state_dict(),optimizer=opt.state_dict(),scheduler=sched.state_dict(),rng=rng.bit_generator.state,torch_rng=torch.get_rng_state(),epoch=epoch+1,steps=steps,members=members,queries=queries,history=history,fold=fold,seed=seed,train_sources=tr,heldout_sources=held,rep=rep,protocol=sha(R/'EXECUTION_SEAL.json'));torch.save(ck,out/'RECOVERY.tmp.pt');(out/'RECOVERY.tmp.pt').replace(out/'RECOVERY.pt');print('TRAIN',out.name,epoch+1,'seconds',round(time.monotonic()-start,1),'loss',round(history[-1]['loss'],6),flush=True)
 oldq=np.load(old/'QUERY_SOURCE_IDS.npy');assert np.array_equal(np.asarray(queries,dtype='i8'),oldq),'Paired query schedule mismatch';oldm=rows(old/'runtime_membership.csv');assert len(oldm)==len(members)
 assert all(a['source_id']==b['source_id'] and a['context_type']==b['context'] for a,b in zip(oldm,members)),'Paired source/context schedule mismatch'
 final=out/'epoch_80.pt';torch.save(dict(state_dict=model.state_dict(),epoch=80,fold=fold,seed=seed,rep=rep,train_sources=tr,heldout_sources=held,parameters=7228,protocol_SHA256=sha(R/'EXECUTION_SEAL.json')),final);table(out/'TRAINING_MEMBERSHIP.csv',members);np.savez_compressed(out/'QUERY_SOURCE_IDS.npz',ids=np.asarray(queries,dtype='i8'));save(out/'COMPLETED.json',dict(UTC=now(),rep=rep,fold=fold,seed=seed,epochs=80,steps=steps,checkpoint=str(final),SHA256=sha(final),parameters=7228,training_s=time.monotonic()-start,same_initial_state_as_baseline=True,exact_historical_query_schedule=True,exact_historical_source_context_schedule=True,heldout_target_access=False,resource=gate()));print('FIT_COMPLETE',out.name,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rep',choices=['GLOBAL','LOCAL'],required=True);p.add_argument('--fold',default='F1');p.add_argument('--seed',type=int,default=20261021);p.add_argument('--dry',action='store_true');a=p.parse_args();run(a.rep,a.fold,a.seed,a.dry)
