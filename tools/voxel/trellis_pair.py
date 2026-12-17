"""Front and back pictures -> TRELLIS v1 points (Gaussian splats). python trellis_pair.py MODE SEED PREFIX...

MODE stochastic or multidiffusion. Needs the local TRELLIS v1 port (TRELLIS_DIR) and PYTORCH_ENABLE_MPS_FALLBACK=1.
Writes PREFIX_<m><seed>.npz for make_model.py.
"""
import sys, os, json, time
T=os.environ.get('TRELLIS_DIR', os.path.expanduser('~/.cache/pixel-models/trellis2'))
os.environ['TORCH_HOME']=T+'/torch_home'; os.environ['DINOV2_DIR']=T+'/dinov2'; sys.path[:0]=[T+'/shim',T+'/v1']
import mac_shim, torch, numpy as np
from PIL import Image
from trellis.pipelines import TrellisImageTo3DPipeline
mode,seed=sys.argv[1],int(sys.argv[2]); pipe=TrellisImageTo3DPipeline.from_pretrained(T+'/weights_v1_run'); pipe.to(torch.device('mps'))
n=lambda a:a.detach().float().cpu().numpy(); turn=lambda a:np.stack([-a[:,0],a[:,2],a[:,1]],1)
for k in sys.argv[3:]:
    out=f'{k}_{mode[0]}{seed}.npz'
    if os.path.exists(out): continue
    t=time.time(); g=pipe.run_multi_image([Image.open(k+'_f.png'),Image.open(k+'_b.png')],seed=seed,formats=['gaussian'],mode=mode)['gaussian'][0]
    np.savez(out,xyz=turn(n(g.get_xyz)),rgb=(n(g._features_dc)[:,0]*0.28209479+.5).clip(0,1),alpha=n(g.get_opacity)[:,0]); print(k,mode,len(g.get_xyz),round(time.time()-t),'s',flush=True)
    del g; torch.mps.empty_cache()
