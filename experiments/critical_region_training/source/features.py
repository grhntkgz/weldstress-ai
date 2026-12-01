from common import *
import numpy as np
from functools import lru_cache
@lru_cache(maxsize=13)
def support(sid):return dict(np.load(E15/'02_source_geometry'/sid/'CORE.npz'))
@lru_cache(maxsize=13)
def fulltiles(sid):return np.load(E14/'03_source_geometry'/(sid+'_SUPPORT.npz'))['tile_id']
@lru_cache(maxsize=64)
def view(rep,sid,condition,tile):
 path=E13/'02_geometry'/(sid+'.npz') if condition=='FULL' else E14/'07_context_geometry'/sid/(condition+'_'+str(tile)+'.npz')
 with np.load(path) as z:g={k:z[k] for k in ['features','neighbors','neighbors_1mm','neighbors_3mm','context','source_ids']}
 if rep=='LOCAL':
  feature=E16/'07_feature_implementation'/sid/(condition+('_BASE' if condition=='FULL' else '_'+str(tile))+'_FEATURES.npy');f=np.load(feature).copy();a=read(E16/'07_feature_implementation'/sid/'ANCHORS.json')[condition+'_'+str(tile)];xyz=np.load(path)['xyz'];f[:,:3]=((xyz-np.array(a['XYZ_mm']))/60).astype('f4');g['features']=f
 return g
def parts(rep,sid,q,condition):
 if rep=='GLOBAL' and condition=='FULL':return [(np.arange(len(q)),view(rep,sid,'FULL',0),np.asarray(q))]
 s=support(sid);pos=np.searchsorted(s['query_original_rows'],q);assert np.array_equal(s['query_original_rows'][pos],q);tile=s['tile_id'][pos];out=[]
 for ti in np.unique(tile):
  loc=np.flatnonzero(tile==ti);g=view(rep,sid,condition,int(ti));ids=s['source_ids'][pos[loc]];ix=np.searchsorted(g['source_ids'],ids);assert np.array_equal(g['source_ids'][ix],ids);out.append((loc,g,ix))
 return out
