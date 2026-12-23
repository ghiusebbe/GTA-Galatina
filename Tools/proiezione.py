"""Dalle coordinate vere a quelle di gioco e ritorno: la stessa formula di Assets/Salento/Scripts/Geo/GeoProjection.cs.

Fra i paesi la mappa è accorciata (mapScale), ma attorno all'origine (Galatina) è stirata: ogni punto è spinto in fuori
di mapPush * (1 - exp(-distanza / mapPushRadius)) metri, così i paesi vicini non si toccano e quelli lontani si
spostano tutti insieme. Funziona con numeri e con matrici numpy.
"""
import math

try:
    import numpy as np
except ImportError:      # i controlli su GitHub girano senza numpy: bastano i numeri
    from types import SimpleNamespace
    np = SimpleNamespace(maximum=max, hypot=math.hypot, exp=math.exp, expm1=math.expm1)

M_LAT, M_LON = 110574.0, 111320.0


class Proiezione:
    def __init__(self, mondo):
        self.lat0, self.lon0 = mondo["origin"]["lat"], mondo["origin"]["lon"]
        self.s = mondo["mapScale"]
        self.spinta, self.raggio = mondo.get("mapPush", 0.0), mondo.get("mapPushRadius", 1.0)
        self.cos0 = math.cos(math.radians(self.lat0))

    def metri(self, lat, lon):
        """Metri veri (est, nord) dall'origine."""
        return (lon - self.lon0) * M_LON * self.cos0, (lat - self.lat0) * M_LAT

    def accorcia(self, x, z):
        """Da metri veri a metri di gioco."""
        r = np.maximum(np.hypot(x, z), 1e-6)
        k = self.s + self.spinta * -np.expm1(-r / self.raggio) / r
        return x * k, z * k

    def allunga(self, x, z):
        """L'inverso di accorcia."""
        g = np.maximum(np.hypot(x, z), 1e-6)
        r = g / self.s
        for _ in range(20):      # Newton: la funzione è crescente e concava
            e = np.exp(-r / self.raggio)
            r = np.maximum(r - (self.s * r + self.spinta * (1 - e) - g) / (self.s + self.spinta / self.raggio * e), 0.0)
        return x * r / g, z * r / g

    def gioco(self, lat, lon):
        return self.accorcia(*self.metri(lat, lon))

    def vero(self, x, z):
        x, z = self.allunga(x, z)
        return self.lat0 + z / M_LAT, self.lon0 + x / (M_LON * self.cos0)


# Paesi di più cerchi lungo la riva, con altri luoghi vicini che non si devono spostare: in scala vera solo dentro, e fuori la costa resta
# dov'era. In mezzo si salta il pezzo che non ci sta (qualche km vero in cento metri di gioco) con una linea dritta.
LUNGHI = ("santamaria",)
# Paesi dove anche i lobi arrivano alla costa vera, e la costa fuori si piega attorno a tutta la zona (Castro, col pendio dal borgo al mare).
# Negli altri paesi con un lobo (Gallipoli) la costa si piega solo attorno al cerchio.
LARGHI = ("castro",)


class Piega:
    """
    La costa (e il terreno dietro) allineata ai paesi di mare.
    Il gioco mette i paesi in scala vera attorno al loro centro e la campagna in scala mapScale: senza correzione, al
    bordo del paese la costa vera e quella in scala non combaciano (cuneo di mare a Gallipoli). Ogni punto si sposta in
    direzione radiale dal centro del paese: entro il raggio R è in scala vera (combacia con la maschera del paese), oltre
    lo spostamento cala come exp(-(d-R)/L) con L = 2.5 R, abbastanza piano da non ripiegare la linea (serve L > R (1-s)/s).
    """

    def __init__(self, pro, paesi):
        """paesi: [((x, z) del centro in metri veri, raggio)]; al posto del raggio può esserci una funzione (dx, dy) -> raggio in quella
        direzione (LARGHI, con zona.raggio)"""
        assert 2.5 > (1 - pro.s) / pro.s, "scala troppo piccola per L = 2.5 R: la costa si ripiegherebbe"
        self.pro, self.paesi = pro, paesi

    def gioco(self, px, py):
        """Da metri veri a coordinate di gioco."""
        x, y = self.pro.accorcia(px, py)
        for (cx, cy), R in self.paesi:
            dx, dy = px - cx, py - cy
            d = np.maximum(np.hypot(dx, dy), 1e-6)
            if callable(R):
                R = R(dx, dy)
            k = np.minimum(d, R) / d      # quanto manca alla scala vera nel punto (o sul bordo del paese, se è fuori)
            gx, gy = self.pro.accorcia(cx + dx * k, cy + dy * k)
            ox, oy = self.pro.accorcia(cx, cy)
            cala = np.exp(-np.maximum(0.0, d - R) / (2.5 * R))
            x = x + (ox + dx * k - gx) * cala
            y = y + (oy + dy * k - gy) * cala
        return x, y

    def vero(self, x, y):
        """L'inverso di gioco (Newton; e = un metro per le derivate)."""
        px, py = self.pro.allunga(x, y)
        for _ in range(40):
            fx, fy = self.gioco(px, py)
            ax, ay = self.gioco(px + 1.0, py)
            bx, by = self.gioco(px, py + 1.0)
            a, b, c, d = ax - fx, bx - fx, ay - fy, by - fy
            ex, ey = x - fx, y - fy
            det = np.maximum(a * d - b * c, 0.02)
            sx, sy = (d * ex - b * ey) / det, (a * ey - c * ex) / det
            m = np.minimum(1.0, 400.0 / np.maximum(np.hypot(sx, sy), 1e-6))
            px, py = px + sx * m, py + sy * m
            if np.max(np.hypot(ex, ey)) < 0.5:
                break
        return px, py


if __name__ == "__main__":
    p = Proiezione({"origin": {"lat": 40.17422, "lon": 18.16949}, "mapScale": 0.35, "mapPush": 1500, "mapPushRadius": 6000})
    for a in ((40.17422, 18.16949), (40.18897, 18.20887), (40.35267, 18.17266), (39.797, 18.363)):
        assert max(abs(u - v) for u, v in zip(p.vero(*p.gioco(*a)), a)) < 1e-9
    print("ok")
