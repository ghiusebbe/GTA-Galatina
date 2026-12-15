using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Video;

namespace Salento.Missions
{
    /// <summary>
    /// La regia dei filmati di calcio sul televisore della sala: monta spezzoni veri a bassa risoluzione
    /// (Resources/Salento/Video/Calcio, tagliati da Tools/video_calcio.py) seguendo la partita virtuale in evidenza.
    /// Niente partite registrate: ogni inquadratura è scelta a caso, ma con gli stessi criteri dei virtualini
    /// (SalaBet.InRegia): chi ha più gol attesi attacca più spesso, le partite da tanti gol hanno più tiri, parate e
    /// angoli, chi perde nel finale spinge di più, e lo spezzone di un gol parte in modo che la palla entri proprio
    /// quando il punteggio cambia; dopo il gol l'esultanza.
    /// Il nome del file dice cos'è: tipo_qualcosa[_dx|_sx][_mNN].mp4
    ///   tipo: azione, tiro, parata, angolo, fallo, gol, esultanza, pubblico
    ///   dx / sx: chi attacca va verso destra / sinistra (l'immagine si specchia per far attaccare la squadra giusta:
    ///   la squadra di casa attacca verso destra)
    ///   mNN: per i gol, il momento in cui la palla entra, in decimi di secondo (m55 = 5,5 s)
    /// Senza filmati il televisore resta quello disegnato a pixel.
    /// </summary>
    public class RegiaCalcio
    {
        const string Cartella = "Salento/Video/Calcio";
        const int W = 320, H = 180;

        class Spezzone
        {
            public VideoClip clip;
            public string tipo;
            public int verso;        // 1 attacca a destra, -1 a sinistra, 0 non si sa
            public float momento;    // per i gol: quando entra la palla
            public float durata;
        }

        readonly Dictionary<string, List<Spezzone>> m_tipi = new Dictionary<string, List<Spezzone>>();
        readonly List<Spezzone> m_recenti = new List<Spezzone>();
        readonly VideoPlayer[] m_lettori = new VideoPlayer[2];
        readonly RenderTexture[] m_rt = new RenderTexture[2];
        readonly int m_quanti;

        int m_attivo = -1, m_prossimo = -1;
        long m_frameAlVia;
        float m_fine;            // quando finisce l'inquadratura in onda (Time.time)
        float m_durataProssima, m_daProssimo, m_avviatoAlle;
        bool m_avviato;
        bool m_specchio, m_specchioProssimo, m_dopoGol;
        int m_chiave = int.MinValue, m_golContati;

        public bool HaVideo => m_quanti > 0;
        public Texture Immagine => m_attivo >= 0 ? m_rt[m_attivo] : null;
        public bool Specchio => m_attivo >= 0 && m_specchio;

        public RegiaCalcio(Transform padre)
        {
            foreach (var clip in Resources.LoadAll<VideoClip>(Cartella))
            {
                var parti = clip.name.ToLowerInvariant().Split('_');
                var s = new Spezzone { clip = clip, tipo = parti[0], durata = (float)clip.length };
                for (int i = 1; i < parti.Length; i++)
                {
                    if (parti[i] == "dx") s.verso = 1;
                    else if (parti[i] == "sx") s.verso = -1;
                    else if (parti[i].Length > 1 && parti[i][0] == 'm' && int.TryParse(parti[i].Substring(1), out int d)) s.momento = d * 0.1f;
                }
                if (s.momento <= 0f) s.momento = Mathf.Min(s.durata * 0.6f, 5f);
                if (s.durata < 1f) continue;
                if (!m_tipi.TryGetValue(s.tipo, out var lista)) m_tipi[s.tipo] = lista = new List<Spezzone>();
                lista.Add(s);
                m_quanti++;
            }
            if (m_quanti == 0) return;

            var go = new GameObject("Regia calcio");
            go.transform.SetParent(padre, false);
            for (int i = 0; i < 2; i++)
            {
                m_rt[i] = new RenderTexture(W, H, 0, RenderTextureFormat.ARGB32) { name = "tv_video_" + i, filterMode = FilterMode.Bilinear };
                var v = go.AddComponent<VideoPlayer>();
                v.playOnAwake = false;
                v.isLooping = true;
                v.skipOnDrop = true;
                v.waitForFirstFrame = true;
                v.audioOutputMode = VideoAudioOutputMode.None;
                v.renderMode = VideoRenderMode.RenderTexture;
                v.targetTexture = m_rt[i];
                v.aspectRatio = VideoAspectRatio.FitOutside;
                m_lettori[i] = v;
            }
        }

