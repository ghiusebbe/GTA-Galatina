"""Ispeziona un PNG con Blender (sul PC non c'e' PIL): dimensioni, canali, range per canale.

Uso: blender -b --python Tools/ispeziona_png.py -- <file.png> [altro.png ...]
"""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for path in args:
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)
    print(f"\n{path}  {w}x{h}  canali={im.channels}")
    for i, name in zip(range(im.channels), "RGBA"):
        c = px[:, :, i]
        print(f"  {name}: min={c.min():.4f} max={c.max():.4f} media={c.mean():.4f} dev={c.std():.4f}")
    bpy.data.images.remove(im)
