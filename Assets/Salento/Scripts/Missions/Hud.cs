using System;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Gli attrezzi con cui si disegna tutta la HUD, in OnGUI: le lettere di tufo del logo (Hud/scritte.png), il testo col contorno,
    /// i tasti, gli inviti "premi F", l'obiettivo, i titoli, il quadrante. Le misure sono in pixel di uno schermo a 1080 righe: si
    /// moltiplicano per <see cref="U"/>. Le y delle scritte sono il piede delle lettere. Immagini: Tools/genera_hud.py.
    /// </summary>
    public static class Hud
    {
        public static readonly Color Tufo = new Color32(255, 219, 146, 255), Panna = new Color32(250, 240, 218, 255), Rosso = new Color32(240, 92, 70, 255),
            Verde = new Color32(150, 214, 110, 255), Azzurro = new Color32(150, 205, 255, 255), Spento = new Color32(70, 62, 56, 255);
        static readonly Color Nero = new Color32(14, 9, 6, 255);

        /// <summary>Quanto è grande la HUD: 1 su uno schermo a 1080 righe.</summary>
        public static float U => Mathf.Clamp(Mathf.Min(Screen.height / 1080f, Screen.width / 1500f), 0.5f, 2.4f);
        /// <summary>Si disegna solo in questo passaggio di OnGUI: negli altri si può uscire subito.</summary>
        public static bool Adesso => Event.current.type == EventType.Repaint;

        // ------------------------------------------------------------------ lettere di tufo

        [Serializable] class Lettera { public int c, x, y, w, h; public float a, sx, sy; }
        [Serializable] class Coppia { public string c; public float v; }
        [Serializable] class Foglio { public float corpo, alto; public int larga, alta; public Lettera[] lettere; public Coppia[] coppie; }

        static Foglio s_foglio;
        static Texture2D s_lettere;
        static readonly Dictionary<char, Lettera> s_lettera = new Dictionary<char, Lettera>(160);
        static readonly Dictionary<int, float> s_coppia = new Dictionary<int, float>(200);

        static bool Carica()
        {
            if (s_foglio != null) return s_lettere != null;
            s_lettere = Immagine("scritte");
            var ta = Resources.Load<TextAsset>("Salento/Hud/scritte");
            s_foglio = ta != null ? JsonUtility.FromJson<Foglio>(ta.text) : new Foglio();
            if (ta == null) { s_lettere = null; return false; }
            foreach (var l in s_foglio.lettere) s_lettera[(char)l.c] = l;
            foreach (var p in s_foglio.coppie) s_coppia[p.c[0] << 16 | p.c[1]] = p.v;
            return s_lettere != null;
        }

        static float Avanza(string s, int i)
        {
            if (!s_lettera.TryGetValue(s[i], out var l)) return 0f;
            return l.a + (i + 1 < s.Length && s_coppia.TryGetValue(s[i] << 16 | s[i + 1], out float v) ? v : 0f);
        }

        /// <summary>Quanto è larga una scritta di tufo con le maiuscole alte tanto.</summary>
        public static float LargaScritta(string s, float maiuscola)
        {
            if (string.IsNullOrEmpty(s) || !Carica()) return 0f;
            float w = 0f;
            for (int i = 0; i < s.Length; i++) w += Avanza(s, i);
            return w * maiuscola / s_foglio.alto;
        }

        /// <summary>Scritta nel carattere del gioco. al: 0 comincia in x, 0.5 è centrata, 1 finisce in x. Restituisce la larghezza.</summary>
        public static float Scritta(string s, float x, float y, float maiuscola, Color colore, float al = 0f)
        {
            if (string.IsNullOrEmpty(s) || !Adesso || !Carica()) return 0f;
            float larga = LargaScritta(s, maiuscola), em = maiuscola / s_foglio.alto, k = em / s_foglio.corpo, alta = s_foglio.alta;
            x -= al * larga;
            var nero = Nero; nero.a = colore.a;
            for (int giro = 0; giro < 2; giro++)       // prima tutti i contorni, poi le lettere: così non si coprono fra vicine
            {
                GUI.color = giro == 0 ? nero : colore;
                float penna = x;
                for (int i = 0; i < s.Length; i++)
                {
                    if (s_lettera.TryGetValue(s[i], out var l) && l.w > 0)
                        GUI.DrawTextureWithTexCoords(new Rect(penna + l.sx * em, y - l.sy * em, l.w * k, l.h * k), s_lettere,
                            new Rect(l.x / (float)s_foglio.larga, 1f - (l.y + l.h + giro * alta) / (2f * alta), l.w / (float)s_foglio.larga, l.h / (2f * alta)));
                    penna += Avanza(s, i) * em;
                }
            }
            GUI.color = Color.white;
            return larga;
        }

        // ------------------------------------------------------------------ testo

        public enum Mano { Forte, Corsivo, Penna }
        static readonly GUIStyle[] s_stili = new GUIStyle[3];
        static readonly GUIContent s_testo = new GUIContent();
        static readonly Dictionary<string, string> s_nudi = new Dictionary<string, string>();
        static readonly Vector2[] s_attorno =
        {
            new Vector2(-1f, 0f), new Vector2(1f, 0f), new Vector2(0f, -1f), new Vector2(0f, 1f),
            new Vector2(-0.71f, -0.71f), new Vector2(0.71f, -0.71f), new Vector2(-0.71f, 0.71f), new Vector2(0.71f, 0.71f),
        };

        static GUIStyle Stile(Mano mano, float corpo, bool aCapo)
        {
            var st = s_stili[(int)mano];
            if (st == null)
                s_stili[(int)mano] = st = new GUIStyle
                {
                    richText = true, clipping = TextClipping.Overflow,
                    font = Resources.Load<Font>("Salento/Hud/" + (mano == Mano.Forte ? "BarlowSemiCondensed-Bold" : mano == Mano.Corsivo ? "BarlowSemiCondensed-MediumItalic" : "OleoScript-Bold")),
                };
            st.fontSize = Mathf.Max(8, Mathf.RoundToInt(corpo));
            st.wordWrap = aCapo;
            st.alignment = aCapo ? TextAnchor.UpperCenter : TextAnchor.UpperLeft;
            return st;
        }

        /// <summary>Il testo senza i colori: per il contorno, che è tutto nero.</summary>
        static string Nudo(string s)
        {
            if (s.IndexOf('<') < 0) return s;
            if (s_nudi.TryGetValue(s, out var n)) return n;
            if (s_nudi.Count > 200) s_nudi.Clear();
            return s_nudi[s] = System.Text.RegularExpressions.Regex.Replace(s, "<color=[^>]*>|</color>", "");
        }

        static void Contornato(Rect r, string s, GUIStyle st, Color colore, float bordo)
        {
            string nudo = Nudo(s);
            var nero = Nero; nero.a = colore.a;
            st.normal.textColor = nero;
            for (int i = 0; i < s_attorno.Length; i++)
                GUI.Label(new Rect(r.x + s_attorno[i].x * bordo, r.y + s_attorno[i].y * bordo + bordo * 0.3f, r.width, r.height), nudo, st);
            st.normal.textColor = colore;
            GUI.Label(r, s, st);
        }

        public static float LargaRiga(string s, float corpo, Mano mano = Mano.Forte)
        {
            if (string.IsNullOrEmpty(s)) return 0f;
            s_testo.text = Nudo(s);
            return Stile(mano, corpo, false).CalcSize(s_testo).x;
        }

        /// <summary>Una riga di testo col contorno nero, nei colori dei tag &lt;color&gt;. al come in <see cref="Scritta"/>.</summary>
        public static float Riga(string s, float x, float y, float corpo, Color colore, float al = 0f, Mano mano = Mano.Forte)
        {
            if (string.IsNullOrEmpty(s) || !Adesso) return 0f;
            float w = LargaRiga(s, corpo, mano);
            var st = Stile(mano, corpo, false);
            Contornato(new Rect(Mathf.Round(x - al * w), Mathf.Round(y - st.fontSize), w + 2f, st.fontSize * 1.3f), s, st, colore, Mathf.Clamp(corpo * 0.085f, 1f, 6f));
            return w;
        }

        /// <summary>Testo centrato che va a capo da solo; y è il bordo di sotto (o di sopra, con dallAlto). Restituisce quanto è alto.</summary>
        public static float Paragrafo(string s, float cx, float y, float larga, float corpo, Color colore, bool dallAlto = false, Mano mano = Mano.Forte)
        {
            if (string.IsNullOrEmpty(s) || !Adesso) return 0f;
            var st = Stile(mano, corpo, true);
            s_testo.text = Nudo(s);
            float h = st.CalcHeight(s_testo, larga);
            Contornato(new Rect(Mathf.Round(cx - larga * 0.5f), Mathf.Round(dallAlto ? y : y - h), larga, h), s, st, colore, Mathf.Clamp(corpo * 0.085f, 1f, 6f));
            return h;
        }

        /// <summary>Come <see cref="Paragrafo"/>, ma allineato a sinistra: y è il bordo di sotto.</summary>
        public static float Colonna(string s, float x, float y, float larga, float corpo, Color colore)
        {
            if (string.IsNullOrEmpty(s) || !Adesso) return 0f;
            var st = Stile(Mano.Forte, corpo, true);
            st.alignment = TextAnchor.UpperLeft;
            s_testo.text = Nudo(s);
            float h = st.CalcHeight(s_testo, larga);
            Contornato(new Rect(x, Mathf.Round(y - h), larga, h), s, st, colore, Mathf.Clamp(corpo * 0.085f, 1f, 6f));
            return h;
        }

        // ------------------------------------------------------------------ pezzi

        static readonly Dictionary<string, Texture2D> s_immagini = new Dictionary<string, Texture2D>();

        /// <summary>Un'immagine di Resources/Salento/Hud, caricata una volta sola.</summary>
        public static Texture2D Immagine(string nome)
        {
            if (!s_immagini.TryGetValue(nome, out var t)) s_immagini[nome] = t = Resources.Load<Texture2D>("Salento/Hud/" + nome);
            return t;
        }

        public static void Arrotondato(Rect r, Color colore, float raggio)
        {
            if (r.width > 0f) GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, colore, 0f, Mathf.Min(raggio, r.width * 0.5f));
        }

        /// <summary>Barra col bordo scuro: fondo, scia chiara di quello appena perso, riempimento con la luce sopra.</summary>
        public static void Barra(Rect r, float quanto, float scia, Color colore, float u)
        {
            float b = 4f * u;
            Arrotondato(r, Nero, 7f * u);
            var d = new Rect(r.x + b, r.y + b, r.width - 2f * b, r.height - 2f * b);
            Arrotondato(d, new Color(colore.r * 0.36f, colore.g * 0.42f, colore.b * 0.42f), 4f * u);
            quanto = Mathf.Clamp01(quanto);
            if (scia > quanto) Arrotondato(new Rect(d.x, d.y, d.width * Mathf.Clamp01(scia), d.height), new Color(1f, 0.84f, 0.59f), 4f * u);
            Arrotondato(new Rect(d.x, d.y, d.width * quanto, d.height), colore, 4f * u);
            Arrotondato(new Rect(d.x, d.y, d.width * quanto, d.height * 0.42f), Color.Lerp(colore, Color.white, 0.2f), 3f * u);
        }

        /// <summary>Un tasto disegnato, col suo nome sopra; yc è il centro. Restituisce la larghezza.</summary>
        public static float Tasto(string nome, float x, float yc, float alto, float alfa = 1f)
        {
            float u = alto / 38f, larga = LargaTasto(nome, alto);
            if (!Adesso) return larga;
            float y = Mathf.Round(yc - alto * 0.5f);
            Color C(float r, float g, float b) => new Color(r, g, b, alfa);
            Arrotondato(new Rect(x, y, larga, alto + 5f * u), C(0.055f, 0.035f, 0.024f), 9f * u);
            Arrotondato(new Rect(x + 3f * u, y + 3f * u, larga - 6f * u, alto - 1f * u), C(0.69f, 0.573f, 0.392f), 7f * u);
            Arrotondato(new Rect(x + 3f * u, y + 3f * u, larga - 6f * u, alto - 6f * u), C(0.98f, 0.933f, 0.824f), 7f * u);
            var st = Stile(Mano.Forte, alto * 0.74f, false);
            st.alignment = TextAnchor.MiddleCenter;
            st.normal.textColor = C(0.157f, 0.094f, 0.055f);
            GUI.Label(new Rect(x, y, larga, alto - 1f * u), nome, st);
            return larga;
        }

        public static float LargaTasto(string nome, float alto) => Mathf.Max(alto, LargaRiga(nome, alto * 0.74f) + alto * 0.5f);

        /// <summary>"[F] Sali su Fiet Pandora", centrato in cx.</summary>
        public static void Invito(KeyCode tasto, string testo, float cx, float yc, float corpo)
        {
            if (!Adesso) return;
            string nome = Comandi.Nome(tasto);
            float alto = corpo * 1.15f, stacco = corpo * 0.42f, x = cx - (LargaTasto(nome, alto) + stacco + LargaRiga(testo, corpo)) * 0.5f;
            x += Tasto(nome, x, yc, alto) + stacco;
            Riga(testo, x, yc + corpo * 0.36f, corpo, Color.white);
        }

        /// <summary>L'invito davanti a un luogo o a chi dà una missione: titolo, che cosa è, e il tasto.</summary>
        public static void InvitoLuogo(string titolo, Color colore, string sotto, KeyCode tasto, string azione)
        {
            if (!Adesso) return;
            float u = U, cx = Screen.width * 0.5f, y = Screen.height * 0.62f;
            Riga(titolo, cx, y, 40f * u, colore, 0.5f, Mano.Penna);
            y += 12f * u;
            if (!string.IsNullOrEmpty(sotto)) y += Paragrafo(sotto, cx, y, Screen.width * 0.5f, 27f * u, Color.white, true) + 4f * u;
            Invito(tasto, azione, cx, y + 26f * u, 30f * u);
        }

        // ------------------------------------------------------------------ obiettivo e titoli

        static int s_metri = -1, s_secondi = -1;
        static string s_metriTesto, s_secondiTesto;

        /// <summary>L'obiettivo in alto al centro; sotto, la distanza con la freccia che punta lì e il tempo che resta.</summary>
        /// <param name="verso">Dov'è rispetto alla visuale, in gradi (0 davanti, 90 a destra).</param>
        public static void Obiettivo(string testo, float? distanza, float verso, float secondi)
        {
            if (!Adesso) return;
            float u = U, cx = Screen.width * 0.5f, y = 24f * u;
            if (!string.IsNullOrEmpty(testo)) y += Paragrafo(testo, cx, y, Mathf.Max(Screen.width * 0.34f, Screen.width - 1010f * u), 34f * u, Color.white, true) + 36f * u;
            else y += 30f * u;

            float wd = 0f, wt = 0f;
            if (distanza.HasValue)
            {
                int m = Mathf.RoundToInt(distanza.Value);
                if (m >= 1000) m = m / 100 * 100;
                if (m != s_metri) { s_metri = m; s_metriTesto = m >= 1000 ? $"{m / 1000},{m % 1000 / 100} km" : m + " m"; }
                wd = 34f * u + LargaRiga(s_metriTesto, 28f * u);
            }
            if (secondi >= 0f)
            {
                int t = Mathf.CeilToInt(secondi);
                if (t != s_secondi) { s_secondi = t; s_secondiTesto = $"{t / 60}:{t % 60:00}"; }
                wt = LargaScritta(s_secondiTesto, 27f * u);
            }
            if (wd <= 0f && wt <= 0f) return;
            float x = cx - (wd + wt + (wd > 0f && wt > 0f ? 44f * u : 0f)) * 0.5f;
            if (wd > 0f)
            {
                var m0 = GUI.matrix;
                var perno = new Vector2(x + 12f * u, y - 11f * u);
                GUIUtility.RotateAroundPivot(verso, perno);
                Scritta("▲", perno.x, perno.y + 13f * u, 26f * u, Azzurro, 0.5f);
                GUI.matrix = m0;
                Riga(s_metriTesto, x + 34f * u, y, 28f * u, Azzurro);
                x += wd + 44f * u;
            }
            // gli ultimi secondi battono
            if (wt > 0f)
            {
                float colpo = secondi <= 15f ? 1f + 0.22f * Mathf.Pow(1f - Mathf.Repeat(-secondi, 1f), 3f) : 1f;
                Scritta(s_secondiTesto, x + wt * 0.5f, y + 1f * u, 27f * u * colpo, Rosso, 0.5f);
            }
        }

        /// <summary>Titolo grande in mezzo allo schermo: sopra, in rosso, il nome in dialetto; sotto una riga, o il guadagno in verde.</summary>
        public static void Titolo(string titolo, string sopra, string sotto, Color colore, float y, float alfa)
        {
            if (!Adesso || string.IsNullOrEmpty(titolo)) return;
            float u = U, W = Screen.width, cx = W * 0.5f;
            var velo = Immagine("velo");
            if (velo != null)
            {
                GUI.color = new Color(1f, 1f, 1f, 0.55f * alfa);
                GUI.DrawTexture(new Rect(0f, y - 210f * u, W, 340f * u), velo);
                GUI.color = Color.white;
            }
            Color Con(Color c) { c.a *= alfa; return c; }
            if (titolo.Length > 34)      // una frase intera: si legge meglio nel carattere dei sottotitoli
            {
                Paragrafo(titolo, cx, y + 20f * u, W * 0.62f, 46f * u, Con(colore));
                y -= 40f * u;
            }
            else
            {
                float cap = 96f * u, larga = LargaScritta(titolo, cap);
                if (larga > W * 0.8f) cap *= W * 0.8f / larga;
                Scritta(titolo, cx, y, cap, Con(colore), 0.5f);
                Riga(sopra, cx, y - cap - 18f * u, 58f * u, Con(Rosso), 0.5f, Mano.Penna);
            }
            if (string.IsNullOrEmpty(sotto)) return;
            if (sotto[0] == '+' && sotto.Length < 12) Scritta(sotto, cx, y + 70f * u, 48f * u, Con(Verde), 0.5f);
            else Paragrafo(sotto, cx, y + 26f * u, W * 0.6f, 34f * u, Con(sotto[0] == '+' ? Verde : Color.white), true);
        }

        // ------------------------------------------------------------------ strumenti

        static readonly string[] s_numeri = new string[1000];
        /// <summary>Un numero intero senza creare una stringa nuova ogni volta.</summary>
        public static string Numero(int n)
        {
            if (n < 0 || n >= s_numeri.Length) return n.ToString();
            return s_numeri[n] ?? (s_numeri[n] = n.ToString());
        }

        /// <summary>"€12.450", "-€300": i punti ogni tre cifre, qualunque sia la lingua del computer.</summary>
        public static string Euro(int soldi)
        {
            string s = Mathf.Abs(soldi).ToString();
            for (int i = s.Length - 3; i > 0; i -= 3) s = s.Insert(i, ".");
            return (soldi < 0 ? "-€" : "€") + s;
        }

        /// <summary>Lo strumento in basso a destra. quanto: 0 a sinistra in basso, 1 a destra in basso. spia: 0 spenta, 1 gialla, 2 rossa che lampeggia.</summary>
        public static void Quadrante(string immagine, float quanto, int numero, string unita, int spia)
        {
            if (!Adesso) return;
            float u = U, cx = Screen.width - 172f * u, cy = Screen.height - 172f * u, lato = 276f * u;
            var fondo = Immagine(immagine);
            var lancetta = Immagine("lancetta");
            if (fondo == null || lancetta == null) return;
            GUI.DrawTexture(new Rect(cx - lato * 0.5f, cy - lato * 0.5f, lato, lato), fondo);
            var icona = spia > 0 ? Immagine("spia") : null;
            if (icona != null && (spia == 1 || Mathf.Repeat(Time.time, 0.6f) < 0.4f))
            {
                GUI.color = spia == 1 ? Tufo : Rosso;
                GUI.DrawTexture(new Rect(cx - 23f * u, cy - 70f * u, 46f * u, 46f * u), icona);
                GUI.color = Color.white;
            }
            Scritta(Numero(numero), cx, cy + 83f * u, 34f * u, Panna, 0.5f);
            Riga(unita, cx, cy + 103f * u, 17f * u, Tufo, 0.5f);
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(-135f + 270f * Mathf.Clamp01(quanto), new Vector2(cx, cy));
            GUI.DrawTexture(new Rect(cx - 14f * u, cy - lato * 0.5f, 28f * u, lato), lancetta);
            GUI.matrix = m0;
        }
    }
}
