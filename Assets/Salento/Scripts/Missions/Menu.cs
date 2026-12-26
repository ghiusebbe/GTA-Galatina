using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// I menu del gioco (diario, negozi, officina, treno...) in OnGUI, con la stessa mano della HUD: la cornice è il legno del
    /// tamburello, i titoli sono di tufo, la voce scelta è dorata, in fondo ci sono i tasti disegnati. Misure come in <see cref="Hud"/>.
    ///
    /// Si usano uguale con tutto: mouse (passare sopra sceglie, il clic conferma, la rotellina scorre), tastiera (frecce o WASD, Invio) e
    /// pad (croce o levetta, A). Q ed E, o LB e RB, cambiano scheda. Esc chiude: lo guarda chi ha aperto il menu.
    /// Col tocco (<see cref="Tocco"/>) il dito è il clic: schede, voci e tasti in fondo si toccano, un elenco lungo si fa scorrere
    /// strisciandoci sopra, e una sua riga si preme quando il dito si alza senza essersi mosso.
    ///
    /// Uso, a ogni OnGUI: <c>var r = Menu.Apri(...)</c>, poi <c>Schede</c>, <c>Elenco</c> e <c>Voce</c>, <c>Regola</c>, <c>Bottone</c>, in fondo <c>Comando</c>,
    /// e alla fine <c>Menu.Chiudi()</c>. Una voce restituisce vero quando viene premuta. Niente si sovrappone: ogni cosa sta nel suo
    /// rettangolo e i testi lunghi si stringono.
    /// </summary>
    public static class Menu
    {
        /// <summary>Colori delle scritte: sulla voce scelta, dei testi secondari, delle voci che non si possono usare.</summary>
        public static readonly Color Inchiostro = new Color32(46, 27, 15, 255), Tenue = new Color32(203, 187, 160, 255), Ferma = new Color32(128, 114, 98, 255);
        static readonly Color s_fondo = new Color32(34, 24, 18, 252), s_riga = new Color(1f, 0.92f, 0.78f, 0.06f), s_filo = new Color(1f, 0.86f, 0.57f, 0.28f);

        const float Margine = 64f;      // dal bordo del legno a dove si scrive: dentro ci stanno i sonagli
        static float U => Hud.U;

        // ------------------------------------------------------------------ scelta: mouse, tastiera, pad

        static object s_chiave;
        static int s_scheda, s_scelta, s_indice, s_letto = -1, s_visto = -9, s_lato, s_cambia;
        static bool s_conferma, s_premi, s_segui, s_libero, s_fila;
        static Vector2 s_mouse;
        static readonly List<(Rect r, bool vede, bool regola)> s_posti = new List<(Rect r, bool vede, bool regola)>(), s_nuovi = new List<(Rect r, bool vede, bool regola)>();

        /// <summary>Il numero della voce scelta, contando tutte quelle del menu.</summary>
        public static int Scelta => s_scelta;
        /// <summary>Quante voci sono già state messe: il numero che avrà la prossima.</summary>
        public static int Prossima => s_indice;
        /// <summary>Il menu (o la scheda) è comparso adesso: il momento per scegliere una voce diversa dalla prima.</summary>
        public static bool AppenaAperto { get; private set; }
        public static void Scegli(int voce) { s_scelta = voce; s_segui = true; }

        /// <summary>Per chi disegna da sé tutto lo schermo (il terminale SalentoBet): legge mouse, tastiera e pad. Poi ogni pulsante è un
        /// <see cref="Tocca"/>, e alla fine <see cref="Chiudi"/>. Di lato la scelta va anche alle righe più in alto o più in basso.</summary>
        public static void Inizia(object chiave)
        {
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, Screen.width, Screen.height));
            Leggi(chiave, 0);
            s_libero = true;
        }

        /// <summary>Per le pagine a due colonne piene di <see cref="Regola"/> e <see cref="Livello"/>, dove di lato si cambia il valore: su e giù
        /// si passa da una voce alla prossima, finita una colonna si va all'altra. Si chiama a ogni OnGUI, dopo <see cref="Apri"/>.</summary>
        public static void InFila() => s_fila = true;

        /// <summary>Q ed E (o LB e RB) con <see cref="Inizia"/>: -1 alla pagina prima, 1 a quella dopo.</summary>
        public static int CambioPagina()
        {
            if (Event.current.type != EventType.Repaint) return 0;
            int c = s_cambia;
            s_cambia = 0;
            if (c != 0) SalentoAudio.PlayUi("hit");
            return c;
        }

        /// <summary>I passi di lato su una cosa messa con regola: -1 cala, 1 cresce.</summary>
        public static int Lato(bool scelta)
        {
            if (!scelta || Event.current.type != EventType.Repaint) return 0;
            int c = s_lato;
            s_lato = 0;
            if (c != 0) SalentoAudio.PlayUi("hit");
            return c;
        }

        static void Leggi(object chiave, int scheda)
        {
            var e = Event.current;
            bool chiuso = s_visto < Time.frameCount - 1, nuovo = chiuso || !Equals(chiave, s_chiave) || scheda != s_scheda;
            s_visto = Time.frameCount;
            s_indice = 0;
            if (nuovo) { s_libero = s_fila = false; s_tiene = -1; }
            s_elenco = false;
            if (nuovo || e.type == EventType.MouseDown) s_dito = s_ditoGiu = false;       // un dito nuovo: se è di un elenco lo dice Elenco
            if (e.type == EventType.Repaint) s_nuovi.Clear();
            if (nuovo)
            {
                s_chiave = chiave; s_scheda = scheda;
                s_scelta = s_scorri = 0;
                s_posti.Clear();
                s_segui = s_trascina = false;
            }
            AppenaAperto = nuovo || (AppenaAperto && s_letto == Time.frameCount);
            if (s_letto != Time.frameCount)
            {
                // l'input si legge una volta per fotogramma; quello con cui si è aperto il menu non conta
                s_letto = Time.frameCount;
                var passo = Comandi.PassoMenu();
                s_lato = s_cambia = 0;
                s_conferma = s_premi;
                s_premi = false;
                if (!nuovo)
                {
                    if (passo != Vector2Int.zero) Sposta(passo);
                    s_conferma |= Comandi.Giu(KeyCode.Return) || Comandi.Giu(KeyCode.KeypadEnter);
                    s_cambia = Comandi.Giu(KeyCode.Q) ? -1 : Input.GetKeyDown(KeyCode.E) || Comandi.Giu(KeyCode.Plus) ? 1 : 0;
                }
            }
            // il mouse sceglie solo quando si muove: fermo sopra una voce non ruba la scelta alle frecce
            if (e.type == EventType.Repaint)
            {
                bool mosso = (e.mousePosition - s_mouse).sqrMagnitude > 1f;
                s_mouse = e.mousePosition;
                if (mosso && !nuovo && !Comandi.UsaPad)
                    for (int i = 0; i < s_posti.Count; i++) if (s_posti[i].vede && s_posti[i].r.Contains(s_mouse)) s_scelta = i;
            }
        }

        /// <summary>Alla voce più vicina in quella direzione. Su una <see cref="Regola"/> i passi di lato cambiano il valore: se ne esce su e giù.</summary>
        static void Sposta(Vector2Int passo)
        {
            int n = s_posti.Count;
            if (n == 0) return;
            if (s_scelta >= n) s_scelta = n - 1;
            var io = s_posti[s_scelta].r;
            bool regola = s_posti[s_scelta].regola;
            if (regola && passo.x != 0) { s_lato = passo.x; return; }
            if (s_fila)
            {
                s_scelta = (s_scelta + passo.x + passo.y + n) % n;
                s_segui = true;
                SalentoAudio.PlayUi("hit");
                return;
            }
            int migliore = -1;
            float punti = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                if (i == s_scelta) continue;
                var lui = s_posti[i].r;
                var d = lui.center - io.center;
                float avanti = passo.x != 0 ? d.x * passo.x : d.y * passo.y, lato = passo.x != 0 ? Mathf.Abs(d.y) : Mathf.Abs(d.x);
                if (s_libero)
                {
                    // conta quanto è fuori strada: zero per chi sta nella stessa riga o colonna, anche solo in parte
                    float fuori = passo.x != 0 ? Mathf.Max(lui.y - io.yMax, io.y - lui.yMax) : Mathf.Max(lui.x - io.xMax, io.x - lui.xMax);
                    if (avanti < 4f || (fuori <= 0f && (passo.x != 0 ? Mathf.Max(lui.x - io.xMax, io.x - lui.xMax) : Mathf.Max(lui.y - io.yMax, io.y - lui.yMax)) < -2f)) continue;
                    float costo = avanti + Mathf.Max(0f, fuori) * 3f + lato * 0.1f;
                    if (costo < punti) { punti = costo; migliore = i; }
                    continue;
                }
                if (avanti < 4f || (passo.x != 0 && lato > io.height * 0.6f)) continue;       // di lato: solo sulla stessa riga
                float p = avanti + lato * 0.35f;
                if (p < punti) { punti = p; migliore = i; }
            }
            if (migliore >= 0) s_scelta = migliore;
            else if (passo.x != 0 || (s_libero && !regola)) return;
            else if (regola) s_scelta = (s_scelta + passo.y + n) % n;       // niente sotto: a quella accanto
            else s_scelta = passo.y > 0 ? 0 : n - 1;       // in fondo si riparte dall'altra parte
            s_segui = true;
            SalentoAudio.PlayUi("hit");
        }

        /// <summary>Mette una cosa che si può scegliere e premere, senza disegnarla: vero quando viene premuta.</summary>
        public static bool Tocca(Rect r, bool vede, bool attiva, out bool scelta, bool regola = false)
        {
            int i = s_indice++;
            var e = Event.current;
            bool premuta = false;
            if (e.type == EventType.Repaint)
            {
                s_nuovi.Add((r, vede, regola));
                if (i == s_scelta && s_conferma) { s_conferma = false; premuta = true; }
            }
            else if (vede && (Sfiora(r) ? Rilasciato(r) : Cliccato(r))) { s_scelta = i; premuta = true; }
            scelta = i == s_scelta;
            if (!premuta || !attiva) return false;
            SalentoAudio.PlayUi("hit");
            return true;
        }

        static bool Cliccato(Rect r)
        {
            var e = Event.current;
            if (e.type != EventType.MouseDown || e.button != 0 || !r.Contains(e.mousePosition)) return false;
            if (Tocco.Preso) return false;      // quel dito ha già toccato un invito o un pulsante: non preme anche la voce che gli è comparsa sotto
            e.Use();
            s_dito = s_ditoGiu = false;         // il dito ha premuto una freccia o una tacca dentro l'elenco: non lo scorre e non preme la riga
            return true;
        }

        /// <summary>Col tocco, una cosa dentro l'elenco: non si preme quando il dito si posa (potrebbe voler scorrere), ma quando si alza.</summary>
        static bool Sfiora(Rect r) => Tocco.Attivo && s_elenco && s_area.Contains(r.center);

        /// <summary>Il dito si è alzato dalla stessa riga su cui si era posato, senza muoversi: vale un clic.</summary>
        static bool Rilasciato(Rect r)
        {
            var e = Event.current;
            if (e.type != EventType.MouseUp || e.button != 0 || !s_dito || s_ditoMosso || !r.Contains(s_ditoDa) || !r.Contains(e.mousePosition)) return false;
            s_dito = false;
            e.Use();
            return true;
        }

        // ------------------------------------------------------------------ pannello

        static float s_xTasti, s_yTasti, s_fineTasti;

        /// <summary>Apre il menu: schermo scurito, cornice, titolo e soldi. Restituisce lo spazio per il contenuto.</summary>
        /// <param name="chiave">Che menu è: quando cambia (o cambia la scheda) la scelta torna alla prima voce.</param>
        /// <param name="larga">Misure della cornice su uno schermo a 1080 righe.</param>
        public static Rect Apri(object chiave, int scheda, string titolo, string sopra, float larga, float alta, int soldi)
        {
            float u = U, W = Screen.width, H = Screen.height;
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, W, H));      // il resto della HUD aspetta
            Leggi(chiave, scheda);
            larga = Mathf.Min(larga * u, W - 50f * u);
            alta = Mathf.Min(alta * u, H - 50f * u);
            var r = new Rect(Mathf.Round((W - larga) * 0.5f), Mathf.Round((H - alta) * 0.5f), Mathf.Round(larga), Mathf.Round(alta));
            if (Hud.Adesso)
            {
                Tinta(new Rect(0f, 0f, W, H), new Color(0.04f, 0.025f, 0.015f, 0.62f));
                Cornice(r);
            }
            return Testata(r, titolo, sopra, soldi);
        }

        /// <summary>Pannello a sinistra, senza scurire il resto: per quando dietro c'è qualcosa da guardare. I tasti li guarda chi lo apre.</summary>
        public static Rect ApriFianco(string titolo, string sopra, float larga, float alta)
        {
            float u = U;
            alta = Mathf.Min(alta * u, Screen.height - 40f * u);
            var r = new Rect(Mathf.Round(30f * u), Mathf.Round((Screen.height - alta) * 0.5f), Mathf.Round(larga * u), Mathf.Round(alta));
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, r.y - 20f * u, r.xMax + 24f * u, r.height + 40f * u));
            Cornice(r);
            return Testata(r, titolo, sopra, int.MinValue);
        }

        static Rect Testata(Rect r, string titolo, string sopra, int soldi)
        {
            float u = U, m = Margine * u, x = r.x + m, fine = r.xMax - m, piede = r.y + m + (string.IsNullOrEmpty(sopra) ? 46f : 86f) * u;
            string euro = soldi != int.MinValue ? Soldi(soldi) : null;
            float ls = euro != null ? Hud.LargaScritta(euro, 40f * u) + 40f * u : 0f, posto = fine - x - ls, cap = 50f * u;
            if (Hud.Adesso)
            {
                if (euro != null) Hud.Scritta(euro, fine, piede, 40f * u, Hud.Tufo, 1f);
                if (!string.IsNullOrEmpty(sopra)) Hud.Riga(sopra, x, r.y + m + 20f * u, Mathf.Min(33f * u, 33f * u * posto / Mathf.Max(1f, Hud.LargaRiga(sopra, 33f * u, Hud.Mano.Penna))), Hud.Rosso, 0f, Hud.Mano.Penna);
                Hud.Scritta(titolo, x, piede, Mathf.Min(cap, cap * posto / Mathf.Max(1f, Hud.LargaScritta(titolo, cap))), Hud.Tufo);
                Tinta(new Rect(x, r.yMax - m - 44f * u, fine - x, Mathf.Max(1f, 2f * u)), s_filo);
            }
            s_xTasti = x;
            s_fineTasti = fine;
            s_yTasti = r.yMax - m - 12f * u;
            return Rect.MinMaxRect(x, piede + 24f * u, fine, r.yMax - m - 56f * u);
        }

        public static void Chiudi()
        {
            if (Event.current.type != EventType.Repaint) return;
            s_posti.Clear();
            s_posti.AddRange(s_nuovi);
            s_scorriVisto = s_scorri;
            if (s_scelta >= s_posti.Count) s_scelta = Mathf.Max(0, s_posti.Count - 1);
        }

        static int s_soldi = int.MinValue;
        static string s_soldiTesto;
        static string Soldi(int n)
        {
            if (n != s_soldi) { s_soldi = n; s_soldiTesto = Hud.Euro(n); }
            return s_soldiTesto;
        }

        public static void Tinta(Rect r, Color c)
        {
            GUI.color = c;
            GUI.DrawTexture(r, Texture2D.whiteTexture);
            GUI.color = Color.white;
        }

        /// <summary>Il pannello: fondo scuro e il legno del tamburello attorno, coi sonagli.</summary>
        static void Cornice(Rect r)
        {
            if (!Hud.Adesso) return;
            float u = U;
            Hud.Arrotondato(new Rect(r.x + 12f * u, r.y + 12f * u, r.width - 24f * u, r.height - 24f * u), s_fondo, 30f * u);
            Legno(r, false);
            // il nastro pende dal bordo di sotto, se c'è posto prima della fine dello schermo
            if (Screen.height - r.yMax > 88f * u) Pezzo("nastro", new Vector2(r.xMax - 92f * u, r.yMax - 26f * u), 0f, u);
        }

        /// <summary>Solo il legno coi sonagli (Tools/genera_hud.py cornice). soloSopra: di lato e sotto senza sonagli.</summary>
        public static void Legno(Rect r, bool soloSopra)
        {
            var legno = Hud.Immagine("cornice");
            if (legno == null || !Hud.Adesso) return;
            float u = U, a = Mathf.Round(40f * u), t = 80f / legno.width;       // l'angolo: sullo schermo e nell'immagine
            for (int riga = 0; riga < 3; riga++)
                for (int col = 0; col < 3; col++)
                {
                    if (riga == 1 && col == 1) continue;
                    var dove = new Rect(col == 0 ? r.x : col == 1 ? r.x + a : r.xMax - a, riga == 0 ? r.y : riga == 1 ? r.y + a : r.yMax - a, col == 1 ? r.width - 2f * a : a, riga == 1 ? r.height - 2f * a : a);
                    GUI.DrawTextureWithTexCoords(dove, legno, new Rect(col == 0 ? 0f : col == 1 ? t : 1f - t, riga == 0 ? 1f - t : riga == 1 ? t : 0f, col == 1 ? 1f - 2f * t : t, riga == 1 ? 1f - 2f * t : t));
                }
            int sopra = 2 * Mathf.Max(1, Mathf.RoundToInt(r.width / (800f * u))), lato = Mathf.Max(1, Mathf.RoundToInt(r.height / (420f * u)));
            for (int i = 0; i < sopra; i++)
            {
                float x = r.x + r.width * (i + 0.5f) / sopra;
                Pezzo("sonaglio", new Vector2(x, r.y), 0f, u);
                if (!soloSopra) Pezzo("sonaglio", new Vector2(x, r.yMax), 180f, u);
            }
            for (int i = 0; i < lato && !soloSopra; i++)
            {
                float y = r.y + r.height * (i + 0.5f) / lato;
                Pezzo("sonaglio", new Vector2(r.x, y), -90f, u);
                Pezzo("sonaglio", new Vector2(r.xMax, y), 90f, u);
            }
        }

        /// <summary>Un pezzo attaccato al legno: p è sul bordo di fuori, giro dice da che lato.</summary>
        static void Pezzo(string nome, Vector2 p, float giro, float u)
        {
            var t = Hud.Immagine(nome);
            if (t == null) return;
            var m0 = GUI.matrix;
            if (giro != 0f) GUIUtility.RotateAroundPivot(giro, p);
            GUI.DrawTexture(new Rect(p.x - t.width * 0.25f * u, p.y - 23.5f * u, t.width * 0.5f * u, t.height * 0.5f * u), t);
            GUI.matrix = m0;
        }

        /// <summary>Targhetta scura col filo chiaro, come il tachimetro: per i riquadri piccoli.</summary>
        public static void Targa(Rect r, float raggio = 14f)
        {
            float u = U;
            Hud.Arrotondato(r, new Color32(14, 9, 6, 255), raggio * u);
            Hud.Arrotondato(new Rect(r.x + 2.5f * u, r.y + 2.5f * u, r.width - 5f * u, r.height - 5f * u), new Color32(214, 206, 190, 255), (raggio - 2.5f) * u);
            Hud.Arrotondato(new Rect(r.x + 5f * u, r.y + 5f * u, r.width - 10f * u, r.height - 10f * u), new Color32(34, 24, 18, 255), (raggio - 5f) * u);
        }

        // ------------------------------------------------------------------ schede

        /// <summary>Le schede in alto. Restituisce quella scelta e toglie il loro spazio dal contenuto.</summary>
        public static int Schede(ref Rect r, string[] nomi, int scelta, bool attive = true)
        {
            float u = U, corpo = 27f * u, alto = 44f * u, tasto = 28f * u;
            bool tasti = !Tocco.Mostra;       // col tocco le schede si toccano e basta: ai lati niente Q ed E, e c'è più posto per i nomi
            string prima = Comandi.Nome(KeyCode.Q), dopo = Comandi.UsaPad ? Comandi.Nome(KeyCode.Plus) : "E";
            float lp = tasti ? Hud.LargaTasto(prima, tasto) + 10f * u : 0f, ld = tasti ? Hud.LargaTasto(dopo, tasto) + 10f * u : 0f, somma = 0f;
            for (int i = 0; i < nomi.Length; i++) somma += Hud.LargaRiga(nomi[i], corpo);
            float posto = r.width - lp - ld, spazio = 34f * u, k = Mathf.Min(1f, (posto - spazio * nomi.Length) / somma);
            float yc = r.y + alto * 0.5f, x = r.x + lp;
            if (attive && tasti) Hud.Tasto(prima, r.x, yc, tasto);
            for (int i = 0; i < nomi.Length; i++)
            {
                float w = Hud.LargaRiga(nomi[i], corpo * k) + spazio;
                var q = new Rect(x, r.y, w, alto);
                bool questa = i == scelta, sopra = attive && !Comandi.UsaPad && q.Contains(Event.current.mousePosition);
                if (questa && Hud.Adesso) Hud.Arrotondato(new Rect(q.x, q.yMax - 5f * u, q.width, 5f * u), Hud.Tufo, 2.5f * u);
                Hud.Testo(nomi[i], new Rect(q.x, q.y, q.width, q.height - 6f * u), corpo * k, questa ? Hud.Tufo : !attive ? Ferma : sopra ? Color.white : Tenue, TextAnchor.MiddleCenter);
                // col dito si prende anche un po' sopra e sotto il nome: lì non c'è altro da toccare
                if (attive && !questa && Cliccato(Tocco.Attivo ? Rect.MinMaxRect(q.x, q.y - 12f * u, q.xMax, q.yMax + 14f * u) : q)) { SalentoAudio.PlayUi("hit"); scelta = i; }
                x += w;
            }
            if (attive && tasti) Hud.Tasto(dopo, x + 10f * u, yc, tasto);
            if (attive && s_cambia != 0 && Event.current.type == EventType.Repaint)
            {
                scelta = (scelta + s_cambia + nomi.Length) % nomi.Length;
                s_cambia = 0;
                SalentoAudio.PlayUi("hit");
            }
            r = Rect.MinMaxRect(r.x, r.y + alto + 16f * u, r.xMax, r.yMax);
            return scelta;
        }

        // ------------------------------------------------------------------ elenchi

        static Rect s_area;
        static float s_alta, s_rotella;
        static int s_scorri, s_scorriVisto, s_stanno;
        static bool s_trascina;

        // col tocco: il dito posato sulle righe (s_dito), dove, se è ancora giù, se si è mosso, e a che riga stava l'elenco quando si è posato
        static bool s_elenco, s_dito, s_ditoGiu, s_ditoMosso;
        static Vector2 s_ditoDa;
        static int s_ditoScorri;

        /// <summary>Prepara un elenco di n righe alte uguali: se non ci stanno tutte scorre, sempre a righe intere.</summary>
        public static void Elenco(Rect area, int n, float alta)
        {
            float u = U;
            alta *= u;
            s_stanno = Mathf.Max(1, Mathf.FloorToInt(area.height / alta + 0.02f));
            int massimo = Mathf.Max(0, n - s_stanno);
            if (massimo > 0) area.width -= 22f * u;
            s_area = area; s_alta = alta;
            s_elenco = true;
            var e = Event.current;
            if (Tocco.Attivo)
            {
                // col dito l'elenco si porta su e giù strisciando sulle righe, sempre a righe intere. Un dito che si muove non preme niente:
                // la riga si preme in Tocca, quando il dito si alza da dove si era posato
                if (e.type == EventType.MouseDown && e.button == 0 && area.Contains(e.mousePosition) && !Tocco.Preso)
                {
                    s_dito = s_ditoGiu = true;
                    s_ditoMosso = false;
                    s_ditoDa = e.mousePosition;
                    s_ditoScorri = s_scorri;
                }
                if (s_ditoGiu && e.type != EventType.Layout && area.Contains(s_ditoDa))
                {
                    Vector2 mosso = e.mousePosition - s_ditoDa;
                    if (mosso.magnitude > 1.5f * Tocco.Mm) s_ditoMosso = true;
                    if (s_ditoMosso && massimo > 0)
                    {
                        int voluta = s_ditoScorri - Mathf.RoundToInt(mosso.y / alta);
                        s_scorri = Mathf.Clamp(voluta, 0, massimo);
                        s_ditoScorri += s_scorri - voluta;      // arrivati in cima o in fondo, tornando indietro l'elenco riparte subito
                    }
                    // il dito si è alzato (anche fuori dalla finestra, dove il MouseUp non arriva)
                    if (e.rawType == EventType.MouseUp || (e.type == EventType.Repaint && Input.touchCount == 0 && !Input.GetMouseButton(0))) s_ditoGiu = false;
                }
            }
            if (s_segui && s_scelta < s_posti.Count)
            {
                // la scelta mossa coi tasti resta in vista, con una riga di margine
                s_segui = false;
                var r = s_posti[s_scelta].r;
                if (r.x >= area.x - 1f && r.x < area.xMax)
                {
                    int riga = Mathf.RoundToInt((r.y - area.y) / alta) + s_scorriVisto;
                    if (riga >= 0 && riga < n) s_scorri = Mathf.Clamp(s_scorri, riga + 2 - s_stanno, Mathf.Max(riga + 2 - s_stanno, riga - 1));
                }
            }
            if (massimo > 0)
            {
                var barra = new Rect(area.xMax + 12f * u, area.y, 8f * u, s_stanno * alta - 6f * u);
                if (e.type == EventType.ScrollWheel)
                {
                    s_rotella += e.delta.y;
                    int scatti = (int)(s_rotella / 1.5f);
                    if (scatti != 0) { s_scorri += scatti; s_rotella = 0f; }
                    e.Use();
                }
                // col dito la barra si prende anche più in là, nel margine del pannello
                else if (e.type == EventType.MouseDown && Cliccato(new Rect(barra.x - 8f * u, barra.y, barra.width + (Tocco.Attivo ? 38f : 16f) * u, barra.height))) s_trascina = true;
                else if (e.type == EventType.MouseUp) s_trascina = false;
                if (s_trascina) s_scorri = Mathf.RoundToInt((e.mousePosition.y - barra.y) / barra.height * n - s_stanno * 0.5f);
                s_scorri = Mathf.Clamp(s_scorri, 0, massimo);
                if (Hud.Adesso)
                {
                    Hud.Arrotondato(barra, s_riga, 4f * u);
                    Hud.Arrotondato(new Rect(barra.x, barra.y + barra.height * s_scorri / n, barra.width, barra.height * s_stanno / n), s_trascina ? Hud.Tufo : Tenue, 4f * u);
                }
            }
            else s_scorri = 0;
        }

        /// <summary>Dove sta una riga dell'elenco, e se adesso si vede.</summary>
        public static bool Riga(int riga, out Rect r)
        {
            r = new Rect(s_area.x, s_area.y + (riga - s_scorri) * s_alta, s_area.width, s_alta - 6f * U);
            return riga >= s_scorri && riga < s_scorri + s_stanno;
        }

        /// <summary>Un titolo in mezzo all'elenco: non si sceglie.</summary>
        public static void Titoletto(int riga, string testo, string destra = null)
        {
            if (!Riga(riga, out var r) || !Hud.Adesso) return;
            float u = U;
            Hud.Riga(testo, r.x + 4f * u, r.yMax - 12f * u, 30f * u, Hud.Rosso, 0f, Hud.Mano.Penna);
            Hud.Testo(destra, new Rect(r.center.x, r.yMax - 38f * u, r.width * 0.5f - 12f * u, 34f * u), 21f * u, Tenue, TextAnchor.MiddleRight);
        }

        /// <summary>Una voce dell'elenco: vero quando viene premuta. Vedi <see cref="Voce(Rect, bool, string, string, string, Color, bool, float)"/>.</summary>
        public static bool Voce(int riga, string nome, string sotto, string destra, Color colore, bool attiva = true, float figura = 0f)
        {
            bool vede = Riga(riga, out var r);
            return Voce(r, vede, nome, sotto, destra, colore, attiva, figura);
        }

        /// <summary>Una voce in un posto qualunque.</summary>
        /// <param name="sotto">La spiegazione, più piccola; va a capo se la riga è alta.</param>
        /// <param name="destra">Il prezzo (di tufo, se comincia con €, + o -) o lo stato, col suo colore.</param>
        /// <param name="attiva">Falso: si può scegliere per leggerla, ma non premere.</param>
        /// <param name="figura">Spazio largo tanto prima del nome, per <see cref="Pallino"/>, <see cref="Figura"/> o altro in <see cref="Quadro"/>.</param>
        public static bool Voce(Rect r, bool vede, string nome, string sotto, string destra, Color colore, bool attiva = true, float figura = 0f)
        {
            bool premuta = Tocca(r, vede, attiva, out bool scelta);
            Quadro = default;
            if (vede) DisegnaVoce(r, scelta, nome, sotto, destra, colore, attiva, figura);
            return premuta;
        }

        /// <summary>Il posto della figura dell'ultima voce; vuoto se la voce non si vede.</summary>
        public static Rect Quadro { get; private set; }

        public static void Pallino(Color c)
        {
            if (Quadro.width <= 0f || !Hud.Adesso) return;
            float u = U, d = Quadro.width;
            Hud.Arrotondato(new Rect(Quadro.x - 2f * u, Quadro.y - 2f * u, d + 4f * u, d + 4f * u), new Color32(14, 9, 6, 255), d);
            Hud.Arrotondato(Quadro, c, d);
        }

        public static void Figura(Texture2D t, bool attiva)
        {
            if (Quadro.width <= 0f || t == null || !Hud.Adesso) return;
            GUI.color = attiva ? Color.white : new Color(1f, 1f, 1f, 0.45f);
            GUI.DrawTexture(Quadro, t, ScaleMode.ScaleToFit, true);
            GUI.color = Color.white;
        }

        /// <summary>Solo il disegno di una voce, per chi si guarda i tasti da sé (l'officina).</summary>
        public static void DisegnaVoce(Rect r, bool scelta, string nome, string sotto, string destra, Color colore, bool attiva, float figura = 0f)
        {
            if (!Hud.Adesso) return;
            float u = U, x = r.x + 18f * u, fine = r.xMax - 18f * u;
            Fondo(r, scelta, attiva);
            Quadro = default;
            if (figura > 0f)
            {
                float d = figura * u;
                Quadro = new Rect(x, r.center.y - d * 0.5f, d, d);
                x += d + 14f * u;
            }
            if (!string.IsNullOrEmpty(destra))
            {
                bool prezzo = destra[0] == '€' || destra[0] == '+' || destra[0] == '-';
                float w;
                if (prezzo) w = Hud.Scritta(destra, fine, r.center.y + 13f * u, 27f * u, !attiva ? Ferma : scelta ? Hud.Rosso : colore, 1f);
                else
                {
                    w = Mathf.Min((fine - x) * 0.5f, Hud.LargaRiga(destra, 23f * u));
                    Hud.Testo(destra, new Rect(fine - w, r.y, w, r.height), 23f * u, scelta ? Inchiostro : attiva ? colore : Ferma, TextAnchor.MiddleRight);
                }
                fine -= w + 20f * u;
            }
            Color primo = scelta ? Inchiostro : attiva ? Hud.Panna : Ferma, secondo = scelta ? new Color(Inchiostro.r, Inchiostro.g, Inchiostro.b, 0.82f) : attiva ? Tenue : Ferma;
            float corpo = 28f * u;
            if (string.IsNullOrEmpty(sotto)) { Hud.Testo(nome, new Rect(x, r.y, fine - x, r.height), corpo, primo); return; }
            bool alta = r.height > 86f * u;
            float h = alta ? Mathf.Min(Hud.AltoParagrafo(sotto, fine - x, 22f * u) + 2f * u, r.height - 40f * u) : 28f * u, y = r.center.y - (36f * u + h) * 0.5f;
            Hud.Testo(nome, new Rect(x, y, fine - x, 36f * u), corpo, primo);
            Hud.Testo(sotto, new Rect(x, y + (alta ? 33f : 35f) * u, fine - x, h), 22f * u, secondo, alta ? TextAnchor.UpperLeft : TextAnchor.MiddleLeft, Hud.Mano.Corsivo, alta);
        }

        static void Fondo(Rect r, bool scelta, bool attiva)
        {
            float u = U;
            if (!scelta) { Hud.Arrotondato(r, s_riga, 9f * u); return; }
            Hud.Arrotondato(r, attiva ? new Color32(236, 192, 112, 255) : new Color32(150, 134, 112, 255), 9f * u);
            Hud.Arrotondato(new Rect(r.x, r.y, r.width, r.height * 0.5f), attiva ? new Color32(255, 219, 146, 255) : new Color32(163, 147, 124, 255), 9f * u);
        }

        /// <summary>Un valore da cambiare a destra e a sinistra: restituisce -1, 0 o +1.</summary>
        /// <param name="posto">Quanto spazio prendono a destra le frecce e il valore.</param>
        public static int Regola(Rect r, string nome, string valore, bool attiva = true, float posto = 250f)
        {
            float u = U;
            var meno = new Rect(r.xMax - posto * u, r.y, 60f * u, r.height);
            var piu = new Rect(r.xMax - 60f * u, r.y, 60f * u, r.height);
            int mossa = attiva && Cliccato(meno) ? -1 : 0;
            bool premuta = Tocca(r, true, attiva, out bool scelta, true);
            if (premuta) mossa = 1;
            if (scelta && attiva && s_lato != 0 && Event.current.type == EventType.Repaint) { mossa = s_lato; s_lato = 0; SalentoAudio.PlayUi("hit"); }
            if (!Hud.Adesso) return mossa;
            Fondo(r, scelta, attiva);
            Hud.Testo(nome, new Rect(r.x + 18f * u, r.y, meno.x - r.x - 24f * u, r.height), 28f * u, scelta ? Inchiostro : attiva ? Hud.Panna : Ferma);
            Punta(meno.center, -90f, scelta);
            Punta(piu.center, 90f, scelta);
            float cap = 27f * u, largo = Hud.LargaScritta(valore, cap), libero = piu.x - meno.xMax;
            if (largo > libero) cap *= libero / largo;
            Hud.Scritta(valore, (meno.xMax + piu.x) * 0.5f, r.center.y + cap * 0.48f, cap, !attiva ? Ferma : scelta ? Hud.Rosso : Hud.Tufo, 0.5f);
            return mossa;
        }

        static int s_tiene = -1;        // il livello che si sta trascinando col mouse

        /// <summary>Un valore a tacche (un volume): frecce ai lati, o col mouse un clic sulle tacche, anche trascinando. Restituisce il valore
        /// nuovo; il suono lo fa chi chiama.</summary>
        /// <param name="posto">Quanto spazio prendono a destra le frecce e le tacche.</param>
        public static int Livello(Rect r, string nome, int valore, int minimo, int massimo, float posto = 290f)
        {
            float u = U;
            int i = s_indice, nuovo = valore;
            var e = Event.current;
            var meno = new Rect(r.xMax - posto * u, r.y, 60f * u, r.height);
            var piu = new Rect(r.xMax - 60f * u, r.y, 60f * u, r.height);
            var tacche = Rect.MinMaxRect(meno.xMax, r.y, piu.x, r.yMax);
            bool qui = true;
            if (Cliccato(meno)) nuovo--;
            else if (Cliccato(piu)) nuovo++;
            else if (Cliccato(tacche)) s_tiene = i;
            else qui = false;
            if (qui) s_scelta = i;
            if (e.rawType == EventType.MouseUp) s_tiene = -1;
            if (s_tiene == i && (qui || e.type == EventType.MouseDrag)) nuovo = Mathf.CeilToInt((e.mousePosition.x - tacche.x) / tacche.width * massimo);
            Tocca(r, true, false, out bool scelta, true);
            if (scelta && s_lato != 0 && e.type == EventType.Repaint) { nuovo += s_lato; s_lato = 0; }
            nuovo = Mathf.Clamp(nuovo, minimo, massimo);
            if (!Hud.Adesso) return nuovo;
            Fondo(r, scelta, true);
            Hud.Testo(nome, new Rect(r.x + 18f * u, r.y, meno.x - r.x - 24f * u, r.height), 28f * u, scelta ? Inchiostro : Hud.Panna);
            Punta(meno.center, -90f, scelta);
            Punta(piu.center, 90f, scelta);
            float passo = tacche.width / massimo, spessa = passo * 0.68f, alta = Mathf.Min(30f * u, r.height * 0.55f);
            for (int k = 0; k < massimo; k++)
            {
                // piene fino al valore, e un po' più alte andando avanti
                float h = alta * Mathf.Lerp(0.55f, 1f, k / Mathf.Max(1f, massimo - 1f));
                var t = new Rect(tacche.x + passo * k + (passo - spessa) * 0.5f, r.center.y + alta * 0.5f - h, spessa, h);
                Hud.Arrotondato(t, k < valore ? scelta ? Hud.Rosso : Hud.Tufo : scelta ? new Color(0.18f, 0.1f, 0.06f, 0.28f) : new Color(1f, 0.92f, 0.78f, 0.16f), 3f * u);
            }
            return nuovo;
        }

        static void Punta(Vector2 c, float giro, bool scelta)
        {
            float u = U;
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(giro, c);
            Hud.Scritta("▲", c.x, c.y + 11f * u, 22f * u, scelta ? Hud.Rosso : Hud.Tufo, 0.5f);
            GUI.matrix = m0;
        }

        /// <summary>Un bottone col testo in mezzo e, se serve, una riga piccola sopra. segnato: è la scelta fatta prima, col bordo d'oro.</summary>
        public static bool Bottone(Rect r, string testo, bool attivo = true, string sopra = null, bool segnato = false)
        {
            bool premuto = Tocca(r, true, attivo, out bool scelto);
            if (!Hud.Adesso) return premuto;
            float u = U;
            if (segnato) Hud.Arrotondato(new Rect(r.x - 3f * u, r.y - 3f * u, r.width + 6f * u, r.height + 6f * u), scelto ? Hud.Rosso : Hud.Tufo, 11f * u);
            if (segnato && !scelto) Hud.Arrotondato(r, new Color32(74, 53, 36, 255), 9f * u);
            else Fondo(r, scelto, attivo);
            Color c = scelto ? Inchiostro : attivo ? segnato ? Hud.Tufo : Hud.Panna : Ferma;
            var dentro = new Rect(r.x + 10f * u, r.y, r.width - 20f * u, r.height);
            if (sopra == null) { Hud.Testo(testo, dentro, 28f * u, c, TextAnchor.MiddleCenter); return premuto; }
            Hud.Testo(sopra, new Rect(dentro.x, r.center.y - 31f * u, dentro.width, 26f * u), 20f * u, scelto ? Inchiostro : Tenue, TextAnchor.MiddleCenter);
            Hud.Testo(testo, new Rect(dentro.x, r.center.y - 6f * u, dentro.width, 34f * u), 27f * u, c, TextAnchor.MiddleCenter);
            return premuto;
        }

        /// <summary>Nome a sinistra e valore a destra, con un filo sotto: per i numeri che si leggono e basta.</summary>
        public static void Dato(Rect r, string nome, string valore, Color colore)
        {
            if (!Hud.Adesso) return;
            float u = U, w = Mathf.Min(r.width * 0.55f, Hud.LargaRiga(valore, 27f * u));
            Hud.Testo(nome, new Rect(r.x, r.y, r.width - w - 20f * u, r.height), 26f * u, Hud.Panna);
            Hud.Testo(valore, new Rect(r.xMax - w, r.y, w, r.height), 27f * u, colore, TextAnchor.MiddleRight);
            Tinta(new Rect(r.x, r.yMax - Mathf.Max(1f, u), r.width, Mathf.Max(1f, u)), new Color(1f, 0.92f, 0.78f, 0.13f));
        }

        // ------------------------------------------------------------------ in fondo: i tasti, e i messaggi

        /// <summary>Un tasto col suo nome in fondo al pannello. Si può anche cliccare: allora restituisce vero (il tasto vero lo guarda chi ha il menu).</summary>
        public static bool Comando(KeyCode tasto, string testo) => Comando(Comandi.Nome(tasto), testo);

        public static bool Comando(string tasto, string testo)
        {
            float u = U, w = Hud.LargaTasto(tasto, 28f * u) + 9f * u + Hud.LargaRiga(testo, 23f * u);
            if (s_xTasti + w > s_fineTasti) return false;
            var r = new Rect(s_xTasti, s_yTasti - 20f * u, w, 40f * u);
            s_xTasti += w + 28f * u;
            if (Hud.Adesso)
            {
                float t = Hud.Tasto(tasto, r.x, r.center.y, 28f * u);
                bool sopra = !Comandi.UsaPad && r.Contains(Event.current.mousePosition);
                Hud.Testo(testo, new Rect(r.x + t + 9f * u, r.y, w - t - 9f * u, r.height), 23f * u, sopra ? Hud.Tufo : Hud.Panna);
            }
            // col dito la scritta è bassa: si prende anche attorno, e sotto fin dentro il margine del pannello
            if (Tocco.Attivo) r = Rect.MinMaxRect(r.x - 12f * u, r.y - 10f * u, r.xMax + 12f * u, r.yMax + 26f * u);
            return Cliccato(r);
        }

        /// <summary>"Frecce" o "Croce": per scegliere. Col tocco non c'è: le voci si toccano, e resta più posto per gli altri.</summary>
        public static void ComandoScegli(string testo = "Scegli")
        {
            if (!Tocco.Mostra) Comando(Comandi.UsaPad ? "Croce" : "Frecce", testo);
        }

        /// <summary>Il tasto che preme la voce scelta; col mouse si può cliccare qui.</summary>
        public static void ComandoConferma(string testo) { if (Comando(KeyCode.Return, testo)) s_premi = true; }

        /// <summary>Un messaggio in fondo a destra, accanto ai tasti: "Non hai abbastanza soldi!".</summary>
        public static void Messaggio(string testo)
        {
            if (string.IsNullOrEmpty(testo)) return;
            Hud.Testo(testo, new Rect(s_xTasti, s_yTasti - 20f * U, s_fineTasti - s_xTasti, 40f * U), 25f * U, Hud.Tufo, TextAnchor.MiddleRight);
        }
    }
}