        /// <summary>Da chiamare spesso (il televisore lo fa 10 volte al secondo). Vero se in onda c'è un filmato.</summary>
        public bool Aggiorna()
        {
            if (m_quanti == 0) return false;
            var m = SalaBet.InRegia();
            float ora = Time.time;
            if (m.chiave != m_chiave)
            {
                // cambia partita o fase: si stacca subito
                m_chiave = m.chiave;
                m_golContati = m.golCasa + m.golOspite;
                m_dopoGol = false;
                m_fine = 0f;
                if (m_prossimo >= 0) { m_lettori[m_prossimo].Stop(); m_prossimo = -1; }
            }
            if (m.golCasa + m.golOspite > m_golContati) { m_golContati = m.golCasa + m.golOspite; m_dopoGol = true; }

            // la prossima inquadratura si prepara un attimo prima, nel lettore che non è in onda
            if (m_prossimo < 0 && ora >= m_fine - 0.5f)
            {
                if (!Scegli(m, Mathf.Max(0f, m_fine - ora), out var s, out float da, out float dura, out bool specchio))
                {
                    if (ora >= m_fine) Spegni();
                    return m_attivo >= 0;
                }
                m_prossimo = m_attivo == 0 ? 1 : 0;
                var v = m_lettori[m_prossimo];
                v.clip = s.clip;
                v.Prepare();
                m_daProssimo = da;
                m_avviato = false;
                m_durataProssima = dura;
                m_specchioProssimo = specchio;
                Usato(s);
            }
            // si manda in onda quando tocca e quando il lettore ha davvero il fotogramma giusto
            if (m_prossimo >= 0 && ora >= m_fine)
            {
                var v = m_lettori[m_prossimo];
                if (!m_avviato && v.isPrepared)
                {
                    v.time = m_daProssimo;
                    v.Play();
                    m_avviato = true;
                    m_frameAlVia = v.frame;
                    m_avviatoAlle = ora;
                }
                if (m_avviato && (v.frame != m_frameAlVia || ora >= m_avviatoAlle + 0.4f))
                {
                    if (m_attivo >= 0 && m_attivo != m_prossimo) m_lettori[m_attivo].Pause();
                    m_attivo = m_prossimo;
                    m_prossimo = -1;
                    m_specchio = m_specchioProssimo;
                    m_fine = ora + m_durataProssima;
                }
            }
            return m_attivo >= 0;
        }

        /// <summary>Il giocatore è uscito dalla sala: i lettori si fermano.</summary>
        public void Ferma()
        {
            Spegni();
            m_chiave = int.MinValue;
        }

        void Spegni()
        {
            foreach (var v in m_lettori) if (v != null) v.Stop();
            m_attivo = m_prossimo = -1;
            m_fine = 0f;
        }

        // ------------------------------------------------------------------ le scelte della regia

