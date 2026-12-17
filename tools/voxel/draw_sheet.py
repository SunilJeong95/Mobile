"""Draws the front and the back of one animal side by side in one picture (FLUX 3 Image Klein, local).

usage: python draw_sheet.py name,name [seed]     names come from animals.json; writes NAME_sSEED.png here
"""
import os, sys, time, json, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pixel', 'gen'))
import styles3d as S
A=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'animals.json'))); seed=int(sys.argv[2]) if len(sys.argv)>2 else 0
P=('A character turnaround sheet with exactly two views of the same 3D voxel art model, side by side, same size, same height. The character is {}. '
 'Left half: front three-quarter view, facing the viewer, big glossy black eyes with a white highlight and rosy pink cheeks. '
 'Right half: rear view of the same character, turned around and facing away from the viewer, showing only the back of its head, its back and {}; no face, no eyes and no cheeks visible on the right. '
 'Big head, small body, built from small solid cubes with crisp edges. Bright even frontal lighting with no dark shadows. '
 'Isolated on a completely flat, uniform, pure blue background, wide empty gap between the two views, no floor, no ground shadow, no text.')
pipe=S.load(torch.bfloat16); pipe.to('mps')
for k in sys.argv[1].split(','):
    f=f'{k}_s{seed}.png'
    if os.path.exists(f): continue
    t=time.time(); r=pipe(prompt=P.format(*A[k]),height=768,width=1536,num_inference_steps=16,generator=torch.Generator('cpu').manual_seed(seed),output='images')
    r[0].save(f); print(k,round(time.time()-t),'s',flush=True)
