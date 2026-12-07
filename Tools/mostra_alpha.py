"""Salva RGB e alpha di un PNG come due immagini opache affiancate (per vedere cosa c'e' davvero).

Uso: blender -b --python Tools/mostra_alpha.py -- <in.png> <out.png>
"""
import sys
import bpy
import numpy as np

src, out = sys.argv[sys.argv.index("--") + 1:][:2]
im = bpy.data.images.load(src, check_existing=False)
im.alpha_mode = "CHANNEL_PACKED"
w, h = im.size
px = np.array(im.pixels[:], np.float32).reshape(h, w, im.channels)
bpy.data.images.remove(im)
rgb = px[:, :, :3]
a = np.repeat(px[:, :, 3:4], 3, axis=2)
s = max(1, w // 384)
sheet = np.concatenate([rgb[::s, ::s], a[::s, ::s]], axis=1)
H, W, _ = sheet.shape
o = bpy.data.images.new("o", W, H, alpha=False)
o.pixels[:] = np.concatenate([sheet, np.ones((H, W, 1), np.float32)], axis=2).ravel()
o.file_format = "PNG"
o.filepath_raw = out
o.save()
