"""
Libreria delle animazioni di Salento Stories, tutta sullo scheletro della Universal Animation Library 1 di Quaternius
(CC0, ossa DEF-...), quello su cui Tools/rig_ual.py mette tutti i personaggi.

    blender -b --python Tools/libreria_animazioni.py -- <UAL1 AnimationLibrary_Godot_Standard.glb> <UAL2_Standard.glb> <uscita.glb>

1) tiene tutte le clip della UAL1;
2) porta sullo scheletro UAL1 le clip della Universal Animation Library 2 (CC0, ossa alla Unreal: pelvis, spine_01...):
   rotazioni del mondo rispetto alla T-pose di ciascuna libreria, bacino e radice spostati in proporzione all'altezza;
3) aggiunge le mosse fatte qui (gesti, sigaretta, ripararsi, calcio, salire in auto e in moto): pose chiave
   ruotate sopra clip esistenti, interpolate;
4) salva un glb con lo scheletro UAL1 e tutte le clip: va dato a rig_ual.py come libreria.
"""
import math
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

ual1, ual2, uscita = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=ual1)
T = next(o for o in sc.objects if o.type == "ARMATURE")
azioni1 = set(bpy.data.actions)
oggetti1 = set(sc.objects)
bpy.ops.import_scene.gltf(filepath=ual2)
S = next(o for o in sc.objects if o.type == "ARMATURE" and o not in oggetti1)
azioni2 = [a for a in bpy.data.actions if a not in azioni1]
nomi2 = {a: a.name for a in azioni2}

# ---- corrispondenza delle ossa (come in rig_ual.py) ---------------------------------------------------------
MAPPA = {"root": "root", "pelvis": "DEF-hips", "spine_01": "DEF-spine.001", "spine_02": "DEF-spine.002",
         "spine_03": "DEF-spine.003", "neck_01": "DEF-neck", "head": "DEF-head"}
for s, L in (("l", "L"), ("r", "R")):
    for m, u in (("clavicle", "shoulder"), ("upperarm", "upper_arm"), ("lowerarm", "forearm"), ("hand", "hand"),
                 ("thigh", "thigh"), ("calf", "shin"), ("foot", "foot"), ("ball", "toe")):
        MAPPA[f"{m}_{s}"] = f"DEF-{u}.{L}"
    for f in ("index", "middle", "pinky", "ring"):
        for i in (1, 2, 3):
            MAPPA[f"{f}_0{i}_{s}"] = f"DEF-f_{f}.0{i}.{L}"
    for i in (1, 2, 3):
        MAPPA[f"thumb_0{i}_{s}"] = f"DEF-thumb.0{i}.{L}"
sorgente = {}
for b in S.pose.bones:
    t = MAPPA.get(b.name.lower())
    if t and t in T.pose.bones:
        sorgente[t] = b.name


def profondita(b):
    n = 0
    while b.parent:
        b, n = b.parent, n + 1
    return n


ORDINE = sorted(T.data.bones, key=profondita)


def posa_mondo(arm, azione, frame):
    arm.animation_data.action = azione
    sc.frame_set(int(frame))
    return {b.name: arm.matrix_world @ b.matrix for b in arm.pose.bones}


def tpose(arm, candidati):
    for a in candidati:
        if a.name.startswith("A_TPose"):
            return posa_mondo(arm, a, a.frame_range[0])
    raise RuntimeError("manca A_TPose")


for a in (T, S):
    if not a.animation_data:
        a.animation_data_create()
    for pb in a.pose.bones:
        pb.rotation_mode = "QUATERNION"
rifT = tpose(T, azioni1)
rifS = tpose(S, azioni2)
k_alt = (rifT["DEF-hips"].translation.z) / max(rifS[sorgente["DEF-hips"]].translation.z, 1e-3)
Tw = T.matrix_world.to_3x3()
Tw_inv = Tw.inverted()


def base_da_mondo(rot_mondo, pos_mondo):
    """Rotazioni (e posizioni di root e bacino) nel mondo -> matrix_basis di ogni osso di T, dai padri ai figli."""
    arm = {}
    basi = {}
    for b in ORDINE:
        if b.parent:
            m0 = arm[b.parent.name] @ (b.parent.matrix_local.inverted() @ b.matrix_local)
        else:
            m0 = b.matrix_local.copy()
        r_arm = Tw_inv @ rot_mondo[b.name]
        r_base = (m0.to_3x3().normalized().inverted() @ r_arm).to_quaternion().normalized()
        loc = Vector()
        if b.name in pos_mondo:
            p_arm = T.matrix_world.inverted() @ pos_mondo[b.name]
            loc = m0.to_3x3().inverted() @ (p_arm - m0.translation)
        base = Matrix.Translation(loc) @ r_base.to_matrix().to_4x4()
        arm[b.name] = m0 @ base
        basi[b.name] = (r_base, loc)
    return basi


