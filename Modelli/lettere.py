"""
Epigrafi lunghe con pochi triangoli: capitali romane fatte di trattini piatti (6-12 triangoli a lettera, contro i 30-60 di kit.inscription).
Nato con Porta Rudiae e Porta San Biagio a Lecce.

    import lettere
    lettere.riga("lettere", "PROSPER LVBELLVS", x0, x1, z, alto, d)     # una riga centrata fra x0 e x1, base a z
"""
import math

import kit


def _arco(cx, cz, a, b, t0, t1, n):
    return [(cx + a * math.cos(math.radians(t0 + (t1 - t0) * i / n)), cz + b * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]


_O = _arco(0.40, 0.5, 0.40, 0.5, 90, 450, 10)
_C = _arco(0.42, 0.5, 0.42, 0.5, 50, 310, 8)
_P = [(0, 1), (0.28, 1), (0.46, 0.88), (0.46, 0.64), (0.28, 0.50), (0, 0.50)]
# lettera: (larghezza, [linee spezzate]) in un quadrato alto 1
FORME = {
    "A": (0.74, [[(0, 0), (0.37, 1), (0.74, 0)], [(0.14, 0.36), (0.60, 0.36)]]), "B": (0.50, [[(0, 0), (0, 1)], _P, [(0.28, 0.5), (0.50, 0.38), (0.50, 0.12), (0.28, 0), (0, 0)]]),
    "C": (0.72, [_C]), "Ɔ": (0.72, [[(0.72 - x, z) for x, z in _C]]), "D": (0.68, [[(0, 0), (0, 1), (0.34, 1), (0.60, 0.82), (0.68, 0.5), (0.60, 0.18), (0.34, 0), (0, 0)]]),
    "E": (0.46, [[(0.46, 1), (0, 1), (0, 0), (0.46, 0)], [(0, 0.52), (0.36, 0.52)]]), "F": (0.44, [[(0.44, 1), (0, 1), (0, 0)], [(0, 0.52), (0.34, 0.52)]]),
    "G": (0.74, [_C + [(0.70, 0.42), (0.50, 0.42)]]), "H": (0.66, [[(0, 0), (0, 1)], [(0.66, 0), (0.66, 1)], [(0, 0.52), (0.66, 0.52)]]), "I": (0.02, [[(0.01, 0), (0.01, 1)]]),
    "L": (0.44, [[(0, 1), (0, 0), (0.44, 0)]]), "M": (0.84, [[(0, 0), (0.12, 1), (0.42, 0.1), (0.72, 1), (0.84, 0)]]), "N": (0.68, [[(0, 0), (0, 1), (0.68, 0), (0.68, 1)]]), "O": (0.80, [_O]),
    "P": (0.48, [[(0, 0), (0, 1)], _P]), "Q": (0.86, [_O, [(0.46, 0.20), (0.90, -0.12)]]), "R": (0.54, [[(0, 0), (0, 1)], _P, [(0.24, 0.5), (0.54, 0)]]),
    "S": (0.44, [[(0.43, 0.86), (0.28, 1), (0.10, 0.95), (0.03, 0.76), (0.12, 0.58), (0.34, 0.44), (0.43, 0.26), (0.34, 0.05), (0.15, 0), (0, 0.14)]]), "T": (0.60, [[(0, 1), (0.60, 1)], [(0.30, 1), (0.30, 0)]]),
    "V": (0.70, [[(0, 1), (0.35, 0), (0.70, 1)]]), "X": (0.62, [[(0, 0), (0.62, 1)], [(0, 1), (0.62, 0)]]), "Æ": (0.98, [[(0, 0), (0.46, 1), (0.98, 1)], [(0.56, 1), (0.56, 0), (0.98, 0)], [(0.16, 0.36), (0.56, 0.36)], [(0.56, 0.52), (0.88, 0.52)]]),
    "Y": (0.66, [[(0, 1), (0.33, 0.48), (0.66, 1)], [(0.33, 0.48), (0.33, 0)]]), "Z": (0.60, [[(0, 1), (0.60, 1), (0, 0), (0.60, 0)]]),
    ".": (0.06, [[(0, 0), (0.08, 0)]]), "·": (0.10, [[(0, 0.5), (0.10, 0.5)]]), ",": (0.06, [[(0.05, 0.05), (0, -0.14)]]), ":": (0.06, [[(0, 0.2), (0.08, 0.2)], [(0, 0.7), (0.08, 0.7)]]),
    "(": (0.18, [_arco(0.55, 0.5, 0.52, 0.62, 125, 235, 4)]), ")": (0.18, [_arco(-0.37, 0.5, 0.52, 0.62, 55, -55, 4)]), " ": (0.34, []),
}
ARIA = 0.24                                                # spazio fra due lettere


def lunga(testo):
    return sum(FORME[c][0] + ARIA for c in testo) - ARIA


def riga(mat, testo, x0, x1, z, alto, d, spesso=0.11, stretta=1.0):
    """una riga centrata fra x0 e x1 con la base a z; se non ci sta si stringe. spesso = larghezza del tratto in parti d'altezza."""
    k = min(alto * stretta, (x1 - x0) / lunga(testo))
    x, t, v, f = (x0 + x1) / 2 - lunga(testo) * k / 2, spesso * alto / 2, [], []
    for c in testo:
        w, linee = FORME[c]
        for ln in linee:
            p = [(x + a * k, z + b * alto) for a, b in ln]
            for (xa, za), (xb, zb) in zip(p, p[1:]):
                q = math.hypot(xb - xa, zb - za)
                ux, uz = (xb - xa) / q, (zb - za) / q
                m = t * (0.72 if abs(ux) > 0.8 else 1.0)   # le orizzontali sono più sottili, come nel marmo inciso
                xa, za, xb, zb = xa - ux * m * 0.5, za - uz * m * 0.5, xb + ux * m * 0.5, zb + uz * m * 0.5
                o = len(v)
                v += [kit.P(a, b, d) for a, b in ((xa + uz * m, za - ux * m), (xb + uz * m, zb - ux * m), (xb - uz * m, zb + ux * m), (xa - uz * m, za + ux * m))]
                f.append([o, o + 1, o + 2, o + 3])
        x += (w + ARIA) * k
    kit.add(mat, v, f)
