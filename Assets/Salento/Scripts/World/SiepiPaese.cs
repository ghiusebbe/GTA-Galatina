using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Dove vanno le siepi di un paese che OSM non ha: attorno ai parchi e ai giardini delle villette. Prima si segnano gli
    /// ostacoli (vie, vialetti, case, oggetti...), poi si chiedono i tratti: stanno solo sul libero, con un varco ogni una
    /// ventina di metri. Solo conti in pianta: la geometria la fa SiepiTende.
    /// </summary>
    public sealed class SiepiPaese
    {
        /// <summary>Tratto dritto di siepe; specie come in SalentoMaterials.Specie.</summary>
        public struct Tratto { public Vector2 a, b; public float alto; public int specie; }

        /// <summary>Giardino davanti a una villetta: a-b è il lato sulla via, 'dentro' va verso la casa (lungo = profondità).</summary>
        public struct Giardino { public Vector2 a, b, dentro; }

        public const float Larga = 0.6f;
        public const float Cancello = 1.9f;
        const float Cell = 16f, Passo = 0.75f, Varco = 2.6f;

        readonly Dictionary<long, List<(Vector2 a, Vector2 b, float r)>> m_linee = new Dictionary<long, List<(Vector2, Vector2, float)>>();
        readonly Dictionary<long, List<List<Vector2>>> m_piante = new Dictionary<long, List<List<Vector2>>>();
        readonly Func<Vector2, bool> m_vietato;
        public readonly List<Tratto> tratti = new List<Tratto>();
        public float Metri { get; private set; }

        /// <param name="vietato">Altri posti dove non si può (mare, monumenti).</param>
        public SiepiPaese(Func<Vector2, bool> vietato) { m_vietato = vietato; }

        static long Chiave(int x, int z) => ((long)x << 32) ^ (uint)z;
        static int Cella(float v) => Mathf.FloorToInt(v / Cell);

        /// <summary>Niente siepi a meno di r metri dal segmento a-b.</summary>
        public void Evita(Vector2 a, Vector2 b, float r)
        {
            // a pezzi di una cella: un tratto lungo in diagonale non riempie tutto il suo rettangolo
            int n = Mathf.Max(1, Mathf.CeilToInt((b - a).magnitude / Cell));
            for (int i = 0; i < n; i++)
            {
                Vector2 p = Vector2.Lerp(a, b, i / (float)n), q = Vector2.Lerp(a, b, (i + 1f) / n);
                for (int x = Cella(Mathf.Min(p.x, q.x) - r); x <= Cella(Mathf.Max(p.x, q.x) + r); x++)
                    for (int z = Cella(Mathf.Min(p.y, q.y) - r); z <= Cella(Mathf.Max(p.y, q.y) + r); z++)
                    {
                        if (!m_linee.TryGetValue(Chiave(x, z), out var l)) m_linee[Chiave(x, z)] = l = new List<(Vector2, Vector2, float)>();
                        l.Add((p, q, r));
                    }
            }
        }

        /// <summary>Niente siepi dentro la pianta né a meno di r metri dai suoi lati.</summary>
        public void Evita(List<Vector2> pianta, float r)
        {
            Vector2 min = pianta[0], max = pianta[0];
            for (int i = 0; i < pianta.Count; i++)
            {
                min = Vector2.Min(min, pianta[i]); max = Vector2.Max(max, pianta[i]);
                if (r > 0f) Evita(pianta[i], pianta[(i + 1) % pianta.Count], r);
            }
            for (int x = Cella(min.x); x <= Cella(max.x); x++)
                for (int z = Cella(min.y); z <= Cella(max.y); z++)
                {
                    if (!m_piante.TryGetValue(Chiave(x, z), out var l)) m_piante[Chiave(x, z)] = l = new List<List<Vector2>>();
                    l.Add(pianta);
                }
        }

        public bool Libero(Vector2 p)
        {
            long k = Chiave(Cella(p.x), Cella(p.y));
            if (m_linee.TryGetValue(k, out var l))
                foreach (var (a, b, r) in l)
                    if ((PolygonUtil.ClosestPointOnSegment(a, b, p) - p).sqrMagnitude < r * r) return false;
            if (m_piante.TryGetValue(k, out var pp))
                foreach (var q in pp)
                    if (PolygonUtil.Contains(q, p)) return false;
            return !m_vietato(p);
        }

        static float Caso(Vector2 p, int sale)
        {
            unchecked
            {
                uint h = (uint)(Mathf.RoundToInt(p.x * 4f) * 73856093 ^ Mathf.RoundToInt(p.y * 4f) * 19349663 ^ sale * 83492791);
                h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
                return (h & 0xffff) / 65536f;
            }
        }

        /// <summary>Siepe lungo il bordo di un parco, dentro di 60 cm; dove il bordo cade sul marciapiede rientra finché serve.</summary>
        public void Parco(List<Vector2> poly, int specie)
        {
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            float giro = 0f;
            for (int i = 0; i < poly.Count; i++) giro += (poly[(i + 1) % poly.Count] - poly[i]).magnitude;
            // i varchi: almeno uno per parco, uno ogni 20 m circa
            float passoVarco = giro / Mathf.Max(1, Mathf.RoundToInt(giro / 20f)), fase = Caso(poly[0], 1) * passoVarco;
            float alto = specie == 3 ? 0.65f : 0.80f + 0.35f * Caso(poly[0], 2);

            int primo = tratti.Count;
            var fila = new List<Vector2>();
            int dentroPrima = -1;
            float s = 0f;
            for (int i = 0; i < poly.Count; i++)
            {
                Vector2 a = poly[i], b = poly[(i + 1) % poly.Count];
                float len = (b - a).magnitude;
                if (len < 0.01f) continue;
                Vector2 d = (b - a) / len, n = ccw ? new Vector2(-d.y, d.x) : new Vector2(d.y, -d.x);
                int passi = Mathf.Max(1, Mathf.RoundToInt(len / Passo));
                for (int k = 0; k < passi; k++)
                {
                    float t = (k + 0.5f) * len / passi;
                    bool varco = (s + t + fase) % passoVarco < Varco;
                    int quale = -1;
                    Vector2 p = a;
                    // si resta sulla riga di prima finché è libera, poi si prova dalla più vicina al bordo
                    for (int j = -1; j < 4 && !varco && quale < 0; j++)
                    {
                        int riga = j < 0 ? dentroPrima : j;
                        if (riga < 0) continue;
                        float r = 0.6f + riga * 0.9f;
                        p = a + d * t + n * r;
                        if (PolygonUtil.Contains(poly, p) && Distanza(poly, p) > r - 0.12f && Libero(p)) quale = riga;
                    }
                    if (quale < 0 || quale != dentroPrima || (fila.Count > 0 && (fila[fila.Count - 1] - p).magnitude > 2.2f))
                        Chiudi(fila, alto, specie);
                    if (quale >= 0) fila.Add(p);
                    dentroPrima = quale;
                }
                s += len;
            }
            Chiudi(fila, alto, specie);
            Prenota(primo, 1.6f);
        }

        /// <summary>Siepe sui tre lati aperti del giardino, col cancello in mezzo al lato sulla via. Falso se non ci sta.</summary>
        public bool Villetta(Giardino g, int specie, out Vector2 cancello)
        {
            Vector2 d = (g.b - g.a).normalized, o = g.dentro.normalized;
            float largo = (g.b - g.a).magnitude, fondo = g.dentro.magnitude, alto = 0.85f + 0.30f * Caso(g.a, 3);
            cancello = (g.a + g.b) * 0.5f + o * 0.35f;
            int primo = tratti.Count;
            Vector2 a = g.a + d * 0.35f + o * 0.35f, b = g.b - d * 0.35f + o * 0.35f;
            float mezzo = Cancello * 0.5f + 0.15f;
            Pezzo(a, cancello - d * mezzo, Vector2.zero, alto, specie);
            Pezzo(cancello + d * mezzo, b, Vector2.zero, alto, specie);
            // sui fianchi solo se di là non c'è già un muro o la siepe del vicino
            Pezzo(a + o * 0.45f, a + o * (fondo - 1.2f), d * -0.5f, alto, specie);
            Pezzo(b + o * 0.45f, b + o * (fondo - 1.2f), d * 0.5f, alto, specie);
            bool fatto = tratti.Count > primo;
            Prenota(primo, 0.68f);
            return fatto && largo > 5f;
        }

        /// <summary>Il pezzo libero più lungo fra p e q (almeno 90 cm); 'fuori' = altro punto da trovare libero, di fianco.</summary>
        void Pezzo(Vector2 p, Vector2 q, Vector2 fuori, float alto, int specie)
        {
            int n = Mathf.Max(1, Mathf.CeilToInt((q - p).magnitude / 0.25f)), da = 0, m0 = 0, m1 = -1;
            for (int i = 0; i <= n + 1; i++)
            {
                Vector2 c = Vector2.Lerp(p, q, i / (float)n);
                if (i <= n && Libero(c) && (fuori.sqrMagnitude < 0.01f || Libero(c + fuori))) continue;
                if (i - 1 - da > m1 - m0) { m0 = da; m1 = i - 1; }
                da = i + 1;
            }
            Vector2 x = Vector2.Lerp(p, q, m0 / (float)n), y = Vector2.Lerp(p, q, m1 / (float)n);
            if (m1 > m0 && (y - x).magnitude >= 0.9f) Aggiungi(x, y, alto, specie);
        }

        static float Distanza(List<Vector2> poly, Vector2 p)
        {
            float best = float.MaxValue;
            for (int i = 0; i < poly.Count; i++)
                best = Mathf.Min(best, (PolygonUtil.ClosestPointOnSegment(poly[i], poly[(i + 1) % poly.Count], p) - p).sqrMagnitude);
            return Mathf.Sqrt(best);
        }

        void Aggiungi(Vector2 a, Vector2 b, float alto, int specie)
        {
            tratti.Add(new Tratto { a = a, b = b, alto = alto, specie = specie });
            Metri += (b - a).magnitude;
        }

        /// <summary>I tratti appena fatti diventano ostacoli: due giardini confinanti non fanno una siepe doppia.</summary>
        void Prenota(int primo, float r)
        {
            for (int i = primo; i < tratti.Count; i++) Evita(tratti[i].a, tratti[i].b, r);
        }

        /// <summary>Da una fila di punti ai tratti dritti: si uniscono finché la siepe non scarta più di 15 cm.</summary>
        void Chiudi(List<Vector2> fila, float alto, int specie)
        {
            if (fila.Count >= 4)                                      // meno di due metri e mezzo non è una siepe
            {
                int da = 0;
                while (da < fila.Count - 1)
                {
                    int a = da + 1;
                    while (a + 1 < fila.Count && Dritto(fila, da, a + 1)) a++;
                    Vector2 p = fila[da], q = fila[a], d = (q - p).normalized;
                    // nelle curve i pezzi si infilano uno nell'altro
                    if (da > 0) p -= d * 0.22f;
                    if (a < fila.Count - 1) q += d * 0.22f;
                    Aggiungi(p, q, alto, specie);
                    da = a;
                }
            }
            fila.Clear();
        }

        static bool Dritto(List<Vector2> fila, int da, int a)
        {
            if ((fila[a] - fila[da]).sqrMagnitude > 12f * 12f) return false;      // il rilievo non è piatto: pezzi non troppo lunghi
            for (int i = da + 1; i < a; i++)
                if ((PolygonUtil.ClosestPointOnSegment(fila[da], fila[a], fila[i]) - fila[i]).sqrMagnitude > 0.15f * 0.15f) return false;
            return true;
        }
    }
}
