"""
I due bunker della vecchia pista di San Pancrazio Salentino (base aerea di guerra, 1943-45): casematte di cemento da pochi soldati, una con
l'ingresso a gomito e una con gli angoli smussati. Si entra in tutte e due. Modello nuovo di dicembre 2026.

    blender -b Modelli/sanpancrazio_bunker.blend --python Modelli/sanpancrazio_bunker.py
    blender -b Modelli/sanpancrazio_bunker.blend --python Tools/blender_landmark.py -- esporta

Pianta, verso e distanza fra i due dalle ortofoto 2019 e 2023 (Regione Puglia - SIT Puglia): 3,0 x 4,1 m quello a nord, 3,8 x 3,6 quello a sud.
Foto da terra non se ne sono trovate: altezza, feritoie a gradini e porte sono quelle comuni delle casematte italiane di quegli anni.
Le collisioni sono i muri coi soli vani delle porte. Metri dal punto in mezzo ai due (40.426727, 17.859698), x = est, y = nord, z dal terreno.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

ID = "sanpancrazio_bunker"
MU, TE, DE, SU, FE = "bun_muro", "bun_tetto", "bun_dentro", "bun_suolo", "bun_ferro"
kit.COLORS.update({MU: (0.63, 0.60, 0.53), TE: (0.60, 0.57, 0.50), DE: (0.62, 0.60, 0.55), SU: (0.44, 0.36, 0.27), FE: (0.30, 0.17, 0.10)})
ALTO = 2.4                                                      # metri di muro per ogni foglio: il basso del foglio è il piede del muro
kit.TILE.update({MU: ALTO, TE: 3.0, DE: ALTO, SU: 2.0, FE: 0.5})
SPESSO, DENTRO, TETTO = 0.45, 2.02, 0.30                        # muri, altezza della stanza, soletta
SOTTO = -0.9                                                    # i muri scendono sotto terra: il terreno non è una tavola


class Posto:
    """coordinate di un bunker: x di traverso, y in lungo, girate e spostate."""

    def __init__(self, x, y, giro):
        self.x, self.y, self.c, self.s = x, y, math.cos(math.radians(giro)), math.sin(math.radians(giro))

    def __call__(self, x, y, z):
        return self.x + x * self.c - y * self.s, self.y + x * self.s + y * self.c, z

    def scatola(self, mat, x0, x1, y0, y1, z0, z1):
        v = [self(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)])

    def prisma(self, mat, pianta, z0, z1, rientro=0.0):
        """pianta estrusa, con l'orlo di sopra smussato di 'rientro'."""
        n = len(pianta)
        cx, cy = sum(p[0] for p in pianta) / n, sum(p[1] for p in pianta) / n
        dentro = [(x - rientro * (1 if x > cx else -1), y - rientro * (1 if y > cy else -1)) for x, y in pianta]
        giri = [(pianta, z0), (pianta, z1 - rientro), (dentro, z1)] if rientro else [(pianta, z0), (pianta, z1)]
        v = [self(x, y, z) for g, z in giri for x, y in g]
        f = [list(range(n))[::-1], [i + n * (len(giri) - 1) for i in range(n)]]
        f += [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(len(giri) - 1) for i in range(n)]
        kit.add(mat, v, f)

    def tubo(self, a, b, r):
        kit.tube(FE, *((p[0], p[2], -p[1]) for p in (self(*a), self(*b))), r, seg=5)               # kit.tube vuole (x, z, d)


