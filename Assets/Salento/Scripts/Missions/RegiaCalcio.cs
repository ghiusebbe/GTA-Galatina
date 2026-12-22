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
        long m_frameCercato;
        VideoPlayer m_cercato;   // il lettore che ha appena finito di saltare al punto giusto
        float m_fine;            // quando finisce l'inquadratura in onda (Time.time)
        float m_durataProssima, m_daProssimo, m_avviatoAlle;
        bool m_avviato;
        bool m_specchio, m_specchioProssimo, m_dopoGol;
        int m_chiave = int.MinValue, m_golContati;
        string m_tipoProssimo;
        float m_momentoProssimo, m_oohAlle = -1f;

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
                // senza mNN: i gol a metà, le occasioni (tagliate fino a poco dopo il tiro) verso la fine
                if (s.momento <= 0f) s.momento = s.tipo == "gol" ? Mathf.Min(s.durata * 0.6f, 5f) : Mathf.Max(1f, s.durata - 2.5f);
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
                v.isLooping = false;   // gli spezzoni non superano mai il filmato: in fondo resta fermo, non riparte dall'inizio
                v.skipOnDrop = true;
                v.waitForFirstFrame = true;
                v.audioOutputMode = VideoAudioOutputMode.None;
                v.renderMode = VideoRenderMode.RenderTexture;
                v.targetTexture = m_rt[i];
                v.aspectRatio = VideoAspectRatio.FitOutside;
                v.seekCompleted += x => { m_cercato = x; m_frameCercato = x.frame; };
                m_lettori[i] = v;
            }
            m_folla = go.AddComponent<AudioSource>();
            m_effetti = go.AddComponent<AudioSource>();
            foreach (var a in new[] { m_folla, m_effetti }) { a.playOnAwake = false; a.spatialBlend = 0f; }
            m_folla.loop = true;
            m_folla.volume = 0f;
            SuoniCalcio.Prepara();   // si fanno entrando nella sala, non a metà partita
        }

        // ------------------------------------------------------------------ il sonoro: folla, fischi, boato del gol

        readonly AudioSource m_folla, m_effetti;
        SalaBet.Fase m_faseSentita = SalaBet.Fase.Scommesse;
        int m_chiaveSentita = int.MinValue, m_golSentiti;
        float m_oraSentita, m_sfogo, m_ultimoSuono;

        /// <summary>
        /// La folla del campo sotto le immagini (forte con la diretta a tutto schermo, piano se il televisore è solo nella
        /// sala), i fischi dell'arbitro a inizio, metà e fine partita, l'"ohhh" sui tiri e il boato ai gol.
        /// I suoni sono fatti dal gioco (SuoniCalcio), come gli altri di SalentoAudio: niente file.
        /// </summary>
        void Suona(SalaBet.Momento m)
        {
            float ora = Time.time, dt = Mathf.Clamp(ora - m_ultimoSuono, 0f, 0.5f);
            m_ultimoSuono = ora;
            bool vivo = m.fase == SalaBet.Fase.Diretta || m.fase == SalaBet.Fase.Risultati && m.ora < m.durata + 10f;
            float vol = Core.SalentoAudio.SfxVolume * (SalaBet.InDiretta ? 1f : 0.35f);
            m_effetti.volume = vol;
            if (vivo && !m_folla.isPlaying) { m_folla.clip = SuoniCalcio.Folla; m_folla.Play(); }

            if (m.chiave != m_chiaveSentita)
            {
                // un'altra partita o un'altra fase: fischi solo se la fase è andata avanti davvero
                if (m_chiaveSentita != int.MinValue && m.fase != m_faseSentita)
                {
                    if (m.fase == SalaBet.Fase.Diretta && m.ora < 3f) m_effetti.PlayOneShot(SuoniCalcio.FischioInizio);
                    else if (m.fase == SalaBet.Fase.Risultati && m.ora < m.durata + 3f) { m_effetti.PlayOneShot(SuoniCalcio.FischioFine); m_effetti.PlayOneShot(SuoniCalcio.Boato, 0.5f); m_sfogo = 0.7f; }
                }
                m_chiaveSentita = m.chiave;
                m_faseSentita = m.fase;
                m_golSentiti = m.golCasa + m.golOspite;
                m_oraSentita = m.ora;
            }
            if (m.fase == SalaBet.Fase.Diretta)
            {
                if (m_oraSentita < m.durata * 0.5f && m.ora >= m.durata * 0.5f) m_effetti.PlayOneShot(SuoniCalcio.FischioMeta);
                if (m.golCasa + m.golOspite > m_golSentiti) { m_effetti.PlayOneShot(SuoniCalcio.Boato); m_sfogo = 1f; }
                if (m_oohAlle > 0f && ora >= m_oohAlle) { m_oohAlle = -1f; m_effetti.PlayOneShot(SuoniCalcio.Ooh, 0.8f); m_sfogo = Mathf.Max(m_sfogo, 0.5f); }
                if (m.prossimoGol >= 0f && m.prossimoGol < 3f) m_sfogo = Mathf.Max(m_sfogo, 0.45f * (1f - m.prossimoGol / 3f));
            }
            m_golSentiti = m.golCasa + m.golOspite;
            m_oraSentita = m.ora;

            m_sfogo = Mathf.MoveTowards(m_sfogo, 0f, dt * 0.15f);
            float voluto = vivo ? vol * (0.45f + 0.55f * m_sfogo) : 0f;
            m_folla.volume = Mathf.MoveTowards(m_folla.volume, voluto, dt * 0.8f);
            if (!vivo && m_folla.volume <= 0f && m_folla.isPlaying) m_folla.Stop();
        }

        /// <summary>Da chiamare spesso (il televisore lo fa 10 volte al secondo). Vero se in onda c'è un filmato.</summary>
        public bool Aggiorna()
        {
            if (m_quanti == 0) return false;
            var m = SalaBet.InRegia();
            Suona(m);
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
            // si manda in onda quando tocca e quando il lettore ha davvero il fotogramma giusto: due fotogrammi dopo il salto,
            // perché la sua immagine tiene ancora per un attimo l'ultima inquadratura che aveva mostrato
            if (m_prossimo >= 0 && ora >= m_fine)
            {
                var v = m_lettori[m_prossimo];
                if (!m_avviato && v.isPrepared)
                {
                    // dall'inizio non serve saltare; altrimenti si aspetta che il salto sia finito, se no per un
                    // attimo si vede l'inizio dello spezzone
                    if (m_daProssimo < 0.05f) { m_cercato = v; m_frameCercato = v.frame; }
                    else { m_cercato = null; v.time = m_daProssimo; }
                    v.Play();
                    m_avviato = true;
                    m_avviatoAlle = ora;
                }
                if (m_avviato && ((m_cercato == v && v.frame >= m_frameCercato + 2) || ora >= m_avviatoAlle + 1.2f))
                {
                    if (m_attivo >= 0 && m_attivo != m_prossimo) m_lettori[m_attivo].Pause();
                    m_attivo = m_prossimo;
                    m_prossimo = -1;
                    m_specchio = m_specchioProssimo;
                    m_fine = ora + m_durataProssima;
                    m_oohAlle = m_tipoProssimo == "tiro" || m_tipoProssimo == "parata" || m_tipoProssimo == "angolo" ? ora + m_momentoProssimo : -1f;
                }
            }
            return m_attivo >= 0;
        }

        /// <summary>Il giocatore è uscito dalla sala: i lettori si fermano.</summary>
        public void Ferma()
        {
            Spegni();
            if (m_folla != null) { m_folla.Stop(); m_folla.volume = 0f; m_effetti.Stop(); }
            m_chiaveSentita = int.MinValue;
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

            m_tipoProssimo = null;
            if (m.fase == SalaBet.Fase.Scommesse) return false;   // mentre si scommette niente filmati: fondo neutro
            if (m.fase != SalaBet.Fase.Diretta)
            {
                // a fine partita: esultanze e pubblico
                s = Pesca("esultanza") ?? Pesca("pubblico");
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
            float spazio = Mathf.Min(aGol >= 0f ? aGol - 5f : 99f, m.durata - ora + 1f);   // fino allo spezzone del gol o al fischio
            s = Pesca(tipo);
            // tiri, parate, angoli e falli si vedono interi, dall'inizio alla fine: se non c'è il tempo, un'azione
            if (s != null && tipo != "azione" && tipo != "pubblico" && s.durata > spazio) s = null;
            s = s ?? Pesca("azione") ?? Pesca("tiro") ?? Pesca("parata") ?? Pesca("angolo") ?? Pesca("pubblico") ?? Pesca("esultanza");
            if (s == null) return false;
            if (s.tipo == "azione" || s.tipo == "pubblico" || s.tipo == "esultanza")
            {
                dura = Mathf.Clamp(Mathf.Min(Random.Range(6f, 10f), spazio, s.durata), Mathf.Min(1.2f, s.durata), s.durata);
                da = Random.Range(0f, s.durata - dura);
            }
            else
            {
                da = 0f;
                dura = Mathf.Max(1.2f, Mathf.Min(s.durata, spazio));
            }
            m_tipoProssimo = s.tipo;
            m_momentoProssimo = s.momento - da;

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

    /// <summary>
    /// I suoni della partita, fatti al volo la prima volta che servono (come quelli di SalentoAudio): la folla in loop
    /// è rumore filtrato più tante "voci" a sillabe su vocali diverse; il boato e l'"ohhh" sono le stesse voci tenute;
    /// il fischietto è un fischio a pallina, una nota alta che trilla.
    /// </summary>
    static class SuoniCalcio
    {
        const int Hz = 22050;
        static AudioClip s_folla, s_boato, s_ooh, s_inizio, s_meta, s_fine;
        static readonly System.Random s_caso = new System.Random(7);

        public static AudioClip Folla => s_folla != null ? s_folla : (s_folla = Crea("folla", Morbido(FaiFolla())));
        public static AudioClip Boato => s_boato != null ? s_boato : (s_boato = Crea("boato", Morbido(FaiVoci(4.2f, 26, 520f, 1300f, 0.25f, 1.6f, false))));
        public static AudioClip Ooh => s_ooh != null ? s_ooh : (s_ooh = Crea("ooh", Morbido(FaiVoci(2.2f, 20, 300f, 460f, 0.45f, 0.4f, true))));
        public static AudioClip FischioInizio => s_inizio != null ? s_inizio : (s_inizio = Crea("fischio_inizio", Fischio(1.1f)));
        public static AudioClip FischioMeta => s_meta != null ? s_meta : (s_meta = Crea("fischio_meta", Fischio(0.3f, 0.9f)));
        public static AudioClip FischioFine => s_fine != null ? s_fine : (s_fine = Crea("fischio_fine", Fischio(0.3f, 0.3f, 1.3f)));

        public static void Prepara() { var x = new[] { Folla, Boato, Ooh, FischioInizio, FischioMeta, FischioFine }; }

        /// <summary>Filtro passa-banda (biquad RBJ).</summary>
        class Banda
        {
            readonly float b0, b2, a1, a2;
            float x1, x2, y1, y2;
            public Banda(float f, float q)
            {
                float w = 2f * Mathf.PI * f / Hz, al = Mathf.Sin(w) / (2f * q), a0 = 1f + al;
                b0 = al / a0; b2 = -al / a0; a1 = -2f * Mathf.Cos(w) / a0; a2 = (1f - al) / a0;
            }
            public float F(float x)
            {
                float y = b0 * x + b2 * x2 - a1 * y1 - a2 * y2;
                x2 = x1; x1 = x; y2 = y1; y1 = y;
                return y;
            }
        }

        /// <summary>Toglie il fruscio alto (sopra i 2,5 kHz circa): la folla sentita da lontano, non pioggia.</summary>
        static float[] Morbido(float[] a)
        {
            float k = 1f - Mathf.Exp(-2f * Mathf.PI * 2500f / Hz), y1 = 0f, y2 = 0f;
            for (int i = 0; i < a.Length; i++) { y1 += k * (a[i] - y1); y2 += k * (y1 - y2); a[i] = y2; }
            return a;
        }

        static float Rumore() => (float)s_caso.NextDouble() * 2f - 1f;
        static float Tra(float a, float b) => a + (float)s_caso.NextDouble() * (b - a);

        static AudioClip Crea(string nome, float[] s)
        {
            float picco = 0.0001f;
            foreach (float v in s) picco = Mathf.Max(picco, Mathf.Abs(v));
            for (int i = 0; i < s.Length; i++) s[i] *= 0.85f / picco;
            var c = AudioClip.Create("calcio_" + nome, s.Length, 1, Hz, false);
            c.SetData(s, 0);
            return c;
        }

        /// <summary>Tante voci: rumore stretto attorno a una vocale, a sillabe (chiacchiera) o tenuto (boato, ohhh).</summary>
        static void Voci(float[] a, int quante, float fMin, float fMax, bool sillabe, float forza)
        {
            for (int v = 0; v < quante; v++)
            {
                var b = new Banda(Tra(fMin, fMax), Tra(4f, 8f));
                float sil = Tra(2.5f, 5.5f), ph = Tra(0f, 6.3f), onda = Tra(0.1f, 0.35f), ph2 = Tra(0f, 6.3f), amp = Tra(0.6f, 1.2f) * forza;
                for (int i = 0; i < a.Length; i++)
                {
                    float t = (float)i / Hz;
                    float inv = sillabe ? Mathf.Max(0f, Mathf.Sin(2f * Mathf.PI * sil * t + ph)) : 1f;
                    inv *= 0.55f + 0.45f * Mathf.Sin(2f * Mathf.PI * onda * t + ph2);
                    a[i] += b.F(Rumore()) * inv * inv * amp;
                }
            }
        }

        static float[] FaiFolla()
        {
            const float Giro = 8f;
            int n = (int)(Hz * (Giro + 1f)), giro = (int)(Hz * Giro);
            var a = new float[n];
            var basso = new Banda(450f, 0.5f);
            var alto = new Banda(1600f, 0.8f);
            for (int i = 0; i < n; i++) { float r = Rumore(); a[i] = basso.F(r) * 0.55f + alto.F(r) * 0.18f; }
            Voci(a, 16, 350f, 1100f, true, 2.2f);
            // il giro si chiude senza scatto: l'ultimo secondo sfuma nel primo
            var s = new float[giro];
            for (int i = 0; i < giro; i++)
            {
                float k = i < Hz ? (float)i / Hz : 1f;
                s[i] = a[i] * k + (i < Hz ? a[i + giro] * (1f - k) : 0f);
            }
            return s;
        }

        static float[] FaiVoci(float durata, int quante, float fMin, float fMax, float salita, float tenuta, bool scende)
        {
            int n = (int)(Hz * durata);
            var a = new float[n];
            var aria = new Banda(1100f, 0.6f);
            for (int i = 0; i < n; i++) a[i] = aria.F(Rumore()) * 0.35f;
            Voci(a, quante, fMin, fMax, false, 2.5f);
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / Hz;
                float inv = t < salita ? t / salita : t < salita + tenuta ? 1f : Mathf.Exp(-(t - salita - tenuta) * (scende ? 3.5f : 1.6f));
                a[i] *= inv * Mathf.Min(1f, (n - i) / (Hz * 0.05f));
            }
            return a;
        }

        /// <summary>Il fischietto dell'arbitro: una nota alta che trilla, per ogni tratto; fra un tratto e l'altro una pausa.</summary>
        static float[] Fischio(params float[] tratti)
        {
            const float Pausa = 0.14f;
            float tot = 0f;
            foreach (float d in tratti) tot += d + Pausa;
            var a = new float[(int)(Hz * tot)];
            var soffio = new Banda(3100f, 3f);
            int i0 = 0;
            float fase = 0f;
            foreach (float d in tratti)
            {
                int n = (int)(Hz * d);
                for (int i = 0; i < n && i0 + i < a.Length; i++)
                {
                    float t = (float)i / Hz;
                    float trillo = Mathf.Sin(2f * Mathf.PI * 27f * t);
                    fase += 2f * Mathf.PI * (2950f + 140f * trillo) / Hz;
                    float inv = Mathf.Min(1f, t / 0.012f) * Mathf.Min(1f, (d - t) / 0.03f);
                    a[i0 + i] = (Mathf.Sin(fase) * (0.7f + 0.3f * trillo) + soffio.F(Rumore()) * 0.6f) * inv;
                }
                i0 += n + (int)(Hz * Pausa);
            }
            return a;
        }
    }
}
