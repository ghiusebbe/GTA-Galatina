using System;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Chi corre, quanto paga e quanto si può puntare alla corsa delle Apette: apette.json.</summary>
    [Serializable]
    public class ApetteRegole
    {
        [Serializable]
        public class Pilota
        {
            public string nome, corto;
            public float quota;
            public int[] colore;
            public Color32 Tinta => new Color32((byte)colore[0], (byte)colore[1], (byte)colore[2], 255);
        }

        public int[] puntate;
        public float dura = 8.5f;
        public List<Pilota> piloti = new List<Pilota>();

        static ApetteRegole s_regole;

        public static ApetteRegole Leggi()
        {
            if (s_regole == null)
            {
                var t = Resources.Load<TextAsset>("Salento/apette");
                s_regole = t != null ? JsonUtility.FromJson<ApetteRegole>(t.text) : new ApetteRegole();
            }
            return s_regole;
        }

        /// <summary>Chi vince: più è bassa la quota, più è facile.</summary>
        public int Estrai()
        {
            float somma = 0f;
            foreach (var p in piloti) somma += 1f / p.quota;
            float caso = UnityEngine.Random.value * somma;
            for (int i = 0; i < piloti.Count; i++) if ((caso -= 1f / piloti[i].quota) < 0f) return i;
            return piloti.Count - 1;
        }

        public int Paga(int puntata, int pilota) => Mathf.RoundToInt(puntata * piloti[pilota].quota);
    }

    /// <summary>
    /// Una corsa delle Apette. Chi vince si sa da prima; qui si decide come: si parte in fila, ci si supera, e gli ultimi metri mettono
    /// ognuno al suo posto. La disegna <see cref="DirettaApette"/>.
    /// </summary>
    public sealed class CorsaApette
    {
        public const int Quanti = 4;
        public const float Lunga = 96f, Semaforo = 2f;       // metri; secondi di semaforo prima del via
        const float Slancio = 1.2f, Frenata = 0.55f, Coda = 2.2f;

        /// <summary>Dov'è il muso di ognuno, in metri dalla partenza; chi è primo, secondo...</summary>
        public readonly float[] metri = new float[Quanti];
        public readonly int[] ordine = new int[Quanti];
        readonly float[] m_dietro = new float[Quanti];
        readonly Vector3[] m_lenta = new Vector3[Quanti], m_svelta = new Vector3[Quanti];     // le onde dei sorpassi: ampiezza, velocità, fase
        float m_dura = 8.5f;

        /// <summary>Secondi dal via; sotto zero c'è il semaforo.</summary>
        public float Ora { get; private set; } = -Semaforo;
        public int Vince { get; private set; } = -1;
        public bool Corre { get; private set; }
        /// <summary>Il primo ha tagliato il traguardo.</summary>
        public bool Arrivata => Vince >= 0 && Ora >= m_dura;
        public float DallArrivo => Ora - m_dura;
        /// <summary>Quante luci del semaforo sono accese: 0 da fermi, poi 1, 2 e 3 rosse, 4 = verde, via.</summary>
        public int Luci => Vince < 0 ? 0 : Ora >= 0f ? 4 : Mathf.Clamp(1 + Mathf.FloorToInt((Ora / Semaforo + 1f) * 3f), 1, 3);

        /// <summary>Tutti fermi alla partenza.</summary>
        public void Schiera()
        {
            Corre = false;
            Vince = -1;
            Ora = -Semaforo;
            for (int i = 0; i < Quanti; i++) { metri[i] = 0f; ordine[i] = i; }
        }

        public void Parte(int vince, float dura)
        {
            Schiera();
            Vince = vince;
            m_dura = dura;
            Corre = true;
            // gli altri tre in un ordine a caso, ognuno un po' più indietro
            float dietro = 0f;
            int primo = UnityEngine.Random.Range(0, 3), verso = UnityEngine.Random.Range(1, 3);
            m_dietro[vince] = 0f;
            for (int k = 0; k < 3; k++)
            {
                int i = (vince + 1 + (primo + k * verso) % 3) % Quanti;
                dietro += k == 0 ? UnityEngine.Random.Range(0.35f, 1.6f) : UnityEngine.Random.Range(0.6f, 1.7f);
                m_dietro[i] = dietro;
            }
            for (int i = 0; i < Quanti; i++)
            {
                m_lenta[i] = new Vector3(UnityEngine.Random.Range(0.8f, 1.5f), UnityEngine.Random.Range(0.7f, 1.3f), UnityEngine.Random.Range(0f, 6.28f));
                m_svelta[i] = new Vector3(UnityEngine.Random.Range(0.1f, 0.35f), UnityEngine.Random.Range(1.6f, 2.4f), UnityEngine.Random.Range(0f, 6.28f));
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
                metri[i] = Mathf.Max(0f, base_ + onda * (a.x * Mathf.Sin(a.y * t + a.z) + b.x * Mathf.Sin(b.y * t + b.z)) - posto * m_dietro[i]);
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

    /// <summary>I suoni della corsa: i motori, più acuti quanto più si corre, i bip del semaforo e la gente al traguardo.</summary>
    public sealed class VoceApette
    {
        readonly AudioSource m_motori, m_colpi;
        int m_luci;
        float m_testa;
        bool m_arrivata;

        /// <param name="nello">Quanto viene dal posto in cui sta (0 = dappertutto uguale).</param>
        public VoceApette(GameObject dove, float nello)
        {
            m_motori = Sorgente(dove, nello);
            m_colpi = Sorgente(dove, nello);
            m_motori.clip = SalentoAudio.GetClip("motori");
            m_motori.loop = true;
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
        public void Segui(CorsaApette c, float dt)
        {
            if (!c.Corre) { Ferma(); return; }
            if (c.Luci != m_luci)
            {
                m_luci = c.Luci;
                Suona(m_luci == 4 ? "via" : "semaforo", 0.6f);
            }
            if (c.Arrivata != m_arrivata)
            {
                m_arrivata = c.Arrivata;
                if (m_arrivata) Suona(SuoniCalcio.Boato, 0.45f);
            }
            float testa = c.metri[c.ordine[0]], corre = dt > 0f ? (testa - m_testa) / dt / 12f : 0f;
            m_testa = testa;
            // da fermi danno gas a vuoto; poi il motore canta con la velocità, e al rallentatore scende
            float nota = c.Ora < 0f ? 0.62f + 0.3f * Mathf.Abs(Mathf.Sin(c.Ora * 4.6f)) : 0.6f + 0.55f * Mathf.Clamp01(corre);
            m_motori.pitch = Mathf.Lerp(m_motori.pitch, nota, dt * 7f);
            m_motori.volume = SalentoAudio.SfxVolume * 0.4f * Mathf.Clamp01(1.6f - c.DallArrivo);
            if (!m_motori.isPlaying && m_motori.clip != null) { m_motori.pitch = 0.6f; m_motori.Play(); }
        }

        public void Ferma()
        {
            if (m_motori.isPlaying) m_motori.Stop();
            m_luci = 0;
            m_testa = 0f;
            m_arrivata = false;
        }
    }
}
