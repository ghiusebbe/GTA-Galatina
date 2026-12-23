"""
Quanto è grande un paese: un cerchio (radius) attorno al centro, più eventuali "lobi" [x, y, raggio, ...] in metri dal
centro (world.json). Servono dove il paese vero esce dal cerchio e attorno c'è solo mare: l'isola di Gallipoli vecchia.
Un lobo è centro storico, tranne nei paesi "moderno": true (marine senza un centro antico) e con "lobiModerni": true (il
quartiere della stazione di Tuglie e Salice). Stessi conti di Zona in Scripts/Geo/SalentoWorldData.cs.
"""
import math


def lobi(d):
    q = d.get("lobi") or []
    return [tuple(q[i:i + 3]) for i in range(0, len(q) - 2, 3)]


def fuori(d, x, y):
    """Metri fuori dal paese (negativo = dentro). d = la voce di world.json o il file del paese. Va bene anche con numpy."""
    if isinstance(x, (int, float)):
        return min([math.hypot(x, y) - d["radius"]] + [math.hypot(x - a, y - b) - r for a, b, r in lobi(d)])
    import numpy as np
    f = np.hypot(x, y) - d["radius"]
    for a, b, r in lobi(d):
        f = np.minimum(f, np.hypot(x - a, y - b) - r)
    return f


def norma(d, x, y):
    """0 al centro, 1 al bordo del cerchio; sotto 0,45-0,52 è centro storico, e un lobo lo è tutto (se non è moderno)."""
    da, per = (0.75, 0.25) if d.get("lobiModerni") else (0.0, 0.5)
    n = min([math.hypot(x, y) / d["radius"]] + [da + per * math.hypot(x - a, y - b) / r for a, b, r in lobi(d) if math.hypot(x - a, y - b) < r])
    return max(0.6, n) if d.get("moderno") else n


def cerchi(d):
    """Tutti i cerchi del paese, quello principale per primo: [(x, y, raggio), ...]."""
    return [(0, 0, d["radius"])] + lobi(d)


CALO = 480.0       # m per radiante: di quanto cala il raggio girando attorno al paese (vedi raggio)


def raggio(d, x, y):
    """Quanto è lontano dal centro il bordo del paese, lobi compresi, nella direzione di (x, y). Va bene anche con numpy. Dove un lobo
    finisce il raggio non torna di colpo a quello del cerchio: cala piano, se no la costa di fuori farebbe un gomito."""
    import numpy as np
    w = np.arange(0, 720) * math.pi / 360
    r_ = np.full(720, float(d["radius"]))
    for a, b, r in lobi(d):
        lungo = a * np.cos(w) + b * np.sin(w)
        q = r * r - (a * a + b * b - lungo * lungo)
        r_ = np.maximum(r_, np.where(q >= 0, lungo + np.sqrt(np.maximum(q, 0.0)), 0.0))
    r_ = np.max([np.roll(r_, k) - CALO * abs(k) * math.pi / 360 for k in range(-240, 241)], axis=0)
    return np.interp(np.arctan2(y, x) % (2 * math.pi), np.append(w, 2 * math.pi), np.append(r_, r_[0]))


def mezzo(d):
    """Mezzo lato del quadrato, attorno al centro, che contiene tutto: il raggio più un numero intero di celle da 4 m,
    così la maschera di terra e mare resta sugli stessi quadretti."""
    oltre = max([0] + [max(abs(a), abs(b)) + r - d["radius"] for a, b, r in lobi(d)])
    return d["radius"] + 4 * math.ceil(oltre / 4)
