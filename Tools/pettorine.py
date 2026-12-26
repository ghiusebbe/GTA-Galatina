"""
Le pettorine dei parcheggiatori abusivi e la divisa del vigile urbano, dipinte sulle texture dei personaggi che ci sono già:

    blender -b --python Tools/pettorine.py [-- <cartella di prova>]

Per ogni pixel della texture cerca il punto del corpo a cui appartiene (dalle coordinate UV del modello, in piedi a braccia aperte) e lo
colora se sta dentro la pettorina: così va bene su tutti i corpi, che hanno le stesse misure. Le pieghe vengono dalla mappa delle normali,
quindi le fantasie della camicia sotto non si vedono. Scrive Resources/Salento/Personaggi/<nome>_tex/ con gli stessi nomi delle texture di
partenza: in gioco le usa il personaggio con quel "texture" (personaggi.json). Arancione = i padroni di prima, gialla = i nostri.
"""
import os
import random
import re
import sys

import bpy
import numpy as np

QUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "Personaggi")
ARANCIO, GIALLO = (218, 86, 26), (196, 206, 46)
GRIGIO, BORDO = (188, 190, 184), (62, 60, 54)
CELESTE, BLU, BIANCO = (128, 152, 178), (32, 37, 56), (214, 214, 206)

# nome della cartella: (corpo di partenza, colore)
CHI = {
    "parcheggio_capitanu": ("pescatore_02", ARANCIO), "parcheggio_capustazione": ("folla_anziano_04", ARANCIO), "parcheggio_manager": ("folla_uomo_12", ARANCIO),
    "parcheggio_pippi": ("folla_uomo_03", GIALLO), "parcheggio_vitu": ("folla_uomo_07", GIALLO), "parcheggio_gigi": ("folla_uomo_02", GIALLO),
    "vigile": ("carabiniere_03", None),
}


