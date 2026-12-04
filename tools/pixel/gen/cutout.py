"""Cut the character out of a generated image with an open segmentation model, so white props (clouds,
snowballs, aprons) are not eaten by a colour-based background fill.

Model: isnet-anime via rembg (MIT; model Apache-2.0). Put isnet-anime.onnx in U2NET_HOME (download with curl
if Python SSL fails: github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx).

usage: python cutout.py IN.png OUT.png [IN OUT ...]
"""
import sys
from PIL import Image
from rembg import new_session, remove

if __name__ == '__main__':
    s = new_session('isnet-anime')
    args = sys.argv[1:]
    for src, dst in zip(args[::2], args[1::2]):
        remove(Image.open(src).convert('RGB'), session=s).save(dst)
        print(dst, flush=True)
