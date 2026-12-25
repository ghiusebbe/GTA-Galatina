using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I fuochi d'artificio di una festa, sparati da un campo: li accende il passo "fuochiArtificio" di una missione e vanno avanti
    /// finché non li si spegne. Allora chiudono come si fa qui, col gran finale e la batteria di colpi, e l'oggetto si toglie da solo.
    /// I disegni sono in Core/Effetti.Fuochi.cs, i botti in SalentoAudio.
    /// </summary>
    public class FuochiArtificio : MonoBehaviour
    {
        const float GranFinale = 6f;            // secondi, poi la batteria di colpi
        const float Suono = 343f;               // metri al secondo: il botto arriva dopo la luce

        class Razzo
        {
            public Vector3 da, a, dove;
            public float parte, sale, raggio, scala, acc;
            public Effetti.Fuoco tipo;
            public Color c1, c2;
            public bool crepita;
        }
        struct Botto { public float quando, volume; public Vector3 da; public bool crepita; }
        class Crepita { public float da, a, raggio, scala, acc; public Vector3 centro; }

        static readonly Color Oro = new Color(1f, 0.70f, 0.28f), Rosso = new Color(1f, 0.30f, 0.20f), Verde = new Color(0.25f, 1f, 0.36f),
            Blu = new Color(0.36f, 0.50f, 1f), Bianco = new Color(1f, 0.95f, 0.86f), Viola = new Color(0.80f, 0.36f, 1f);
        static readonly Color[] Colori = { Oro, Rosso, Verde, Blu, Bianco, Viola };

        readonly List<Razzo> m_razzi = new List<Razzo>();
        readonly List<Botto> m_botti = new List<Botto>();
        readonly List<Crepita> m_crepitii = new List<Crepita>();
        Vector3 m_campo;
        float m_prossimo, m_volata;
        float m_finaleDa = -1f;                 // negativo: la festa va avanti
        bool m_batteria;
        Camera m_cam;

        /// <param name="campo">il punto a terra da cui si spara, alla quota del terreno</param>
        public static FuochiArtificio Accendi(Vector3 campo)
        {
            var f = new GameObject("FuochiArtificio").AddComponent<FuochiArtificio>();
            f.m_campo = campo;
            // si comincia con tre colpi, come alle feste vere, e poi i colori
            for (int i = 0; i < 3; i++) f.Lancia(Effetti.Fuoco.Colpo, 0.2f + i * 0.7f);
            f.m_prossimo = Time.time + 3.2f;
            f.m_volata = Time.time + 16f;
            return f;
        }

        /// <summary>Se l'oggetto sono i fuochi di una festa li fa chiudere col gran finale e dice vero; altrimenti non fa niente.</summary>
        public static bool Spegni(GameObject go)
        {
            var f = go.GetComponent<FuochiArtificio>();
            if (f == null) return false;
            if (f.m_finaleDa < 0f) { f.m_finaleDa = Time.time; f.m_prossimo = Time.time; }
            return true;
        }

        void Update()
        {
            if (Time.deltaTime <= 0f) return;       // in pausa non si spara
            float ora = Time.time;
            if (m_finaleDa < 0f) Festa(ora); else Finale(ora);

            for (int i = m_razzi.Count - 1; i >= 0; i--)
            {
                var r = m_razzi[i];
                if (ora < r.parte) continue;
                float t = (ora - r.parte) / r.sale;
                if (t < 1f)
                {
                    Vector3 p = Vector3.Lerp(r.da, r.a, 1f - (1f - t) * (1f - t));      // parte forte e arriva quasi fermo
                    if (r.tipo != Effetti.Fuoco.Colpo) Effetti.Scia(r.dove, p, r.scala, ref r.acc);
                    r.dove = p;
                    continue;
                }
                m_razzi.RemoveAt(i);
                Scoppia(r, ora);
            }

            for (int i = m_crepitii.Count - 1; i >= 0; i--)
            {
                var c = m_crepitii[i];
                if (ora > c.a) { m_crepitii.RemoveAt(i); continue; }
                if (ora >= c.da) Effetti.Crepitio(c.centro, c.raggio, c.scala, ref c.acc);
            }

            for (int i = m_botti.Count - 1; i >= 0; i--)
            {
                var b = m_botti[i];
                if (ora < b.quando) continue;
                m_botti.RemoveAt(i);
                SalentoAudio.PlayFuoco(b.da, b.volume, b.crepita);
            }
        }

        /// <summary>Un razzo ogni uno o due secondi, e ogni tanto una volata.</summary>
        void Festa(float ora)
        {
            if (ora >= m_volata)
            {
                m_volata = ora + Random.Range(18f, 28f);
                m_prossimo = ora + 3.5f;
                int n = Random.Range(5, 8);
                var tipo = Random.value < 0.5f ? Effetti.Fuoco.Peonia : Effetti.Fuoco.Doppia;
                for (int i = 0; i < n; i++) Lancia(tipo, i * 0.28f);
                return;
            }
            if (ora < m_prossimo) return;
            m_prossimo = ora + Random.Range(1.1f, 2.3f);
            float caso = Random.value;
            Lancia(caso < 0.34f ? Effetti.Fuoco.Peonia : caso < 0.58f ? Effetti.Fuoco.Doppia : caso < 0.74f ? Effetti.Fuoco.Anello
                : caso < 0.92f ? Effetti.Fuoco.Salice : Effetti.Fuoco.Colpo, 0f);
        }

        void Finale(float ora)
        {
            float t = ora - m_finaleDa;
            if (t < GranFinale)
            {
                if (ora < m_prossimo) return;
                m_prossimo = ora + Random.Range(0.16f, 0.3f);
                Lancia(Random.value < 0.4f ? Effetti.Fuoco.Salice : Random.value < 0.6f ? Effetti.Fuoco.Doppia : Effetti.Fuoco.Peonia, 0f);
            }
            else if (!m_batteria)
            {
                m_batteria = true;              // sempre più fitti, una pausa, e l'ultimo
                float q = 1.2f;
                for (int i = 0; i < 12; i++) { Lancia(Effetti.Fuoco.Colpo, q); q += Mathf.Lerp(0.34f, 0.12f, i / 11f); }
                Lancia(Effetti.Fuoco.Colpo, q + 0.8f);
            }
            else if (m_razzi.Count == 0 && m_botti.Count == 0 && m_crepitii.Count == 0)
                Destroy(gameObject);
        }

        void Lancia(Effetti.Fuoco tipo, float fra)
        {
            Vector3 da = m_campo + new Vector3(Random.Range(-18f, 18f), 0f, Random.Range(-18f, 18f));
            Vector3 a = m_campo + new Vector3(Random.Range(-75f, 75f), tipo == Effetti.Fuoco.Colpo ? Random.Range(70f, 95f) : Random.Range(62f, 125f), Random.Range(-30f, 30f));
            float scala = Avvicina(ref da, ref a);
            int c = Random.Range(0, Colori.Length), d = (c + Random.Range(1, Colori.Length)) % Colori.Length;
            m_razzi.Add(new Razzo
            {
                da = da, a = a, dove = da, scala = scala, tipo = tipo,
                parte = Time.time + fra,
                sale = Random.Range(1.3f, 1.8f),
                raggio = tipo == Effetti.Fuoco.Salice ? Random.Range(32f, 40f) : Random.Range(34f, 52f),
                c1 = tipo == Effetti.Fuoco.Salice ? Oro : Colori[c],
                c2 = Colori[d],
                crepita = (tipo == Effetti.Fuoco.Peonia || tipo == Effetti.Fuoco.Salice) && Random.value < 0.3f,
            });
        }

        void Scoppia(Razzo r, float ora)
        {
            Effetti.ScoppioInCielo(r.a, r.raggio, r.tipo, r.c1, r.c2, r.scala);
            bool colpo = r.tipo == Effetti.Fuoco.Colpo;
            SalentoAtmosphere.Bagliore(colpo ? Color.white : r.c1, colpo ? 0.16f : 0.11f);

            // il suono parte dal punto vero, non da quello avvicinato alla telecamera
            float ritardo = Orecchio(out var o) ? (r.a - o).magnitude / Mathf.Max(0.1f, r.scala) / Suono : 0f;
            m_botti.Add(new Botto { quando = ora + ritardo, da = r.a, volume = colpo ? 1f : Random.Range(0.6f, 0.8f) });
            if (!r.crepita) return;
            float quando = ora + (r.tipo == Effetti.Fuoco.Salice ? 1.8f : 1.1f);
            m_crepitii.Add(new Crepita { da = quando, a = quando + 0.8f, centro = r.a + Vector3.down * (4f * r.scala), raggio = r.raggio * 0.9f * r.scala, scala = r.scala });
            m_botti.Add(new Botto { quando = quando + ritardo, da = r.a, volume = 0.5f, crepita = true });
        }

        /// <summary>Oltre la distanza di disegno (di notte poco più di 400 m, meno con lo scirocco) non si vedrebbe niente: il razzo si
        /// porta verso la telecamera e si rimpicciolisce in proporzione, così nel cielo sta nello stesso punto e grande uguale.</summary>
        float Avvicina(ref Vector3 da, ref Vector3 a)
        {
            if (!Orecchio(out var o)) return 1f;
            float d = (a - o).magnitude, max = m_cam.farClipPlane * 0.8f;
            if (d <= max) return 1f;
            float k = max / d;
            da = o + (da - o) * k;
            a = o + (a - o) * k;
            return k;
        }

        bool Orecchio(out Vector3 p)
        {
            if (m_cam == null) m_cam = Camera.main;
            p = m_cam != null ? m_cam.transform.position : Vector3.zero;
            return m_cam != null;
        }
    }
}