def leggi(png):
    im = bpy.data.images.load(png)
    im.colorspace_settings.name = "Non-Color"
    L = im.size[0]
    a = np.empty(L * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(-1, L, 4)[..., :3] * 255                 # la riga 0 è in basso, come le UV


def meta(png, modello):
    if os.path.exists(png + ".meta"):
        return
    if not os.path.exists(modello + ".meta"):                  # certi corpi il .meta non ce l'hanno: le impostazioni sono uguali per tutti
        modello = os.path.join(QUI, "folla_uomo_07_tex", "m019_body_color.png")
    testo = open(modello + ".meta", encoding="utf-8").read()
    guid = "%032x" % random.Random("pettorine/" + "/".join(png.replace("\\", "/").split("/")[-2:])).getrandbits(128)
    open(png + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def scrivi(a, png, modello):
    H, L = a.shape[:2]
    im = bpy.data.images.new("x", L, H, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    p = np.ones((H, L, 4), np.float32)
    p[..., :3] = np.clip(a, 0, 255) / 255
    im.pixels.foreach_set(p.ravel())
    im.filepath_raw, im.file_format = png, "PNG"
    im.save()
    bpy.data.images.remove(im)
    if modello:
        meta(png, modello)


def sfoca(a, r):
    """Media su una finestra di 2r+1 pixel, due volte."""
    for _ in range(2):
        for asse in (0, 1):
            b = np.concatenate([np.repeat(np.take(a, [0], asse), r + 1, asse), a, np.repeat(np.take(a, [-1], asse), r, asse)], asse)
            c = np.cumsum(b, asse, dtype=np.float64)
            n = a.shape[asse]
            a = (np.take(c, range(2 * r + 1, n + 2 * r + 1), asse) - np.take(c, range(n), asse)) / (2 * r + 1)
    return a


def corpo(fbx):
    """Triangoli del modello vicino: per materiale, UV e punti nello spazio (z in alto, y avanti)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(QUI, fbx + ".fbx"), use_anim=False)
    out = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or ("LOD" in o.name and "LOD0" not in o.name):
            continue
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        lp, vt, mi = np.empty(n * 3, int), np.empty(n * 3, int), np.empty(n, int)
        me.loop_triangles.foreach_get("loops", lp)
        me.loop_triangles.foreach_get("vertices", vt)
        me.loop_triangles.foreach_get("material_index", mi)
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        m = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        for k, mat in enumerate(me.materials):
            s = mi == k
            out[mat.name.split(".")[0]] = (uv.reshape(-1, 2)[lp].reshape(-1, 3, 2)[s], co[vt].reshape(-1, 3, 3)[s])
    return out


def punti(tri, L):
    """Per ogni pixel il punto del corpo (nan dove la texture non è usata), con due pixel di bordo in più."""
    uv, co = tri
    P = np.full((L, L, 3), np.nan)
    for t, q in zip(uv * L - .5, co):
        a, b = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 2
        a, b = np.maximum(a, 0), np.minimum(b, L)
        if (b <= a).any():
            continue
        y, x = np.mgrid[a[1]:b[1], a[0]:b[0]]
        e, f = t[1] - t[0], t[2] - t[0]
        d = e[0] * f[1] - e[1] * f[0]
        if abs(d) < 1e-9:
            continue
        u = ((x - t[0, 0]) * f[1] - (y - t[0, 1]) * f[0]) / d
        v = ((y - t[0, 1]) * e[0] - (x - t[0, 0]) * e[1]) / d
        s = 1.0 / max(1.0, np.sqrt(abs(d)))                    # un pixel oltre i lati, se no restano fili del colore di prima
        dentro = (u > -s) & (v > -s) & (u + v < 1 + s)
        z = P[a[1]:b[1], a[0]:b[0]]
        z[dentro] = (q[0] + u[..., None] * (q[1] - q[0]) + v[..., None] * (q[2] - q[0]))[dentro]
    return P


def stoffa(cartella, nome, rgb, colore, scuro=.0):
    """Il colore con le pieghe: dettaglio dalle normali, ombre grandi dalla luminosità."""
    n = os.path.join(QUI, cartella, nome.replace("_color", "_normal"))
    L = rgb.shape[0]
    luce = rgb.mean(2)
    largo = sfoca(luce, L // 28)
    ombra = np.clip((largo + 40) / (sfoca(luce, L // 7) + 40), .72, 1.18)
    if os.path.exists(n) and os.path.getsize(n) > 500:
        k = leggi(n)
        if k.shape[0] != L:
            r = np.arange(L) * k.shape[0] // L
            k = k[r][:, r]
        ombra = ombra * np.clip(1 + ((k[..., 1] - 128) * .55 + (k[..., 0] - 128) * .35) / 128, .6, 1.35)
    return np.asarray(colore, float) * (ombra[..., None] - scuro)


def p_grande(x, z):
    """La P sulla schiena, larga 14 cm e alta 20: vero dentro."""
    asta = (x > -.055) & (x < -.02) & (z > -.10) & (z < .10)
    r = np.hypot(np.maximum(x, 0), z - .042)
    return asta | ((x >= -.02) & (r < .058) & (r > .024))


def pettorina(P, colore, tessuto, rgb):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    # giro manica: largo sulla spalla, si stringe un po' davanti; sotto l'ascella prende tutto il fianco
    manica = np.where(z > 1.30, .172 + .02 * np.clip((1.50 - z) / .2, 0, 1), .30)
    scollo = np.where(y > .01, .085 * np.clip((z - 1.25) / .16, 0, 1) ** .8, .085 * np.sqrt(np.clip((z - 1.465) / .035, 0, 1)))      # a V davanti, tondo dietro
    alto = np.where(y > .01, z > 1.25, z > 1.465)
    dentro = (z > .985) & (z < 1.53) & (x < manica) & ~(alto & (x < scollo))
    out = rgb.copy()
    fili = (x > manica - .008) | (z < .994) | (alto & (x < scollo + .008)) | ((y > .01) & (z <= 1.25) & (x < .004))
    bande = ((z > 1.06) & (z < 1.105)) | ((z > 1.165) & (z < 1.21)) | ((x > .100) & (x < .136) & (z > 1.21))
    vicini = ((z > 1.052) & (z < 1.113)) | ((z > 1.157) & (z < 1.218)) | ((x > .092) & (x < .144) & (z > 1.21))
    lettera = (y < 0) & p_grande(P[..., 0], z - 1.335) & (x < .08)
    out[dentro] = tessuto(colore)[dentro]
    out[dentro & vicini] = (tessuto(colore) * .82)[dentro & vicini]
    out[dentro & bande] = tessuto(GRIGIO)[dentro & bande]
    out[dentro & lettera] = tessuto(BORDO)[dentro & lettera]
    out[dentro & fili & ~bande] = tessuto(BORDO)[dentro & fili & ~bande]
    return out


def vigile(P, nome, tessuto, rgb):
    """Camicia celeste, pantaloni blu senza bande, berretto bianco con la visiera scura; via la bandoliera e le mostrine rosse."""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    pelle = (r > 90) & (r - b > 30) & (g > .5 * r) & (g < .9 * r)
    out = rgb.copy()
    if "body" in nome:
        camicia = (z > 1.0) & (x < .74)
        colletto = (z > 1.47) & (x < .10) & ~pelle
        cravatta = (y > 0) & (x < .022) & (z > 1.12) & (z < 1.50)
        cinta = (z > .985) & (z < 1.03) & (x < .3)
        pantaloni = ((z > .10) | ((z > .03) & (r > 1.5 * g))) & (z <= .985) & (x < .4)
        out[pantaloni] = tessuto(BLU)[pantaloni]
        out[camicia] = tessuto(CELESTE)[camicia]
        out[colletto] = tessuto(CELESTE)[colletto]
        out[cravatta] = tessuto(BLU)[cravatta]
        out[cinta] = tessuto(BIANCO)[cinta]
    else:
        berretto = (z > 1.755) & ~pelle
        visiera = (y > .115) & (z < 1.79)
        out[berretto & ~visiera] = tessuto(BIANCO)[berretto & ~visiera]
        colletto = (z < 1.56) & ~pelle
        out[colletto] = tessuto(CELESTE)[colletto]
    return out


def main():
    prova = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else None
    for chi, (fbx, colore) in CHI.items():
        tri = corpo(fbx)
        da = fbx + "_tex"
        out = os.path.join(prova or QUI, chi + "_tex")
        os.makedirs(out, exist_ok=True)
        for mat, t in tri.items():
            nome = mat + "_color.png"
            png = os.path.join(QUI, da, nome)
            if not os.path.exists(png) or not (mat.endswith("_body") or mat.endswith("_head")) or (not colore and not mat.startswith("m172")):
                continue                                       # del vigile si cambia la divisa, non il viso
            rgb = leggi(png)
            P = punti(t, rgb.shape[0])
            with np.errstate(invalid="ignore"):
                def tessuto(c):
                    return stoffa(da, nome, rgb, c)
                nuova = pettorina(P, colore, tessuto, rgb) if colore else vigile(P, nome, tessuto, rgb)
            if np.abs(nuova - rgb).max() < 1:
                continue                                       # qui non c'è niente da cambiare: resta quella di prima
            scrivi(nuova, os.path.join(out, nome), None if prova else png)
            print("scritto", chi, nome, rgb.shape[0])


main()
