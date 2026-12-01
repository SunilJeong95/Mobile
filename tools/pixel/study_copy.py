"""Master-study copy step: v2_<name>_native.png -> copy_<name>.txt (palette + char map) -> redraw from
the text only -> compare_<name>.png (original | copy). Run inside refs/study; study copies stay local.
usage: python study_copy.py ORIGINAL_IMAGE NAME"""
import sys
from collections import Counter
from PIL import Image
orig, name = sys.argv[1], sys.argv[2]
nat = Image.open(f'v2_{name}_native.png').convert('RGB')
bg = Counter((nat.get_flattened_data() if hasattr(nat, "get_flattened_data") else nat.getdata())).most_common(1)[0][0]
chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@$&*+=-~'
pal = {}
rows = []
for y in range(nat.height):
    r = ''
    for x in range(nat.width):
        c = nat.getpixel((x, y))
        if c == bg: r += '.'; continue
        if c not in pal: pal[c] = chars[len(pal)]
        r += pal[c]
    rows.append(r)
with open(f'copy_{name}.txt', 'w') as f:
    f.write('. #%02x%02x%02x\n' % bg)
    for c, ch in pal.items(): f.write('%s #%02x%02x%02x\n' % (ch, *c))
    f.write('\n' + '\n'.join(rows) + '\n')
# redraw from the text only
lines = open(f'copy_{name}.txt').read().split('\n\n')
P = {l[0]: tuple(int(l[3+i:5+i], 16) for i in (0, 2, 4)) for l in lines[0].splitlines()}
G = lines[1].strip('\n').splitlines()
cp = Image.new('RGB', (len(G[0]), len(G)))
for y, r in enumerate(G):
    for x, ch in enumerate(r): cp.putpixel((x, y), P[ch])
assert cp.tobytes() == nat.tobytes()   # the text alone reproduces the recovered sprite
o = Image.open(orig).convert('RGB')
H = 640
o2 = o.resize((round(o.width * H / o.height), H), Image.LANCZOS)
k = max(1, H // cp.height)
c2 = cp.resize((cp.width * k, cp.height * k), Image.NEAREST)
sh = Image.new('RGB', (o2.width + c2.width + 30, H), (255, 255, 255))
sh.paste(o2, (0, 0)); sh.paste(c2, (o2.width + 30, (H - c2.height) // 2))
sh.save(f'compare_{name}.png')
print(name, cp.size, 'colours', len(P))