def scrivi(nome, fotogrammi):
    """fotogrammi: lista di dict osso -> (quaternione, posizione) -> nuova azione su T."""
    az = bpy.data.actions.new(nome)
    az.use_fake_user = True
    for b in T.pose.bones:
        dp_r = f'pose.bones["{b.name}"].rotation_quaternion'
        dp_l = f'pose.bones["{b.name}"].location'
        cr = [az.fcurves.new(dp_r, index=i, action_group=b.name) for i in range(4)]
        cl = [az.fcurves.new(dp_l, index=i, action_group=b.name) for i in range(3)]
        prec = None
        for f, posa in enumerate(fotogrammi):
            q, l = posa[b.name]
            if prec is not None and prec.dot(q) < 0:
                q = -q                    # stesso emisfero del fotogramma prima: niente giri a vuoto
            prec = q
            for i in range(4):
                cr[i].keyframe_points.insert(f, q[i], options={"FAST"})
            for i in range(3):
                cl[i].keyframe_points.insert(f, l[i], options={"FAST"})
        for c in cr + cl:
            c.update()
    return az


def trasferisci(az2):
    f0, f1 = int(az2.frame_range[0]), int(az2.frame_range[1])
    rotT_rif = {n: m.to_3x3() for n, m in rifT.items()}
    fotogrammi = []
    for f in range(f0, f1 + 1):
        ps = posa_mondo(S, az2, f)
        rot, pos = {}, {}
        for b in ORDINE:
            n = b.name
            if n in sorgente:
                s = sorgente[n]
                rot[n] = ps[s].to_3x3() @ rifS[s].to_3x3().inverted() @ rotT_rif[n]
                if n in ("root", "DEF-hips"):
                    pos[n] = rifT[n].translation + (ps[s].translation - rifS[s].translation) * k_alt
            else:
                # osso senza corrispondente: segue il padre come nella T-pose
                p = b.parent.name
                rot[n] = rot[p] @ rotT_rif[p].inverted() @ rotT_rif[n]
        fotogrammi.append(base_da_mondo(rot, pos))
    return scrivi(nomi2[az2], fotogrammi)


SALTA = {"A_TPose"}
nuove = []
for a in azioni2:
    nome = nomi2[a]
    if nome.split(".")[0] in SALTA:
        continue
    a.name = nome + "_ual2"      # libera il nome per la clip trasferita
    nomi2[a] = nome
    nuove.append(trasferisci(a))
    print("TRASFERITA", nome, len(nuove[-1].fcurves[0].keyframe_points), "fotogrammi")

# ---- mosse fatte qui: pose chiave sopra una clip di base -----------------------------------------------------

def posa_di(nome_clip, frame):
    """Basi (quaternione, posizione) di T in un fotogramma di una clip."""
    az = bpy.data.actions[nome_clip]
    T.animation_data.action = az
    sc.frame_set(int(frame))
    return {b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in T.pose.bones}


def ruota(posa, osso, asse, gradi):
    """Ruota un osso attorno a un asse del MONDO (x destra del personaggio, y avanti, z su per Quaternius: guarda -Y)."""
    T.animation_data.action = None
    for b in T.pose.bones:
        q, l = posa[b.name]
        b.rotation_quaternion, b.location = q, l
    bpy.context.view_layer.update()
    pb = T.pose.bones[osso]
    m_mondo = T.matrix_world @ pb.matrix
    r = Quaternion(Vector(asse), math.radians(gradi)).to_matrix()
    nuova = r @ m_mondo.to_3x3()
    padre = (T.matrix_world @ pb.parent.matrix) if pb.parent else T.matrix_world
    rest_rel = (pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local) if pb.parent else pb.bone.matrix_local
    m0 = (padre @ rest_rel).to_3x3()
    q = (m0.inverted() @ nuova).to_quaternion().normalized()
    out = dict(posa)
    out[osso] = (q, posa[osso][1])
    return out


