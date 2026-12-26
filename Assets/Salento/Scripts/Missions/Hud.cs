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
    /// Niente si copre: ogni pezzo chiede il suo posto con <see cref="Posa"/> (o lo prende con <see cref="Occupa"/>) prima di disegnarsi.
    /// </summary>
    public static class Hud
    {
        public static readonly Color Tufo = new Color32(255, 219, 146, 255), Panna = new Color32(250, 240, 218, 255), Rosso = new Color32(240, 92, 70, 255),
            Verde = new Color32(150, 214, 110, 255), Azzurro = new Color32(150, 205, 255, 255), Spento = new Color32(70, 62, 56, 255);
        static readonly Color Nero = new Color32(14, 9, 6, 255);

        /// <summary>Quanto è grande la HUD: 1 su uno schermo a 1080 righe.</summary>
        public static float U => Mathf.Clamp(Mathf.Min(Screen.height * (Tocco.Attivo ? InMano : 1f) / 1080f, Screen.width / 1500f), 0.5f, 2.4f);
        /// <summary>Su un telefono tutto è più grande di un quarto: lo schermo è piccolo e sta in mano. In larghezza restano le stesse 1500 parti.</summary>
        const float InMano = 1.25f;
        /// <summary>Si disegna solo in questo passaggio di OnGUI: negli altri si può uscire subito.</summary>
        public static bool Adesso => Event.current.type == EventType.Repaint;

        // ------------------------------------------------------------------ posti

        /// <summary>I pezzi sullo schermo, dal più importante: chi viene dopo si sposta, o aspetta che si liberi il posto.</summary>
        public enum Posto
        {
            Pannello, Ruota,
            Tasto0, Tasto1, Tasto2, Tasto3, Tasto4, Tasto5, Tasto6, Tasto7, Tasto8, Tasto9, Tasto10, Tasto11,       // i pulsanti dei comandi a tocco, uno per uno (Tocco.cs)
            Stato, Stelle, Radar, Strumenti, Telefono, Mirino, Obiettivo, Umore, Sottotitoli, Allarme, Cartello, Titolo, Salire, Luogo, Radio, Partite,
            Avviso, Esiti, Logo, NomeMezzo, NomePaese, Comandi, Guida, Misure, Colpo, Colpo2, Colpo3, Colpo4, Frasi, Quanti
        }

        static readonly Rect[] s_posti = new Rect[(int)Posto.Quanti];
        static readonly int[] s_quando = new int[(int)Posto.Quanti];      // il fotogramma in cui ognuno si è disegnato
        static float Aria => 10f * U;

        /// <summary>Il pezzo è sullo schermo (in questo fotogramma o in quello prima: l'ordine degli OnGUI non è fisso).</summary>
        public static bool Preso(Posto chi) => s_quando[(int)chi] == Time.frameCount || s_quando[(int)chi] == Time.frameCount - 1;

        /// <summary>Segna un pezzo che sta sempre nello stesso posto. Falso se lì, in questo fotogramma, si è già disegnato uno meno importante:
        /// dal prossimo si sposta lui, fino ad allora non ci si disegna sopra.</summary>
        public static bool Occupa(Posto chi, Rect r)
        {
            s_posti[(int)chi] = r;
            s_quando[(int)chi] = Time.frameCount;
            for (int i = (int)chi + 1; i < (int)Posto.Quanti; i++) if (s_quando[i] == Time.frameCount && s_posti[i].Overlaps(r)) return false;
            return true;
        }

        static int Urta(Rect r, int fino)
        {
            float a = Aria * 0.95f;
            var largo = new Rect(r.x - a, r.y - a, r.width + 2f * a, r.height + 2f * a);
            for (int i = 0; i < fino; i++) if (Preso((Posto)i) && s_posti[i].Overlaps(largo)) return i;
            return -1;
        }

        /// <summary>Per quello che si muove sullo schermo (frasi sopra le persone, archi dei colpi): vero se lì non c'è niente di più importante di 'chi'.</summary>
        public static bool Libero(Rect r, Posto chi = Posto.Frasi) => Urta(r, (int)chi) < 0;

        /// <summary>Cerca posto a un pezzo che vorrebbe stare in r: se c'è già uno più importante si sposta in giù (verso 1) o in su (-1),
        /// o rinuncia (0). Falso = non c'è posto fra le due altezze: non si disegna, e chi ha un tempo aspetta.</summary>
        public static bool Posa(Posto chi, ref Rect r, int verso, float dallAlto = 0f, float alFondo = float.MaxValue)
        {
            for (int giri = 0; giri < (int)Posto.Quanti; giri++)
            {
                if (r.y < dallAlto || r.yMax > Mathf.Min(alFondo, Screen.height)) return false;
                int i = Urta(r, (int)chi);
                if (i < 0) return Occupa(chi, r);
                if (verso == 0) return false;
                r.y = verso > 0 ? s_posti[i].yMax + Aria : s_posti[i].y - Aria - r.height;
            }
            return false;
        }

        /// <summary>Quanto può essere larga una cosa in mezzo allo schermo senza arrivare alle stelle e ai loro avvisi, o al telefono.</summary>
        public static float LargoInMezzo
        {
            get
            {
                float largo = Screen.width * 0.8f;
                if (Preso(Posto.Stelle)) largo = Fino(Posto.Stelle);
                return Preso(Posto.Telefono) ? Mathf.Min(largo, Fino(Posto.Telefono)) : largo;
            }
        }
        static float Fino(Posto chi) => 2f * (s_posti[(int)chi].x - Screen.width * 0.5f - 2f * Aria);

        /// <summary>Il centro di un pezzo largo 'larga' che vorrebbe stare in mezzo allo schermo, fra y e y + alto. Coi comandi a tocco, se a
        /// quell'altezza ci sono i pulsanti del pollice destro, si scosta a sinistra quanto basta per non finirci sotto: un invito che non
        /// trova posto non si disegna, e col tocco vorrebbe dire non poterlo premere. Senza tocco è sempre il mezzo dello schermo.</summary>
        public static float Mezzo(float larga, float y, float alto)
        {
            float cx = Screen.width * 0.5f;
            if (!Tocco.Mostra) return cx;
            Rect p = Tocco.Ingombro;
            if (p.width <= 0f || y + alto < p.y - Aria) return cx;
            return Mathf.Max(Mathf.Min(cx, p.x - Aria - larga * 0.5f), Screen.safeArea.xMin + Aria + larga * 0.5f);
        }

        /// <summary>Quanto può essere largo quel pezzo: tutto lo schermo, o coi comandi a tocco lo spazio a sinistra dei pulsanti.</summary>
        public static float LargoLibero(float y, float alto)
        {
            if (!Tocco.Mostra) return Screen.width;
            Rect p = Tocco.Ingombro;
            return p.width <= 0f || y + alto < p.y - Aria ? Screen.width : p.x - Screen.safeArea.xMin - 2f * Aria;
        }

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

        /// <summary>Scritta di tufo che va a capo fra le parole; y è il bordo di sopra. Restituisce quanto è alta.</summary>
        public static float ScrittaACapo(string s, float x, float y, float larga, float maiuscola, Color colore, bool disegna = true)
        {
            if (string.IsNullOrEmpty(s)) return 0f;
            float passo = maiuscola * 1.42f, y0 = y;
            while (s.Length > 0)
            {
                int fine = s.Length;
                while (LargaScritta(s.Substring(0, fine), maiuscola) > larga)
                {
                    int spazio = s.LastIndexOf(' ', fine - 1);
                    if (spazio <= 0) break;
                    fine = spazio;
                }
                string riga = s.Substring(0, fine);
                float l = LargaScritta(riga, maiuscola), k = l > larga ? larga / l : 1f;
                if (disegna) Scritta(riga, x, y + maiuscola * 1.12f, maiuscola * k, colore);
                y += passo;
                s = s.Substring(fine).TrimStart();
            }
            return y - y0;
        }

        // ------------------------------------------------------------------ testo

        public enum Mano { Forte, Corsivo, Penna, Piana, Stampante }
        static readonly string[] s_caratteri = { "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-MediumItalic", "OleoScript-Bold", "BarlowSemiCondensed-Medium", "CartaTermica" };
        static readonly GUIStyle[] s_stili = new GUIStyle[5];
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
                    font = Resources.Load<Font>("Salento/Hud/" + s_caratteri[(int)mano]),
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

        /// <summary>Quanto è alto un <see cref="Paragrafo"/>.</summary>
        public static float AltoParagrafo(string s, float larga, float corpo, Mano mano = Mano.Forte)
        {
            if (string.IsNullOrEmpty(s)) return 0f;
            var st = Stile(mano, corpo, true);
            s_testo.text = Nudo(s);
            return st.CalcHeight(s_testo, larga);
        }

        /// <summary>Il carattere, per chi disegna le scritte per conto suo (i nomi sulla mappa, che girano con le vie).</summary>
        public static Font Carattere(Mano mano) => Stile(mano, 20f, false).font;

        /// <summary>Testo senza contorno, per i pannelli dei menu: sta dentro r, e se è troppo lungo rimpicciolisce.</summary>
        public static void Testo(string s, Rect r, float corpo, Color colore, TextAnchor dove = TextAnchor.MiddleLeft, Mano mano = Mano.Forte, bool aCapo = false)
        {
            if (string.IsNullOrEmpty(s) || !Adesso) return;
            if (aCapo) { for (int i = 0; i < 8 && AltoParagrafo(s, r.width, corpo, mano) > r.height + 1f; i++) corpo *= 0.94f; }
            else
            {
                float w = LargaRiga(s, corpo, mano);
                if (w > r.width) corpo *= r.width / w;
            }
            var st = Stile(mano, corpo, aCapo);
            st.alignment = dove;
            st.normal.textColor = colore;
            GUI.Label(new Rect(Mathf.Round(r.x), Mathf.Round(r.y), Mathf.Ceil(r.width) + (aCapo ? 0f : 2f), Mathf.Round(r.height)), s, st);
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

        static readonly Dictionary<int, Texture2D> s_armi = new Dictionary<int, Texture2D>();

        /// <summary>"850 m", "3,2 km".</summary>
        public static string Metri(int m) => m >= 1000 ? $"{m / 1000},{m % 1000 / 100} km" : m + " m";

        /// <summary>Il disegno di un'arma, dal suo numero (arma_346.png); null se non c'è.</summary>
        public static Texture2D Arma(int id)
        {
            if (!s_armi.TryGetValue(id, out var t)) s_armi[id] = t = Immagine("arma_" + id);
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

        // le icone di tasti.png, coi nomi che dà Comandi: una riga per dispositivo, nello stesso ordine di Tools/genera_hud.py
        static readonly string[][] s_iconeTasti =
        {
            new[] { "X", "Cerchio", "Quadrato", "Triangolo", "L1", "R1", "L2", "R2", "R3", "Levetta sx", "Levetta dx", "Croce", "Croce su", "Croce giù", "Croce destra", "Croce sinistra" },
            new[] { "A", "B", "X", "Y", "LB", "RB", "LT", "RT", "Levetta dx premuta", "Levetta sx", "Levetta dx", "Croce", "Croce su", "Croce giù", "Croce destra", "Back", "Start", "Croce sinistra" },
            new[] { "Click sx", "Click dx", "Mouse", "Rotellina", "Frecce", "Freccia su", "Freccia giù", "Frecce ai lati" },
        };
        const int ColonneTasti = 18;

        static int RigaTasti(bool pad) => !pad ? 2 : Comandi.PlayStation ? 0 : 1;

        /// <summary>Un tasto: l'icona del pulsante o del mouse, o il tasto della tastiera col suo nome sopra. yc è il centro.
        /// Restituisce la larghezza. pad: di chi è il nome ("X" e "Y" ci sono su tutti e due); se non si dice, del dispositivo in uso.</summary>
        public static float Tasto(string nome, float x, float yc, float alto, float alfa = 1f, bool? pad = null)
        {
            bool delPad = pad ?? Comandi.UsaPad;
            float u = alto / 38f, larga = LargaTasto(nome, alto, pad);
            if (!Adesso) return larga;
            if (pad == null && Tocco.Mostra)
            {
                // col tocco non c'è un tasto da nominare: un dito, e chi disegna l'invito lo rende toccabile (Tocco.Zona)
                float lato = Mathf.Round(alto * 1.2f);
                Tocco.SimboloTocca(new Rect(Mathf.Round(x + (larga - lato) * 0.5f), Mathf.Round(yc + u - lato * 0.5f), lato, lato), alfa);
                return larga;
            }
            int riga = RigaTasti(delPad), icona = System.Array.IndexOf(s_iconeTasti[riga], nome);
            var foglio = icona < 0 ? null : Immagine("tasti");
            if (foglio != null)
            {
                // più alta di un tasto: attorno al pulsante la casella è vuota
                float lato = Mathf.Round(alto * 1.5f);
                GUI.color = new Color(1f, 1f, 1f, alfa);
                GUI.DrawTextureWithTexCoords(new Rect(Mathf.Round(x + (larga - lato) * 0.5f), Mathf.Round(yc + u - lato * 0.5f), lato, lato), foglio,
                    new Rect(icona / (float)ColonneTasti, (2 - riga) / 3f, 1f / ColonneTasti, 1f / 3f));
                GUI.color = Color.white;
                return larga;
            }
            float y = Mathf.Round(yc - alto * 0.5f);
            Color C(float r, float g, float b) => new Color(r, g, b, alfa);
            if (delPad)
            {
                // i pulsanti che si chiamano con una parola (Share, Options): una capsula scura come le icone
                var q = new Rect(x, y + 3f * u, larga, alto - 4f * u);
                Arrotondato(q, C(0.12f, 0.12f, 0.12f), q.height * 0.5f);
                Arrotondato(new Rect(q.x + 2.5f * u, q.y + 2.5f * u, q.width - 5f * u, q.height - 5f * u), C(0.55f, 0.55f, 0.55f), q.height * 0.5f - 2.5f * u);
                Arrotondato(new Rect(q.x + 5f * u, q.y + 5f * u, q.width - 10f * u, q.height - 10f * u), C(0.36f, 0.36f, 0.36f), q.height * 0.5f - 5f * u);
                var sp = Stile(Mano.Forte, alto * 0.58f, false);
                sp.alignment = TextAnchor.MiddleCenter;
                sp.normal.textColor = C(0.96f, 0.96f, 0.96f);
                GUI.Label(new Rect(q.x, q.y - 1f * u, larga, q.height), nome, sp);
                return larga;
            }
            Arrotondato(new Rect(x, y, larga, alto + 5f * u), C(0.055f, 0.035f, 0.024f), 9f * u);
            Arrotondato(new Rect(x + 3f * u, y + 3f * u, larga - 6f * u, alto - 1f * u), C(0.69f, 0.573f, 0.392f), 7f * u);
            Arrotondato(new Rect(x + 3f * u, y + 3f * u, larga - 6f * u, alto - 6f * u), C(0.98f, 0.933f, 0.824f), 7f * u);
            var st = Stile(Mano.Forte, alto * 0.74f, false);
            st.alignment = TextAnchor.MiddleCenter;
            st.normal.textColor = C(0.157f, 0.094f, 0.055f);
            GUI.Label(new Rect(x, y, larga, alto - 1f * u), nome, st);
            return larga;
        }

        public static float LargaTasto(string nome, float alto, bool? pad = null)
        {
            if (pad == null && Tocco.Mostra) return alto * 1.24f;
            bool delPad = pad ?? Comandi.UsaPad;
            if (System.Array.IndexOf(s_iconeTasti[RigaTasti(delPad)], nome) >= 0) return alto * 1.24f;
            return delPad ? LargaRiga(nome, alto * 0.58f) + alto * 0.8f : Mathf.Max(alto, LargaRiga(nome, alto * 0.74f) + alto * 0.5f);
        }

        static float LargoInvito(KeyCode tasto, string testo, float corpo) => LargaTasto(Comandi.Nome(tasto), corpo * 1.15f) + corpo * 0.42f + LargaRiga(testo, corpo);

        static void Invito(KeyCode tasto, string testo, float cx, float yc, float corpo, float largaZona = 0f)
        {
            string nome = Comandi.Nome(tasto);
            float larga = LargoInvito(tasto, testo, corpo), x = cx - larga * 0.5f;
            // col tocco tutto l'invito è un pulsante. Più righe una sotto l'altra si toccano larghe uguali (largaZona): fra due zone
            // uguali che si accavallano Tocco dà il dito a quella col centro più vicino, e una riga corta non ne ruba a una lunga
            float lz = Mathf.Max(larga, largaZona);
            Tocco.Zona(new Rect(cx - lz * 0.5f, yc - corpo * 0.75f, lz, corpo * 1.5f), tasto);
            x += Tasto(nome, x, yc, corpo * 1.15f) + corpo * 0.42f;
            Riga(testo, x, yc + corpo * 0.36f, corpo, Color.white);
        }

        /// <summary>"[F] Sali su Fiet Pandora", in basso al centro: sopra i sottotitoli, se qualcuno parla.</summary>
        public static void Invito(KeyCode tasto, string testo)
        {
            if (!Adesso || PlayerController.TelefonoAperto) return;      // col telefono in mano la croce del pad sceglie lì
            Tocco.Invitato(tasto);      // anche se poi l'invito non trova posto: col tocco "sali" ha il suo pulsante
            float u = U, corpo = 33f * u, larga = LargoInvito(tasto, testo, corpo), alto = 48f * u;
            float y = Screen.height - 190f * u - alto;
            float troppo = larga / Mathf.Min(Screen.width - 780f * u, LargoLibero(y, alto));        // fra il radar e il quadrante
            if (troppo > 1f) { corpo /= troppo; larga /= troppo; }
            var r = new Rect(Mezzo(larga, y, alto) - larga * 0.5f, y, larga, alto);
            if (Posa(Posto.Salire, ref r, -1, Screen.height * 0.3f)) Invito(tasto, testo, r.center.x, r.center.y - 2f * u, corpo);
        }

        static readonly KeyCode[] s_unTasto = new KeyCode[1];
        static readonly string[] s_unaAzione = new string[1];

        /// <summary>L'invito davanti a un luogo o a chi dà una missione: titolo, che cosa è, e il tasto.</summary>
        public static void InvitoLuogo(string titolo, Color colore, string sotto, KeyCode tasto, string azione)
        {
            s_unTasto[0] = tasto;
            s_unaAzione[0] = azione;
            InvitoLuogo(titolo, colore, sotto, s_unTasto, s_unaAzione, 1);
        }

        /// <summary>Lo stesso, quando si può fare più di una cosa: una riga per tasto.</summary>
        public static void InvitoLuogo(string titolo, Color colore, string sotto, KeyCode[] tasti, string[] azioni, int quante)
        {
            if (!Adesso || PlayerController.TelefonoAperto) return;
            float u = U, posto = 700f * u, cx = Screen.width * 0.5f;
            float corpo = 40f * u * Mathf.Min(1f, posto / Mathf.Max(1f, LargaRiga(titolo, 40f * u, Mano.Penna)));
            float hs = AltoParagrafo(sotto, posto, 27f * u), alto = 60f * u + hs + 48f * u * quante;
            float larga = Mathf.Max(LargaRiga(titolo, corpo, Mano.Penna), Mathf.Min(posto, LargaRiga(sotto, 27f * u)));
            for (int i = 0; i < quante; i++) larga = Mathf.Max(larga, LargoInvito(tasti[i], azioni[i], 30f * u));
            cx = Mezzo(larga, Screen.height * 0.62f - 44f * u, alto);
            var r = new Rect(cx - larga * 0.5f, Screen.height * 0.62f - 44f * u, larga, alto);
            if (!Posa(Posto.Luogo, ref r, -1, Screen.height * 0.3f)) return;
            Riga(titolo, cx, r.y + 44f * u, corpo, colore, 0.5f, Mano.Penna);
            Paragrafo(sotto, cx, r.y + 56f * u, posto, 27f * u, Color.white, true);
            for (int i = 0; i < quante; i++) Invito(tasti[i], azioni[i], cx, r.y + 60f * u + hs + (24f + 48f * i) * u, 30f * u, larga);
        }

        /// <summary>Una riga in alto, sotto l'obiettivo: avvisi del lavoro, del jet. Falso se per ora non c'è posto.</summary>
        public static bool Avviso(Posto chi, string testo, Color colore, float corpo)
        {
            if (!Adesso || string.IsNullOrEmpty(testo)) return true;
            if (s_quando[(int)chi] == Time.frameCount) return false;       // c'è già un altro avviso
            float u = U, posto = Mathf.Min(Screen.width * 0.6f, LargoInMezzo), alto = AltoParagrafo(testo, posto, corpo * u), larga = Mathf.Min(posto, LargaRiga(testo, corpo * u));
            float cx = Mezzo(larga, Screen.height * 0.15f, alto);
            var r = new Rect(cx - larga * 0.5f, Screen.height * 0.15f, larga, alto);
            if (!Posa(chi, ref r, 1, 0f, Screen.height * 0.62f)) return false;
            Paragrafo(testo, cx, r.y, posto, corpo * u, colore, true);
            return true;
        }

        // ------------------------------------------------------------------ obiettivo e titoli

        static int s_metri = -1, s_secondi = -1;
        static string s_metriTesto, s_secondiTesto;

        /// <summary>Come sta chi viaggia col giocatore: il nome e una barra che si riempie, sotto l'obiettivo. Verso la fine lampeggia.</summary>
        public static void Umore(string nome, float quanto)
        {
            if (!Adesso) return;
            float u = U, scritta = LargaRiga(nome, 26f * u), larga = scritta + 254f * u;
            var r = new Rect((Screen.width - larga) * 0.5f, 22f * u, larga, 28f * u);
            if (!Posa(Posto.Umore, ref r, 1, 0f, Screen.height * 0.4f)) return;
            Riga(nome, r.x, r.y + 23f * u, 26f * u, Panna);
            var colore = Color.Lerp(Color.Lerp(Verde, Tufo, quanto * 2f), Rosso, quanto * 2f - 1f);
            if (quanto > 0.75f) colore = Color.Lerp(colore, Color.white, 0.2f + 0.2f * Mathf.Sin(Time.time * 12f));
            Barra(new Rect(r.x + scritta + 14f * u, r.y + 3f * u, 240f * u, 22f * u), quanto, 0f, colore, u);
        }

        /// <summary>L'obiettivo in alto al centro; sotto, la distanza con la freccia che punta lì e il tempo che resta.</summary>
        /// <param name="verso">Dov'è rispetto alla visuale, in gradi (0 davanti, 90 a destra).</param>
        public static void Obiettivo(string testo, float? distanza, float verso, float secondi)
        {
            if (!Adesso) return;
            float u = U, cx = Screen.width * 0.5f, y = 22f * u, posto = Screen.width - 1010f * u, alto = AltoParagrafo(testo, posto, 34f * u);
            bool riga = distanza.HasValue || secondi >= 0f;
            float larga = Mathf.Max(Mathf.Min(posto, LargaRiga(testo, 34f * u)), 300f * u);
            if (!Occupa(Posto.Obiettivo, new Rect(cx - larga * 0.5f, y, larga, alto + (riga ? 46f * u : 0f)))) return;
            Paragrafo(testo, cx, y, posto, 34f * u, Color.white, true);
            y += alto + 38f * u;

            float wd = 0f, wt = 0f;
            if (distanza.HasValue)
            {
                int m = Mathf.RoundToInt(distanza.Value);
                if (m >= 1000) m = m / 100 * 100;
                if (m != s_metri) { s_metri = m; s_metriTesto = Metri(m); }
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
                Scritta(s_secondiTesto, x + wt * 0.5f, y + (1f + 13.5f * (colpo - 1f)) * u, 27f * u * colpo, Rosso, 0.5f);     // batte dal centro: non tocca la riga sopra
            }
        }

        /// <summary>Titolo grande, sopra il centro dello schermo: sopra, in rosso, il nome in dialetto; sotto una riga, o il guadagno in verde.
        /// Falso se per ora non c'è posto.</summary>
        public static bool Titolo(Posto chi, string titolo, string sopra, string sotto, Color colore, float alfa)
        {
            if (!Adesso || string.IsNullOrEmpty(titolo)) return true;
            if (chi == Posto.Titolo && Preso(Posto.Cartello)) return false;         // un titolo alla volta: prima "Arrestato", poi "Missione fallita"
            float u = U, W = Screen.width, cx = W * 0.5f, posto = LargoInMezzo - (Preso(Posto.Stelle) ? 60f * U : 0f);
            posto = Mathf.Min(posto, LargoLibero(Screen.height * 0.37f, Screen.height * 0.2f));
            bool frase = titolo.Length > 34, premio = !string.IsNullOrEmpty(sotto) && sotto[0] == '+' && sotto.Length < 12;      // una frase intera si legge meglio nel carattere dei sottotitoli
            float cap = 96f * u, penna = 58f * u, hSopra = 0f, hTitolo, larga, sub = Mathf.Min(posto, W * 0.6f);
            if (frase) { larga = Mathf.Min(posto, W * 0.62f); hTitolo = AltoParagrafo(titolo, larga, 46f * u); }
            else
            {
                larga = LargaScritta(titolo, cap);
                if (larga > posto) { cap *= posto / larga; larga = posto; }
                if (!string.IsNullOrEmpty(sopra))
                {
                    float l = LargaRiga(sopra, penna, Mano.Penna);
                    if (l > posto) { penna *= posto / l; l = posto; }
                    larga = Mathf.Max(larga, l); hSopra = penna + 10f * u;
                }
                hTitolo = cap * 1.4f;             // sopra ci stanno gli accenti, sotto la coda della Q
            }
            float hSotto = string.IsNullOrEmpty(sotto) ? 0f : premio ? 66f * u : AltoParagrafo(sotto, sub, 34f * u) + 6f * u;
            if (hSotto > 0f && !premio) larga = Mathf.Max(larga, Mathf.Min(sub, LargaRiga(sotto, 34f * u)));

            cx = Mezzo(larga, Screen.height * 0.37f - cap * 1.2f - hSopra, hSopra + hTitolo + hSotto);
            var r = new Rect(cx - larga * 0.5f, Screen.height * 0.37f - cap * 1.2f - hSopra, larga, hSopra + hTitolo + hSotto);
            if (!Posa(chi, ref r, 1, 0f, Screen.height * 0.82f)) return false;
            Color Con(Color c) { c.a *= alfa; return c; }
            var velo = Immagine("velo");
            if (velo != null)
            {
                GUI.color = new Color(1f, 1f, 1f, 0.55f * alfa);
                GUI.DrawTexture(new Rect(r.x - 100f * u, r.y - 40f * u, r.width + 200f * u, r.height + 80f * u), velo);
                GUI.color = Color.white;
            }
            if (hSopra > 0f) Riga(sopra, cx, r.y + penna, penna, Con(Rosso), 0.5f, Mano.Penna);
            float y = r.y + hSopra + hTitolo;
            if (frase) Paragrafo(titolo, cx, y, Mathf.Min(posto, W * 0.62f), 46f * u, Con(colore));
            else Scritta(titolo, cx, y - cap * 0.2f, cap, Con(colore), 0.5f);
            if (premio) Scritta(sotto, cx, y + 54f * u, 48f * u, Con(Verde), 0.5f);
            else if (hSotto > 0f) Paragrafo(sotto, cx, y + 2f * u, sub, 34f * u, Con(sotto[0] == '+' ? Verde : Color.white), true);
            return true;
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
        public static string Euro(int soldi) => (soldi < 0 ? "-€" : "€") + Migliaia(Mathf.Abs(soldi));

        /// <summary>"12.450": un numero coi punti ogni tre cifre.</summary>
        public static string Migliaia(int n)
        {
            string s = n.ToString();
            for (int i = s.Length - 3; i > 0; i -= 3) s = s.Insert(i, ".");
            return s;
        }

        /// <summary>Quanto si è guadagnato o perso: "+€50", "-€300".</summary>
        public static string Bilancio(int soldi) => soldi >= 0 ? "+" + Euro(soldi) : Euro(soldi);

        /// <summary>Lo strumento in basso a destra. quanto: 0 a sinistra in basso, 1 a destra in basso. spia: 0 spenta, 1 gialla, 2 rossa che lampeggia.</summary>
        public static void Quadrante(string immagine, float quanto, int numero, string unita, int spia)
        {
            if (!Adesso) return;
            float u = U, cx = Screen.width - 172f * u, cy = Screen.height - 172f * u, lato = 276f * u;
            var fondo = Immagine(immagine);
            var lancetta = Immagine("lancetta");
            if (fondo == null || lancetta == null) return;
            Occupa(Posto.Strumenti, new Rect(cx - 186f * u, cy - 140f * u, 326f * u, 280f * u));
            GUI.DrawTexture(new Rect(cx - lato * 0.5f, cy - lato * 0.5f, lato, lato), fondo);
            var icona = spia > 0 ? Immagine("spia") : null;
            if (icona != null && (spia == 1 || Mathf.Repeat(Time.time, 0.6f) < 0.4f))
            {
                GUI.color = spia == 1 ? Tufo : Rosso;
                GUI.DrawTexture(new Rect(cx - 181f * u, cy + 88f * u, 46f * u, 46f * u), icona);     // fuori dal quadrante, dove non passa la lancetta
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
