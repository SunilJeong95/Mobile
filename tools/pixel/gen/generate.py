"""Generate pixel-art character candidates with open models (runs locally on Apple Silicon / CUDA).

Base model: black-forest-labs/FLUX.2-klein-4B (Apache-2.0)
No LoRA: limbicnation/pixel-art-lora was tried; its modulation layers turn every image black in
diffusers (even at strength 0.5), and with those layers dropped it adds nothing over the base model,
which already draws clean pixel sprites from the prompt below.
Outputs are 'fake pixel' 512x512 images; run clean.py to snap them to a real 64x64 grid.

usage: python generate.py OUT_DIR "character description" [n_seeds=8] [first_seed=0]
needs: torch, diffusers (git main, Flux2KleinPipeline), transformers, accelerate
"""
import os
import sys
import torch
from diffusers import Flux2KleinPipeline

out, desc = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
s0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
os.makedirs(out, exist_ok=True)
dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
pipe = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', dtype=torch.float16 if dev == 'mps' else torch.bfloat16)  # bf16 gives black images on MPS
pipe.to(dev)
prompt = f'pixel art sprite, {desc}, game asset, transparent background'
with open(os.path.join(out, 'prompt.txt'), 'w') as f:
    f.write(prompt + '\n')
for seed in range(s0, s0 + n):
    g = torch.Generator('cpu').manual_seed(seed)
    im = pipe(prompt=prompt, num_inference_steps=4, guidance_scale=1.0, height=512, width=512, generator=g).images[0]
    im.save(os.path.join(out, f'gen_{seed:03d}.png'))
    print('seed', seed, flush=True)