def sposta(posa, osso, delta_mondo):
    T.animation_data.action = None
    for b in T.pose.bones:
        q, l = posa[b.name]
        b.rotation_quaternion, b.location = q, l
    bpy.context.view_layer.update()
    pb = T.pose.bones[osso]
    padre = (T.matrix_world @ pb.parent.matrix) if pb.parent else T.matrix_world
    rest_rel = (pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local) if pb.parent else pb.bone.matrix_local
    m0 = (padre @ rest_rel).to_3x3()
    out = dict(posa)
    out[osso] = (posa[osso][0], posa[osso][1] + m0.inverted() @ Vector(delta_mondo))
    return out


def chiudi_mano(posa, lato, quanto=70, pollice=40):
    for f in ("index", "middle", "ring", "pinky"):
        for i in (1, 2, 3):
            n = f"DEF-f_{f}.0{i}.{lato}"
            if n in T.pose.bones:
                q, l = posa[n]
                posa = dict(posa)
                posa[n] = (q @ Quaternion((1, 0, 0), math.radians(quanto)), l)
    for i in (2, 3):
        n = f"DEF-thumb.0{i}.{lato}"
        if n in T.pose.bones:
            q, l = posa[n]
            posa = dict(posa)
            posa[n] = (q @ Quaternion((1, 0, 0), math.radians(pollice)), l)
    return posa


def misto(a, b, t):
    return {n: (a[n][0].slerp(b[n][0], t), a[n][1].lerp(b[n][1], t)) for n in a}


def anima(nome, chiavi, loop=False):
    """chiavi: [(fotogramma, posa)]; interpolazione morbida (smoothstep) fra le chiavi."""
    if loop:
        chiavi = chiavi + [(chiavi[-1][0] + (chiavi[1][0] - chiavi[0][0]), chiavi[0][1])]
    fot = []
    for i in range(len(chiavi) - 1):
        (f0, p0), (f1, p1) = chiavi[i], chiavi[i + 1]
        for f in range(f0, f1):
            t = (f - f0) / (f1 - f0)
            fot.append(misto(p0, p1, t * t * (3 - 2 * t)))
    fot.append(chiavi[-1][1])
    az = scrivi(nome, fot)
    print("FATTA", nome, len(fot), "fotogrammi")
    return az


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
for o in sc.objects:
    o.select_set(False)

