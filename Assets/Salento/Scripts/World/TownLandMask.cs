using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Terra/mare VERI attorno a un paese di mare (dalla costa di OpenStreetMap, a celle di pochi metri).
    /// Dentro il cerchio del paese vale questa maschera, fuori vale la costa in scala della mappa.
    /// </summary>
    public class TownLandMask
    {
        readonly Vector3 m_center;
        readonly float m_meta;     // mezzo lato del quadrato di celle
        readonly OsmTownData m_zona;
        readonly float m_cell;
        readonly int m_size;
        readonly bool[,] m_land; // [riga (y dal basso), colonna (x)]
        readonly float[,] m_riva; // metri dalla linea di costa vera (positivo = terra), dal centro della cella; null = non c'è la linea
        readonly float[,] m_rientro; // quanto la terra si ferma prima della linea (dipende dal tipo di riva)
        readonly byte[,] m_suolo;    // 0 terra, 1 cemento (moli e banchine), 2 sabbia
        const float Vicino = 9f;     // oltre questa distanza dalla riva non serve sapere quant'è lontana

        /// <summary>La linea di costa vera a tratti, nelle coordinate della mappa (vuota se il paese non l'ha).</summary>
        public readonly List<Riva.Tratto> Costa = new List<Riva.Tratto>();

        public Vector3 Center => m_center;
        /// <summary>Metri fuori dal paese (negativo = dentro): il cerchio più i suoi lobi.</summary>
        public float Fuori(Vector3 p) => m_zona.Fuori(new Vector2(p.x - m_center.x, p.z - m_center.z));
        public float Cell => m_cell;
        public int Size => m_size;

        public TownLandMask(Vector3 center, OsmTownData data)
        {
            m_center = center;
            m_zona = data;
            m_meta = data.maskHalf > 0f ? data.maskHalf : data.radius;
            m_cell = data.maskCell > 0 ? data.maskCell : 4f;
            m_size = data.maskSize;
            m_land = new bool[m_size, m_size];
            m_suolo = new byte[m_size, m_size];
            Leggi(data.maskRuns, (r, c) => m_land[r, c] = true);
            Leggi(data.cemento, (r, c) => m_suolo[r, c] = 1);
            Leggi(data.sabbia, (r, c) => { if (m_suolo[r, c] == 0) m_suolo[r, c] = 2; });
            if (data.costa == null || data.costa.Count == 0) return;

            m_riva = new float[m_size, m_size];
            m_rientro = new float[m_size, m_size];
            for (int r = 0; r < m_size; r++) for (int c = 0; c < m_size; c++) m_riva[r, c] = Vicino;
            foreach (var pezzo in data.costa)
            {
                var t = new Riva.Tratto { tipo = pezzo.kind };
                for (int i = 0; i + 1 < pezzo.points.Count; i += 2)
                    t.punti.Add(new Vector2(m_center.x + pezzo.points[i], m_center.z + pezzo.points[i + 1]));
                if (t.punti.Count < 2) continue;
                Costa.Add(t);
                for (int i = 0; i + 1 < t.punti.Count; i++) Segna(t.punti[i], t.punti[i + 1], Riva.Rientro(t.tipo));
            }
            for (int r = 0; r < m_size; r++) for (int c = 0; c < m_size; c++) if (!m_land[r, c]) m_riva[r, c] = -m_riva[r, c];
        }

        /// <summary>Tratti di celle per riga: [quanti, inizio, lunghezza, inizio, lunghezza...], dal basso.</summary>
        void Leggi(List<int> tratti, System.Action<int, int> cella)
        {
            if (tratti == null) return;
            int i = 0;
            for (int row = 0; row < m_size && i < tratti.Count; row++)
            {
                int runs = tratti[i++];
                for (int k = 0; k < runs && i + 1 < tratti.Count; k++)
                {
                    int start = tratti[i++], len = tratti[i++];
                    for (int c = start; c < start + len && c < m_size; c++) cella(row, c);
                }
            }
        }

        /// <summary>Aggiorna la distanza dalla riva nelle celle attorno a un lato della costa.</summary>
        void Segna(Vector2 a, Vector2 b, float rientro)
        {
            ToCell(new Vector3(Mathf.Min(a.x, b.x) - Vicino, 0, Mathf.Min(a.y, b.y) - Vicino), out int r0, out int c0);
            ToCell(new Vector3(Mathf.Max(a.x, b.x) + Vicino, 0, Mathf.Max(a.y, b.y) + Vicino), out int r1, out int c1);
            Vector2 d = b - a;
            float l2 = Mathf.Max(d.sqrMagnitude, 1e-6f);
            for (int r = Mathf.Max(0, r0); r <= r1 && r < m_size; r++)
                for (int c = Mathf.Max(0, c0); c <= c1 && c < m_size; c++)
                {
                    Vector3 q = CellCenter(r, c);
                    var p = new Vector2(q.x, q.z);
                    float k = Mathf.Clamp01(((p.x - a.x) * d.x + (p.y - a.y) * d.y) / l2);
                    float dist = (p - (a + d * k)).magnitude;
                    if (dist < m_riva[r, c]) { m_riva[r, c] = dist; m_rientro[r, c] = rientro; }
                }
        }

        /// <summary>Quanto è "terra" il centro della cella, per tagliare il bordo dove vale 0,5: 0 mare, 1 terra, in mezzo
        /// secondo la distanza dalla linea di costa vera (meno il rientro che copre la striscia della riva).</summary>
        public float Terra(int row, int col)
        {
            if (m_riva == null || Mathf.Abs(m_riva[row, col]) >= Vicino) return m_land[row, col] ? 1f : 0f;
            return 0.5f + Mathf.Clamp(m_riva[row, col] - m_rientro[row, col], -4f, 4f) / 8f;
        }

        /// <summary>Il suolo della cella: 0 terra, 1 cemento, 2 sabbia.</summary>
        public byte SuoloCella(int row, int col) => m_suolo[row, col];
        /// <summary>Il punto è su una spiaggia del paese?</summary>
        public bool Spiaggia(Vector3 p)
        {
            ToCell(p, out int r, out int c);
            return r >= 0 && c >= 0 && r < m_size && c < m_size && m_suolo[r, c] == 2;
        }
        /// <summary>Quanto è sabbia il suolo attorno a un punto: 1 in mezzo, 0 sul confine con la terra. Acqua e cemento non contano.</summary>
        public float Sabbiosa(Vector2 p)
        {
            float gx = (p.x - m_center.x + m_meta) / m_cell - 0.5f, gy = (p.y - m_center.z + m_meta) / m_cell - 0.5f, somma = 0f;
            int c = Mathf.FloorToInt(gx), r = Mathf.FloorToInt(gy);
            for (int k = 0; k < 4; k++)
            {
                int cc = c + k % 2, rr = r + k / 2;
                bool terra = cc >= 0 && rr >= 0 && cc < m_size && rr < m_size && m_land[rr, cc] && m_suolo[rr, cc] == 0;
                if (!terra) somma += (k % 2 == 0 ? 1f - gx + c : gx - c) * (k / 2 == 0 ? 1f - gy + r : gy - r);
            }
            return Mathf.Clamp01(somma * 2f - 1f);
        }
        public bool ConCosta => m_riva != null;
        public bool Di(OsmTownData data) => m_zona == data;

        /// <summary>Tratti di riva lungo il bordo del paese, dove la terra vera (dentro) e quella in scala (fuori) non si
        /// incontrano, con quanti metri coprire verso terra: lì i due suoli finiscono a scalini.</summary>
        /// <param name="fuoriTerra">la mappa in scala ha terra in quel punto?</param>
        public List<(Riva.Tratto tratto, float dietro)> Raccordi(System.Func<Vector2, bool> fuoriTerra)
        {
            var fatti = new List<(Riva.Tratto, float)>();
            var c = new Vector2(m_center.x, m_center.z);
            foreach (var (centro, raggio) in Cerchi())
            {
                int n = Mathf.CeilToInt(raggio * 2f * Mathf.PI / 3f);
                var ora = new List<Vector2>();
                int prima = 0;
                for (int i = 0; i <= n; i++)
                {
                    float g = i * 2f * Mathf.PI / n;
                    var d = new Vector2(Mathf.Cos(g), Mathf.Sin(g));
                    int tipo = 0;
                    if (i < n && m_zona.Fuori(centro + d * raggio) > -0.5f)   // qui il bordo non è dentro un altro cerchio
                    {
                        Vector2 q = c + centro + d * (raggio - 2f);
                        bool dentro = IsLand(new Vector3(q.x, 0f, q.y)), fuori = fuoriTerra(c + centro + d * (raggio + 2f));
                        tipo = dentro && !fuori ? 1 : fuori && !dentro ? -1 : 0;
                    }
                    if (tipo != prima)
                    {
                        if (ora.Count > 2)
                        {
                            if (prima < 0) ora.Reverse();   // la terra sta fuori: si gira al contrario, per averla sempre a sinistra
                            var t = new Riva.Tratto { tipo = Riva.Scoglio };
                            t.punti.AddRange(ora);
                            fatti.Add((t, prima > 0 ? 5f : 16f));
                        }
                        ora.Clear();
                        prima = tipo;
                    }
                    // la terra vera sborda di 8 m, quella in scala finisce a pezzi da 16 m tagliati sul cerchio
                    if (tipo != 0) ora.Add(c + centro + d * (raggio + (tipo > 0 ? 7f : -9f)));
                }
            }
            return fatti;
        }

        IEnumerable<(Vector2 centro, float raggio)> Cerchi()
        {
            yield return (Vector2.zero, m_zona.radius);
            for (int i = 0; m_zona.lobi != null && i + 2 < m_zona.lobi.Count; i += 3)
                yield return (new Vector2(m_zona.lobi[i], m_zona.lobi[i + 1]), m_zona.lobi[i + 2]);
        }

        public bool Covers(Vector3 p) =>
            Fuori(p) < 0f;

        bool ToCell(Vector3 p, out int row, out int col)
        {
            col = Mathf.FloorToInt((p.x - m_center.x + m_meta) / m_cell);
            row = Mathf.FloorToInt((p.z - m_center.z + m_meta) / m_cell);
            return row >= 0 && col >= 0 && row < m_size && col < m_size;
        }

        public bool IsLand(Vector3 p)
        {
            if (!ToCell(p, out int r, out int c)) return false;
            if (m_riva == null || Mathf.Abs(m_riva[r, c]) >= Vicino * 0.75f) return m_land[r, c];
            // vicino alla riva: di qua o di là dalla linea vera, non a quadretti da 4 m
            float gx = (p.x - m_center.x + m_meta) / m_cell - 0.5f, gz = (p.z - m_center.z + m_meta) / m_cell - 0.5f;
            int c0 = Mathf.Clamp(Mathf.FloorToInt(gx), 0, m_size - 2), r0 = Mathf.Clamp(Mathf.FloorToInt(gz), 0, m_size - 2);
            float fx = Mathf.Clamp01(gx - c0), fz = Mathf.Clamp01(gz - r0);
            return Mathf.Lerp(Mathf.Lerp(m_riva[r0, c0], m_riva[r0, c0 + 1], fx), Mathf.Lerp(m_riva[r0 + 1, c0], m_riva[r0 + 1, c0 + 1], fx), fz) > 0f;
        }

        public bool IsLandCell(int row, int col) => m_land[row, col];

        public Vector3 CellCenter(int row, int col) =>
            m_center + new Vector3(-m_meta + (col + 0.5f) * m_cell, 0, -m_meta + (row + 0.5f) * m_cell);

        /// <summary>Cella di mare più vicina a p (per i porti). False se non c'è mare nel raggio di ricerca.</summary>
        public bool NearestSea(Vector3 p, float maxDistance, out Vector3 seaPoint)
        {
            seaPoint = p;
            if (!ToCell(p, out int r0, out int c0)) return false;
            int maxR = Mathf.CeilToInt(maxDistance / m_cell);
            float best = float.MaxValue;
            for (int dr = -maxR; dr <= maxR; dr++)
            for (int dc = -maxR; dc <= maxR; dc++)
            {
                int r = r0 + dr, c = c0 + dc;
                if (r < 0 || c < 0 || r >= m_size || c >= m_size || m_land[r, c]) continue;
                float d = dr * dr + dc * dc;
                if (d < best) { best = d; seaPoint = CellCenter(r, c); }
            }
            return best < float.MaxValue;
        }
    }
}
