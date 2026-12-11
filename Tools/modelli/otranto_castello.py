"""
Castello Aragonese di Otranto (1485-98, bastioni del 1578), sulla sagoma vera di OpenStreetMap:
tre torrioni cilindrici ("rondelle") con scarpa e doppio cordone, il bastione a punta di lancia verso
il porto, il cortile interno, l'ingresso da Piazza Castello col ponte sul fossato e lo stemma di Carlo V.

Muratura e stemma vengono da una foto vera del lato d'ingresso (Tools/modelli/otranto_texture.py).
Il gioco ha il terreno piatto: il fossato resta a quota 0 e la scarpa è accorciata, il resto ha le misure vere.

    blender -b --python Tools/modelli/otranto_castello.py                  (esporta l'FBX e l'anteprima)
    blender -b --python Tools/modelli/otranto_castello.py -- --viste DIR   (in più: 4 viste di controllo in DIR)

Assi: con heading = 0 l'FBX di _comune.py arriva in Unity girato di 180 gradi, quindi qui est = -X e nord = -Y.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401
from _comune import _collega, _materiali  # noqa: E402
from mathutils import geometry  # noqa: E402

CARTELLA_TEX_GIOCO = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")


def mat_gioco(nome, file_texture):
    """Materiale con una texture del gioco: Unity la ritrova per nome del file."""
    if nome in _materiali:
        return _materiali[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nodi = m.node_tree.nodes
    img = nodi.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(CARTELLA_TEX_GIOCO, file_texture))
    m.node_tree.links.new(img.outputs["Color"], nodi["Principled BSDF"].inputs["Base Color"])
    nodi["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    _materiali[nome] = m
    return m


nuova_scena()
MURO = mat_gioco("otr_muro", "otr_muro.jpg")
SCARPA = mat_gioco("otr_scarpa", "otr_scarpa.jpg")
STEMMA = mat_gioco("otr_stemma", "otr_stemma.jpg")
CHIARA = mat_gioco("otr_pietra_chiara", "otr_pietra_chiara.jpg")
TERRAZZA = mat_gioco("otr_terrazza", "lastrico.png")
BASOLATO = mat_gioco("otr_basolato", "basolato.png")
BUIO, PORTA, FERRO_ = OMBRA(), LEGNO(), FERRO()
TAVOLE = materiale("legno_tavole", srgb(120, 92, 62))
METRI = {MURO.name: 6.5, SCARPA.name: 4.0, CHIARA.name: 3.0, TERRAZZA.name: 4.0, BASOLATO.name: 4.0}


def B(e, n):
    """Metri verso est e nord dal punto del luogo (40.14446, 18.49235) -> coordinate Blender."""
    return Vector((-e, -n))


# ---------------------------------------------------------------- pianta (OpenStreetMap, relazione 4850925)
TORRI = {  # centro (est, nord), raggio alla base, lati
    "nord": (B(-1.8, 24.9), 7.1, 24),
    "ovest": (B(-29.3, -2.4), 10.7, 32),
    "sud": (B(-3.4, -21.3), 9.7, 28),
}
CINTA = [B(*p) for p in (
    (3.3, 18.7), (-2.0, 22.0), (-8.4, 21.2), (-22.7, 6.7), (-27.0, -2.0), (-24.0, -11.9), (-11.9, -17.1),
    (-4.0, -21.0), (6.2, -23.6), (34.2, -21.8), (36.5, -1.2), (60.0, 1.1), (66.8, 32.5), (34.9, 22.5),
    (35.0, 15.7), (24.1, 8.0), (19.4, 5.1))]          # i punti dentro i torrioni restano nascosti
CORTILE = [B(*p) for p in ((-2.2, 11.3), (14.3, -3.6), (3.5, -13.0), (-14.3, -2.3), (-7.4, 5.5))]
PORTALE = B(-16.8, 12.7)                             # dove il ponte tocca il muro (lato di Piazza Castello)

# profilo del muro: (quota, rientro dalla linea di base). Scarpa, cordone basso, muro a leggera scarpa,
# cordone alto, parapetto dritto, spessore del parapetto, terrazza.
H_TERRAZZA, H_CINTA = 11.3, 12.8
PROFILO = [(-0.2, 0.0), (4.0, 1.35), (4.08, 1.05), (4.42, 1.05), (4.5, 1.4), (9.8, 2.05), (9.88, 1.77),
           (10.22, 1.77), (10.3, 2.1), (H_CINTA, 2.1), (H_CINTA, 3.7), (H_TERRAZZA, 3.7)]
H_TERRAZZA_T, H_TORRE = 12.9, 14.2
PROFILO_T = [(-0.2, 0.0), (4.0, 1.2), (4.08, 0.9), (4.42, 0.9), (4.5, 1.25), (9.8, 1.8), (9.88, 1.5),
             (10.22, 1.5), (10.3, 1.85), (H_TORRE, 1.85), (H_TORRE, 3.5), (H_TERRAZZA_T, 3.5)]


def rientro(z, profilo=PROFILO):
    """Di quanto il muro rientra a quota z (senza i cordoni)."""
    lisci = [profilo[0], profilo[1], profilo[4], profilo[5], profilo[8], profilo[9]]
    for (z0, r0), (z1, r1) in zip(lisci, lisci[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * max(0.0, (z - z0)) / max(z1 - z0, 1e-6)
    return lisci[-1][1]


def antiorario(pts):
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def rientra(pts, d):
    """Poligono antiorario spostato verso l'interno di d metri (spigoli a punta)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))     # normali verso fuori
        m = (n1 + n2).normalized()
        out.append(p1 - m * (d / max(m.dot(n1), 0.3)))
    return out


