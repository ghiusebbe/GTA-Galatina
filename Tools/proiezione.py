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


if __name__ == "__main__":
    p = Proiezione({"origin": {"lat": 40.17422, "lon": 18.16949}, "mapScale": 0.35, "mapPush": 1500, "mapPushRadius": 6000})
    for a in ((40.17422, 18.16949), (40.18897, 18.20887), (40.35267, 18.17266), (39.797, 18.363)):
        assert max(abs(u - v) for u, v in zip(p.vero(*p.gioco(*a)), a)) < 1e-9
    print("ok")
