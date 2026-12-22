"""
Anteprima di chi guida sulle moto (e sul trattore), nella posa che si vede in gioco.

Prende la clip seduta da Assets/Salento/Animazioni/animazioni.fbx, un personaggio vero, le misure "seat", "manubrio",
"pedane" e "gambe" di veicoli.json e rifà la stessa posa di Core/ManiManubrio.cs (stessi conti, stessi nomi: se si cambia
uno si cambia l'altro). Serve per misurare una moto nuova: si guarda se il sedere tocca la sella, se le dita stringono la
manopola, se le suole poggiano sulle pedane e se le gambe non passano nella carena.

Uso (gli FBX sono in Git LFS: prima `git lfs pull --include=...` per animazioni.fbx, personaggio e moto):
  blender -b --python Tools/pilota_moto.py -- <uscita.png> [--viste fianco,tre,mano] [--chi uccio] 461 462 ...
Viste: fianco, tre (tre quarti davanti), retro, sinistra (mano sinistra da vicino), mano (mano destra da vicino),
piede (piede destro da vicino, di fianco), piede_s (il sinistro), piedi (tutti e due da davanti).
"""
import json
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALENTO = os.path.join(ROOT, "Assets", "Salento")
RISORSE = os.path.join(SALENTO, "Resources", "Salento")
C = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]])       # personaggio: da Blender a Unity (x destra, y su, z avanti)
ANCHE = np.array([0, 0.5415, -0.3315])                   # come in ManiManubrio.cs, e così le due righe sotto
TESO, BUSTO_MAX, SPESSORE = 0.93, 55, 0.032
PIANTA, SUOLA, CAVIGLIA, PUNTA_MAX = 0.08, 0.018, 25, 35
LATO = 520


def norma(v):
    return v / max(np.linalg.norm(v), 1e-9)


def gira_asse(asse, gradi):
    a, g = norma(np.array(asse, float)), math.radians(gradi)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(g) * k + (1 - math.cos(g)) * k @ k


def da_a(u, v):
    u, v = norma(u), norma(v)
    w = np.cross(u, v)
    return gira_asse(w, math.degrees(math.atan2(np.linalg.norm(w), u @ v))) if np.linalg.norm(w) > 1e-8 else np.eye(3)


def guarda(avanti, su):
    f = norma(avanti)
    r = norma(np.cross(su, f))
    return np.stack([r, np.cross(f, r), f], 1)


def importa(percorso):
    if os.path.getsize(percorso) < 1000:
        raise SystemExit(f"{percorso} è un segnaposto: git lfs pull --include=\"{os.path.relpath(percorso, ROOT)}\"")
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=percorso)
    return [o for o in bpy.data.objects if o not in prima]


def clip_seduta():
    """Rotazione e posto di ogni osso nella clip "Sitting_Idle_Loop" (lo stato "Moto" del controller)."""
    nuovi = importa(os.path.join(SALENTO, "Animazioni", "animazioni.fbx"))
    arm = next(o for o in nuovi if o.type == "ARMATURE")
    a = next(a for a in bpy.data.actions if a.name.endswith("|Sitting_Idle_Loop"))
    arm.animation_data_create()
    arm.animation_data.action = a
    arm.animation_data.action_slot = a.slots[0]
    for f in (3, 2):                                     # il primo cambio di fotogramma non aggiorna la posa
        bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    return {b.name: np.array(arm.matrix_world @ b.matrix) for b in arm.pose.bones}


