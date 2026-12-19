"""Image prep (RECONSTRUCTED, simple version of what was done by hand per town):
  1. crop watermark strips (pass --crop-bottom 0.08 / --crop-top 0.10 per file),
  2. upscale to >= 2880 px wide (the Ken Burns canvas in photo.py is 2880x1620) with Lanczos
     (originals were upscaled with a better upscaler; Lanczos is the free fallback),
  3. save as high-quality JPEG into mt_up/<Town>/<name>.jpg
Usage: python3 prep_imgs.py in_dir out_dir [--crop-bottom F] [--crop-top F]
"""
import sys, os, glob
from PIL import Image, ImageOps
a = sys.argv[1:]; src, dst = a[0], a[1]
cb = float(a[a.index('--crop-bottom')+1]) if '--crop-bottom' in a else 0
ct = float(a[a.index('--crop-top')+1]) if '--crop-top' in a else 0
os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(os.path.join(src, '*'))):
    try: im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    except Exception: continue
    w, h = im.size; im = im.crop((0, int(h*ct), w, int(h*(1-cb)))); w, h = im.size
    if w < 2880: s = 2880 / w; im = im.resize((2880, round(h*s)), Image.LANCZOS)
    im.save(os.path.join(dst, os.path.splitext(os.path.basename(p))[0] + '.jpg'), quality=95)
    print(p, im.size)
