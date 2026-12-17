"""Quanto il modello combacia col disegno in proiezione ortogonale: per fianco, fronte e sopra la sagoma piena del
disegno contro quella delle viste del modello (`Tools/livree_viste.py`), in percentuale (intersezione / unione,
senza la linea di terra). Scrive anche un'immagine per vista: grigio = coincide, rosso = solo nel disegno,
blu = solo nel modello. Usa le costanti del disegno di `Tools/sagome_da_proiezioni.py` (stesso disegno).
Uso: blender -b --python Tools/livree_viste.py -- <cartella> <id>
     python3 Tools/sagome_coincidenza.py <disegno> <cartella> <id>
Obiettivo (skill salento-veicolo-da-disegni): fianco >= 95%, fronte e sopra >= 92%."""
import collections
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sagome_da_proiezioni as sp       # noqa: E402

K = 400                                 # px/m del confronto


def sagoma_disegno(dis, box, kd):
    cr = dis.crop(box)
    cr = cr.resize((int(cr.width * K / kd), int(cr.height * K / kd)))
    a = np.asarray(cr) < 170
    a = np.asarray(Image.fromarray(a.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
    h, w = a.shape
    fuori = np.zeros_like(a)
    q = collections.deque()
    for y in range(h):
        for x in range(w):
            if (y in (0, h - 1) or x in (0, w - 1)) and not a[y, x]:
                fuori[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and not a[yy, xx] and not fuori[yy, xx]:
                fuori[yy, xx] = True
                q.append((yy, xx))
    return ~fuori


def vista(cart, id_, nome, rot=0):
    im = Image.open(f"{cart}/{id_}_{nome}.png").convert("RGBA")
    if rot:
        im = im.rotate(rot, expand=True)
    im = im.resize((im.width * K // 200, im.height * K // 200))
    a = Image.fromarray(((np.asarray(im)[..., 3] > 20) * 255).astype(np.uint8))
    # chiude le righe sottili trasparenti (contorni scuri del foglio) dentro la sagoma
    return np.asarray(a.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0


def confronta(nome, sd, sm, ancora_dis, ancora_can, box, kd, terra, uscita):
    f = K / kd
    ox = int(ancora_can[0] - (ancora_dis[0] - box[0]) * f)
    oy = int(ancora_can[1] - (ancora_dis[1] - box[1]) * f)
    big = np.zeros_like(sm)
    ys, xs = np.nonzero(sd)
    ys, xs = ys + oy, xs + ox
    ok = (ys >= 0) & (ys < big.shape[0]) & (xs >= 0) & (xs < big.shape[1])
    big[ys[ok], xs[ok]] = True
    if terra is not None:                       # la linea tratteggiata della terra non conta
        big[terra - 6:] = False
        sm[terra - 6:] = False
    u = (big | sm).sum()
    pc = 100 * (big & sm).sum() / u
    print(f"{nome}: coincidenza {pc:.1f}%  (solo disegno {100 * (big & ~sm).sum() / u:.1f}%, "
          f"solo modello {100 * (sm & ~big).sum() / u:.1f}%)")
    vis = np.full(sm.shape + (3,), 255, np.uint8)
    vis[big & sm] = (150, 150, 150)
    vis[big & ~sm] = (230, 40, 40)
    vis[sm & ~big] = (40, 90, 230)
    Image.fromarray(vis).save(uscita)
    return pc


def main(disegno, cart, id_):
    dis = Image.open(disegno).convert("L")
    kd = (sp.X1 - sp.X0) / sp.LUNGHEZZA
    vi = json.load(open(f"{cart}/{id_}_viste.json"))
    M = np.asarray(dis) < 150
    a0, a1 = sp.ZONA_FRONTE
    rb = np.nonzero(M[sp.TERRA - int(0.65 * kd), a0:a1])[0]
    fc = a0 + (rb.min() + rb.max()) / 2                      # centro della vista di fronte
    s0, s1 = sp.ZONA_SOPRA
    cb = np.nonzero(M[s0:s1, (sp.X0 + sp.X1) // 2])[0]
    tc = s0 + (cb.min() + cb.max()) / 2                      # asse della vista da sopra
    margine = (vi["destra"]["larg"] - sp.LUNGHEZZA) / 2 * K  # le viste hanno un bordo attorno al veicolo
    out = {}
    # fianco: retro e terra del disegno
    d = vi["destra"]
    sm = vista(cart, id_, "destra")
    terra = int((d["centro"][1] + d["alt"] / 2) * K)
    box = (sp.X0 - 66, 230, sp.X1 + 61, sp.TERRA + 25)
    out["fianco"] = confronta("fianco", sagoma_disegno(dis, box, kd), sm, (sp.X0, sp.TERRA), (margine, terra),
                              box, kd, terra, f"{cart}/{id_}_coincidenza_fianco.png")
    # fronte: centro e terra
    fv = vi["fronte"]
    sm = vista(cart, id_, "fronte")
    terra = int((fv["centro"][1] + fv["alt"] / 2) * K)
    box = (a0, 230, a1, sp.TERRA + 25)
    out["fronte"] = confronta("fronte", sagoma_disegno(dis, box, kd), sm, (fc, sp.TERRA), (sm.shape[1] / 2, terra),
                              box, kd, terra, f"{cart}/{id_}_coincidenza_fronte.png")
    # sopra: il modello ha il muso in basso, lo giro col muso a destra come nel disegno
    sm = vista(cart, id_, "sopra", rot=90)
    box = (sp.X0 - 66, s0 + 30, sp.X1 + 61, s1)
    out["sopra"] = confronta("sopra", sagoma_disegno(dis, box, kd), sm, (sp.X0, tc), (margine, sm.shape[0] / 2),
                             box, kd, None, f"{cart}/{id_}_coincidenza_sopra.png")
    return out


if __name__ == "__main__":
    main(*sys.argv[1:4])
