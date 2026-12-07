"""Foglio di controllo: ogni texture affiancata 2x2 (per vedere se si cuce) e messa in fila, opaca.

Uso: blender -b --python Tools/foglio_texture.py -- <out.png> <tex1.png> [tex2.png ...]
"""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
out, srcs = args[0], args[1:]
LATO = 256
tiles = []
for p in srcs:
    im = bpy.data.images.load(p, check_existing=False)
    im.alpha_mode = "CHANNEL_PACKED"
    w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, im.channels)[:, :, :3]
    bpy.data.images.remove(im)
    # riporta ogni texture a LATO x LATO (campionamento al punto piu' vicino) e affianca 2x2
    ys = (np.arange(LATO) * h // LATO)
    xs = (np.arange(LATO) * w // LATO)
    t = px[ys][:, xs]
    tiles.append(np.tile(t, (2, 2, 1)))
gap = np.ones((LATO * 2, 8, 3), np.float32)
row = []
for t in tiles:
    row += [t, gap]
sheet = np.concatenate(row[:-1], axis=1)
H, W, _ = sheet.shape
rgba = np.concatenate([sheet, np.ones((H, W, 1), np.float32)], axis=2)
im = bpy.data.images.new("foglio", W, H, alpha=False)
im.pixels[:] = rgba.ravel()
im.file_format = "PNG"
im.filepath_raw = out
im.save()
print("foglio", out, W, "x", H)