class Persona:
    """Un personaggio del gioco nella posa della clip, in coordinate Unity, con le ossa che si girano come i Transform."""

    def __init__(self, nome, clip):
        nuovi = importa(os.path.join(RISORSE, "Personaggi", nome + ".fbx"))
        arm = next(o for o in nuovi if o.type == "ARMATURE")
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        ossa = list(arm.data.bones)
        self.nomi = [b.name for b in ossa]
        self.padre = [self.nomi.index(b.parent.name) if b.parent else -1 for b in ossa]
        riposo = [np.array(arm.matrix_world @ b.matrix_local) for b in ossa]

        def rot(m):
            return C @ (m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)) @ C.T
        self.rr, self.pr = [rot(m) for m in riposo], [C @ m[:3, 3] for m in riposo]
        rc = [rot(clip[n]) for n in self.nomi]
        self.r0, self.p0 = [None] * len(ossa), [None] * len(ossa)
        for i, q in enumerate(self.padre):               # rotazioni della clip, lunghezze delle ossa del personaggio
            if q < 0 or self.nomi[i] == "DEF-hips":
                self.r0[i], self.p0[i] = rc[i], C @ clip[self.nomi[i]][:3, 3]
                continue
            self.r0[i] = self.r0[q] @ rc[q].T @ rc[i]
            self.p0[i] = self.p0[q] + self.r0[q] @ (self.rr[q].T @ (self.pr[i] - self.pr[q]))
        self.sotto = [[j for j in range(len(ossa)) if self._discende(j, i)] for i in range(len(ossa))]
        self.mesh = []
        for o in [o for o in nuovi if o.type == "MESH" and o.vertex_groups]:
            o.shape_key_clear()                          # le forme del viso comanderebbero sulle posizioni nuove
            v = np.array([o.matrix_world @ x.co for x in o.data.vertices])
            w = np.zeros((len(v), len(ossa)))
            gruppi = {g.index: g.name for g in o.vertex_groups}
            for x in o.data.vertices:
                for g in x.groups:
                    if gruppi[g.group] in self.nomi:
                        w[x.index, self.nomi.index(gruppi[g.group])] = g.weight
            dati = o.data.copy()
            dati.use_fake_user = True
            self.mesh.append((dati, (C @ v.T).T, w / np.maximum(w.sum(1, keepdims=True), 1e-6)))
        self.riparti()

    def _discende(self, j, i):
        while j >= 0:
            if j == i:
                return True
            j = self.padre[j]
        return False

    def riparti(self):
        self.r, self.p = [m.copy() for m in self.r0], [v.copy() for v in self.p0]

    def pos(self, nome):
        return self.p[self.nomi.index(nome)]

    def gira(self, nome, q):
        i = self.nomi.index(nome)
        c = self.p[i].copy()
        for j in self.sotto[i]:
            self.r[j], self.p[j] = q @ self.r[j], c + q @ (self.p[j] - c)

    def sposta(self, d):
        self.p = [v + d for v in self.p]

    def punta(self, nome, dopo, verso):
        self.gira(nome, da_a(self.pos(dopo) - self.pos(nome), verso))

    def in_scena(self):
        """Le mesh già in posa, in coordinate della moto in Blender (muso verso -Y)."""
        for dati, v, w in self.mesh:
            out = np.zeros_like(v)
            for i in range(len(self.nomi)):
                if w[:, i].any():
                    m = self.r[i] @ self.rr[i].T
                    out += w[:, i:i + 1] * ((m @ (v - self.pr[i]).T).T + self.p[i])
            me = dati.copy()
            me.vertices.foreach_set("co", np.stack([-out[:, 0], -out[:, 2], out[:, 1]], 1).ravel())
            me.flip_normals()                            # il giro di coordinate è uno specchio
            me.update()
            bpy.context.scene.collection.objects.link(bpy.data.objects.new("Pilota", me))


def gamba(s, n, lato, appoggio, apri):
    """ManiManubrio.Gamba. Restituisce (gamba distesa: 1 = tesa, gradi della punta in giù)."""
    destra, su, avanti = np.eye(3)
    c, g, f, t = (f"DEF-{o}{n}" for o in ("thigh", "shin", "foot", "toe"))
    pianta = avanti * PIANTA - su * (s.pos(f)[1] - s.pos(t)[1] + SUOLA)
    verso = norma(avanti + su) + destra * lato * math.tan(math.radians(apri))
    a = s.pos(c).copy()
    l1, l2 = np.linalg.norm(s.pos(g) - a), np.linalg.norm(s.pos(f) - s.pos(g))
    punta = 0.0
    for giro in range(4):
        v = np.array(appoggio, float) - gira_asse(destra, punta) @ pianta - a
        d = min(np.linalg.norm(v), (l1 + l2) * 0.995)
        v = norma(v)
        x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        piega = a + v * x + norma(verso - v * (verso @ v)) * math.sqrt(max(l1 * l1 - x * x, 0))
        caviglia = a + v * d
        if giro == 3:
            break
        inclina = math.degrees(math.atan2((piega - caviglia) @ avanti, (piega - caviglia) @ su))
        punta = min(max(inclina - CAVIGLIA, 0), PUNTA_MAX)
    i = s.nomi.index(f)
    piatto = s.r[i].copy()
    s.punta(c, g, piega - a)
    s.punta(g, f, caviglia - s.pos(g))
    s.gira(f, gira_asse(destra, punta) @ piatto @ s.r[i].T)
    return round(float(d / (l1 + l2)), 2), round(punta)


