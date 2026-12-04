"""Generate candidates for growth families (baby -> child -> adult branches) in one run.

Every form in a family shares the family prompt (same body colours, eyes, outline and one marker that
survives every stage); each form adds its stage or branch description.

usage: python roster.py OUT_DIR FAMILY[,FAMILY] [seeds=4] [only=form,form]
       FAMILY: mos | gureum | horong | nunsong | dotori
"""
import os
import sys
import torch
from diffusers import Flux2KleinPipeline

STYLE = ('big round shiny black eyes with white highlights, rosy pink cheeks, thick dark brown outline, '
         'full body, front view, 32-bit pixel art, game asset, transparent background')

FAMILIES = {
    'mos': ('pixel art sprite, chibi cute bear, light brown fur, cream muzzle and cream belly, ' + STYLE, {
        'baby':      'tiny newborn baby bear cub, very round body, sitting, wearing a small green moss cap with one tiny sprout',
        'child':     'small young bear cub, sitting, wearing a green moss cap with a small sprout on top, holding a pink flower',
        'bloom':     'grown bear standing, green moss cap covered in blooming pink and white flowers, gentle smile',
        'mushroom':  'grown sleepy bear sitting, wearing a big red mushroom cap with white spots on its head, half-closed sleepy eyes',
        'forest':    'big sturdy grown bear standing, a small green leafy tree growing out of its mossy head, calm face',
        'adventurer': 'grown bear standing in a heroic pose, green moss cap, wearing a green leaf cape, holding a wooden stick sword',
        'bookworm':  'grown bear sitting, green moss beret, round glasses, holding an open book',
        'chef':      'grown bear standing, white chef hat with green moss and a sprout, small apron, holding a wooden ladle',
        'firefly':   'grown bear standing at night, dark blue-green moss cap with glowing yellow fireflies, holding a small glowing lantern',
        'berry':     'chubby round grown bear sitting, moss cap with a berry bush full of red berries, holding berries, happy',
    }),
    # 구름: rabbit, marker = a small white cloud floating on its head
    # (lavender fur and short upright ears: white + long drooping ears + clouds read as Cinnamoroll)
    'gureum': ('pixel art sprite, chibi cute bunny, soft pale lavender fur, white belly, short upright rounded ears with pink inside, '
               'a small fluffy white cloud on top of its head, ' + STYLE, {
        'baby':    'tiny newborn baby bunny, very round body, sitting, a tiny cloud on its head',
        'child':   'small young bunny sitting, a small cloud on its head, holding a little blue raindrop',
        'rainbow': 'grown bunny standing, cloud on its head with a small rainbow arching from it, rainbow striped scarf, cheerful',
        'raincloud': 'grown bunny standing, small grey rain cloud on its head, wearing a yellow raincoat, holding a small umbrella',
    }),
    # 호롱: cat, marker = a small round paper lantern hanging from the tail tip
    # (a flame on the tail tip read as Charmander)
    'horong': ('pixel art sprite, chibi cute kitten, orange tabby fur with cream belly, pointed ears, '
               'a small round glowing red paper lantern hangs from the tip of its curled tail, ' + STYLE, {
        'baby':    'tiny newborn baby kitten, very round body, sitting, tiny paper lantern on its tail',
        'child':   'small young kitten sitting, paper lantern on its tail, playing with a ball of yarn',
        'moonmage': 'grown cat standing, wearing a dark purple wizard hat with a crescent moon and stars, paper lantern on its tail, holding a small star wand',
        'angler':  'grown cat sitting, wearing a straw hat, holding a small fishing rod with a little blue fish, paper lantern on its tail',
    }),
    # 눈송이: penguin, marker = a snowflake hairpin
    'nunsong': ('pixel art sprite, chibi cute penguin, dark navy back, white belly, small orange beak and feet, '
                'a light blue snowflake hairpin on its head, ' + STYLE, {
        'baby':    'tiny fluffy grey baby penguin chick, very round body, standing, tiny snowflake hairpin',
        'child':   'small young penguin standing, snowflake hairpin, holding a small snowball',
        'skater':  'grown penguin gliding on ice skates, long red knitted scarf flowing, snowflake hairpin',
        'icecream': 'grown penguin standing, small striped shop apron, holding a big ice cream cone, snowflake hairpin',
    }),
    # 도토리: hamster, marker = an acorn cap worn as a hat
    # (grey and white dwarf hamster: orange and white read as Hamtaro)
    'dotori': ('pixel art sprite, chibi cute dwarf hamster, soft grey and white fur, round puffy cheeks, small round ears, '
               'wearing a brown acorn cap as a hat, ' + STYLE, {
        'baby':    'tiny newborn baby hamster, very round body, sitting, tiny acorn cap',
        'child':   'small young hamster sitting, acorn cap, holding a sunflower seed with both paws',
        'explorer': 'grown hamster standing, acorn cap, small brown backpack, holding a rolled map, adventurous',
        'baker':   'grown hamster standing, acorn cap on top of a small baker hat, white apron, holding a round loaf of bread',
    }),
}


if __name__ == '__main__':
    out = sys.argv[1]
    fams = sys.argv[2].split(',') if len(sys.argv) > 2 else ['mos']
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
    dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
    pipe = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',
                                              dtype=torch.float16 if dev == 'mps' else torch.bfloat16)
    pipe.to(dev)
    for fam in fams:
        family, forms = FAMILIES[fam]
        for name in (only or list(forms)):
            d = os.path.join(out, fam, name) if fam != 'mos' else os.path.join(out, name)
            os.makedirs(d, exist_ok=True)
            prompt = f'{family}, {forms[name]}'
            open(os.path.join(d, 'prompt.txt'), 'w').write(prompt + '\n')
            for seed in range(n):
                g = torch.Generator('cpu').manual_seed(seed)
                im = pipe(prompt=prompt, num_inference_steps=4, guidance_scale=1.0, height=512, width=512,
                          generator=g).images[0]
                im.save(os.path.join(d, f'gen_{seed:03d}.png'))
            print(fam, name, flush=True)
