using UnityEngine;

namespace Salento.Geo
{
    /// <summary>
    /// Converte coordinate geografiche (WGS84) in coordinate di gioco.
    /// Asse X = est, asse Z = nord, Y = quota (il Salento è quasi tutto pianeggiante: Y = 0).
    ///
    /// La mappa usa due scale:
    ///  - "geografica" (mapScale, es. 0.25): distanze fra città, costa, strade extraurbane.
    ///    Così Galatina–Lecce (~20 km) diventa ~5 km di guida: giocabile.
    ///    Attorno all'origine (Galatina) la mappa è stirata: ogni punto è spinto in fuori di
    ///    spinta * (1 - exp(-distanza / raggio)) metri, così i paesi vicini non si toccano e quelli lontani si
    ///    spostano tutti insieme. La stessa formula è in Tools/proiezione.py.
    ///  - "urbana" (1:1): dentro le città strade ed edifici hanno dimensioni reali.
    /// </summary>
    public class GeoProjection
    {
        const double MetersPerDegLat = 110574.0;
        const double MetersPerDegLonAtEquator = 111320.0;

        readonly double m_lat0;
        readonly double m_lon0;
        readonly double m_cosLat0;
        public float MapScale { get; }
        readonly double m_spinta, m_raggio;

        public GeoProjection(double originLat, double originLon, float mapScale, float spinta = 0f, float raggio = 1f)
        {
            m_lat0 = originLat;
            m_lon0 = originLon;
            m_cosLat0 = System.Math.Cos(originLat * System.Math.PI / 180.0);
            MapScale = mapScale;
            m_spinta = spinta;
            m_raggio = System.Math.Max(1.0, raggio);
        }

        /// <summary>Spostamento in metri reali fra due punti (approssimazione equirettangolare, ottima su ~100 km).</summary>
        public Vector2 RealMetersBetween(double latA, double lonA, double latB, double lonB)
        {
            double x = (lonB - lonA) * MetersPerDegLonAtEquator * m_cosLat0;
            double y = (latB - latA) * MetersPerDegLat;
            return new Vector2((float)x, (float)y);
        }

        /// <summary>Posizione di gioco alla scala geografica.</summary>
        public Vector3 ToWorld(double lat, double lon, float y = 0f)
        {
            double x = (lon - m_lon0) * MetersPerDegLonAtEquator * m_cosLat0, z = (lat - m_lat0) * MetersPerDegLat;
            double r = System.Math.Max(1e-6, System.Math.Sqrt(x * x + z * z));
            double k = MapScale + m_spinta * (1.0 - System.Math.Exp(-r / m_raggio)) / r;
            return new Vector3((float)(x * k), y, (float)(z * k));
        }

        public Vector3 ToWorld(LatLon ll, float y = 0f) => ToWorld(ll.lat, ll.lon, y);
    }
}
