using System;
using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La strada da fare fino all'obiettivo, disegnata sulla minimappa e sulla mappa grande.
    /// La linea è una texture trasparente grande poco più della vista: si ridisegna solo quando cambia il percorso o la vista esce.
    /// </summary>
    public class LineaPercorso
    {
        const int Passi = 1500;               // nodi cercati per fotogramma
        const float Ogni = 0.4f;              // ogni quanto si riguarda dov'è il giocatore
        const float Arrivato = 25f;           // sotto, l'obiettivo si vede: niente linea
        const float Mossa = 10f;              // l'obiettivo si è spostato (un inseguito, il segnaposto): si cerca di nuovo
        const float Altrove = 200f;           // ... così tanto che è un obiettivo nuovo
        const float Mezza = 2.4f, Bordo = 1.5f;   // mezza larghezza della linea e del suo contorno, in pixel dello schermo

        Percorso m_percorso;
        RoadNetwork m_net;
        Vector3? m_meta;
        bool m_piedi;
        float m_prossimo, m_riprova;
        List<Vector2> m_punti = new List<Vector2>(256), m_nuovi = new List<Vector2>(256);
        int m_versione;

        /// <summary>Il viola della linea e del segnaposto.</summary>
        public static readonly Color32 Viola = new Color32(210, 58, 245, 255);
        /// <summary>Dove finisce la linea: il punto della strada più vicino all'obiettivo. Nullo se la linea non c'è.</summary>
        public Vector2? Capolinea => m_punti.Count > 1 ? m_punti[m_punti.Count - 1] : (Vector2?)null;

        class Foglio { public Texture2D tex; public Color32[] px; public byte[] forza; public float x0, z0, lato, pxPerM; public int versione = -1; }
        readonly Foglio m_piccolo = new Foglio(), m_grande = new Foglio();
        static Color32[] s_colori;

        /// <summary>Da chiamare a ogni fotogramma. meta nulla = nessun obiettivo da raggiungere.</summary>
        public void Aggiorna(RoadNetwork net, Vector3? meta, Vector3 io, bool piedi)
        {
            if (net != null && m_net != net) { m_net = net; m_percorso = new Percorso(net); m_meta = null; }   // subito, finché si carica
            if (net == null || !meta.HasValue || Lontano(meta.Value, io) < Arrivato)
            {
                if (m_punti.Count > 0) { m_punti.Clear(); m_versione++; }
                m_meta = null;
                return;
            }

            float mossa = m_meta.HasValue ? Lontano(meta.Value, m_meta.Value) : float.MaxValue;
            if (mossa > Altrove || piedi != m_piedi || (mossa > Mossa && !m_percorso.Cercando))   // chi scappa non fa ricominciare la ricerca a metà
            {
                if (mossa > Altrove && m_punti.Count > 0) { m_punti.Clear(); m_versione++; }   // la linea vecchia porta da un'altra parte
                m_meta = meta; m_piedi = piedi;
                m_percorso.Cerca(meta.Value, io, piedi);
            }
            bool finito = m_percorso.Avanza(Passi);
            if (!finito && Time.unscaledTime < m_prossimo) return;
            if (m_percorso.Cercando && m_punti.Count == 0) return;   // la linea di prima non vale più, quella nuova non c'è ancora
            m_prossimo = Time.unscaledTime + Ogni;

            bool trovata = m_percorso.Traccia(io, m_nuovi);
            // uscito dalla zona già cercata: si cerca ancora da qui
            if (!trovata && m_percorso.Pronto && !m_percorso.Intera && !m_percorso.Cercando && Time.unscaledTime > m_riprova)
            {
                m_riprova = Time.unscaledTime + 2f;
                m_percorso.Cerca(m_meta.Value, io, m_piedi);
            }
            if (Uguali(m_nuovi, m_punti)) return;
            (m_punti, m_nuovi) = (m_nuovi, m_punti);
            m_versione++;
        }

        static float Lontano(Vector3 a, Vector3 b) => new Vector2(a.x - b.x, a.z - b.z).magnitude;

        static bool Uguali(List<Vector2> a, List<Vector2> b)
        {
            if (a.Count != b.Count) return false;
            for (int i = 0; i < a.Count; i++) if ((a[i] - b[i]).sqrMagnitude > 0.25f) return false;
            return true;
        }

        /// <summary>Dentro il gruppo della mappa: stesso centro e stessa scala dei riquadri.</summary>
        public void Disegna(Rect rect, Vector3 centro, float pxPerM, bool grande)
        {
            if (m_punti.Count < 2) return;
            var f = grande ? m_grande : m_piccolo;
            float vista = rect.width / pxPerM, mezza = vista * 0.5f;
            bool dentro = centro.x - mezza >= f.x0 && centro.x + mezza <= f.x0 + f.lato && centro.z - mezza >= f.z0 && centro.z + mezza <= f.z0 + f.lato;
            if (f.versione != m_versione || !dentro || Mathf.Abs(f.pxPerM / pxPerM - 1f) > 0.08f)
            {
                f.lato = vista * 1.2f; f.x0 = centro.x - f.lato * 0.5f; f.z0 = centro.z - f.lato * 0.5f;
                f.pxPerM = pxPerM; f.versione = m_versione;
                Dipingi(f, grande ? 1024 : 320);
            }
            GUI.color = Color.white;
            GUI.DrawTexture(new Rect((f.x0 - centro.x) * pxPerM + rect.width / 2f, (centro.z - f.z0 - f.lato) * pxPerM + rect.height / 2f,
                f.lato * pxPerM, f.lato * pxPerM), f.tex);
        }

        /// <summary>Quella della mappa grande pesa 4 MB: quando si chiude la mappa si butta.</summary>
        public void ChiudiGrande()
        {
            if (m_grande.tex == null) return;
            UnityEngine.Object.Destroy(m_grande.tex);
            m_grande.tex = null; m_grande.px = null; m_grande.forza = null; m_grande.versione = -1;
        }

        public void Butta()
        {
            ChiudiGrande();
            if (m_piccolo.tex != null) UnityEngine.Object.Destroy(m_piccolo.tex);
            m_piccolo.tex = null; m_piccolo.versione = -1;
        }

        // ------------------------------------------------------------------ pennello

        void Dipingi(Foglio f, int n)
        {
            if (f.tex == null)
            {
                f.tex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, name = "Percorso" };
                f.px = new Color32[n * n]; f.forza = new byte[n * n];
            }
            Array.Clear(f.px, 0, f.px.Length);
            Array.Clear(f.forza, 0, f.forza.Length);

            float s = n / f.lato, larga = s / f.pxPerM;            // pixel della texture per metro, e per pixel dello schermo
            float raggio = (Mezza + Bordo + 1f) * larga;
            var origine = new Vector2(f.x0, f.z0);
            Vector2 a = (m_punti[0] - origine) * s;
            for (int i = 1; i < m_punti.Count; i++)
            {
                Vector2 b = (m_punti[i] - origine) * s;
                if ((b - a).sqrMagnitude < 0.25f && i < m_punti.Count - 1) continue;   // da lontano i punti si accavallano
                if (Ritaglia(a, b, raggio, n, out Vector2 da, out Vector2 fino))
                {
                    int pezzi = Mathf.Max(1, Mathf.CeilToInt(Vector2.Distance(da, fino) / 8f));   // corti: si guardano meno pixel
                    for (int k = 0; k < pezzi; k++)
                        Tratto(f, n, Vector2.Lerp(da, fino, k / (float)pezzi), Vector2.Lerp(da, fino, (k + 1) / (float)pezzi), raggio);
                }
                a = b;
            }
            f.tex.SetPixels32(f.px);
            f.tex.Apply(false);
        }

        /// <summary>La parte del segmento che tocca il foglio (con un margine): le strade lunghe escono di chilometri.</summary>
        static bool Ritaglia(Vector2 a, Vector2 b, float margine, int n, out Vector2 da, out Vector2 fino)
        {
            float t0 = 0f, t1 = 1f, min = -margine, max = n + margine;
            Vector2 d = b - a;
            da = a; fino = b;
            for (int asse = 0; asse < 2; asse++)
            {
                float p = asse == 0 ? a.x : a.y, v = asse == 0 ? d.x : d.y;
                if (Mathf.Abs(v) < 1e-6f) { if (p < min || p > max) return false; continue; }
                float u0 = (min - p) / v, u1 = (max - p) / v;
                t0 = Mathf.Max(t0, Mathf.Min(u0, u1)); t1 = Mathf.Min(t1, Mathf.Max(u0, u1));
            }
            if (t0 >= t1) return false;
            da = a + d * t0; fino = a + d * t1;
            return true;
        }

        static void Tratto(Foglio f, int n, Vector2 a, Vector2 b, float raggio)
        {
            Vector2 d = b - a;
            float inv = 1f / Mathf.Max(d.sqrMagnitude, 1e-6f), scala = 254f / raggio;
            int x0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.x, b.x) - raggio)), x1 = Mathf.Min(n - 1, Mathf.CeilToInt(Mathf.Max(a.x, b.x) + raggio));
            int y0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.y, b.y) - raggio)), y1 = Mathf.Min(n - 1, Mathf.CeilToInt(Mathf.Max(a.y, b.y) + raggio));
            var colori = s_colori ??= Colori();
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    float px = x + 0.5f - a.x, py = y + 0.5f - a.y;
                    float t = Mathf.Clamp01((px * d.x + py * d.y) * inv);
                    px -= d.x * t; py -= d.y * t;
                    float q = 255f - Mathf.Sqrt(px * px + py * py) * scala;   // 255 al centro della linea, 1 al bordo
                    int i = y * n + x;
                    if (q < 1f || (byte)q <= f.forza[i]) continue;            // dove due tratti si toccano vince il più vicino
                    f.forza[i] = (byte)q;
                    f.px[i] = colori[(byte)q];
                }
        }

        /// <summary>Dal centro della linea al bordo: colore pieno, contorno scuro, trasparente, con le sfumature in mezzo.</summary>
        static Color32[] Colori()
        {
            var c = new Color32[256];
            for (int i = 1; i < c.Length; i++)
            {
                float d = (255 - i) / 254f * (Mezza + Bordo + 1f);
                float dentro = Mathf.Clamp01(Mezza + 0.5f - d), alfa = Mathf.Clamp01(Mezza + Bordo + 0.5f - d) * Mathf.Lerp(0.85f, 1f, dentro);
                c[i] = new Color32((byte)Mathf.Lerp(20f, Viola.r, dentro), (byte)Mathf.Lerp(8f, Viola.g, dentro), (byte)Mathf.Lerp(30f, Viola.b, dentro), (byte)(alfa * 255f));
            }
            return c;
        }
    }
}