CINTA, CORTILE = antiorario(CINTA), antiorario(CORTILE)


def _uv(bm):
    return bm.loops.layers.uv.verify()


def _quad(bm, uv, vs, uvs, mat_i):
    f = bm.faces.new(vs)
    f.material_index = mat_i
    for loop, t in zip(f.loops, uvs):
        loop[uv].uv = t
    return f


def _tappo(bm, uv, anelli, z, mat_i, metri):
    """Chiude con un piano il poligono (primo anello = bordo, gli altri = buchi)."""
    piatto = [[Vector((p.x, p.y, 0)) for p in a] for a in anelli]
    vs = [bm.verts.new((p.x, p.y, z)) for a in anelli for p in a]
    for tri in geometry.tessellate_polygon(piatto):
        try:
            f = bm.faces.new([vs[i] for i in tri])
        except ValueError:
            continue
        f.material_index = mat_i
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x / metri, loop.vert.co.y / metri)


def cinta():
    """Il corpo del castello: muri a scarpa lungo la sagoma, terrazza col parapetto e cortile scavato."""
    bm = bmesh.new()
    uv = _uv(bm)
    n = len(CINTA)
    lung = [0.0]
    for a, b in zip(CINTA, CINTA[1:] + CINTA[:1]):
        lung.append(lung[-1] + (b - a).length)
    v_prof = [0.0]
    for (z0, r0), (z1, r1) in zip(PROFILO, PROFILO[1:]):
        v_prof.append(v_prof[-1] + math.hypot(z1 - z0, r1 - r0))
    anelli = [[bm.verts.new((p.x, p.y, z)) for p in rientra(CINTA, r)] for z, r in PROFILO]
    for k in range(len(PROFILO) - 1):
        mi = 1 if k == 0 else 0
        s = METRI[SCARPA.name] if k == 0 else METRI[MURO.name]
        for i in range(n):
            j = (i + 1) % n
            _quad(bm, uv, [anelli[k][i], anelli[k][j], anelli[k + 1][j], anelli[k + 1][i]],
                  [(lung[i] / s, v_prof[k] / s), (lung[i + 1] / s, v_prof[k] / s),
                   (lung[i + 1] / s, v_prof[k + 1] / s), (lung[i] / s, v_prof[k + 1] / s)], mi)
    # terrazza (col buco del cortile), pareti del cortile, fondo
    _tappo(bm, uv, [rientra(CINTA, PROFILO[-1][1]), CORTILE[::-1]], H_TERRAZZA, 2, METRI[TERRAZZA.name])
    m = len(CORTILE)
    su = [bm.verts.new((p.x, p.y, H_TERRAZZA)) for p in CORTILE]
    giu = [bm.verts.new((p.x, p.y, -0.2)) for p in CORTILE]
    s, u = METRI[MURO.name], 0.0
    for i in range(m):
        j = (i + 1) % m
        du = (CORTILE[j] - CORTILE[i]).length
        _quad(bm, uv, [giu[j], giu[i], su[i], su[j]],
              [((u + du) / s, 0), (u / s, 0), (u / s, H_TERRAZZA / s), ((u + du) / s, H_TERRAZZA / s)], 0)
        u += du
    _tappo(bm, uv, [CINTA, CORTILE[::-1]], -0.2, 0, s)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("cinta")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("cinta", me)
    for mt in (MURO, SCARPA, TERRAZZA):
        me.materials.append(mt)
    return _collega(ob)