def in_sella(s, sella, manubrio, gambe, pedane=None):
    """ManiManubrio.Calcola. Restituisce i gradi del busto, quanto sono distese le braccia (1 = tese) e le due gambe."""
    s.sposta(np.array(sella) + ANCHE - s.pos("DEF-hips"))
    if not manubrio:
        return 0, [], []
    destra, su, avanti = np.eye(3)
    interno, esterno = np.array(manubrio[:3], float), np.array(manubrio[3:], float)
    piedi = []
    if pedane:
        altro = pedane[3:] or [-pedane[0], *pedane[1:3]]
        piedi = [gamba(s, ".R", 1, pedane[:3], gambe), gamba(s, ".L", -1, altro, gambe)]
    else:
        s.gira("DEF-thigh.R", gira_asse(su, gambe))
        s.gira("DEF-thigh.L", gira_asse(su, -gambe))

    def lungo(a, b):
        return np.linalg.norm(s.pos(b) - s.pos(a))
    # busto
    spalla = s.pos("DEF-upper_arm.R")
    voluto = (lungo("DEF-upper_arm.R", "DEF-forearm.R") + lungo("DEF-forearm.R", "DEF-hand.R")) * TESO \
        + lungo("DEF-hand.R", "DEF-f_middle.01.R") * 0.7
    perno = s.pos("DEF-spine.001")
    mezzo = (spalla + s.pos("DEF-upper_arm.L")) / 2 - perno
    m = (interno + esterno) / 2
    lato = abs(m[0]) - abs(spalla[0])
    gradi = 0
    while gradi < BUSTO_MAX:
        d = m - perno - gira_asse(destra, gradi) @ mezzo
        if d[1] ** 2 + d[2] ** 2 + lato ** 2 <= voluto ** 2:
            break
        gradi += 1
    for osso, parte in (("spine.001", 0.6), ("spine.002", 0.4), ("neck", -0.45), ("head", -0.4)):
        s.gira("DEF-" + osso, gira_asse(destra, gradi * parte))
    # braccia, mani e dita
    disteso = []
    for lato, n in ((1, ".R"), (-1, ".L")):
        a, b, h, med = "DEF-upper_arm" + n, "DEF-forearm" + n, "DEF-hand" + n, "DEF-f_middle.01" + n
        spec = np.array([lato, 1, 1])
        barra, centro, sp = norma((esterno - interno) * spec), m * spec, s.pos(a).copy()
        l1, l2, palmo_l = lungo(a, b), lungo(b, h), lungo(h, med)
        arriva = centro - sp
        for _ in range(3):
            dita = norma(arriva - barra * (arriva @ barra))
            palmo = lato * np.cross(dita, -barra)
            v = centro - dita * palmo_l * 0.95 - palmo * SPESSORE - sp
            d = min(np.linalg.norm(v), (l1 + l2) * 0.995)
            v = norma(v)
            x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
            fuori = destra * lato * 0.55 - su - avanti * 0.25
            piega = sp + v * x + norma(fuori - v * (fuori @ v)) * math.sqrt(max(l1 * l1 - x * x, 0))
            polso = sp + v * d
            arriva = polso - piega
        s.punta(a, b, piega - sp)
        s.punta(b, h, polso - s.pos(b))

        def gira_mano():
            f = s.pos(med) - s.pos(h)
            return guarda(dita, palmo) @ guarda(f, lato * np.cross(f, nocche())).T

        def nocche():
            return s.pos("DEF-f_index.01" + n) - s.pos("DEF-f_pinky.01" + n)
        asse = norma(polso - piega)
        u, w = nocche(), gira_mano() @ nocche()
        u, w = u - asse * (u @ asse), w - asse * (w @ asse)
        s.gira(b, gira_asse(asse, math.degrees(math.atan2(np.cross(u, w) @ asse, u @ w)) * 0.5))
        s.gira(h, gira_mano())
        for dito in ("index", "middle", "ring", "pinky"):
            o = [f"DEF-f_{dito}.0{k}{n}" for k in (1, 2, 3)]
            for k, g in ((0, 40), (1, 115)):
                s.punta(o[k], o[k + 1], dita * math.cos(math.radians(g)) + palmo * math.sin(math.radians(g)))
            s.gira(o[2], gira_asse(np.cross(dita, palmo), 60))
        o, sotto = [f"DEF-thumb.0{k}{n}" for k in (1, 2, 3)], dita * 0.95 + palmo * 0.25
        s.punta(o[0], o[1], dita * 0.6 - barra * 0.45 + palmo * 0.65)
        s.punta(o[1], o[2], sotto)
        s.gira(o[2], da_a(sotto, dita - palmo))
        disteso.append(round(float(d / (l1 + l2)), 2))
    return gradi, disteso, piedi


def luci_e_camera():
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("cielo")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.85, 1)
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy = 2.6
    sole.rotation_euler = (0.7, 0.5, 0.5)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    for o in (sole, cam):
        sc.collection.objects.link(o)
    sc.camera = cam
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 8
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = LATO
    return cam


