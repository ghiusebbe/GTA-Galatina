using System;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Chi corre, quanto paga e quanto si può puntare alla corsa dei cavalli: cavalli.json.</summary>
    [Serializable]
    public class CavalliRegole
    {
        [Serializable]
        public class Cavallo
        {
            public string nome;
            public float quota;
            public int[] colore;
            public Color32 Tinta => new Color32((byte)colore[0], (byte)colore[1], (byte)colore[2], 255);
            /// <summary>La quota come si scrive: x2,6.</summary>
            public string Volte => "x" + quota.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',');
        }

        public int[] puntate;
        public float dura = 10f;
        public List<Cavallo> cavalli = new List<Cavallo>();

        static CavalliRegole s_regole;

        public static CavalliRegole Leggi()
        {
            if (s_regole == null)
            {
                var t = Resources.Load<TextAsset>("Salento/cavalli");
                s_regole = t != null ? JsonUtility.FromJson<CavalliRegole>(t.text) : new CavalliRegole();
            }
            return s_regole;
        }

        /// <summary>Chi vince: più è bassa la quota, più è facile.</summary>
        public int Estrai()
        {
            float somma = 0f;
            foreach (var p in cavalli) somma += 1f / p.quota;
            float caso = UnityEngine.Random.value * somma;
            for (int i = 0; i < cavalli.Count; i++) if ((caso -= 1f / cavalli[i].quota) < 0f) return i;
            return cavalli.Count - 1;
        }

        public int Paga(int puntata, int cavallo) => Mathf.RoundToInt(puntata * cavalli[cavallo].quota);
    }

    /// <summary>
    /// Una corsa dei cavalli. Chi vince si sa da prima; qui si decide come: si esce dalle gabbie, ci si supera, e gli ultimi metri mettono
    /// ognuno al suo posto. La disegna <see cref="DirettaCavalli"/>.
    /// </summary>
    public sealed class CorsaCavalli
    {
        public const int Quanti = 6;
        public const float Lunga = 160f, Gabbie = 2f;       // metri; secondi fermi nelle gabbie prima del via
        const float Slancio = 1.6f, Frenata = 0.75f, Coda = 2.6f;

        /// <summary>Dov'è il muso di ognuno, in metri dalla partenza; chi è primo, secondo...</summary>
        public readonly float[] metri = new float[Quanti];
        /// <summary>Metri al secondo di ognuno.</summary>
        public readonly float[] corre = new float[Quanti];
        public readonly int[] ordine = new int[Quanti];
        readonly float[] m_dietro = new float[Quanti];
        readonly int[] m_fila = new int[Quanti];
        readonly Vector3[] m_lenta = new Vector3[Quanti], m_svelta = new Vector3[Quanti];     // le onde dei sorpassi: ampiezza, velocità, fase
        float m_dura = 10f;

        /// <summary>Secondi dal via; sotto zero sono ancora nelle gabbie.</summary>
        public float Ora { get; private set; } = -Gabbie;
        public int Vince { get; private set; } = -1;
        public bool Corre { get; private set; }
        /// <summary>Il primo ha tagliato il traguardo.</summary>
        public bool Arrivata => Vince >= 0 && Ora >= m_dura;
        public float DallArrivo => Ora - m_dura;
        /// <summary>Tutti fermi alla partenza.</summary>
        public void Schiera()
        {
            Corre = false;
            Vince = -1;
            Ora = -Gabbie;
            for (int i = 0; i < Quanti; i++) { metri[i] = corre[i] = 0f; ordine[i] = i; }
        }

        public void Parte(int vince, float dura)
        {
            Schiera();
            Vince = vince;
            m_dura = dura;
            Corre = true;
            // gli altri in un ordine a caso, ognuno un po' più indietro
            for (int i = 0; i < Quanti; i++) m_fila[i] = i;
            (m_fila[0], m_fila[vince]) = (vince, 0);
            float dietro = 0f;
            m_dietro[vince] = 0f;
            for (int k = 1; k < Quanti; k++)
            {
                int a = UnityEngine.Random.Range(k, Quanti);
                (m_fila[k], m_fila[a]) = (m_fila[a], m_fila[k]);
                dietro += k == 1 ? UnityEngine.Random.Range(0.35f, 1.4f) : UnityEngine.Random.Range(0.5f, 1.6f);
                m_dietro[m_fila[k]] = dietro;
            }
            for (int i = 0; i < Quanti; i++)
            {
                m_lenta[i] = new Vector3(UnityEngine.Random.Range(1.1f, 2.6f), UnityEngine.Random.Range(0.6f, 1.15f), UnityEngine.Random.Range(0f, 6.28f));
                m_svelta[i] = new Vector3(UnityEngine.Random.Range(0.1f, 0.4f), UnityEngine.Random.Range(1.6f, 2.4f), UnityEngine.Random.Range(0f, 6.28f));
            }
        }

        /// <summary>Falso quando è finita: tutti oltre il traguardo e fermi.</summary>
        public bool Avanza(float dt)
        {
            if (!Corre) return false;
            float manca = m_dura - Ora;
            Ora += dt * (manca > 0f && manca < 0.4f ? 0.35f : 1f);      // gli ultimi metri al rallentatore
            float t = Mathf.Max(0f, Ora), q = t / m_dura, base_ = Strada(t);
            float onda = Mathf.SmoothStep(0f, 1f, t / 1.5f) * (1f - Mathf.SmoothStep(0f, 1f, (q - 0.72f) / 0.28f)), posto = Mathf.SmoothStep(0f, 1f, (q - 0.6f) / 0.4f);
            for (int i = 0; i < Quanti; i++)
            {
                Vector3 a = m_lenta[i], b = m_svelta[i];
                float prima = metri[i];
                metri[i] = Mathf.Max(0f, base_ + onda * (a.x * Mathf.Sin(a.y * t + a.z) + b.x * Mathf.Sin(b.y * t + b.z)) - posto * m_dietro[i]);
                if (dt > 0f) corre[i] = (metri[i] - prima) / dt;
            }
            for (int i = 1; i < Quanti; i++)
                for (int k = i; k > 0 && metri[ordine[k]] > metri[ordine[k - 1]]; k--) (ordine[k], ordine[k - 1]) = (ordine[k - 1], ordine[k]);
            if (Ora > m_dura + Coda) Corre = false;
            return Corre;
        }

        /// <summary>I metri fatti dal vincitore: prende velocità, corre, e passato il traguardo frena.</summary>
        float Strada(float t)
        {
            float v = Lunga / (m_dura - Slancio * 0.5f);
            if (t < Slancio) return v * t * t / (2f * Slancio);
            if (t < m_dura) return v * (t - Slancio * 0.5f);
            return Lunga + v * Frenata * (1f - Mathf.Exp((m_dura - t) / Frenata));
        }
    }

    /// <summary>I suoni della corsa: la campana del via, gli zoccoli, più fitti quanto più si corre, e la gente al traguardo.</summary>
    public sealed class VoceCavalli
    {
        readonly AudioSource m_zoccoli, m_colpi;
        bool m_partiti, m_arrivata;

        /// <param name="nello">Quanto viene dal posto in cui sta (0 = dappertutto uguale).</param>
        public VoceCavalli(GameObject dove, float nello)
        {
            m_zoccoli = Sorgente(dove, nello);
            m_colpi = Sorgente(dove, nello);
            m_zoccoli.clip = SalentoAudio.GetClip("galoppo");
            m_zoccoli.loop = true;
            _ = SuoniCalcio.Boato;                  // si fa adesso, non al traguardo
        }

        static AudioSource Sorgente(GameObject dove, float nello)
        {
            var a = dove.AddComponent<AudioSource>();
            a.playOnAwake = false;
            a.spatialBlend = nello;
            a.minDistance = 1.5f;
            a.maxDistance = 9f;
            a.rolloffMode = AudioRolloffMode.Linear;
            return a;
        }

        public void Suona(string id, float volume) => Suona(SalentoAudio.GetClip(id), volume);

        void Suona(AudioClip clip, float volume) { if (clip != null) m_colpi.PlayOneShot(clip, volume * SalentoAudio.SfxVolume); }

        /// <summary>A ogni passo della corsa, dopo Avanza.</summary>
        public void Segui(CorsaCavalli c, float dt)
        {
            if (!c.Corre) { Ferma(); return; }
            if (c.Ora >= 0f != m_partiti)
            {
                m_partiti = c.Ora >= 0f;
                if (m_partiti) Suona("campana", 0.6f);
            }
            if (c.Arrivata != m_arrivata)
            {
                m_arrivata = c.Arrivata;
                if (m_arrivata) Suona(SuoniCalcio.Boato, 0.45f);
            }
            // al rallentatore dell'arrivo scendono anche loro
            float passo = Mathf.Clamp01(c.corre[c.ordine[0]] / 16f);
            m_zoccoli.pitch = Mathf.Lerp(m_zoccoli.pitch, 0.55f + 0.5f * passo, dt * 7f);
            m_zoccoli.volume = SalentoAudio.SfxVolume * 0.6f * Mathf.Clamp01(passo * 3f);
            if (!m_zoccoli.isPlaying && m_zoccoli.clip != null) { m_zoccoli.pitch = 0.55f; m_zoccoli.Play(); }
        }

        public void Ferma()
        {
            if (m_zoccoli.isPlaying) m_zoccoli.Stop();
            m_partiti = false;
            m_arrivata = false;
        }
    }
}