def muro(b, sol, a, c, fuori, porta=None, feritoie=(), capi=(0, 0)):
    """Un muro dritto da a a c (pianta, faccia di fuori) spesso SPESSO; 'fuori' = verso della faccia. porta = (inizio, fine) e feritoie = [mezzo] lungo il muro;
    capi = 1 dove la testata del muro si vede da fuori: lì la calce di dentro si ferma prima."""
    L = math.dist(a, c)
    u, n = ((c[0] - a[0]) / L, (c[1] - a[1]) / L), fuori

    def pezzo(mat, s0, s1, d0, d1, z0, z1):                                    # d = profondità dalla faccia di fuori
        if d0 == 0 and d1 == SPESSO:                                           # muro intero: cemento fuori, calce scrostata dentro
            pezzo(mat, s0, s1, 0, SPESSO - 0.12, z0, z1)
            i, f = max(s0, SPESSO * capi[0]), min(s1, L - SPESSO * capi[1])
            for m, p, q in ((MU, s0, i), (DE, i, f), (MU, f, s1)):
                if q - p > 1e-4:
                    pezzo(m, p, q, SPESSO - 0.12, SPESSO, z0, z1)
            return
        v = [b(a[0] + u[0] * s - n[0] * d, a[1] + u[1] * s - n[1] * d, z) for z in (z0, z1) for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)])

    vani = sorted([(porta[0], porta[1], SOTTO, 1.92, 0)] if porta else []) + sorted((m - 0.52, m + 0.52, 1.14, 1.62, 1) for m in feritoie)
    vani.sort()
    sol(True)
    s = 0.0
    for s0, s1, z0, z1, tipo in vani + [(L, L, 0, 0, 2)]:
        if s0 > s:
            pezzo(MU, s, s0, 0, SPESSO, SOTTO, DENTRO)
        if tipo == 0:
            pezzo(MU, s0, s1, 0, SPESSO, z1, DENTRO)
        if tipo == 1:
            pezzo(MU, s0, s1, 0, SPESSO, SOTTO, z0)
            pezzo(MU, s0, s1, 0, SPESSO, z1, DENTRO)
            sol(False)                                                         # la strombatura: tre gradini che si stringono verso dentro
            m, q = (s0 + s1) / 2, (z0 + z1) / 2
            misure = [(0.52, 0.24), (0.40, 0.185), (0.28, 0.13), (0.16, 0.085)]
            for k in range(1, 4):
                (l0, h0), (l1, h1), d0, d1 = misure[0], misure[k], (0, 0.11, 0.22, SPESSO - 0.12, SPESSO)[k], (0, 0.11, 0.22, SPESSO - 0.12, SPESSO)[k + 1]
                mat = MU if k < 3 else DE
                pezzo(mat, m - l0, m - l1, d0, d1, q - h0, q + h0)
                pezzo(mat, m + l1, m + l0, d0, d1, q - h0, q + h0)
                pezzo(mat, m - l1, m + l1, d0, d1, q - h0, q - h1)
                pezzo(mat, m - l1, m + l1, d0, d1, q + h1, q + h0)
            sol(True)
        s = s1


def soletta(b, sol, pianta, z=DENTRO):
    sol(True)
    b.prisma(TE, pianta, z, z + TETTO, 0.05)


def ferri(b, posti):
    """tondini arrugginiti che escono dove il cemento è saltato."""
    for (x, y, z), (dx, dy, dz), storto in posti:
        m = (x + dx * 0.55, y + dy * 0.55, z + dz * 0.55)
        b.tubo((x, y, z), m, 0.011)
        b.tubo(m, (x + dx, y + dy, z + dz + storto), 0.011)


