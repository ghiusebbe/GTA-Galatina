using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La diretta della corsa dei cavalli: sei cavalli visti di fianco, l'ippodromo che scorre, la classifica e la puntata, come in
    /// televisione. È una mesh sola con una texture sola (Hud/corsa_cavalli, la fa Tools/corsa_cavalli.py), rifatta a ogni fotogramma: sta
    /// davanti al televisore della sala (CavalliTv) o dentro il pannello delle missioni (InPannello). Schermo di 1024 x 576, y in su.
    /// </summary>
    public sealed class DirettaCavalli
    {
        public const float W = 1024f, H = 576f;
        const float Foglio = 4096f, FoglioAlto = 2048f, Metro = 64f;        // punti di schermo per metro
        const float PistaY = 38f, PistaAlta = 236f, SteccatoY = 268f, Sbieco = 112f;     // la pista si guarda un po' di sbieco: chi è più lontano sta più a destra
        const float FotoL = 256f, FotoH = 208f, K = Metro * 3.4f / FotoL;   // le foto dei cavalli: 3,4 metri
        const int Pose = 10, InFila = 16;                                   // le pose del galoppo (dopo c'è quella da fermo); quante foto per riga del foglio
        const float Falcata = 5.4f;                                         // metri per giro di galoppo

        /// <summary>Quello che va scritto e segnato in questo momento.</summary>
        public struct Quadro
        {
            public int mio;                          // il cavallo di chi gioca; -1 = nessuno
            public string sinistra, centro, destra;  // la riga in fondo
            public string esito;                     // sotto a "Vince ...", all'arrivo
            public bool festa;                       // ha vinto chi gioca: coriandoli
            public float tempo, passo;               // l'orologio e quanto è passato dall'ultima volta
        }

        [Serializable] class Corridore { public float coda, muso, musoFermo, tetto, terra; }
        [Serializable] class Lettera { public string c; public float x, y, w, passo; }
        [Serializable] class Misure { public List<Corridore> corridori = new List<Corridore>(); public List<Lettera> lettere = new List<Lettera>(); }

        // dove stanno i pezzi nel foglio: x, y dall'alto, larghezza, altezza (le ZONE di Tools/corsa_cavalli.py)
        static readonly Rect s_campagna = new Rect(0, 1040, 2048, 288), s_steccato = new Rect(2048, 1040, 2048, 96), s_pista = new Rect(2048, 1136, 2048, 192),
            s_tribuna = new Rect(2560, 832, 640, 208), s_gabbia = new Rect(3200, 832, 256, 208), s_gente = new Rect(0, 1332, 1024, 104), s_titolo = new Rect(1024, 1332, 640, 104),
            s_scacchi = new Rect(2048, 1328, 64, 256), s_polvere = new Rect(2112, 1328, 128, 128), s_ombra = new Rect(2240, 1328, 256, 64), s_freccia = new Rect(2240, 1392, 64, 64),
            s_tondo = new Rect(2304, 1392, 64, 64), s_tessera = new Rect(2369, 1393, 62, 62), s_bagliore = new Rect(2112, 1456, 128, 128), s_palo = new Rect(2240, 1456, 64, 128), s_bianco = new Rect(2500, 1332, 8, 8);
        static readonly float[] s_corsie = { 232f, 196f, 160f, 124f, 88f, 52f };      // dove toccano terra, dalla più lontana
        static readonly Color32 s_tinta = new Color32(255, 255, 255, 255), s_scuro = new Color32(20, 13, 9, 205), s_targa = new Color32(24, 16, 11, 246), s_nero = new Color32(14, 9, 6, 255), s_oro = new Color32(255, 204, 92, 255),
            s_panna = new Color32(250, 240, 218, 255), s_verde = new Color32(140, 224, 110, 255), s_rosso = new Color32(255, 120, 96, 255), s_inchiostro = new Color32(46, 27, 15, 255);

        readonly CavalliRegole m_regole;
        readonly Misure m_misure;
        readonly Dictionary<char, Lettera> m_lettere = new Dictionary<char, Lettera>();
        readonly string[] m_quote = new string[CorsaCavalli.Quanti], m_vince = new string[CorsaCavalli.Quanti];
        static readonly string[] s_numeri = { "1", "2", "3", "4", "5", "6" };
        readonly float[] m_posto = { 0f, 1f, 2f, 3f, 4f, 5f };                      // la riga della classifica, che scivola quando si superano
        readonly Mesh m_mesh = new Mesh { name = "Corsa dei cavalli", hideFlags = HideFlags.DontSave };
        readonly Material m_mat;
        readonly List<Vector3> m_v = new List<Vector3>(4096);
        readonly List<Vector2> m_uv = new List<Vector2>(4096);
        readonly List<Color32> m_c = new List<Color32>(4096);
        readonly List<int> m_t = new List<int>(6144);

        public Mesh Mesh => m_mesh;
        public Material Materiale => m_mat;
        /// <summary>Falso se manca la texture o lo shader: allora resta il vecchio elenco.</summary>
        public bool Pronta => m_mat != null && m_misure.corridori.Count == CorsaCavalli.Quanti && m_regole.cavalli.Count == CorsaCavalli.Quanti;

        public DirettaCavalli(CavalliRegole regole)
        {
            m_regole = regole;
            var t = Resources.Load<TextAsset>("Salento/Hud/corsa_cavalli_misure");
            m_misure = t != null ? JsonUtility.FromJson<Misure>(t.text) : new Misure();
            foreach (var l in m_misure.lettere) m_lettere[l.c[0]] = l;
            var foglio = Resources.Load<Texture2D>("Salento/Hud/corsa_cavalli");
            var shader = Shader.Find("Sprites/Default");
            if (foglio == null || shader == null) return;
            m_mat = new Material(shader) { mainTexture = foglio, name = "corsa_cavalli", hideFlags = HideFlags.DontSave };
            m_mesh.MarkDynamic();
            for (int i = 0; i < CorsaCavalli.Quanti && i < regole.cavalli.Count; i++)
            {
                m_quote[i] = regole.cavalli[i].Volte;
                m_vince[i] = "Vince " + regole.cavalli[i].nome + "!";
            }
        }

        public void Butta()
        {
            UnityEngine.Object.Destroy(m_mesh);
            if (m_mat != null) UnityEngine.Object.Destroy(m_mat);
        }

        /// <summary>Dentro un pannello, in OnGUI (solo quando si disegna davvero).</summary>
        public void InPannello(Rect r)
        {
            if (!m_mat.SetPass(0)) return;
            Graphics.DrawMeshNow(m_mesh, Matrix4x4.TRS(new Vector3(r.x, r.yMax, 0f), Quaternion.identity, new Vector3(r.width / W, -r.height / H, 1f)));
        }

        // ------------------------------------------------------------------ il quadro

        public void Disegna(CorsaCavalli c, in Quadro q)
        {
            m_v.Clear(); m_uv.Clear(); m_c.Clear(); m_t.Clear();
            float da = Vista(c);
            Sfondo(c, q, da);
            for (int i = 0; i < CorsaCavalli.Quanti; i++) Cavallo(c, q, da, i);
            if (q.mio >= 0) Segno(c, q, da);
            if (!c.Corre && !c.Arrivata) Quote(c, q, da);
            else if (c.Arrivata) { Classifica(c, q); Arrivo(c, q); }
            else { Classifica(c, q); Percorso(c, q); }
            if (c.Corre && c.Ora < 1.2f) Via(c);
            Fondo(q);
            m_mesh.Clear();
            m_mesh.SetVertices(m_v);
            m_mesh.SetUVs(0, m_uv);
            m_mesh.SetColors(m_c);
            m_mesh.SetTriangles(m_t, 0, false);
            m_mesh.bounds = new Bounds(new Vector3(W * 0.5f, H * 0.5f, 0f), new Vector3(W, H, 1f));
        }

        /// <summary>I metri al bordo sinistro dello schermo: segue il gruppo, e al traguardo si ferma.</summary>
        static float Vista(CorsaCavalli c)
        {
            float media = 0f;
            foreach (float m in c.metri) media += m / CorsaCavalli.Quanti;
            float dopo = Mathf.SmoothStep(0f, 1f, (media - CorsaCavalli.Lunga) / 9f);
            return media - Mathf.Lerp(5.6f, 9f, media / 25f) - 3.2f * dopo;
        }

        /// <summary>Di quanto si sposta a destra una riga della pista, per lo sbieco.</summary>
        static float Obliquo(float y) => Sbieco * (y - PistaY) / PistaAlta;

        /// <summary>Una linea di traverso alla pista (partenza, traguardo), a fette per seguire lo sbieco.</summary>
        void Traverso(float x, float larga, Rect f, Color32 c, int fette)
        {
            float alta = (PistaAlta - 24f) / fette, foto = f.height / fette;
            for (int i = 0; i < fette; i++)
            {
                float y = PistaY + 12f + i * alta;
                Foto(x + Obliquo(y + alta * 0.5f), y, larga, alta + 0.2f, new Rect(f.x, f.y + f.height - (i + 1) * foto, f.width, foto), c);
            }
        }

        void Sfondo(CorsaCavalli c, in Quadro q, float da)
        {
            Striscia(s_campagna, SteccatoY, 308f, da * 24f + 700f);
            const float Fine = CorsaCavalli.Lunga;
            Foto(330f + (Fine - 3.2f - da) * Metro * 0.75f, SteccatoY + 6f, s_tribuna.width, s_tribuna.height, s_tribuna, s_tinta);       // più lontana: scorre più piano
            // la gente alla staccionata; quando arrivano salta
            float salto = c.Vince >= 0 && c.metri[c.ordine[0]] > Fine - 20f ? 9f : 1.5f;
            Gente(-9f, da, q.tempo, 1.5f);
            Gente(Fine * 0.5f, da, q.tempo + 5f, 4f);
            Gente(Fine - 13f, da, q.tempo + 3f, salto);
            Striscia(s_steccato, SteccatoY - 5f, 96f * Metro / 80f, da * Metro, Metro / 80f);
            Striscia(s_pista, PistaY, PistaAlta, da * Metro);
            Traverso(-da * Metro + 2f, 5f, s_bianco, new Color32(240, 240, 232, 150), 48);
            // l'arrivo: la riga bianca, e il palo col disco dietro
            float x = (Fine - da) * Metro;
            Foto(x + Obliquo(SteccatoY) - 34f, SteccatoY - 6f, 72f, 144f, s_palo, s_tinta);
            Traverso(x, 9f, s_bianco, new Color32(250, 250, 244, 240), 48);
        }

        void Gente(float metri, float da, float tempo, float salto)
        {
            const float G = Metro / 88f;
            float x = (metri - da) * Metro;
            if (x > W || x < -s_gente.width * G) return;
            for (int i = 0; i < 8; i++)
            {
                float su = Mathf.Abs(Mathf.Sin(tempo * (3.1f + i * 0.37f % 1.3f) + i * 1.7f)) * salto;
                Foto(x + i * 128f * G, SteccatoY + 58f + su, 128f * G, 104f * G, new Rect(s_gente.x + i * 128f, s_gente.y, 128f, 104f), s_tinta);
            }
        }

        void Cavallo(CorsaCavalli c, in Quadro q, float da, int i)
        {
            var m = m_misure.corridori[i];
            float corsia = s_corsie[i], riga = Obliquo(corsia) - da * Metro, muso = c.metri[i] * Metro + riga;
            bool va = c.corre[i] > 1.6f;
            float x = muso - (va ? m.muso : m.musoFermo) * K, y = corsia - (FotoH - m.terra) * K;
            Foto(muso - (m.muso - m.coda) * K * 0.92f, corsia - 9f, (m.muso - m.coda) * K * 0.9f, 20f, s_ombra, s_tinta);
            int giro = Mathf.FloorToInt((c.metri[i] / Falcata + i * 0.37f) * Pose);
            int k = i * (Pose + 1) + (va ? giro % Pose : Pose);
            Foto(x + K, y + K, (FotoL - 2f) * K, (FotoH - 2f) * K, new Rect(k % InFila * FotoL + 1f, k / InFila * FotoH + 1f, FotoL - 2f, FotoH - 2f), s_tinta);
            if (va)                                     // le zolle che saltano dietro agli zoccoli
                for (int j = 0; j < 4; j++)
                {
                    float p = Mathf.Repeat(q.tempo * 2.1f + j / 4f + i * 0.37f, 1f), d = 10f + 34f * p;
                    Foto(x + (m.coda + (j % 2 == 0 ? 30f : 120f)) * K - p * 60f - d * 0.5f, corsia - 9f + p * (1.6f - p) * 26f, d, d, s_polvere, new Color32(255, 255, 255, (byte)(130f * (1f - p))));
                }
            // le gabbie restano dove sono
            Foto(riga - (m.musoFermo - 10f) * K, corsia - 13f, FotoL * K, FotoH * K, s_gabbia, s_tinta);
        }

        /// <summary>La freccia sopra al cavallo su cui si punta.</summary>
        void Segno(CorsaCavalli c, in Quadro q, float da)
        {
            var m = m_misure.corridori[q.mio];
            float x = (c.metri[q.mio] - da) * Metro + Obliquo(s_corsie[q.mio]) - 108f * K, y = s_corsie[q.mio] + (m.terra - m.tetto) * K;
            Foto(x - 17f, y + 5f + 4f * Mathf.Sin(q.tempo * 5f), 34f, 34f, s_freccia, s_oro);
        }

        /// <summary>Alla partenza, accanto a ognuno: chi è e quanto paga.</summary>
        void Quote(CorsaCavalli c, in Quadro q, float da)
        {
            Foto((W - 540f) * 0.5f, H - 100f, 540f, 88f, s_titolo, s_tinta);
            for (int i = 0; i < CorsaCavalli.Quanti; i++)
            {
                bool scelto = i == q.mio;
                float y = s_corsie[i] - 9f, x = -da * Metro + Obliquo(s_corsie[i]) + 40f, larga = W - 16f - x;
                Riquadro(x, y, larga, 33f, scelto ? s_oro : s_scuro, 8f);
                Numero(i, x, y, 33f);
                Testo(m_regole.cavalli[i].nome, x + 44f, y + 8f, 26f, scelto ? s_inchiostro : s_panna, -1, !scelto);
                Testo(m_quote[i], x + larga - 12f, y + 7.5f, 28f, scelto ? s_inchiostro : s_oro, 1, !scelto);
            }
        }

        /// <summary>Il quadratino coi colori e il numero della scuderia, come sul panno del cavallo.</summary>
        void Numero(int i, float x, float y, float lato)
        {
            var t = m_regole.cavalli[i].Tinta;
            Riquadro(x, y, lato, lato, t, 8f);
            Testo(s_numeri[i], x + lato * 0.5f, y + lato * 0.24f, lato * 0.8f, t.r * 3 + t.g * 6 + t.b > 1300 ? s_inchiostro : s_panna, 0, false);
        }

        void Classifica(CorsaCavalli c, in Quadro q)
        {
            for (int p = 0; p < CorsaCavalli.Quanti; p++)
            {
                int i = c.ordine[p];
                m_posto[i] = Mathf.MoveTowards(m_posto[i], p, q.passo * 10f);
                bool mio = i == q.mio;
                float y = H - 12f - 34f * (m_posto[i] + 1f);
                Riquadro(14f, y, 226f, 31f, mio ? s_oro : s_targa, 8f);
                Numero(i, 14f, y, 31f);
                Testo(m_regole.cavalli[i].nome, 54f, y + 7.5f, 24f, mio ? s_inchiostro : s_panna, -1, !mio);
            }
        }

        /// <summary>In alto a destra: quanto manca, con un pallino per ognuno.</summary>
        void Percorso(CorsaCavalli c, in Quadro q)
        {
            const float X = 640f, Lungo = 350f;
            float y = H - 34f;
            Riquadro(X - 22f, y - 20f, Lungo + 44f, 40f, s_scuro, 12f);
            Foto(X, y - 2f, Lungo, 4f, s_bianco, new Color32(250, 240, 218, 120));
            Foto(X + Lungo - 3f, y - 14f, 12f, 28f, new Rect(s_scacchi.x, s_scacchi.y, 32f, 80f), s_tinta);
            for (int k = CorsaCavalli.Quanti - 1; k >= 0; k--)
            {
                int i = c.ordine[k];
                float x = X + Mathf.Clamp01(c.metri[i] / CorsaCavalli.Lunga) * Lungo, d = i == q.mio ? 24f : 16f;
                Foto(x - d * 0.5f - 2f, y - d * 0.5f - 2f, d + 4f, d + 4f, s_tondo, i == q.mio ? s_oro : s_nero);
                Foto(x - d * 0.5f, y - d * 0.5f, d, d, s_tondo, m_regole.cavalli[i].Tinta);
            }
        }

        void Via(CorsaCavalli c)
        {
            bool via = c.Ora >= 0f;
            float x = W * 0.5f, larga = via ? 300f : 340f;
            Riquadro(x - larga * 0.5f, 452f, larga, 76f, s_scuro, 16f);
            if (via) Foto(x - 190f, 400f, 380f, 180f, s_bagliore, new Color32(255, 204, 92, (byte)(130f * Mathf.Clamp01(1.2f - c.Ora))));
            Testo(via ? "Partiti!" : "Tutti in gabbia", x, 474f, via ? 58f : 42f, via ? s_oro : s_panna, 0, true);
        }

        void Arrivo(CorsaCavalli c, in Quadro q)
        {
            if (q.festa)
                for (int k = 0; k < 70; k++)
                {
                    float a = Mathf.Repeat(k * 0.6180f, 1f), b = Mathf.Repeat(k * 0.7549f, 1f), giu = c.DallArrivo * (0.35f + 0.3f * b) - a * 0.9f;
                    if (giu < 0f) continue;
                    var tinta = k % 7 == 6 ? s_oro : m_regole.cavalli[k % 7].Tinta;
                    Foto(Mathf.Repeat(b * 7.3f, 1f) * W + 14f * Mathf.Sin(q.tempo * 3f + k), H - Mathf.Repeat(giu, 1f) * H, 9f, 5f + 8f * Mathf.Abs(Mathf.Sin(q.tempo * 6f + k)), s_bianco, tinta);
                }
            bool due = !string.IsNullOrEmpty(q.esito);
            float alta = due ? 104f : 64f, y = H - 16f - alta;
            Riquadro(256f, y, W - 272f, alta, s_scuro, 14f);
            Testo(m_vince[c.Vince], 256f + (W - 272f) * 0.5f, y + alta - 46f, 44f, s_oro, 0, true);
            if (due) Testo(q.esito, 256f + (W - 272f) * 0.5f, y + 17f, 34f, q.festa ? s_verde : s_rosso, 0, true);
        }

        void Fondo(in Quadro q)
        {
            Foto(0f, 0f, W, 40f, s_bianco, new Color32(20, 13, 9, 235));
            Foto(0f, 40f, W, 2.5f, s_bianco, s_oro);
            Testo(q.sinistra, 18f, 11f, 27f, s_panna, -1, false);
            Testo(q.centro, W * 0.5f, 11f, 27f, s_panna, 0, false);
            Testo(q.destra, W - 18f, 11f, 27f, s_oro, 1, false);
        }

        // ------------------------------------------------------------------ i pezzi

        /// <summary>Un rettangolo del foglio sullo schermo, tagliato ai bordi.</summary>
        void Foto(float x, float y, float w, float h, Rect f, Color32 c)
        {
            if (w <= 0f || h <= 0f || x >= W || y >= H || x + w <= 0f || y + h <= 0f) return;
            float a = Mathf.Max(0f, -x / w), b = Mathf.Min(1f, (W - x) / w), s = Mathf.Max(0f, -y / h), t = Mathf.Min(1f, (H - y) / h);
            float u0 = (f.x + f.width * a) / Foglio, u1 = (f.x + f.width * b) / Foglio, v0 = 1f - (f.y + f.height * (1f - s)) / FoglioAlto, v1 = 1f - (f.y + f.height * (1f - t)) / FoglioAlto;
            int n = m_v.Count;
            m_v.Add(new Vector3(x + w * a, y + h * s, 0f)); m_v.Add(new Vector3(x + w * a, y + h * t, 0f)); m_v.Add(new Vector3(x + w * b, y + h * t, 0f)); m_v.Add(new Vector3(x + w * b, y + h * s, 0f));
            m_uv.Add(new Vector2(u0, v0)); m_uv.Add(new Vector2(u0, v1)); m_uv.Add(new Vector2(u1, v1)); m_uv.Add(new Vector2(u1, v0));
            for (int k = 0; k < 4; k++) m_c.Add(c);
            m_t.Add(n); m_t.Add(n + 1); m_t.Add(n + 2); m_t.Add(n); m_t.Add(n + 2); m_t.Add(n + 3);
        }

        /// <summary>Uno sfondo che si ripete: 'scorri' è quanto è già passato. Mezzo pixel di margine sopra e sotto, per non prendere il vicino.</summary>
        void Striscia(Rect f, float y, float h, float scorri, float k = 1f)
        {
            float larga = f.width * k;
            var g = new Rect(f.x, f.y + 0.5f, f.width, f.height - 1f);
            for (float x = -Mathf.Repeat(scorri, larga); x < W; x += larga) Foto(x, y, larga, h, g, s_tinta);
        }

        /// <summary>Un riquadro con gli angoli tondi.</summary>
        void Riquadro(float x, float y, float w, float h, Color32 c, float raggio)
        {
            const float A = 18f;
            var t = s_tessera;
            float mw = w - 2f * raggio, mh = h - 2f * raggio;
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    Foto(x + (i == 0 ? 0f : i == 1 ? raggio : w - raggio), y + (j == 0 ? 0f : j == 1 ? raggio : h - raggio), i == 1 ? mw : raggio, j == 1 ? mh : raggio,
                         new Rect(t.x + (i == 0 ? 0f : i == 1 ? A : t.width - A), t.y + (j == 2 ? 0f : j == 1 ? A : t.height - A), i == 1 ? t.width - 2f * A : A, j == 1 ? t.height - 2f * A : A), c);
        }

        Lettera Cerca(char c) => m_lettere.TryGetValue(c == '\u00A0' ? ' ' : c, out var l) ? l : null;

        /// <summary>Una riga di testo; y è la linea di base, 'dove' -1 a sinistra, 0 in mezzo, 1 a destra.</summary>
        void Testo(string s, float x, float y, float corpo, Color32 c, int dove, bool ombra)
        {
            if (string.IsNullOrEmpty(s)) return;
            float k = corpo / 48f, larga = 0f;
            foreach (char a in s) { var l = Cerca(a); if (l != null) larga += l.passo * k; }
            x -= dove < 0 ? 0f : dove == 0 ? larga * 0.5f : larga;
            if (ombra) Riga(s, x + 1.5f, y - 2f, k, new Color32(0, 0, 0, 200));
            Riga(s, x, y, k, c);
        }

        void Riga(string s, float x, float y, float k, Color32 c)
        {
            foreach (char a in s)
            {
                var l = Cerca(a);
                if (l == null) continue;
                if (a != ' ') Foto(x - 3f * k, y - 14f * k, l.w * k, 60f * k, new Rect(l.x, l.y, l.w, 60f), c);
                x += l.passo * k;
            }
        }
    }
}