def main():
    argomenti = sys.argv[sys.argv.index("--") + 1:]
    uscita, resto = argomenti[0], argomenti[1:]
    viste, chi, ids = ["fianco", "tre", "mano"], "uccio", []
    while resto:
        a = resto.pop(0)
        if a == "--viste":
            viste = resto.pop(0).split(",")
        elif a == "--chi":
            chi = resto.pop(0)
        else:
            ids.append(a)
    with open(os.path.join(RISORSE, "veicoli.json"), encoding="utf-8-sig") as f:
        cat = json.load(f)
    voci = {str(v["model"]): v for v in cat["veicoli"]}
    classi = {c["id"]: c for c in cat["classi"]}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    persona = Persona(chi, clip_seduta())
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    cam = luci_e_camera()
    fissi = set(bpy.data.objects)
    foglio = np.ones((LATO * len(ids), LATO * len(viste), 4), np.float32)
    tmp = os.path.join(tempfile.mkdtemp(), "v.png")
    for r, i in enumerate(ids):
        voce = voci[i]
        mezzo = importa(os.path.join(RISORSE, "Veicoli", i + ".fbx"))
        for m in {s.material for o in mezzo for s in o.material_slots if s.material}:
            b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
            if b and m.name.startswith("vernice") and not b.inputs["Base Color"].is_linked:
                b.inputs["Base Color"].default_value = (0.35, 0.03, 0.03, 1)   # la tinta la dà il gioco: bianca non si legge
        bpy.context.view_layer.update()
        lungo = max(abs((o.matrix_world @ Vector(a)).y) for o in mezzo if o.type == "MESH" for a in o.bound_box) * 2
        k = max(1.0, lungo / 2.2)                        # i mezzi grandi (trattore) si guardano da più lontano
        persona.riparti()
        man = voce.get("manubrio")
        ped = voce.get("pedane")
        gradi, disteso, piedi = in_sella(persona, voce.get("seat") or classi[voce["classe"]]["seat"], man, voce.get("gambe", 0), ped)
        print(f"[pilota] {i} {voce['modello']}: busto {gradi} gradi, braccia distese {disteso} (oltre 0.99: sella troppo indietro)"
              + (f", gambe distese {[p[0] for p in piedi]}, punte in giù {[p[1] for p in piedi]} gradi" if piedi else ", senza \"pedane\""))
        persona.in_scena()
        m = [(a + b) / 2 for a, b in zip(man[:3], man[3:])] if man else [0.3, 1.0, 0.3]
        pd = ped or [0.2, 0.3, 0]
        ps = pd[3:] or [-pd[0], *pd[1:3]]
        inquadra = {"fianco": ((0, 0, 0.85 * k), (1, 0, 0.05), 2.4 * k), "tre": ((0, 0, 0.85 * k), (0.75, -1, 0.35), 2.4 * k),
                    "retro": ((0, 0, 0.95 * k), (-0.5, 1, 0.55), 2.1 * k),
                    "sinistra": ((m[0], -m[2], m[1]), (0.55, -0.5, 0.5), 0.42), "mano": ((-m[0], -m[2], m[1]), (-0.2, 1, 0.75), 0.42),
                    "piede": ((-pd[0], -pd[2], pd[1] + 0.12), (-1, -0.25, 0.15), 0.7), "piede_s": ((-ps[0], -ps[2], ps[1] + 0.12), (1, -0.25, 0.15), 0.7),
                    "piedi": ((0, -pd[2], pd[1] + 0.2), (-0.15, -1, 0.25), 1.0)}
        for c, vista in enumerate(viste):
            centro, verso, cam.data.ortho_scale = inquadra[vista]
            verso = Vector(verso).normalized()
            cam.location = Vector(centro) + verso * 8
            cam.rotation_euler = verso.to_track_quat("Z", "Y").to_euler()
            bpy.context.scene.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(tmp)
            px = np.empty(LATO * LATO * 4, np.float32)
            img.pixels.foreach_get(px)
            bpy.data.images.remove(img)
            y = LATO * (len(ids) - 1 - r)
            foglio[y:y + LATO, c * LATO:(c + 1) * LATO] = px.reshape(LATO, LATO, 4)
        for o in [o for o in bpy.data.objects if o not in fissi]:
            bpy.data.objects.remove(o, do_unlink=True)
    img = bpy.data.images.new("foglio", foglio.shape[1], foglio.shape[0])
    img.pixels.foreach_set(foglio.ravel())
    img.filepath_raw, img.file_format = os.path.abspath(uscita), "PNG"
    img.save()
    print("[pilota]", img.filepath_raw)


main()
