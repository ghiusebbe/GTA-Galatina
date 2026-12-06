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

        public GeoProjection(double originLat, double originLon, float mapScale)
        {
            m_lat0 = originLat;
            m_lon0 = originLon;
            m_cosLat0 = System.Math.Cos(originLat * System.Math.PI / 180.0);
            MapScale = mapScale;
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
            Vector2 m = RealMetersBetween(m_lat0, m_lon0, lat, lon) * MapScale;
            return new Vector3(m.x, y, m.y);
        }

        public Vector3 ToWorld(LatLon ll, float y = 0f) => ToWorld(ll.lat, ll.lon, y);

        /// <summary>Inverso di ToWorld (utile per debug e per la minimappa).</summary>
        public LatLon ToLatLon(Vector3 world)
        {
            double mx = world.x / MapScale;
            double my = world.z / MapScale;
            return new LatLon
            {
                lat = m_lat0 + my / MetersPerDegLat,
                lon = m_lon0 + mx / (MetersPerDegLonAtEquator * m_cosLat0),
            };
        }
    }
}