def torrione(nome, centro, raggio, lati):
    """Torrione cilindrico: scarpa, due cordoni, parapetto spesso e terrazza."""
    bm = bmesh.new()
    uv = _uv(bm)
    v_prof = [0.0]
    for (z0, r0), (z1, r1) in zip(PROFILO_T, PROFILO_T[1:]):
        v_prof.append(v_prof[-1] + math.hypot(z1 - z0, r1 - r0))
    giro = 2 * math.pi * (raggio - 1.5)
    anelli = [[bm.verts.new((centro.x + math.cos(2 * math.pi * i / lati) * (raggio - r),
                             centro.y + math.sin(2 * math.pi * i / lati) * (raggio - r), z))
               for i in range(lati)] for z, r in PROFILO_T]
    for k in range(len(PROFILO_T) - 1):
        mi = 1 if k == 0 else 0
        s = METRI[SCARPA.name] if k == 0 else METRI[MURO.name]
        rip = max(1, round(giro / s))            # la texture fa un numero intero di giri: niente giunta
        for i in range(lati):
            j = (i + 1) % lati
            _quad(bm, uv, [anelli[k][i], anelli[k][j], anelli[k + 1][j], anelli[k + 1][i]],
                  [(rip * i / lati, v_prof[k] / s), (rip * (i + 1) / lati, v_prof[k] / s),
                   (rip * (i + 1) / lati, v_prof[k + 1] / s), (rip * i / lati, v_prof[k + 1] / s)], mi)
    for anello, mi in ((anelli[-1], 2), (anelli[0][::-1], 0)):
        f = bm.faces.new(anello)
        f.material_index = mi
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x / METRI[TERRAZZA.name], loop.vert.co.y / METRI[TERRAZZA.name])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for mt in (MURO, SCARPA, TERRAZZA):
        me.materials.append(mt)
    return _collega(bpy.data.objects.new(nome, me))


# ---------------------------------------------------------------- pezzi appoggiati ai muri

def sul_muro(obs, origine, fuori, rientro_z=None):
    """Porta dei pezzi costruiti "in piano" (x lungo il muro, y verso fuori, z in alto) su un muro:
    origine sulla linea di base, 'fuori' = normale del muro. Con rientro_z i pezzi seguono la scarpa."""
    lungo = Vector((fuori.y, -fuori.x))
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        for v in ob.data.vertices:
            x, y, z = v.co
            p = origine + lungo * x + fuori * (y - (rientro_z(z) if rientro_z else 0.0))
            v.co = (p.x, p.y, z)
        ob.data.update()


def cannoniera(z, largo=1.3):
    """Bocca da fuoco ad arco con il davanzale in pietra chiara, come sul lato d'ingresso."""
    buco = arco_a_tutto_sesto("cannoniera", (0, 0.0, z), largo, largo * 0.35, 0.16, BUIO)
    soglia = box("cannoniera_soglia", (0, 0.06, z - 0.28), (largo + 0.5, 0.3, 0.28), CHIARA)
    return [buco, soglia]


def lato(pts, i):
    a, b = pts[i], pts[(i + 1) % len(pts)]
    e = (b - a).normalized()
    return a, b, Vector((e.y, -e.x)), (b - a).length          # normale verso fuori (poligono antiorario)


def nel_poligono(p, pts):
    dentro = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            dentro = not dentro
    return dentro


def dentro_un_torrione(p, margine=1.0):
    return any((p - c).length < r + margine for c, r, _ in TORRI.values())


# ---------------------------------------------------------------- costruzione
corpo = cinta()
torri = {nome: torrione("torre_" + nome, *dati) for nome, dati in TORRI.items()}

# lato d'ingresso: è il lato della cinta che passa dal punto del portale
i_ing = min(range(len(CINTA)), key=lambda i: geometry.intersect_point_line(
    PORTALE.to_3d(), CINTA[i].to_3d(), CINTA[(i + 1) % len(CINTA)].to_3d())[0].to_2d().__sub__(PORTALE).length)
FUORI = lato(CINTA, i_ing)[2]

