"""3D-look samples of existing characters, using the generated art as the reference image.

Model: FLUX 3 Image Klein (FLUX Kommunity License: commercial use of outputs is allowed for users under
US$5M gross annual revenue, affiliates included; review outputs before release, disclose AI use where
the law requires it). Fetch the text_encoder/, transformer/, vae/ folders and modular_model_index.json
of unsloth/flux-3-image-klein-FP8 into MODEL_DIR (default ~/.cache/pixel-models/flux-3-image-klein).

- voxel: built from small cubes   - toy: 3D vinyl figure   - hibit: 2D pixel art with strong volume

usage: python styles3d.py OUT_DIR [seeds=1] [style,style] [char,char]      (DTYPE=bf16|fp16, SIZE=768)
"""
import json
import os
import sys
import tempfile
import time

import torch
from diffusers import ModularPipeline
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', '..', '..', 'art', 'concepts')
MODEL_DIR = os.environ.get('MODEL_DIR', os.path.expanduser('~/.cache/pixel-models/flux-3-image-klein'))

CHARS = {
    'mos': ('round18/generated/child.png',
            'a chibi baby bear with light brown fur, a cream muzzle and belly, rosy cheeks and big glossy black eyes, '
            'wearing a round green moss cap with a small two-leaf sprout, sitting and holding a pink flower in both paws'),
    'gureum': ('round19/generated/gureum_child.png',
               'a chibi bunny with pale lavender fur, a white belly, upright ears with pink insides, rosy cheeks and big '
               'glossy black eyes, a small fluffy white cloud resting on its head, sitting and holding a blue water drop'),
    'horong': ('round19/generated/horong_child.png',
               'a chibi orange tabby kitten with a cream chest, rosy cheeks and big glossy black eyes, a round glowing red '
               'paper lantern hanging from the tip of its raised striped tail, sitting next to a ball of red yarn'),
    'nunsong': ('round19/generated/nunsong_child.png',
                'a chibi penguin with a dark navy back, a white belly, a small orange beak and feet, rosy cheeks and big '
                'glossy black eyes, a light blue snowflake hairpin on its head, standing and holding a small snowball'),
}
STYLES = {
    'voxel': 'A 3D voxel art model of {c}. The whole character is built from small solid cubes with crisp edges. '
             'Three-quarter view from slightly above, soft global illumination, gentle ambient occlusion between the cubes, '
             'a soft contact shadow, plain off-white background.',
    'toy': 'A 3D render of a collectible vinyl toy figure of {c}. Smooth rounded volumes, soft matte plastic with subtle '
           'highlights, three-quarter view, soft studio key light from the upper left, warm rim light, ambient occlusion, '
           'a soft contact shadow, plain off-white background.',
    'hibit': 'A detailed pixel art game sprite of {c}. Crisp square pixels on a clean grid, a limited palette, a dark brown '
             'outline, and strong sculpted volume: light from the upper left, clear core shadows, bounce light and a thin '
             'rim light. Three-quarter view, a small contact shadow, plain off-white background.',
}
KEEP = ' Keep the same character design, colours, proportions and accessories as the reference image.'


def load(dtype):
    """load every component from MODEL_DIR; the optional prompt upsampler is left out."""
    with open(os.path.join(MODEL_DIR, 'modular_model_index.json')) as f:
        index = json.load(f)
    names = ['text_encoder', 'tokenizer', 'transformer', 'vae']
    for n in names:
        index[n][2]['pretrained_model_name_or_path'] = MODEL_DIR
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, 'modular_model_index.json'), 'w') as f:
            json.dump(index, f)
        # prompts below are already full captions: drop the upsampler step (an extra 18.8 GB model)
        blocks = ModularPipeline.from_pretrained(d).blocks
        blocks.sub_blocks.pop('prompt_upsampler')
        pipe = blocks.init_pipeline(d)
        pipe.load_components(names=names, dtype=dtype)
    return pipe


if __name__ == '__main__':
    out = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    styles = sys.argv[3].split(',') if len(sys.argv) > 3 else list(STYLES)
    chars = sys.argv[4].split(',') if len(sys.argv) > 4 else list(CHARS)
    size = int(os.environ.get('SIZE', 768))
    dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
    pipe = load({'bf16': torch.bfloat16, 'fp16': torch.float16}[os.environ.get('DTYPE', 'bf16')])
    pipe.to(dev)
    for st in styles:
        for ch in chars:
            ref, desc = CHARS[ch]
            d = os.path.join(out, st, ch)
            os.makedirs(d, exist_ok=True)
            prompt = STYLES[st].format(c=desc) + KEEP
            with open(os.path.join(d, 'prompt.txt'), 'w') as f:
                f.write(prompt + '\n')
            image = Image.open(os.path.join(ART, ref)).convert('RGB')
            for seed in range(n):
                t = time.time()
                im = pipe(prompt=prompt, image=image, height=size, width=size,
                          generator=torch.Generator('cpu').manual_seed(seed), output='images')[0]
                im.save(os.path.join(d, f'gen_{seed:03d}.png'))
                print(st, ch, seed, f'{time.time() - t:.0f}s', flush=True)
