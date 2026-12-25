using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La diretta della corsa delle Apette: i mezzi del gioco visti di fianco, la campagna che scorre, la classifica e la puntata, come in
    /// televisione. È una mesh sola con una texture sola (Hud/corsa_apette, la fa Tools/corsa_apette.py), rifatta a ogni fotogramma: sta
    /// davanti al televisore della sala (ApetteTv) o dentro il pannello delle missioni (InPannello). Schermo di 1024 x 576, y in su.
    /// </summary>
    public sealed class DirettaApette
    {
        public const float W = 1024f, H = 576f;
        const float Foglio = 2048f, FoglioAlto = 1024f, Metro = 88f;        // punti di schermo per metro: gli stessi delle foto
        const float StradaY = 38f, StradaAlta = 236f, MuroY = 270f, Sbieco = 112f;     // la strada si guarda un po' di sbieco: chi è più lontano sta più a destra

        /// <summary>Quello che va scritto e segnato in questo momento.</summary>
        public struct Quadro
        {
            public int mio;                          // il pilota di chi gioca; -1 = nessuno
            public string sinistra, centro, destra;  // la riga in fondo
            public string esito;                     // sotto a "Vince ...", all'arrivo
            public bool festa;                       // ha vinto chi gioca: coriandoli
            public float tempo, passo;               // l'orologio e quanto è passato dall'ultima volta
        }

        [Serializable] class Mezzo { public float metri, terra, muso, coda, tetto; public float[] ruote; }
        [Serializable] class Lettera { public string c; public float x, y, w, passo; }
        [Serializable] class Misure { public List<Mezzo> piloti = new List<Mezzo>(); public List<Lettera> lettere = new List<Lettera>(); }

        // dove stanno i pezzi nel foglio: x, y dall'alto, larghezza, altezza (le ZONE di Tools/corsa_apette.py)
        static readonly Rect s_campagna = new Rect(0, 0, 2048, 288), s_muretto = new Rect(0, 288, 2048, 96), s_strada = new Rect(0, 640, 2048, 160),
            s_gente = new Rect(0, 800, 1024, 104), s_titolo = new Rect(1024, 800, 640, 104), s_scacchi = new Rect(1536, 384, 64, 256), s_polvere = new Rect(1600, 384, 128, 128),
            s_ombra = new Rect(1728, 384, 256, 64), s_freccia = new Rect(1728, 448, 64, 64), s_tondo = new Rect(1792, 448, 64, 64), s_tessera = new Rect(1856, 448, 64, 64),
            s_bagliore = new Rect(1600, 512, 128, 128), s_bandiera = new Rect(1728, 512, 128, 96), s_bianco = new Rect(1988, 388, 8, 8);
        static readonly float[] s_corsie = { 224f, 171f, 118f, 65f };       // dove toccano terra, dalla più lontana
        static readonly float[] s_cerchio = { 0.88f, 0.62f, 0.62f, 0.74f }; // quanto di ogni ruota gira (il resto è sotto il parafango)
        static readonly Color32 s_tinta = new Color32(255, 255, 255, 255), s_scuro = new Color32(20, 13, 9, 205), s_targa = new Color32(24, 16, 11, 246), s_nero = new Color32(14, 9, 6, 255), s_oro = new Color32(255, 204, 92, 255),
            s_panna = new Color32(250, 240, 218, 255), s_verde = new Color32(140, 224, 110, 255), s_rosso = new Color32(255, 120, 96, 255), s_inchiostro = new Color32(46, 27, 15, 255);

        readonly ApetteRegole m_regole;
        readonly Misure m_misure;
        readonly Dictionary<char, Lettera> m_lettere = new Dictionary<char, Lettera>();
        readonly string[] m_quote = new string[CorsaApette.Quanti], m_vince = new string[CorsaApette.Quanti];
        static readonly string[] s_numeri = { "1", "2", "3", "4" };
        readonly float[] m_posto = { 0f, 1f, 2f, 3f };                      // la riga della classifica, che scivola quando si superano
        readonly Mesh m_mesh = new Mesh { name = "Corsa delle Apette", hideFlags = HideFlags.DontSave };
        readonly Material m_mat;
        readonly List<Vector3> m_v = new List<Vector3>(4096);
        readonly List<Vector2> m_uv = new List<Vector2>(4096);
        readonly List<Color32> m_c = new List<Color32>(4096);
        readonly List<int> m_t = new List<int>(6144);

        public Mesh Mesh => m_mesh;
        public Material Materiale => m_mat;
        /// <summary>Falso se manca la texture o lo shader: allora resta il vecchio elenco.</summary>
        public bool Pronta => m_mat != null && m_misure.piloti.Count == CorsaApette.Quanti && m_regole.piloti.Count == CorsaApette.Quanti;

        public DirettaApette(ApetteRegole regole)
        {
            m_regole = regole;
            var t = Resources.Load<TextAsset>("Salento/Hud/corsa_apette_misure");
            m_misure = t != null ? JsonUtility.FromJson<Misure>(t.text) : new Misure();
            foreach (var l in m_misure.lettere) m_lettere[l.c[0]] = l;
            var foglio = Resources.Load<Texture2D>("Salento/Hud/corsa_apette");
            var shader = Shader.Find("Sprites/Default");
            if (foglio == null || shader == null) return;
            m_mat = new Material(shader) { mainTexture = foglio, name = "corsa_apette", hideFlags = HideFlags.DontSave };
            m_mesh.MarkDynamic();
            for (int i = 0; i < CorsaApette.Quanti && i < regole.piloti.Count; i++)
            {
                m_quote[i] = "x" + regole.piloti[i].quota.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',');
                m_vince[i] = "Vince " + regole.piloti[i].nome + "!";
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

        public void Disegna(CorsaApette c, in Quadro q)
        {
            m_v.Clear(); m_uv.Clear(); m_c.Clear(); m_t.Clear();
            float da = Vista(c);
            Sfondo(c, q, da);
            for (int i = 0; i < CorsaApette.Quanti; i++) Mezzi(c, q, da, i);
            if (q.mio >= 0) Segno(c, q, da);
            if (!c.Corre && !c.Arrivata) Quote(c, q, da);
            else if (c.Arrivata) { Classifica(c, q); Arrivo(c, q); }
            else { Classifica(c, q); Percorso(c, q); }
            if (c.Corre && c.Ora < 0.9f) Semaforo(c);
            Fondo(q);
            m_mesh.Clear();
            m_mesh.SetVertices(m_v);
            m_mesh.SetUVs(0, m_uv);
            m_mesh.SetColors(m_c);
            m_mesh.SetTriangles(m_t, 0, false);
            m_mesh.bounds = new Bounds(new Vector3(W * 0.5f, H * 0.5f, 0f), new Vector3(W, H, 1f));
        }

        /// <summary>I metri al bordo sinistro dello schermo: segue il gruppo, e al traguardo si ferma.</summary>
        static float Vista(CorsaApette c)
        {
            float media = 0f;
            foreach (float m in c.metri) media += m / CorsaApette.Quanti;
            float avanti = Mathf.SmoothStep(0f, 1f, (media - CorsaApette.Lunga + 24f) / 18f);
            return Mathf.Min(media - Mathf.Lerp(Mathf.Lerp(5.9f, 6.6f, media / 12f), 5.4f, avanti), CorsaApette.Lunga - 2.6f);
        }

        /// <summary>Di quanto si sposta a destra una riga della strada, per lo sbieco.</summary>
        static float Obliquo(float y) => Sbieco * (y - StradaY) / StradaAlta;

        /// <summary>Una linea di traverso alla strada (partenza, traguardo), a fette per seguire lo sbieco.</summary>
        void Traverso(float x, float larga, Rect f, Color32 c, int fette)
        {
            float alta = (StradaAlta - 24f) / fette, foto = f.height / fette;
            for (int i = 0; i < fette; i++)
            {
                float y = StradaY + 12f + i * alta;
                Foto(x + Obliquo(y + alta * 0.5f), y, larga, alta + 0.2f, new Rect(f.x, f.y + f.height - (i + 1) * foto, f.width, foto), c);
            }
        }

        void Sfondo(CorsaApette c, in Quadro q, float da)
        {
            Striscia(s_campagna, H - 288f, 288f, da * 24f + 700f);
            // la gente alla partenza e al traguardo; quando arrivano saltano
            float salto = c.Vince >= 0 && c.metri[c.ordine[0]] > CorsaApette.Lunga - 14f ? 12f : 2f;
            Gente(-7.6f, da, q.tempo, 2f);
            Gente(CorsaApette.Lunga - 5.8f, da, q.tempo + 3f, salto);
            float palo = (CorsaApette.Lunga - da) * Metro + Obliquo(MuroY) + 20f;
            Foto(palo, MuroY + 20f, 6f, 226f, s_bianco, s_nero);
            Foto(palo + 6f, MuroY + 146f, 128f, 96f, s_bandiera, s_tinta);
            Striscia(s_muretto, MuroY, 96f, da * Metro);
            Striscia(s_strada, StradaY, StradaAlta, da * Metro);
            Traverso(-da * Metro + 2f, 9f, s_bianco, new Color32(236, 232, 220, 215), 48);
            Traverso((CorsaApette.Lunga - da) * Metro, 52f, s_scacchi, s_tinta, 16);
        }

        void Gente(float metri, float da, float tempo, float salto)
        {
            float x = (metri - da) * Metro;
            if (x > W || x < -s_gente.width) return;
            for (int i = 0; i < 8; i++)
            {
                float su = Mathf.Abs(Mathf.Sin(tempo * (3.1f + i * 0.37f % 1.3f) + i * 1.7f)) * salto;
                Foto(x + i * 128f, MuroY + 74f + su, 128f, 104f, new Rect(s_gente.x + i * 128f, s_gente.y, 128f, 104f), s_tinta);
            }
        }

        void Mezzi(CorsaApette c, in Quadro q, float da, int i)
        {
            var m = m_misure.piloti[i];
            float k = m.metri * Metro / 384f, corsia = s_corsie[i], x = (c.metri[i] - da) * Metro + Obliquo(corsia) - m.muso * k;
            bool va = c.Corre && c.Ora > 0f && c.DallArrivo < 0.9f;
            float balla = va ? Mathf.Sin(c.metri[i] * 2.3f + i) * 1.1f : Mathf.Sin(q.tempo * 41f + i * 2f) * 0.45f;
            Foto(x + m.coda * k - 6f, corsia - 11f, (m.muso - m.coda) * k + 12f, 22f, s_ombra, s_tinta);
            if (va)
                for (int j = 0; j < 3; j++)
                {
                    float p = Mathf.Repeat(q.tempo * 1.7f + j / 3f + i * 0.37f, 1f), d = 16f + 50f * p;
                    Foto(x + m.coda * k + 14f - p * 78f - d * 0.5f, corsia - 8f + p * 12f, d, d, s_polvere, new Color32(255, 255, 255, (byte)(120f * (1f - p))));
                }
            var foto = new Rect(i * 384f + 1f, 385f, 382f, 254f);
            float y = corsia - (640f - 384f - m.terra) * k + balla;
            Foto(x + k, y + k, foto.width * k, foto.height * k, foto, s_tinta);
            for (int r = 0; r < 6; r += 3)
                Ruota(x + m.ruote[r] * k, y + (256f - m.ruote[r + 1]) * k, i * 384f + m.ruote[r], 384f + m.ruote[r + 1], m.ruote[r + 2] * s_cerchio[i], k, c.metri[i] * Metro / (m.ruote[r + 2] * k));
        }

        /// <summary>La freccia sopra al mezzo su cui si punta.</summary>
        void Segno(CorsaApette c, in Quadro q, float da)
        {
            var m = m_misure.piloti[q.mio];
            float k = m.metri * Metro / 384f, x = (c.metri[q.mio] - da) * Metro + Obliquo(s_corsie[q.mio]) - (m.muso - m.coda) * 0.5f * k, y = s_corsie[q.mio] + (m.terra - m.tetto) * k;
            Foto(x - 17f, y + 5f + 4f * Mathf.Sin(q.tempo * 5f), 34f, 34f, s_freccia, s_oro);
        }

        /// <summary>Alla partenza, accanto a ognuno: chi è e quanto paga.</summary>
        void Quote(CorsaApette c, in Quadro q, float da)
        {
            Foto((W - 540f) * 0.5f, H - 100f, 540f, 88f, s_titolo, s_tinta);
            for (int i = 0; i < CorsaApette.Quanti; i++)
            {
                bool scelto = i == q.mio;
                float y = s_corsie[i] - 8f, x = -da * Metro + Obliquo(s_corsie[i]) + 26f, larga = W - 16f - x;
                Riquadro(x, y, larga, 42f, scelto ? s_oro : s_scuro, 9f);
                Foto(x + 10f, y + 9f, 7f, 24f, s_bianco, m_regole.piloti[i].Tinta);
                Testo(m_regole.piloti[i].nome, x + 27f, y + 12f, 27f, scelto ? s_inchiostro : s_panna, -1, !scelto);
                Testo(m_quote[i], x + larga - 12f, y + 11f, 30f, scelto ? s_inchiostro : s_oro, 1, !scelto);
            }
        }

        void Classifica(CorsaApette c, in Quadro q)
        {
            for (int p = 0; p < CorsaApette.Quanti; p++)
            {
                int i = c.ordine[p];
                m_posto[i] = Mathf.MoveTowards(m_posto[i], p, q.passo * 9f);
                bool mio = i == q.mio;
                float y = H - 16f - 40f * (m_posto[i] + 1f);
                Riquadro(16f, y, 250f, 36f, mio ? s_oro : s_targa, 8f);
                Riquadro(16f, y, 36f, 36f, m_regole.piloti[i].Tinta, 8f);
                Testo(s_numeri[Mathf.RoundToInt(m_posto[i])], 34f, y + 9f, 28f, s_inchiostro, 0, false);
                Testo(m_regole.piloti[i].corto, 62f, y + 9.5f, 26f, mio ? s_inchiostro : s_panna, -1, !mio);
            }
        }

        /// <summary>In alto a destra: quanto manca, con un pallino per ognuno.</summary>
        void Percorso(CorsaApette c, in Quadro q)
        {
            const float X = 640f, Lungo = 350f;
            float y = H - 34f;
            Riquadro(X - 22f, y - 20f, Lungo + 44f, 40f, s_scuro, 12f);
            Foto(X, y - 2f, Lungo, 4f, s_bianco, new Color32(250, 240, 218, 120));
            Foto(X + Lungo - 3f, y - 14f, 12f, 28f, new Rect(s_scacchi.x, s_scacchi.y, 32f, 80f), s_tinta);
            for (int k = CorsaApette.Quanti - 1; k >= 0; k--)
            {
                int i = c.ordine[k];
                float x = X + Mathf.Clamp01(c.metri[i] / CorsaApette.Lunga) * Lungo, d = i == q.mio ? 24f : 16f;
                Foto(x - d * 0.5f - 2f, y - d * 0.5f - 2f, d + 4f, d + 4f, s_tondo, i == q.mio ? s_oro : s_nero);
                Foto(x - d * 0.5f, y - d * 0.5f, d, d, s_tondo, m_regole.piloti[i].Tinta);
            }
        }

        void Semaforo(CorsaApette c)
        {
            bool via = c.Ora >= 0f;
            const float X = W * 0.5f, Y = 484f;
            Riquadro(X - 104f, Y - 36f, 208f, 72f, s_nero, 16f);
            for (int k = 0; k < 3; k++)
            {
                bool acceso = c.Luci > k;
                float x = X + (k - 1) * 62f;
                var luce = via ? new Color32(96, 230, 90, 255) : acceso ? new Color32(255, 62, 44, 255) : new Color32(70, 34, 28, 255);
                if (acceso) Foto(x - 52f, Y - 52f, 104f, 104f, s_bagliore, new Color32(luce.r, luce.g, luce.b, 150));
                Foto(x - 24f, Y - 24f, 48f, 48f, s_tondo, luce);
            }
        }

        void Arrivo(CorsaApette c, in Quadro q)
        {
            if (q.festa)
                for (int k = 0; k < 70; k++)
                {
                    float a = Mathf.Repeat(k * 0.6180f, 1f), b = Mathf.Repeat(k * 0.7549f, 1f), giu = c.DallArrivo * (0.35f + 0.3f * b) - a * 0.9f;
                    if (giu < 0f) continue;
                    var tinta = k % 5 == 4 ? s_oro : m_regole.piloti[k % 5].Tinta;
                    Foto(Mathf.Repeat(b * 7.3f, 1f) * W + 14f * Mathf.Sin(q.tempo * 3f + k), H - Mathf.Repeat(giu, 1f) * H, 9f, 5f + 8f * Mathf.Abs(Mathf.Sin(q.tempo * 6f + k)), s_bianco, tinta);
                }
            bool due = !string.IsNullOrEmpty(q.esito);
            float alta = due ? 104f : 64f, y = H - 16f - alta;
            Riquadro(284f, y, W - 300f, alta, s_scuro, 14f);
            Testo(m_vince[c.Vince], 284f + (W - 300f) * 0.5f, y + alta - 46f, 44f, s_oro, 0, true);
            if (due) Testo(q.esito, 284f + (W - 300f) * 0.5f, y + 17f, 34f, q.festa ? s_verde : s_rosso, 0, true);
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
        void Striscia(Rect f, float y, float h, float scorri)
        {
            float x = -Mathf.Repeat(scorri, f.width);
            var g = new Rect(f.x, f.y + 0.5f, f.width, f.height - 1f);
            Foto(x, y, f.width, h, g, s_tinta);
            Foto(x + f.width, y, f.width, h, g, s_tinta);
        }

        /// <summary>Il cerchione, ripreso dalla foto e girato: 'angolo' in radianti, in senso orario.</summary>
        void Ruota(float x, float y, float fx, float fy, float raggio, float k, float angolo)
        {
            float r = raggio * k;
            if (x - r < 0f || x + r > W) return;
            const int Lati = 14;
            int n = m_v.Count;
            m_v.Add(new Vector3(x, y, 0f)); m_uv.Add(new Vector2(fx / Foglio, 1f - fy / FoglioAlto)); m_c.Add(s_tinta);
            for (int i = 0; i < Lati; i++)
            {
                float a = i * 2f * Mathf.PI / Lati, b = a + angolo;
                m_v.Add(new Vector3(x + Mathf.Cos(a) * r, y + Mathf.Sin(a) * r, 0f));
                m_uv.Add(new Vector2((fx + Mathf.Cos(b) * raggio) / Foglio, 1f - (fy - Mathf.Sin(b) * raggio) / FoglioAlto));
                m_c.Add(s_tinta);
                m_t.Add(n); m_t.Add(n + 1 + (i + 1) % Lati); m_t.Add(n + 1 + i);
            }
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