# avancorpo del portale (dritto, in pietra chiara) e galleria fino al cortile
avancorpo = box("portale_avancorpo", (0, -0.75, 0), (4.6, 1.8, 4.5), CHIARA)
uv_cubo(avancorpo, METRI[CHIARA.name])
taglio = arco_a_tutto_sesto("taglio", (0, -6.0, -0.5), 2.8, 3.1, 16.0, MURO)
uv_cubo(taglio, METRI[MURO.name])
sul_muro([avancorpo, taglio], PORTALE, FUORI)
sottrai(avancorpo, taglio, elimina_taglio=False)
sottrai(corpo, taglio)

# cannoniere sui parapetti: tagli veri nello spessore del muro
tagli = []
for i in range(len(CINTA)):
    a, b, fuori, lung = lato(CINTA, i)
    if lung < 9:
        continue
    quante = max(1, int(lung // 9))
    for k in range(quante):
        p = a + (b - a) * ((k + 0.5) / quante)
        if dentro_un_torrione(p, 2.0) or (p - PORTALE).length < 4:
            continue
        t = box("taglio_parapetto", (0, 0, H_TERRAZZA + 0.75), (1.2, 2.6, 1.2), MURO)
        sul_muro(t, p - fuori * 2.9, fuori)
        tagli.append(t)
for nome, (c, r, lati) in TORRI.items():
    quante = 6 if r < 8 else 8
    tt = []
    for k in range(quante):
        ang = 2 * math.pi * (k + 0.5) / quante
        fuori = Vector((math.cos(ang), math.sin(ang)))
        t = box("taglio_parapetto", (0, 0, H_TERRAZZA_T + 0.7), (1.3, 2.6, 1.2), MURO)
        sul_muro(t, c + fuori * (r - 2.7), fuori)
        tt.append(t)
    with bpy.context.temp_override(active_object=tt[0], selected_editable_objects=tt):
        bpy.ops.object.join()
    uv_cubo(tt[0], METRI[MURO.name])
    sottrai(torri[nome], tt[0])
for t in tagli:                      # uno alla volta: tutti insieme la booleana svuota il corpo
    uv_cubo(t, METRI[MURO.name])
    prima = corpo.data.copy()
    sottrai(corpo, t)
    if len(corpo.data.polygons) < len(prima.polygons):
        corpo.data = prima
        print("taglio del parapetto saltato")

# sopra il portale: fascia chiara che interrompe il cordone alto, stemma di Carlo V, caditoia in cima
fascia_r = lambda z: 1.4 + 0.7 * (z - 4.5) / (H_CINTA - 4.5)      # noqa: E731
fascia = box("portale_fascia", (0, -0.2, 4.5), (3.4, 0.64, H_CINTA - 4.5), CHIARA)
uv_cubo(fascia, METRI[CHIARA.name])
bm = bmesh.new()
uv = _uv(bm)
L, H0, H1 = 3.0, 6.9, 9.7
_quad(bm, uv, [bm.verts.new((L / 2, 0.16, H0)), bm.verts.new((-L / 2, 0.16, H0)),
               bm.verts.new((-L / 2, 0.16, H1)), bm.verts.new((L / 2, 0.16, H1))],
      [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
me = bpy.data.meshes.new("portale_stemma")
bm.to_mesh(me)
bm.free()
me.materials.append(STEMMA)
stemma = _collega(bpy.data.objects.new("portale_stemma", me))
sul_muro([fascia, stemma], PORTALE, FUORI, fascia_r)
caditoia = [box("caditoia", (0, 0.4, 11.9), (2.4, 0.9, 1.3), CHIARA)]
caditoia += [box("caditoia_mensola", (x, 0.3, 11.35), (0.32, 0.7, 0.55), CHIARA) for x in (-0.85, 0, 0.85)]
for o in caditoia:
    uv_cubo(o, METRI[CHIARA.name])
sul_muro(caditoia, PORTALE, FUORI, lambda z: 2.1)
portone = [box("portone_anta", (x, -1.2, 0), (0.12, 1.3, 3.3), PORTA) for x in (-1.34, 1.34)]   # ante aperte
sul_muro(portone, PORTALE, FUORI)

# finestre e bocche da fuoco del lato d'ingresso (come nella foto)
for x, z in ((-6.0, 2.3), (6.0, 2.3), (9.0, 6.6)):
    sul_muro(cannoniera(z), PORTALE + Vector((FUORI.y, -FUORI.x)) * x, FUORI, rientro)
finestra = [box("finestra_vetro", (0, 0.0, 6.2), (1.1, 0.14, 1.3), VETRO()),
            box("finestra_cornice", (0, -0.02, 6.05), (1.5, 0.12, 1.6), CHIARA)]
sul_muro(finestra, PORTALE + Vector((FUORI.y, -FUORI.x)) * -6.0, FUORI, rientro)

# bocche da fuoco sugli altri lati e sui torrioni
for i in range(len(CINTA)):
    a, b, fuori, lung = lato(CINTA, i)
    if lung < 12 or i == i_ing:
        continue
    quante = int(lung // 13)
    for k in range(quante):
        p = a + (b - a) * ((k + 0.5) / quante)
        if not dentro_un_torrione(p, 2.5):
            sul_muro(cannoniera(1.9 if k % 2 == 0 else 6.4), p, fuori, rientro)
for nome, (c, r, lati) in TORRI.items():
    quante = 5 if r < 8 else 7
    for k in range(quante):
        ang = 2 * math.pi * k / quante + 0.3
        fuori = Vector((math.cos(ang), math.sin(ang)))
        if nel_poligono(c + fuori * (r + 1.5), CINTA):      # da quella parte c'è il muro, non il fossato
            continue
        sul_muro(cannoniera(1.9 if k % 2 == 0 else 6.6, 1.4), c + fuori * r, fuori,
                 lambda z: rientro(z, PROFILO_T))

# ponte sul fossato: tavolato in legno fra due spallette in pietra
LP = 12.3
ponte = [box("ponte_tavolato", (0, LP / 2, 0), (3.5, LP, 0.14), TAVOLE)]
for x in (-2.0, 2.0):
    ponte.append(box("ponte_spalletta", (x, LP / 2 + 0.2, 0), (0.5, LP - 0.4, 1.0), MURO))
    ponte.append(box("ponte_copertina", (x, LP / 2 + 0.2, 1.0), (0.62, LP - 0.3, 0.12), CHIARA))
    ponte.append(box("ponte_pilastrino", (x, LP + 0.1, 0), (0.75, 0.75, 1.45), CHIARA))
for o in ponte[1:]:
    uv_cubo(o, METRI[MURO.name])
sul_muro(ponte, PORTALE, FUORI)

# pavimento del cortile e della galleria
bm = bmesh.new()
_tappo(bm, _uv(bm), [CORTILE], 0.05, 0, METRI[BASOLATO.name])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("cortile_pavimento")
bm.to_mesh(me)
bm.free()
me.materials.append(BASOLATO)
pav = _collega(bpy.data.objects.new("cortile_pavimento", me))
if pav.data.polygons[0].normal.z < 0:
    capovolgi(pav)
galleria = box("galleria_pavimento", (0, -6.3, 0), (2.8, 13.0, 0.05), BASOLATO)
sul_muro(galleria, PORTALE, FUORI)
uv_cubo(galleria, METRI[BASOLATO.name])

# cortile: archi a piano terra, marcapiano, finestre al primo piano, scala esterna e pozzo
USCITA = PORTALE - FUORI * 11.8
for i in range(len(CORTILE)):
    a, b, fuori, lung = lato(CORTILE, i)
    verso = -fuori                                    # la parete guarda dentro il cortile
    lungo = Vector((verso.y, -verso.x))
    centro = (a + b) / 2
    pezzi = [box("cortile_marcapiano", (0, 0.1, 5.3), (lung - 0.2, 0.24, 0.3), CHIARA)]
    scala = i == max(range(len(CORTILE)), key=lambda j: lato(CORTILE, j)[3])
    quante = max(1, int(lung // 4.6))
    for k in range(quante):
        x = (k + 0.5 - quante / 2) * (lung / quante)
        p = centro + lungo * x
        if (p - USCITA).length < 3.2:
            continue
        if not (scala and x > -1.0):
            pezzi.append(arco_a_tutto_sesto("cortile_arco", (x, 0.0, 0.05), 2.3, 2.1, 0.16, BUIO))
            pezzi.append(box("cortile_porta", (x, 0.02, 0.05), (1.5, 0.18, 2.3), PORTA))
        pezzi.append(box("cortile_finestra", (x, 0.0, 6.6), (1.1, 0.14, 1.7), BUIO))
        pezzi.append(box("cortile_finestra_cornice", (x, -0.02, 6.45), (1.5, 0.12, 2.0), CHIARA))
    if scala:                                         # scala in pietra lungo la parete, fino al ballatoio
        for g in range(15):
            pezzi.append(box("scala_gradino", (-0.6 + g * 0.6, 0.85, 0.05), (0.6, 1.7, 0.31 * (g + 1)), CHIARA))
        pezzi.append(box("scala_ballatoio", (-0.6 + 15 * 0.6 + 0.9, 0.85, 0.05), (2.4, 1.7, 0.31 * 15), CHIARA))
        pezzi.append(box("scala_porta", (-0.6 + 15 * 0.6 + 0.9, 0.02, 4.7), (1.3, 0.2, 2.3), PORTA))
    for o in pezzi:
        if o.data.materials[0] == CHIARA:
            uv_cubo(o, METRI[CHIARA.name])
    sul_muro(pezzi, centro, verso)
cx = sum((p for p in CORTILE), Vector((0, 0))) / len(CORTILE)
pozzo = [cilindro("pozzo", (cx.x, cx.y, 0.05), 1.0, 0.9, CHIARA, lati=10),
         cilindro("pozzo_buio", (cx.x, cx.y, 0.9), 0.72, 0.07, BUIO, lati=10)]
for dx in (-0.95, 0.95):
    pozzo.append(box("pozzo_montante", (cx.x + dx, cx.y, 0.95), (0.1, 0.1, 1.5), FERRO_))
pozzo.append(box("pozzo_traversa", (cx.x, cx.y, 2.4), (2.0, 0.1, 0.1), FERRO_))
uv_cubo(pozzo[0], METRI[CHIARA.name])

# un pezzo per materiale (il corpo e i torrioni ne hanno tre)
for ob in [corpo] + list(torri.values()):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
for ob in bpy.context.scene.objects:
    if ob.type == "MESH" and len(ob.data.materials) > 1:
        usati = {p.material_index for p in ob.data.polygons}
        tieni = ob.data.materials[min(usati)] if usati else ob.data.materials[0]
        ob.data.materials.clear()
        ob.data.materials.append(tieni)
        for p in ob.data.polygons:
            p.material_index = 0

esporta("otranto_castello", anteprima=False)


# ---------------------------------------------------------------- anteprime
def vista(percorso, da, verso, lente=32, larga=(960, 640)):
    cam = bpy.context.scene.camera
    cam.location = da
    cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = larga
    bpy.context.scene.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("ANTEPRIMA", percorso)


scena = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
bpy.context.object.data.materials.append(materiale("terreno_prato", srgb(118, 128, 84)))
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scena.camera = _collega(cam)
sole = _collega(bpy.data.objects.new("Sole", bpy.data.lights.new("Sole", "SUN")))
sole.rotation_euler = (math.radians(52), 0, math.radians(-150))     # sole da sud-ovest, come il pomeriggio
sole.data.energy = 4.0
sole.data.angle = math.radians(2)
mondo = bpy.data.worlds.new("Cielo")
mondo.use_nodes = True
mondo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.62, 0.85, 1)
mondo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
scena.world = mondo
scena.render.engine = "CYCLES"
scena.cycles.samples = 40
scena.cycles.device = "CPU"
scena.view_settings.view_transform = "Standard"

p3 = lambda p, z: (p.x, p.y, z)      # noqa: E731
davanti = PORTALE + FUORI * 60
vista(os.path.join(CARTELLA_ANTEPRIME, "otranto_castello.png"),
      p3(davanti + Vector((FUORI.y, -FUORI.x)) * 25, 38), p3(B(8, 2), 4), lente=30)
if "--viste" in sys.argv:
    d = sys.argv[sys.argv.index("--viste") + 1]
    os.makedirs(d, exist_ok=True)
    vista(os.path.join(d, "portale.png"), p3(PORTALE + FUORI * 17 + Vector((FUORI.y, -FUORI.x)) * 2.5, 2.2),
          p3(PORTALE, 6.5), lente=24)
    vista(os.path.join(d, "bastione.png"), p3(B(105, -45), 30), p3(B(25, 5), 5), lente=32)
    vista(os.path.join(d, "alto.png"), (0.01, 0, 190), (0, 0, 0), lente=50)
    vista(os.path.join(d, "cortile.png"), p3(B(8, -22), 40), p3(B(0, 2), 2), lente=35)
    vista(os.path.join(d, "torri_sud.png"), p3(B(-50, -50), 9), p3(B(-12, -8), 7), lente=28)