def nord(sol):
    """quello di nord: stretto e lungo, con l'ingresso a gomito sul lato di ponente."""
    b, X, Y, G = Posto(-2.8, 10.3, 8.0), 1.5, 2.05, 2.62
    muro(b, sol, (-X, Y), (X, Y), (0, 1), feritoie=[X], capi=(1, 1))
    muro(b, sol, (X, Y - SPESSO), (X, -Y + SPESSO), (1, 0), feritoie=[0.85, 2.35])
    muro(b, sol, (X, -Y), (-X, -Y), (0, -1), feritoie=[X], capi=(1, 1))
    muro(b, sol, (-X, -Y + SPESSO), (-X, Y - SPESSO), (-1, 0), porta=(2.05, 3.05), feritoie=[0.95])
    # il muro davanti alla porta, chiuso a nord: si entra da sud e si gira
    sol(True)
    b.scatola(MU, -G - 0.28, -G, 0.10, Y, SOTTO, DENTRO)
    b.scatola(MU, -G, -X, Y - 0.28, Y, SOTTO, DENTRO)
    soletta(b, sol, [(-X - 0.1, -Y - 0.1), (X - 0.55, -Y - 0.1), (X - 0.36, -Y + 0.05), (X - 0.12, -Y + 0.10), (X - 0.02, -Y + 0.42), (X + 0.1, -Y + 0.62), (X + 0.1, Y + 0.1), (-X - 0.1, Y + 0.1)])
    soletta(b, sol, [(-G - 0.33, 0.05), (-X - 0.1, 0.05), (-X - 0.1, Y + 0.05), (-G - 0.33, Y + 0.05)], DENTRO - 0.0005)
    sol(False)
    ferri(b, [((X - 0.40, -Y + 0.10, DENTRO + 0.10), (0.20, -0.22, 0.02), -0.06), ((X - 0.15, -Y + 0.16, DENTRO + 0.10), (0.16, -0.20, 0.0), 0.05), ((X - 0.05, -Y + 0.45, DENTRO + 0.17), (0.24, -0.10, 0.03), -0.08)])
    b.scatola(SU, -X + 0.3, X - 0.3, -Y + 0.3, Y - 0.3, -0.5, 0.02)
    b.scatola(DE, -X + SPESSO - 0.02, X - SPESSO + 0.02, -Y + SPESSO - 0.02, Y - SPESSO + 0.02, DENTRO - 0.02, DENTRO + 0.05)
    # il gradone per i piedi dei tiratori e una mensola sotto la feritoia di levante
    sol(True)
    b.scatola(DE, X - SPESSO - 0.34, X - SPESSO + 0.02, -Y + SPESSO, Y - SPESSO, -0.4, 0.16)
    sol(False)
    b.scatola(DE, X - SPESSO - 0.24, X - SPESSO + 0.02, -0.05, 1.15, 0.94, 1.02)


def sud(sol):
    """quello di sud: quasi quadrato, con gli angoli di sud-ovest e di nord-est smussati."""
    b, X, Y, T = Posto(2.5, -10.2, 14.0), 1.9, 1.8, 0.85
    muro(b, sol, (-X, Y), (X - T, Y), (0, 1), feritoie=[1.35], capi=(1, 0))
    muro(b, sol, (X, Y - T), (X, -Y), (1, 0), feritoie=[1.10], capi=(0, 1))
    muro(b, sol, (X - SPESSO, -Y), (-X + T, -Y), (0, -1), feritoie=[1.15])
    muro(b, sol, (-X, -Y + T), (-X, Y - SPESSO), (-1, 0), porta=(0.95, 1.95))
    r = math.sqrt(0.5)
    muro(b, sol, (X - T, Y), (X, Y - T), (r, r), feritoie=[T * math.sqrt(2) / 2])
    muro(b, sol, (-X + T, -Y), (-X, -Y + T), (-r, -r))
    k = 0.1
    soletta(b, sol, [(-X - k, -Y + T - k), (-X + T - k, -Y - k), (X + k, -Y - k), (X + k, Y - T + k), (X - T + k, Y + k), (-X + 0.30, Y + k), (-X + 0.16, Y - 0.12), (-X - 0.02, Y - 0.20), (-X - k, Y - 0.44)])
    sol(False)
    ferri(b, [((-X + 0.22, Y - 0.10, DENTRO + 0.12), (-0.14, 0.24, 0.04), -0.10), ((-X + 0.02, Y - 0.24, DENTRO + 0.12), (-0.24, 0.10, 0.0), 0.06)])
    i = SPESSO - 0.02
    dentro = [(-X + i, -Y + T), (-X + T, -Y + i), (X - i, -Y + i), (X - i, Y - T), (X - T, Y - i), (-X + i, Y - i)]
    b.prisma(SU, dentro, -0.5, 0.02)
    b.prisma(DE, dentro, DENTRO - 0.02, DENTRO + 0.05)
    # pezzi di soletta caduti ai piedi del muro, sotto l'angolo rotto
    for x, y, l, p, a, g in ((-X - 0.35, Y + 0.30, 0.42, 0.26, 0.20, 20), (-X + 0.25, Y + 0.45, 0.30, 0.24, 0.16, -35), (-X - 0.62, Y - 0.25, 0.22, 0.20, 0.13, 60)):
        c = Posto(*b(x, y, 0)[:2], 14 + g)
        c.prisma(TE, [(-l, -p), (l * 0.8, -p * 1.1), (l, p * 0.7), (-l * 0.5, p)], -0.1, a, 0.03)