# assi del personaggio: Quaternius guarda verso -Y; destra del personaggio = -X
T.animation_data.action = bpy.data.actions["Idle_Loop"]
sc.frame_set(0)
avanti = (T.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
destra = avanti.cross(Vector((0, 0, 1))).normalized()
# rotazioni attorno a D: angolo negativo = in avanti (braccia che si alzano davanti, busto che si piega)
A, D = tuple(avanti), tuple(-destra)

# 1) gesto "a pigna" mentre si parla: avambraccio destro su, mano chiusa a punta, scossa su e giù
base = posa_di("Idle_Talking_Loop", 10)
p = ruota(base, "DEF-upper_arm.R", D, -35)
p = ruota(p, "DEF-forearm.R", D, -95)
p = chiudi_mano(p, "R", 55, 45)
su = ruota(p, "DEF-forearm.R", D, -18)
giu = ruota(p, "DEF-forearm.R", D, 8)
anima("Gesto_Pigna_Loop", [(0, giu), (8, su), (16, giu), (24, su), (32, giu), (44, base), (60, giu)], loop=False)

# 2) sigaretta: la mano destra va alla bocca, tiro, torna giù lungo il fianco
base = posa_di("Idle_Loop", 0)
fumo = ruota(base, "DEF-upper_arm.R", D, -15)
fumo = ruota(fumo, "DEF-upper_arm.R", Z, -30)
fumo = ruota(fumo, "DEF-forearm.R", D, -140)
fumo = chiudi_mano(fumo, "R", 35, 20)
giu_s = chiudi_mano(ruota(base, "DEF-forearm.R", D, -30), "R", 35, 20)
anima("Fumare_Loop", [(0, giu_s), (25, giu_s), (40, fumo), (62, fumo), (78, giu_s), (110, giu_s)])

# 3) ripararsi: accovacciato con le braccia sopra la testa
base = posa_di("Crouch_Idle_Loop", 0)
r = base
for lato, s in (("L", 1), ("R", -1)):
    r = ruota(r, f"DEF-upper_arm.{lato}", D, 120)
    r = ruota(r, f"DEF-upper_arm.{lato}", A, s * 25)
    r = ruota(r, f"DEF-forearm.{lato}", A, s * 70)
r = ruota(r, "DEF-spine.003", D, -25)
r = ruota(r, "DEF-head", D, -20)
r2 = ruota(r, "DEF-spine.002", A, 4)
anima("Ripararsi_Loop", [(0, r), (12, r2), (24, r)], loop=True)

# 4) calcio frontale destro
base = posa_di("Idle_Loop", 0)
car = ruota(base, "DEF-thigh.R", D, -55)
car = ruota(car, "DEF-shin.R", D, 85)
car = ruota(car, "DEF-spine.001", D, -10)
for lato, s in (("L", 1), ("R", -1)):
    car = ruota(car, f"DEF-upper_arm.{lato}", D, -30)
    car = ruota(car, f"DEF-forearm.{lato}", D, -80)
colpo = ruota(car, "DEF-thigh.R", D, -35)
colpo = ruota(colpo, "DEF-shin.R", D, -85)
colpo = ruota(colpo, "DEF-spine.001", D, -10)
anima("Calcio", [(0, base), (8, car), (13, colpo), (19, colpo), (27, car), (38, base)])

# 5) salire in auto: girarsi di fianco, piegarsi, gamba dentro, sedersi (finisce nella posa di guida)
base = posa_di("Idle_Loop", 0)
guida = posa_di("Driving_Loop", 0)
piega = ruota(base, "DEF-spine.001", D, 35)
piega = ruota(piega, "DEF-thigh.R", D, -60)
piega = ruota(piega, "DEF-shin.R", D, 70)
piega = sposta(piega, "DEF-hips", (0, 0, -0.18))
anima("Entra_Auto", [(0, base), (12, piega), (26, misto(piega, guida, 0.6)), (36, guida)])
anima("Esci_Auto", [(0, guida), (10, misto(piega, guida, 0.6)), (24, piega), (36, base)])

# 6) salire in Vespa: gamba destra alzata di lato sopra la sella, poi seduti
alza = ruota(base, "DEF-thigh.R", A, 55)
alza = ruota(alza, "DEF-thigh.R", D, -30)
alza = ruota(alza, "DEF-shin.R", D, 45)
alza = ruota(alza, "DEF-spine.001", A, -8)
anima("Sale_Moto", [(0, base), (12, alza), (24, guida)])
anima("Scende_Moto", [(0, guida), (12, alza), (24, base)])

# 7) agitato: guarda in giro e scuote le braccia (chi vede una rissa o un incidente)
base = posa_di("Idle_Loop", 0)
g1 = ruota(ruota(base, "DEF-head", Z, 35), "DEF-spine.003", Z, 10)
g2 = ruota(ruota(base, "DEF-head", Z, -35), "DEF-spine.003", Z, -10)
for lato, s in (("L", 1), ("R", -1)):
    g1 = ruota(g1, f"DEF-upper_arm.{lato}", D, -25)
    g1 = ruota(g1, f"DEF-forearm.{lato}", D, -60)
anima("Guarda_Loop", [(0, base), (20, g1), (45, g2), (70, base)])

# ---- emozioni (scene delle missioni: campo "mood" delle battute) ----------------------------------------------

def chiudi_dita(posa, lato, dita, quanto=80):
    for f in dita:
        for i in (1, 2, 3):
            n = f"DEF-f_{f}.0{i}.{lato}"
            if n in T.pose.bones:
                q, l = posa[n]
                posa = dict(posa)
                posa[n] = (q @ Quaternion((1, 0, 0), math.radians(quanto)), l)
    return posa


def mano_dove(posa, lato):
    T.animation_data.action = None
    for b in T.pose.bones:
        q, l = posa[b.name]
        b.rotation_quaternion, b.location = q, l
    bpy.context.view_layer.update()
    return T.matrix_world @ T.pose.bones[f"DEF-hand.{lato}"].tail, T.matrix_world @ T.pose.bones[f"DEF-forearm.{lato}"].head


def punto(p):
    return Vector((0, 0, p[2])) + Vector(destra) * p[0] + Vector(avanti) * p[1]


def punta(posa, osso, verso):
    """Gira l'osso (nel mondo) finché la sua direzione testa->coda è "verso"."""
    T.animation_data.action = None
    for b in T.pose.bones:
        q, l = posa[b.name]
        b.rotation_quaternion, b.location = q, l
    bpy.context.view_layer.update()
    pb = T.pose.bones[osso]
    m_mondo = T.matrix_world @ pb.matrix
    ora = (m_mondo.to_3x3() @ Vector((0, 1, 0))).normalized()
    r = ora.rotation_difference(Vector(verso).normalized()).to_matrix()
    nuova = r @ m_mondo.to_3x3()
    padre = (T.matrix_world @ pb.parent.matrix) if pb.parent else T.matrix_world
    rest_rel = (pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local) if pb.parent else pb.bone.matrix_local
    m0 = (padre @ rest_rel).to_3x3()
    out = dict(posa)
    out[osso] = ((m0.inverted() @ nuova).to_quaternion().normalized(), posa[osso][1])
    return out


def raggiungi(posa, lato, polso, gomito):
    """IK a due ossa: il polso va nel punto (destra, avanti, su), il gomito si piega verso il punto "gomito"."""
    mano_dove(posa, lato)
    S = T.matrix_world @ T.pose.bones[f"DEF-upper_arm.{lato}"].head
    L1 = T.pose.bones[f"DEF-upper_arm.{lato}"].length * T.matrix_world.to_scale().x
    L2 = T.pose.bones[f"DEF-forearm.{lato}"].length * T.matrix_world.to_scale().x
    H, P = punto(polso), punto(gomito)
    v = H - S
    d = min(v.length, (L1 + L2) * 0.995)
    u = v.normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    n = (P - S) - u * (P - S).dot(u)
    n = n.normalized() if n.length > 1e-4 else Vector((0, 0, -1))
    E = S + u * a + n * h
    q = punta(posa, f"DEF-upper_arm.{lato}", E - S)
    mano_dove(q, lato)
    E2 = T.matrix_world @ T.pose.bones[f"DEF-forearm.{lato}"].head
    q = punta(q, f"DEF-forearm.{lato}", (S + u * d) - E2)
    m, g = mano_dove(q, lato)
    print("  polso", lato, polso, "errore %.2f m" % ((T.matrix_world @ T.pose.bones[f"DEF-forearm.{lato}"].tail) - (S + u * d)).length)
    return q


def apri_mano(posa, lato, dita=("index", "middle", "ring", "pinky", "thumb"), quanto=0.9):
    """Raddrizza le dita (verso la posa di riposo, dita distese): le pose di Quaternius hanno la mano chiusa."""
    out = dict(posa)
    for f in dita:
        for i in (1, 2, 3):
            n = f"DEF-thumb.0{i}.{lato}" if f == "thumb" else f"DEF-f_{f}.0{i}.{lato}"
            if n in out:
                q, l = out[n]
                out[n] = (q.slerp(Quaternion(), quanto), l)
    return out


def diritto(posa):
    """Le pose di riposo di Quaternius hanno il busto girato (spalla destra 12 cm indietro): lo raddrizza,
    se no la mano destra non arriva mai davanti al petto."""
    def storto(q):
        T.animation_data.action = None
        for b in T.pose.bones:
            qq, l = q[b.name]
            b.rotation_quaternion, b.location = qq, l
        bpy.context.view_layer.update()
        r = T.matrix_world @ T.pose.bones["DEF-upper_arm.R"].head
        l = T.matrix_world @ T.pose.bones["DEF-upper_arm.L"].head
        return abs((r - l).dot(Vector(avanti)))
    prove = [ruota(posa, "DEF-spine.002", Z, g) for g in range(-30, 31, 2)]
    return min(prove, key=storto)


base = diritto(posa_di("Idle_Loop", 0))
# testa e busto puntano in su: per loro "in avanti" attorno a D è positivo (per le braccia, che pendono, è negativo)

# 8) arrabbiato: punta l'indice contro chi ascolta, l'altra mano sul fianco, busto in avanti, colpetti col dito
ar = ruota(ruota(base, "DEF-spine.003", D, 8), "DEF-head", D, 6)
ar = raggiungi(ar, "R", (0.14, 0.6, 1.38), (0.2, 0.32, 1.3))
ar = raggiungi(ar, "L", (-0.24, 0.06, 1.0), (-0.36, -0.08, 1.1))
ar = apri_mano(ar, "R", ("index",), 1.0)   # l'indice puntato, le altre dita chiuse
ar2 = raggiungi(ar, "R", (0.14, 0.56, 1.3), (0.2, 0.3, 1.27))
anima("Arrabbiato_Loop", [(0, ar), (6, ar2), (12, ar), (18, ar2), (24, ar), (40, ar)])

# 9) triste: testa bassa, spalle cadute, piccolo dondolio
tr = ruota(base, "DEF-head", D, 28)
tr = ruota(tr, "DEF-spine.003", D, 12)
tr = ruota(tr, "DEF-spine.002", D, 5)
tr2 = ruota(tr, "DEF-head", Z, 6)
anima("Triste_Loop", [(0, tr), (40, tr2), (80, tr)])

# 10) disperato: mani sulla testa, busto piegato, dondola
di = ruota(ruota(base, "DEF-spine.003", D, 15), "DEF-head", D, 15)
di = raggiungi(di, "R", (0.14, 0.12, 1.6), (0.36, 0.12, 1.5))
di = raggiungi(di, "L", (-0.14, 0.12, 1.6), (-0.36, 0.12, 1.5))
di = apri_mano(apri_mano(di, "R"), "L")
di2 = ruota(di, "DEF-spine.002", D, 8)
anima("Disperato_Loop", [(0, di), (22, di2), (44, di)])

# 11) sorpreso: si tira indietro con le mani aperte davanti, poi si riprende
so = sposta(base, "DEF-hips", tuple(-0.1 * x for x in avanti))
so = ruota(ruota(so, "DEF-spine.003", D, -10), "DEF-head", D, -8)
so = raggiungi(so, "R", (0.24, 0.18, 1.42), (0.32, 0.02, 1.12))
so = raggiungi(so, "L", (-0.24, 0.18, 1.42), (-0.32, 0.02, 1.12))
so = apri_mano(apri_mano(so, "R", quanto=1.0), "L", quanto=1.0)   # palmi aperti
anima("Sorpreso", [(0, base), (6, so), (30, so), (48, base)])

# 12) ride: busto che sobbalza all'indietro, una mano sulla pancia
ri = ruota(ruota(base, "DEF-spine.003", D, -10), "DEF-head", D, -14)
ri = raggiungi(ri, "L", (-0.04, 0.2, 1.02), (-0.26, 0.04, 1.05))
ri = apri_mano(ri, "L")
ri2 = ruota(ri, "DEF-spine.003", D, 12)
anima("Ride_Loop", [(0, ri), (5, ri2), (10, ri), (15, ri2), (20, ri), (34, ri2), (44, ri)])

# 13) implora: mani giunte davanti al petto, su e giù (paura, chiedere pietà)
im = ruota(ruota(base, "DEF-spine.003", D, 8), "DEF-head", D, 8)
im = raggiungi(im, "R", (0.03, 0.3, 1.25), (0.2, 0.12, 1.05))
im = raggiungi(im, "L", (-0.03, 0.3, 1.25), (-0.2, 0.12, 1.05))
im = apri_mano(apri_mano(im, "R", quanto=1.0), "L", quanto=1.0)   # mani giunte, dita distese
im2 = raggiungi(raggiungi(im, "R", (0.03, 0.32, 1.17), (0.2, 0.12, 1.02)), "L", (-0.03, 0.32, 1.17), (-0.2, 0.12, 1.02))
anima("Implora_Loop", [(0, im), (10, im2), (20, im), (30, im2), (40, im)])

# 14) spallucce: "e ce sacciu?" mani in fuori all'altezza della vita, testa di lato
sp_ = raggiungi(base, "R", (0.42, 0.25, 1.02), (0.3, 0.0, 1.06))
sp_ = raggiungi(sp_, "L", (-0.42, 0.25, 1.02), (-0.3, 0.0, 1.06))
sp_ = apri_mano(apri_mano(sp_, "R", quanto=1.0), "L", quanto=1.0)
sp_ = ruota(sp_, "DEF-head", A, 8)
anima("Spallucce", [(0, base), (8, sp_), (24, sp_), (36, base)])

# ---- uscita: solo lo scheletro UAL1 con tutte le clip --------------------------------------------------------
for o in list(sc.objects):
    if o not in oggetti1:
        bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    if a.name.endswith("_ual2") or a in azioni2:
        bpy.data.actions.remove(a)
T.animation_data.action = None
for pb in T.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
for a in bpy.data.actions:
    a.use_fake_user = True
    tr = T.animation_data.nla_tracks.new()
    tr.name = a.name
    tr.strips.new(a.name, int(a.frame_range[0]), a)
bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_animation_mode="NLA_TRACKS",
                          export_force_sampling=True, export_optimize_animation_size=False)
print("LIBRERIA", uscita, len(bpy.data.actions), "clip")
