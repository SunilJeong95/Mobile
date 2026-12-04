"""Generate candidates for the 모스 growth family (baby -> child -> 8 adult branches) in one run.

Every form shares the family prompt (same fur, eyes, outline, moss-cap marker) so the set reads as one
family; each form adds its stage or branch description.

usage: python roster.py OUT_DIR [seeds=4] [only=name,name]
"""
import os
import sys
import torch
from diffusers import Flux2KleinPipeline

FAMILY = ('pixel art sprite, chibi cute bear, light brown fur, cream muzzle and cream belly, '
          'big round shiny black eyes with white highlights, rosy pink cheeks, thick dark brown outline, '
          'full body, front view, 32-bit pixel art, game asset, transparent background')

FORMS = {
    # stages
    'baby':      'tiny newborn baby bear cub, very round body, sitting, wearing a small green moss cap with one tiny sprout',
    'child':     'small young bear cub, sitting, wearing a green moss cap with a small sprout on top, holding a pink flower',
    # adult branches
    'bloom':     'grown bear standing, green moss cap covered in blooming pink and white flowers, gentle smile',
    'mushroom':  'grown sleepy bear sitting, wearing a big red mushroom cap with white spots on its head, half-closed sleepy eyes',
    'forest':    'big sturdy grown bear standing, a small green leafy tree growing out of its mossy head, calm face',
    'adventurer': 'grown bear standing in a heroic pose, green moss cap, wearing a green leaf cape, holding a wooden stick sword',
    'bookworm':  'grown bear sitting, green moss beret, round glasses, holding an open book',
    'chef':      'grown bear standing, white chef hat with green moss and a sprout, small apron, holding a wooden ladle',
    'firefly':   'grown bear standing at night, dark blue-green moss cap with glowing yellow fireflies, holding a small glowing lantern',
    'berry':     'chubby round grown bear sitting, moss cap with a berry bush full of red berries, holding berries, happy',
}

if __name__ == '__main__':
    out = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    only = sys.argv[3].split(',') if len(sys.argv) > 3 else list(FORMS)
    dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
    pipe = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',
                                              dtype=torch.float16 if dev == 'mps' else torch.bfloat16)
    pipe.to(dev)
    for name in only:
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        prompt = f'{FAMILY}, {FORMS[name]}'
        open(os.path.join(d, 'prompt.txt'), 'w').write(prompt + '\n')
        for seed in range(n):
            g = torch.Generator('cpu').manual_seed(seed)
            im = pipe(prompt=prompt, num_inference_steps=4, guidance_scale=1.0, height=512, width=512,
                      generator=g).images[0]
            im.save(os.path.join(d, f'gen_{seed:03d}.png'))
        print(name, flush=True)