        /// <summary>L'inquadratura dopo: tipo, punto di partenza, durata e verso, secondo la partita.</summary>
        bool Scegli(SalaBet.Momento m, float fra, out Spezzone s, out float da, out float dura, out bool specchio)
        {
            s = null; da = 0f; dura = 0f; specchio = false;
            float ora = m.ora + fra;   // quando andrà in onda, in secondi dal fischio d'inizio

            if (m.fase != SalaBet.Fase.Diretta)
            {
                // prima del fischio e a fine partita: pubblico, esultanze; altrimenti il campo disegnato
                s = Pesca(m.fase == SalaBet.Fase.Risultati ? "esultanza" : "pubblico") ?? Pesca("pubblico");
                if (s == null) return false;
                dura = Mathf.Min(s.durata, Random.Range(3f, 6f));
                da = Random.Range(0f, s.durata - dura);
                specchio = s.verso != 0 && Random.value < 0.5f;
                return true;
            }

            float aGol = m.prossimoGol >= 0f ? m.prossimoGol - fra : -1f;
            if (m_dopoGol)
            {
                m_dopoGol = false;
                s = Pesca("esultanza");
                if (s != null && (aGol < 0f || aGol > 4f))
                {
                    dura = Mathf.Min(s.durata, Random.Range(2.5f, 4f));
                    da = Random.Range(0f, s.durata - dura);
                    specchio = s.verso != 0 && Random.value < 0.5f;
                    return true;
                }
            }

            // un gol in arrivo: si parte in modo che la palla entri quando cambia il punteggio
            var gol = Elenco("gol") ?? Elenco("tiro");
            if (aGol >= 0f && gol != null)
            {
                float momentoTipico = 5f;
                if (aGol <= momentoTipico + 1.5f)
                {
                    s = Pesca(gol[0].tipo, aGol);
                    da = Mathf.Max(0f, s.momento - aGol);
                    dura = Mathf.Max(1.5f, Mathf.Min(s.durata - da, s.momento - da + 2.5f));
                    specchio = Specchia(s, m.golDiCasa);
                    return true;
                }
            }

            // il resto della partita: azioni, e più tiri, parate e angoli se la partita è da gol
            float intensita = Mathf.Clamp((m.attesiCasa + m.attesiOspite) / 2.6f, 0.5f, 1.8f);
            string tipo = Tira(intensita);
            s = Pesca(tipo) ?? Pesca("azione") ?? Pesca("tiro") ?? Pesca("parata") ?? Pesca("angolo") ?? Pesca("pubblico") ?? Pesca("esultanza");
            if (s == null) return false;
            dura = Random.Range(3f, 6f);
            if (aGol >= 0f) dura = Mathf.Min(dura, aGol - 5f);   // si lascia il posto allo spezzone del gol
            dura = Mathf.Clamp(Mathf.Min(dura, s.durata), 1.2f, s.durata);
            if (m.durata - ora < dura + 1f) dura = Mathf.Max(1.2f, Mathf.Min(s.durata, m.durata - ora + 1f));
            da = Random.Range(0f, s.durata - dura);

            // chi attacca: chi ha più gol attesi, e nel finale chi sta perdendo
            float casa = m.attesiCasa / Mathf.Max(0.01f, m.attesiCasa + m.attesiOspite);
            if (ora > m.durata * 0.6f && m.golCasa != m.golOspite) casa += m.golCasa < m.golOspite ? 0.2f : -0.2f;
            specchio = Specchia(s, Random.value < Mathf.Clamp(casa, 0.15f, 0.85f));
            return true;
        }

        string Tira(float intensita)
        {
            float azione = 1f, tiro = 0.45f * intensita, parata = 0.3f * intensita, angolo = 0.25f * intensita, fallo = 0.15f, pubblico = 0.06f;
            float r = Random.value * (azione + tiro + parata + angolo + fallo + pubblico);
            if ((r -= azione) < 0f) return "azione";
            if ((r -= tiro) < 0f) return "tiro";
            if ((r -= parata) < 0f) return "parata";
            if ((r -= angolo) < 0f) return "angolo";
            if ((r -= fallo) < 0f) return "fallo";
            return "pubblico";
        }

        /// <summary>La squadra di casa attacca verso destra: se lo spezzone va dall'altra parte, si specchia.</summary>
        static bool Specchia(Spezzone s, bool attaccaCasa)
        {
            if (s.verso == 0) return Random.value < 0.25f;
            return (s.verso > 0) != attaccaCasa;
        }

        List<Spezzone> Elenco(string tipo) => m_tipi.TryGetValue(tipo, out var l) && l.Count > 0 ? l : null;

        /// <summary>Uno spezzone a caso del tipo, evitando gli ultimi visti; per i gol, se si può, uno che arrivi in tempo.</summary>
        Spezzone Pesca(string tipo, float entroGol = -1f)
        {
            var l = Elenco(tipo);
            if (l == null) return null;
            Spezzone scelto = null;
            int visti = 0;
            for (int i = 0; i < l.Count; i++)
            {
                var s = l[i];
                if (m_recenti.Contains(s) && l.Count > 1) continue;
                if (entroGol >= 0f && s.momento > entroGol + 3f && l.Count > 1) continue;
                visti++;
                if (Random.Range(0, visti) == 0) scelto = s;   // scelta a caso fra quelli buoni
            }
            return scelto ?? l[Random.Range(0, l.Count)];
        }

        void Usato(Spezzone s)
        {
            m_recenti.Remove(s);
            m_recenti.Add(s);
            if (m_recenti.Count > 4) m_recenti.RemoveAt(0);
        }
    }
}