def disegni():
    """cemento gettato fra le assi: corsi di 20 cm, colature sotto la soletta e muschio al piede; dentro, calce scrostata."""
    rng = np.random.default_rng(1943)

    def liscio(n, celle):
        a, x = rng.random((celle, celle)), np.arange(n) * celle / n
        i = x.astype(int)
        t = (x - i) ** 2 * (3 - 2 * (x - i))
        r = a[i] * (1 - t)[:, None] + a[(i + 1) % celle] * t[:, None]
        return r[:, i] * (1 - t) + r[:, (i + 1) % celle] * t - 0.5

    esito = {}
    for nome in (MU, DE, TE, SU):
        n = 256
        y, x = np.mgrid[0:n, 0:n]
        z = y / n * ALTO                                                       # la prima riga dell'immagine è in basso
        grana, m1, m2, m3 = rng.random((n, n)) - 0.5, liscio(n, 32), liscio(n, 12), liscio(n, 5)
        t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + grana * 0.10 + m1 * 0.10 + m2 * 0.10 + m3 * 0.14)[..., None]
        if nome in (MU, DE):
            asse = y * 12 // n
            taglio = (rng.integers(0, n, 12)[asse] - x) % n < 1.5
            t *= (1 + rng.uniform(-0.09, 0.08, 12)[asse])[..., None]
            t[((y * 12 % n) < 12) | taglio] *= 0.80
            venature = np.repeat(rng.random((n, 1)) - 0.5, n, 1) * 0.07
            t *= (1 + venature)[..., None]
        if nome == MU:
            riga = np.clip(liscio(n, 32)[:1] * 1.6 + liscio(n, 85 if n % 85 == 0 else 64)[1:2] * 0.8 + 0.05, 0, 1)
            giu = np.clip((z - 0.55) / 1.45, 0, 1) ** 1.6 * (z < 2.1)
            t *= (1 - np.repeat(riga, n, 0) * giu * 0.75)[..., None] ** np.array((0.9, 1.0, 1.1))
            piede = np.clip(1 - z / 0.42 + m2 * 1.3, 0, 1) * (z < 1.0)
            t = t * (1 - piede[..., None] * 0.6) + np.array((0.33, 0.32, 0.20)) * piede[..., None] * 0.6
        if nome == DE:
            calce = np.clip((m1 * 0.7 + m2 + m3 * 0.5 + 0.10) * 4, 0, 1)[..., None] * 0.42
            t = t * (1 - calce) + np.array((0.76, 0.73, 0.65)) * calce
            umido = np.clip(1 - z / 0.5 + m2 * 1.6, 0, 1)[..., None] * 0.5
            t *= 1 - umido * 0.55
        if nome == TE:
            licheni = np.clip((liscio(n, 21) + liscio(n, 43 if n % 43 == 0 else 32) * 0.6 - 0.24) * 8, 0, 1)[..., None]
            t = t * (1 - licheni * 0.6) + np.array((0.66, 0.58, 0.32)) * licheni * 0.6
            nero = np.clip((liscio(n, 8) - 0.12) * 5, 0, 1)[..., None]
            t *= 1 - nero * 0.30
        if nome == SU:
            t[rng.random((n, n)) < 0.05] *= 1.35
            t[rng.random((n, n)) < 0.05] *= 0.65
        if nome in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[nome])
        img = bpy.data.images.new(nome, n, n)
        img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
        img.filepath_raw = os.path.join(kit.HERE, "textures", nome + ".png")
        img.file_format = "PNG"
        img.save()
        esito[nome] = img
    return esito


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    nord(sol)
    sud(sol)
    sol(False)
    for m in kit.parts:
        print("   %-12s %5d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, disegni())
    ob["lod1_min"] = 0.3
    ob["lod1_fermi"] = f"{MU},{TE},{DE}"                                       # semplificati, gli angoli del tetto si alzavano di 30 cm
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


if __name__ == "__main__":
    main()
