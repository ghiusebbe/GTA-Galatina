using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il terminale SalentoBet: una macchina da sala scommesse vista di fronte. Attorno c'è la macchina (Tools/terminale_salentobet.py:
    /// lettore di biglietti, banconote, stampante), dentro lo schermo a tocco: testata col credito, pagine a sinistra, palinsesto coi
    /// tasti delle quote in mezzo, schedina a destra, proprio sopra la stampante da cui esce il biglietto.
    /// Le misure sono in "u": lo schermo del computer è alto 720 u. Pulsanti e scelta con tastiera e pad li gestisce <see cref="Menu"/>.
    /// Ogni cosa ha il suo rettangolo e i messaggi prendono il posto della riga di spiegazione: niente si sovrappone.
    /// Col tocco (<see cref="Tocco"/>) lo schermo si tocca davvero: sul telefono la macchina intera sta in sette centimetri, quindi i tasti piccoli
    /// si prendono anche un po' attorno (<see cref="Presa"/>), e in fondo non ci sono i tasti della tastiera.
    /// </summary>
    public partial class SalaBet
    {
        static readonly Color Bet = new Color32(215, 38, 46, 255), Buio = new Color32(22, 23, 29, 255), Scuro = new Color32(37, 39, 48, 255),
            ScuroTasto = new Color32(56, 59, 71, 255), Vetro = new Color32(226, 230, 236, 255), Tasto = new Color32(233, 237, 243, 255),
            Spento = new Color32(241, 243, 246, 255), Linea = new Color32(203, 208, 217, 255), Inchiostro = new Color32(27, 29, 39, 255),
            Grigio = new Color32(100, 106, 121, 255), Chiaro = new Color32(178, 184, 199, 255), Sole = new Color32(255, 206, 10, 255),
            Verde = new Color32(20, 146, 72, 255), VerdeTenue = new Color32(196, 236, 208, 255), VerdeLuce = new Color32(94, 232, 134, 255),
            Rosso = new Color32(226, 58, 54, 255), Scelto = new Color32(0, 116, 255, 255);

        /// <summary>I simboli di bet_icone.png, nello stesso ordine dello script che li disegna.</summary>
        enum Icona { Calcio, Diretta, Risultati, Classifica, Schedine, Esci, Chiuso, Orologio, Ok, No, Togli, Soldi, Stampa, Barre, Cestino, Attesa, Prima, Dopo, Freccia }

        static readonly string[] s_slogan =
        {
            "Gioca con la testa. Se l'hai lasciata a casa, valla a prendere.",
            "Compare Peppe dice che stavolta è sicura. Pure ieri.",
            "Qui vince sempre qualcuno. Di solito siamo noi.",
            "La multipla da cinque: quattro giuste e una bestemmia.",
            "Se perdi non è colpa del terminale. Neanche dell'arbitro.",
            "Il pareggio non lo gioca nessuno. Apposta esce.",
        };

        static float u = 1f;        // quanti pixel è una "u": cambia fra il terminale e la diretta
        bool m_appenaAperto;
        int m_pagina, m_guarda;     // la pagina dell'elenco e il biglietto che si sta guardando
        bool m_cercato;             // m_guarda è cambiato da solo: l'elenco va alla sua pagina
        float m_scritto = -9f;      // l'ultimo numero dell'importo scritto con la tastiera: dopo un po' si ricomincia da capo
        bool m_eranoAperte;

        string Postazione => m_banco == Banco.Totem ? "Totem 1" : m_banco == Banco.Cassa ? "Cassa" : m_banco == Banco.Tv ? "Terminale a muro" : "Postazione 1";

        static string s_salaId, s_sala = "Sala SalentoBet";
        static string Sala
        {
            get
            {
                string id = SalaSlotInterno.Paese;
                if (id != s_salaId)
                {
                    s_salaId = id;
                    string nome = SalentoWorld.Instance != null && id != null ? SalentoWorld.Instance.Data.GetTown(id)?.name : null;
                    s_sala = string.IsNullOrEmpty(nome) ? "Sala SalentoBet" : "Sala di " + nome;
                }
                return s_sala;
            }
        }

        static int Credito => MissionManager.Instance != null ? MissionManager.Instance.Save.money : 0;

        void OnGUI()
        {
            if (s_partite == null) return;
            GUI.depth = -50;
            if (m_schermo == Schermo.Terminale) Terminale();
            else if (m_schermo == Schermo.Diretta) Diretta();
            else if (Hud.Adesso)
            {
                u = Screen.height / 720f;
                if (PlayerController.UiOpen || PlayerController.CutsceneActive) Aspettano(0);
                else { Guida(); Riquadretto(); Avvisi(); }
            }
        }

        // ------------------------------------------------------------------ gli attrezzi

        /// <summary>Un rettangolo dentro r, in u dal suo angolo; larghezza o altezza negative contano dal bordo opposto.</summary>
        static Rect Qui(Rect r, float x, float y, float w, float h)
        {
            float x0 = Mathf.Round(r.x + x * u), y0 = Mathf.Round(r.y + y * u);
            return new Rect(x0, y0, w <= 0f ? Mathf.Round(r.xMax + w * u) - x0 : Mathf.Round(w * u), h <= 0f ? Mathf.Round(r.yMax + h * u) - y0 : Mathf.Round(h * u));
        }

        static void Fondo(Rect r, Color c, float raggio = 0f)
        {
            if (!Hud.Adesso || r.width <= 0f || r.height <= 0f) return;
            if (raggio <= 0f) Menu.Tinta(r, c); else Hud.Arrotondato(r, c, raggio * u);
        }

        static void Scrivi(string s, Rect r, float corpo, Color c, TextAnchor dove = TextAnchor.MiddleLeft, Hud.Mano mano = Hud.Mano.Forte) => Hud.Testo(s, r, corpo * u, c, dove, mano);

        static void Simbolo(Icona i, Vector2 centro, float lato, Color c, float giro = 0f)
        {
            var foglio = Hud.Immagine("bet_icone");
            if (foglio == null || !Hud.Adesso) return;
            lato = Mathf.Round(lato * u);
            var m0 = GUI.matrix;
            if (giro != 0f) GUIUtility.RotateAroundPivot(giro, centro);
            GUI.color = c;
            GUI.DrawTextureWithTexCoords(new Rect(Mathf.Round(centro.x - lato * 0.5f), Mathf.Round(centro.y - lato * 0.5f), lato, lato), foglio,
                new Rect((int)i % 4 / 4f, 1f - ((int)i / 4 + 1) / 5f, 0.25f, 0.2f));
            GUI.color = Color.white;
            GUI.matrix = m0;
        }

        /// <summary>Il bordo azzurro della cosa scelta con frecce, pad o mouse.</summary>
        static void Contorno(Rect r, float raggio) => Fondo(new Rect(r.x - 3f * u, r.y - 3f * u, r.width + 6f * u, r.height + 6f * u), Scelto, raggio + 3f);

        /// <summary>Col dito un tasto piccolo si prende anche attorno, dove non c'è altro da toccare: tante u a sinistra, sopra, a destra e sotto.
        /// Il disegno non cambia. Con mouse, tastiera e pad resta il rettangolo del tasto.</summary>
        static Rect Presa(Rect r, float sx, float su, float dx, float giu) =>
            Tocco.Mostra ? Rect.MinMaxRect(r.x - sx * u, r.y - su * u, r.xMax + dx * u, r.yMax + giu * u) : r;

        /// <summary>Un tasto dello schermo a tocco: faccia piena col bordo di sotto più scuro. Vero quando viene premuto.</summary>
        /// <param name="presa">Dove si prende col dito, se è più di come è disegnato (<see cref="Presa"/>).</param>
        static bool Bottone(Rect r, string testo, Color faccia, Color scritta, float corpo, Icona? icona = null, bool attivo = true, Rect presa = default)
        {
            bool premuto = Menu.Tocca(presa.width > 0f ? presa : r, true, attivo, out bool scelta);
            if (!Hud.Adesso) return premuto;
            if (!attivo) { faccia = Color.Lerp(faccia, Vetro, 0.72f); scritta = Color.Lerp(Grigio, Vetro, 0.25f); }
            if (scelta) Contorno(r, 7f);
            Fondo(r, Color.Lerp(faccia, Color.black, 0.26f), 7f);
            var su = new Rect(r.x, r.y, r.width, r.height - 3f * u);
            Fondo(su, faccia, 7f);
            if (icona.HasValue)
            {
                float lato = Mathf.Min(corpo * 1.25f, su.height / u * 0.7f), wi = string.IsNullOrEmpty(testo) ? 0f : lato * u + 7f * u;
                float wt = Mathf.Min(Hud.LargaRiga(testo, corpo * u), r.width - wi - 12f * u), x = su.center.x - (wi + wt) * 0.5f;
                Simbolo(icona.Value, wi > 0f ? new Vector2(x + lato * u * 0.5f, su.center.y) : su.center, lato, scritta);
                Scrivi(testo, new Rect(x + wi, su.y, wt, su.height), corpo, scritta);
            }
            else Scrivi(testo, new Rect(su.x + 5f * u, su.y, su.width - 10f * u, su.height), corpo, scritta, TextAnchor.MiddleCenter);
            return premuto;
        }

        /// <summary>Un'etichetta tonda agli angoli, con la scritta in mezzo.</summary>
        static void Targhetta(Rect r, string testo, Color fondo, Color scritta, float corpo)
        {
            Fondo(r, fondo, r.height / u * 0.5f);
            Scrivi(testo, new Rect(r.x + 8f * u, r.y, r.width - 16f * u, r.height), corpo, scritta, TextAnchor.MiddleCenter);
        }

        static Color MagliaDi(int i) => i >= 0 && i < Maglia.Length ? (Color)Maglia[i] : Grigio;
        static Color BordoDi(int i) => i >= 0 && i < Bordo.Length ? (Color)Bordo[i] : Color.white;

        /// <summary>I colori della squadra: la maglia con la riga in mezzo.</summary>
        static void Colori(Rect r, int squadra)
        {
            Fondo(r, MagliaDi(squadra), 2.5f);
            Fondo(new Rect(r.x, Mathf.Round(r.y + r.height * 0.36f), r.width, Mathf.Max(1f, Mathf.Round(r.height * 0.28f))), BordoDi(squadra));
        }

        static bool Lampeggia => Mathf.Repeat(Time.unscaledTime, 1f) < 0.6f;

        // ------------------------------------------------------------------ la macchina

        const float LatoTelaio = 20f, AltoConsole = 90f, LargaColonna = 292f, Fessura = 57f;     // la fessura: dal fondo della macchina

        void Terminale()
        {
            float W = Screen.width, H = Screen.height;
            u = Mathf.Min(H / 720f, W / 1120f);
            var fase = FaseOra(out float t);
            Menu.Inizia("salabet");
            int pagina = Menu.CambioPagina();
            if (pagina != 0) Pagina((Scheda)(((int)m_scheda + pagina + 4) % 4));

            float larga = Mathf.Round(Mathf.Min(W - 20f * u, 1280f * u)), alta = Mathf.Round(Mathf.Min(H - 12f * u, 790f * u));
            var m = new Rect(Mathf.Round((W - larga) * 0.5f), Mathf.Round((H - alta) * 0.5f), larga, alta);
            var v = Qui(m, LatoTelaio, LatoTelaio, -LatoTelaio, -AltoConsole);       // il vetro
            Fondo(new Rect(0f, 0f, W, H), new Color(0.02f, 0.02f, 0.03f, 0.74f));    // dietro, la sala
            Fondo(new Rect(v.x - 2f, v.y - 2f, v.width + 4f, v.height + 4f), Vetro);

            Testata(Qui(v, 0f, 0f, 0f, 52f));
            bool esce = m_stampata != null;
            Piede(Qui(v, 0f, v.height / u - 26f, 0f, 26f), esce ? m.xMax - (176f + 126f + 14f) * u : v.xMax - 12f * u);    // il biglietto che esce passa di lì
            var corpo = Qui(v, 0f, 55f, 0f, -26f);
            Pagine(Qui(corpo, 0f, 0f, 172f, 0f), fase, t);

            var colonna = Qui(corpo, corpo.width / u - LargaColonna - 10f, 9f, LargaColonna, -9f);
            var centro = Rect.MinMaxRect(corpo.x + Mathf.Round(182f * u), colonna.y, colonna.x - Mathf.Round(10f * u), colonna.yMax);
            var spiega = Qui(centro, 0f, centro.height / u - 27f, 0f, 27f);
            var foglio = Qui(centro, 0f, 0f, 0f, -33f);
            string aiuto = "";
            switch (m_scheda)
            {
                case Scheda.Palinsesto: Palinsesto(foglio, fase, t); aiuto = "1 casa · X pareggio · 2 ospite · UN fino a 2 gol · OV da 3 in su · GG segnano tutte e due · NG no"; break;
                case Scheda.Risultati: Risultati(foglio); aiuto = "In verde gli esiti usciti: 1 X 2, Under e Over 2,5, Goal e No goal"; break;
                case Scheda.Classifica: Classifica(foglio); aiuto = "Tre punti a chi vince, uno per il pareggio. A parità conta la differenza reti."; break;
                default: Biglietti(foglio); aiuto = Sportello ? "I biglietti vincenti si riscuotono qui." : "I biglietti vincenti si riscuotono alla cassa o al totem."; break;
            }
            if (!Messaggio(spiega)) Scrivi(aiuto, spiega, 13f, Grigio, TextAnchor.MiddleCenter, Hud.Mano.Piana);

            if (esce) Stampata(colonna);
            else if (m_scheda == Scheda.Schedine && s_schedine.Count > 0) Biglietto(colonna);
            else Compila(colonna, fase);

            Macchina(m);
            if (esce) Rotolo(m);
            if (Hud.Adesso)
            {
                // le quote compaiono e spariscono con l'orario: chi era lì non si deve ritrovare su un altro tasto
                bool aperte = fase == Fase.Scommesse, cambia = aperte != m_eranoAperte && m_scheda == Scheda.Palinsesto && Menu.Scelta > 5;
                m_eranoAperte = aperte;
                if (m_appenaAperto || cambia) Menu.Scegli(m_primo);
                m_appenaAperto = false;
            }
            Menu.Chiudi();
        }

        int m_primo;        // la voce su cui si parte aprendo il terminale

        bool Sportello => m_banco == Banco.Cassa || m_banco == Banco.Totem;

        void Pagina(Scheda s)
        {
            m_scheda = s;
            m_pagina = m_guarda = 0;
            m_stampata = null;
            Menu.Scegli((int)s + (s > Scheda.Palinsesto ? 1 : 0));      // il suo tasto a sinistra: in mezzo c'è la diretta
        }

        static void Fetta(Texture2D t, float x0, float x1, float y0, float y1, float u0, float u1, float v0, float v1) =>
            GUI.DrawTextureWithTexCoords(Rect.MinMaxRect(x0, y0, x1, y1), t, Rect.MinMaxRect(u0 / t.width, 1f - v1 / t.height, u1 / t.width, 1f - v0 / t.height));

        /// <summary>La macchina attorno al vetro. Le immagini hanno 2 pixel per u; le strisce lisce si allungano.</summary>
        static void Macchina(Rect m)
        {
            Texture2D telaio = Hud.Immagine("bet_telaio"), console = Hud.Immagine("bet_console");
            if (!Hud.Adesso || telaio == null || console == null) return;
            float a = Mathf.Round(60f * u), giu = m.yMax - Mathf.Round(120f * u), sx = m.x + a, dx = m.xMax - a, su = m.y + a;
            Fetta(telaio, m.x, sx, m.y, su, 0f, 120f, 0f, 120f);
            Fetta(telaio, sx, dx, m.y, su, 124f, 132f, 0f, 120f);
            Fetta(telaio, dx, m.xMax, m.y, su, 136f, 256f, 0f, 120f);
            Fetta(telaio, m.x, sx, su, giu, 0f, 120f, 124f, 132f);
            Fetta(telaio, dx, m.xMax, su, giu, 136f, 256f, 124f, 132f);
            // il ripiano: lettore a sinistra (212 u), banconote in mezzo (400 u), stampante a destra (330 u)
            float x1 = m.x + Mathf.Round(212f * u), x4 = m.xMax - Mathf.Round(330f * u), x2 = Mathf.Round(x1 + (x4 - x1 - 400f * u) * 0.5f), x3 = x2 + Mathf.Round(400f * u);
            Fetta(console, m.x, x1, giu, m.yMax, 0f, 424f, 0f, 240f);
            Fetta(console, x1, x2, giu, m.yMax, 428f, 436f, 0f, 240f);
            Fetta(console, x2, x3, giu, m.yMax, 440f, 1240f, 0f, 240f);
            Fetta(console, x3, x4, giu, m.yMax, 1244f, 1252f, 0f, 240f);
            Fetta(console, x4, m.xMax, giu, m.yMax, 1256f, 1916f, 0f, 240f);
        }

        // ------------------------------------------------------------------ attorno: testata, piede, pagine

        void Testata(Rect r)
        {
            if (!Hud.Adesso) return;
            Fondo(r, Buio);
            Fondo(new Rect(r.x, r.yMax, r.width, Mathf.Round(3f * u)), Bet);
            var logo = Hud.Immagine("logo_salentobet");
            float x = 14f;
            if (logo != null)
            {
                float w = 34f * logo.width / logo.height;
                GUI.DrawTexture(Qui(r, x, 9f, w, 34f), logo);
                x += w + 16f;
            }
            Scrivi(Postazione, Qui(r, x, 7f, 190f, 22f), 18f, Color.white);
            Scrivi(Sala, Qui(r, x, 27f, 190f, 18f), 13.5f, Chiaro, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            float fine = r.width / u;
            var credito = Qui(r, fine - 192f, 7f, 180f, 38f);
            Fondo(credito, new Color32(8, 9, 12, 255), 6f);
            Scrivi("CREDITO", Qui(credito, 10f, 0f, 56f, 0f), 12f, Chiaro);
            Scrivi(Soldi(Credito), Qui(credito, 68f, 0f, -10f, 0f), 24f, VerdeLuce, TextAnchor.MiddleRight);
            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null)
            {
                Simbolo(Icona.Attesa, new Vector2(r.x + (fine - 270f) * u, r.center.y), 18f, Chiaro);
                Scrivi(Ora(cielo), Qui(r, fine - 256f, 0f, 54f, 0f), 19f, Color.white);
            }
            float da = x + 200f, a = fine - 292f;
            Scrivi(s_slogan[Mathf.FloorToInt(Time.unscaledTime / 9f) % s_slogan.Length], Qui(r, da, 0f, a - da, 0f), 15f, Chiaro, TextAnchor.MiddleCenter, Hud.Mano.Corsivo);
        }

        static int s_soldi = int.MinValue, s_minuto = -1;
        static string s_soldiTesto, s_oraTesto;
        static string Soldi(int n)
        {
            if (n != s_soldi) { s_soldi = n; s_soldiTesto = Hud.Euro(n); }
            return s_soldiTesto;
        }
        static string Ora(SalentoAtmosphere cielo)
        {
            int m = Mathf.FloorToInt(cielo.Hours * 60f);
            if (m != s_minuto) { s_minuto = m; s_oraTesto = cielo.TimeFormatted; }
            return s_oraTesto;
        }

        static void Piede(Rect r, float x)
        {
            if (!Hud.Adesso) return;
            Fondo(r, Buio);
            float corpo = 14f * u, tasto = 17f * u, y = r.center.y;
            void Aiuto(string nome, string testo, string prima = null)
            {
                float w = Hud.LargaRiga(testo, corpo);
                x -= w;
                Scrivi(testo, new Rect(x, r.y, w + 1f, r.height), 14f, Color.white);
                x -= Hud.LargaTasto(nome, tasto) + 6f * u;
                Hud.Tasto(nome, x, y - 1f * u, tasto);
                if (prima != null) { x -= Hud.LargaTasto(prima, tasto) + 4f * u; Hud.Tasto(prima, x, y - 1f * u, tasto); }
                x -= 14f * u;
            }
            // col tocco non c'è niente da ricordare: uscita e pagine sono tasti dello schermo, e tutta la riga resta all'avviso
            if (!Tocco.Mostra)
            {
                Aiuto(Comandi.Nome(KeyCode.Escape), "Esci");
                Aiuto(Comandi.UsaPad ? Comandi.Nome(KeyCode.Plus) : "E", "Pagina", Comandi.Nome(KeyCode.Q));
                Aiuto(Comandi.Nome(KeyCode.Return), "Tocca");
                Aiuto(Comandi.UsaPad ? "Croce" : "Frecce", "Scegli");
            }
            var bollo = Qui(r, 12f, 4f, 30f, 18f);
            Fondo(bollo, Bet, 9f);
            Scrivi("18+", bollo, 13f, Color.white, TextAnchor.MiddleCenter);
            float da = bollo.xMax + 8f * u;
            Scrivi("Può causare dipendenza, debiti e cugini che ti chiedono soldi.", new Rect(da, r.y, x - da, r.height), 13f, Chiaro, TextAnchor.MiddleLeft, Hud.Mano.Piana);
        }

        /// <summary>Le pagine a sinistra, il conto alla rovescia e l'uscita.</summary>
        void Pagine(Rect r, Fase fase, float t)
        {
            Fondo(r, Scuro);
            int vinte = DaRiscuotere();
            float y = 9f;
            if (PaginaTasto(r, ref y, "Calcio virtuale", Icona.Calcio, m_scheda == Scheda.Palinsesto, null, Bet)) Pagina(Scheda.Palinsesto);
            if (PaginaTasto(r, ref y, "Diretta", Icona.Diretta, false, fase == Fase.Diretta ? "" : null, Lampeggia ? Bet : ScuroTasto)) m_schermo = Schermo.Diretta;
            if (PaginaTasto(r, ref y, "Risultati", Icona.Risultati, m_scheda == Scheda.Risultati, null, Bet)) Pagina(Scheda.Risultati);
            if (PaginaTasto(r, ref y, "Classifica", Icona.Classifica, m_scheda == Scheda.Classifica, null, Bet)) Pagina(Scheda.Classifica);
            if (PaginaTasto(r, ref y, "I miei biglietti", Icona.Schedine, m_scheda == Scheda.Schedine, vinte > 0 ? Hud.Numero(vinte) : null, Verde)) Pagina(Scheda.Schedine);

            float fine = r.height / u;
            var esci = Qui(r, 9f, fine - 47f, -9f, 38f);
            if (Bottone(esci, "Esci", ScuroTasto, Color.white, 16f, Icona.Esci, true, Presa(esci, 9f, 5f, 9f, 20f))) m_schermo = Schermo.Chiuso;
            if (!Hud.Adesso) return;

            // il conto alla rovescia, grande come nelle sale
            var q = Qui(r, 9f, fine - 164f, -9f, 106f);
            Fondo(q, Buio, 8f);
            float quanto; string sopra, cifre; Color colore = Color.white;
            if (fase == Fase.Scommesse)
            {
                float m = TempoGioco - t;
                sopra = "SI GIOCA TRA"; cifre = Orologio(m); quanto = m / TempoGioco;
                if (m < 10f) colore = Lampeggia ? Rosso : Color.white;
            }
            else if (fase == Fase.Diretta) { sopra = "IN DIRETTA"; cifre = Minuto(Progresso(t)); quanto = Progresso(t); colore = Sole; }
            else { sopra = "NUOVA GIORNATA TRA"; cifre = Orologio(Totale - t); quanto = (Totale - t) / TempoRisultati; }
            Scrivi(sopra, Qui(q, 8f, 9f, -8f, 18f), 13f, Chiaro, TextAnchor.MiddleCenter);
            Scrivi(cifre, Qui(q, 8f, 27f, -8f, 54f), 48f, colore, TextAnchor.MiddleCenter);
            var barra = Qui(q, 12f, 89f, -12f, 6f);
            Fondo(barra, ScuroTasto, 3f);
            Fondo(new Rect(barra.x, barra.y, Mathf.Max(barra.height, barra.width * Mathf.Clamp01(quanto)), barra.height), fase == Fase.Diretta ? Sole : Bet, 3f);
        }

        static bool PaginaTasto(Rect r, ref float y, string nome, Icona icona, bool questa, string bollo, Color colore)
        {
            var q = Qui(r, 9f, y, -9f, 46f);
            y += 52f;
            bool premuto = Menu.Tocca(Presa(q, 9f, 3f, 9f, 3f), true, true, out bool scelta);
            if (!Hud.Adesso) return premuto;
            if (scelta) Contorno(q, 7f);
            Fondo(q, questa ? Bet : ScuroTasto, 7f);
            Simbolo(icona, new Vector2(q.x + 23f * u, q.center.y), 24f, Color.white);
            Scrivi(nome, Qui(q, 43f, 0f, bollo != null ? -30f : -6f, 0f), 17f, Color.white);
            if (bollo == null) return premuto;
            float lato = bollo == "" ? 12f : 22f;
            var b = new Rect(q.xMax - (15f + lato * 0.5f) * u, q.center.y - lato * 0.5f * u, lato * u, lato * u);
            Fondo(b, colore, lato * 0.5f);
            Scrivi(bollo, b, 14f, Color.white, TextAnchor.MiddleCenter);
            return premuto;
        }

        static readonly string[] s_minuti = new string[91];
        /// <summary>"43'": a che punto è la partita.</summary>
        static string Minuto(float prog)
        {
            int m = Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90);
            return s_minuti[m] ?? (s_minuti[m] = m + "'");
        }

        /// <summary>Il titolo di una pagina, con quello che va a destra già disegnato da chi chiama (largo tanto).</summary>
        static void Intestazione(Rect r, Icona icona, string titolo, string accanto, float aDestra)
        {
            if (!Hud.Adesso) return;
            Simbolo(icona, new Vector2(r.x + 14f * u, r.y + 15f * u), 26f, Bet);
            float w = Mathf.Min(Hud.LargaRiga(titolo, 23f * u) + 2f, r.width - (42f + aDestra) * u);
            Scrivi(titolo, new Rect(r.x + 34f * u, r.y, w, 30f * u), 23f, Inchiostro);
            float da = r.x + 44f * u + w;
            if (accanto != null) Scrivi(accanto, new Rect(da, r.y + 2f * u, Mathf.Max(20f, r.xMax - aDestra * u - da), 30f * u), 15.5f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
        }

        /// <summary>Freccia indietro, "2 di 5", freccia avanti, in alto a destra. Occupa 150 u.</summary>
        void Sfoglia(Rect r, int quante)
        {
            m_pagina = Mathf.Clamp(m_pagina, 0, Mathf.Max(0, quante - 1));
            var q = Qui(r, r.width / u - 150f, 0f, 150f, 30f);
            // col dito le due frecce si prendono anche sopra, di lato e fin dentro il numero della pagina
            Rect indietro = Qui(q, 0f, 0f, 40f, 0f), avanti = Qui(q, 110f, 0f, 40f, 0f);
            if (Bottone(indietro, "", Color.white, Inchiostro, 15f, Icona.Prima, m_pagina > 0, Presa(indietro, 20f, 16f, 14f, 4f))) m_pagina--;
            if (Hud.Adesso) Scrivi($"{m_pagina + 1} di {quante}", Qui(q, 42f, 0f, 66f, 0f), 15f, Inchiostro, TextAnchor.MiddleCenter);
            if (Bottone(avanti, "", Color.white, Inchiostro, 15f, Icona.Dopo, m_pagina < quante - 1, Presa(avanti, 14f, 16f, 5f, 4f))) m_pagina++;
        }

        static void Vuoto(Rect r, Icona icona, string testo)
        {
            Fondo(r, Color.white, 8f);
            Simbolo(icona, new Vector2(r.center.x, r.center.y - 34f * u), 76f, Linea);
            Hud.Testo(testo, new Rect(r.x + 24f * u, r.center.y + 16f * u, r.width - 48f * u, 70f * u), 17f * u, Grigio, TextAnchor.UpperCenter, Hud.Mano.Piana, true);
        }

        // ------------------------------------------------------------------ il palinsesto e i risultati

        static float LargoNomi(Rect r) => Mathf.Max(190f, r.width / u * 0.33f);
        /// <summary>La casella dell'esito e, dentro la riga r: tre gruppi (1X2, under e over, goal) con un po' d'aria fra l'uno e l'altro.</summary>
        static Rect Casella(Rect r, int e, float sopra, float sotto)
        {
            float nomi = LargoNomi(r), larga = (r.width / u - nomi - 6f - 20f) / NumEsiti;
            return Qui(r, nomi + e * larga + (e >= 5 ? 20f : e >= 3 ? 10f : 0f), sopra, larga - 5f, -sotto);
        }

        static readonly string[] s_gruppi = { "ESITO FINALE", "UNDER/OVER 2,5", "GOAL/NO GOAL" };

        static void Colonne(Rect r)
        {
            if (!Hud.Adesso) return;
            Fondo(r, Scuro, 6f);
            Scrivi("PARTITA", Qui(r, 12f, 0f, LargoNomi(r) - 20f, 0f), 13f, Chiaro);
            for (int e = 0; e < NumEsiti; e++) Scrivi(Esiti[e], Casella(r, e, 16f, 2f), 17f, Color.white, TextAnchor.MiddleCenter);
            for (int g = 0; g < 3; g++)
            {
                Rect a = Casella(r, g == 0 ? 0 : g == 1 ? 3 : 5, 3f, 2f), b = Casella(r, g == 0 ? 2 : g == 1 ? 4 : 6, 3f, 2f);
                Scrivi(s_gruppi[g], Rect.MinMaxRect(a.x, a.y, b.xMax, a.y + Mathf.Round(14f * u)), 11.5f, Chiaro, TextAnchor.MiddleCenter);
            }
        }

        static Rect Riga(Rect r, int i, float da)
        {
            float alta = Mathf.Min(86f, (r.height / u - da) / NumPartite);
            return Qui(r, 0f, da + i * alta, 0f, alta - 5f);
        }

        /// <summary>Numero della partita, squadre coi colori e, se si gioca o si è giocato, i gol.</summary>
        static void Squadre(Rect q, int i, Partita p, float prog, bool gol, Color coloreGol)
        {
            if (!Hud.Adesso) return;
            float nomi = LargoNomi(q), c = q.height / u * 0.5f;
            Scrivi(Hud.Numero(101 + i), Qui(q, 11f, 0f, 27f, 0f), 13f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            for (int s = 0; s < 2; s++)
            {
                float y = s == 0 ? c - 23f : c + 1f;
                int squadra = s == 0 ? p.casa : p.ospite;
                Colori(Qui(q, 40f, y + 4f, 11f, 14f), squadra);
                Scrivi(Nome(squadra), Qui(q, 58f, y, nomi - 58f - (gol ? 38f : 8f), 22f), 17f, Inchiostro);
                if (gol) Scrivi(Hud.Numero(Gol(s == 0 ? p.tempiC : p.tempiO, prog)), Qui(q, nomi - 36f, y, 26f, 22f), 20f, coloreGol, TextAnchor.MiddleRight);
            }
        }

        /// <summary>Una quota che non si può toccare: verde pieno se l'esito è uscito, verde chiaro se per ora va bene.</summary>
        static void QuotaFerma(Rect q, Partita p, int e, float prog)
        {
            if (!Hud.Adesso) return;
            int st = prog <= 0f ? 0 : Stato(p, e, prog);
            Fondo(q, st == 1 ? Verde : st == 2 ? VerdeTenue : Spento, 6f);
            Scrivi(p.qt[e], new Rect(q.x + 2f * u, q.y, q.width - 4f * u, q.height), 17f, st == 1 ? Color.white : st == 2 ? new Color32(12, 92, 46, 255) : new Color32(150, 156, 168, 255), TextAnchor.MiddleCenter);
        }

        void Palinsesto(Rect r, Fase fase, float t)
        {
            bool aperte = fase == Fase.Scommesse;
            float prog = Progresso(t);
            Intestazione(r, Icona.Calcio, "Salento League", Giornata(s_giornata), 176f);
            if (Hud.Adesso)
                Targhetta(Qui(r, r.width / u - 168f, 3f, 168f, 25f), aperte ? "SCOMMESSE APERTE" : fase == Fase.Diretta ? "IN DIRETTA" : "SCOMMESSE CHIUSE",
                    aperte ? Verde : fase == Fase.Diretta ? Bet : Grigio, Color.white, 14f);
            Colonne(Qui(r, 0f, 37f, 0f, 38f));
            for (int i = 0; i < NumPartite; i++)
            {
                var p = s_partite[i];
                var q = Riga(r, i, 80f);
                int mia = Scelta(i);
                Fondo(q, Color.white, 7f);
                if (mia >= 0) Fondo(Qui(q, 0f, 0f, 6f, 0f), Sole, 3f);
                Squadre(q, i, p, prog, !aperte, fase == Fase.Diretta ? Bet : Inchiostro);
                for (int e = 0; e < NumEsiti; e++)
                {
                    var c = Casella(q, e, 7f, 7f);
                    if (!aperte) { QuotaFerma(c, p, e, prog); continue; }
                    if (i == 0 && e == 0) m_primo = Menu.Prossima;
                    if (Bottone(c, p.qt[e], mia == e ? Sole : Tasto, Inchiostro, 19f, presa: Presa(c, 2f, 7f, 2f, 7f))) { m_stampata = null; Scegli(i, e); }       // col dito: tutta l'altezza della riga
                }
            }
            if (!aperte) m_primo = 0;
        }

        static int s_giornataScritta = -1;
        static string s_giornataTesto;
        static string Giornata(int n)
        {
            if (n != s_giornataScritta) { s_giornataScritta = n; s_giornataTesto = "Giornata " + n; }
            return s_giornataTesto;
        }

        void Risultati(Rect r)
        {
            m_primo = 2;
            if (s_passate.Count == 0)
            {
                Intestazione(r, Icona.Risultati, "Risultati", null, 0f);
                Vuoto(Qui(r, 0f, 37f, 0f, 0f), Icona.Orologio, "Ancora nessuna giornata finita: la prima diretta sta per arrivare.");
                return;
            }
            Sfoglia(r, s_passate.Count);
            var g = s_passate[m_pagina];
            Intestazione(r, Icona.Risultati, "Risultati", Giornata(g.giornata), 158f);
            Colonne(Qui(r, 0f, 37f, 0f, 38f));
            for (int i = 0; i < NumPartite; i++)
            {
                var q = Riga(r, i, 80f);
                Fondo(q, Color.white, 7f);
                Squadre(q, i, g.partite[i], 1f, true, Inchiostro);
                for (int e = 0; e < NumEsiti; e++) QuotaFerma(Casella(q, e, 7f, 7f), g.partite[i], e, 1f);
            }
        }

        // ------------------------------------------------------------------ la classifica

        static readonly List<int> s_ordine = new List<int>();
        static int s_ordineDi = -1;

        static void Ordina()
        {
            int fatte = s_passate.Count > 0 ? s_passate[0].giornata : 0;
            if (fatte == s_ordineDi && s_ordine.Count == s_punti.Length) return;
            s_ordineDi = fatte;
            s_ordine.Clear();
            for (int i = 0; i < s_punti.Length; i++) s_ordine.Add(i);
            s_ordine.Sort((a, b) => s_punti[b] != s_punti[a] ? s_punti[b].CompareTo(s_punti[a])
                : s_gf[b] - s_gs[b] != s_gf[a] - s_gs[a] ? (s_gf[b] - s_gs[b]).CompareTo(s_gf[a] - s_gs[a]) : a.CompareTo(b));
        }

        static readonly string[] s_colonne = { "G", "V", "N", "P", "GOL", "ULTIME 5", "PUNTI" };
        static readonly float[] s_larghe = { 32f, 32f, 32f, 32f, 60f, 116f, 58f };

        void Classifica(Rect r)
        {
            m_primo = 3;
            if (!Hud.Adesso) return;
            Ordina();
            Intestazione(r, Icona.Classifica, "Classifica", s_passate.Count > 0 ? "dopo la giornata " + s_ordineDi : "si parte adesso", 0f);
            var testa = Qui(r, 0f, 37f, 0f, 26f);
            Fondo(testa, Scuro, 6f);
            Scrivi("SQUADRA", Qui(testa, 60f, 0f, 90f, 0f), 13f, Chiaro);
            for (int k = 0; k < s_colonne.Length; k++) Scrivi(s_colonne[k], Colonna(testa, k), 13f, Chiaro, TextAnchor.MiddleCenter);
            int n = s_ordine.Count;
            float alta = Mathf.Min(46f, (r.height / u - 67f) / n);
            for (int k = 0; k < n; k++)
            {
                int i = s_ordine[k], perse = s_giocate[i] - s_vinte[i] - s_pari[i];
                var q = Qui(r, 0f, 67f + k * alta, 0f, alta - 3f);
                Fondo(q, Color.white, 6f);
                bool prima = k == 0 && s_punti[i] > 0;
                if (prima) Fondo(Qui(q, 0f, 0f, 6f, 0f), Sole, 3f);
                Scrivi(Hud.Numero(k + 1), Qui(q, 10f, 0f, 24f, 0f), 16f, prima ? Inchiostro : Grigio, TextAnchor.MiddleCenter);
                Colori(new Rect(q.x + 41f * u, q.center.y - 7f * u, 11f * u, 14f * u), i);
                Scrivi(Nome(i), Rect.MinMaxRect(q.x + 60f * u, q.y, Colonna(q, 0).x - 4f * u, q.yMax), 17f, Inchiostro);
                Numeretto(q, 0, s_giocate[i]); Numeretto(q, 1, s_vinte[i]); Numeretto(q, 2, s_pari[i]); Numeretto(q, 3, perse);
                Scrivi(s_gf[i] + ":" + s_gs[i], Colonna(q, 4), 16f, Grigio, TextAnchor.MiddleCenter, Hud.Mano.Piana);
                Forma(Colonna(q, 5), i);
                Scrivi(Hud.Numero(s_punti[i]), Colonna(q, 6), 20f, Inchiostro, TextAnchor.MiddleCenter);
            }
        }

        static void Numeretto(Rect q, int k, int n) => Scrivi(Hud.Numero(n), Colonna(q, k), 16f, Grigio, TextAnchor.MiddleCenter, Hud.Mano.Piana);

        static Rect Colonna(Rect r, int k)
        {
            float x = r.width / u - 6f;
            for (int i = s_larghe.Length - 1; i >= k; i--) x -= s_larghe[i];
            return Qui(r, x, 0f, s_larghe[k], 0f);
        }

        /// <summary>Le ultime cinque partite: verde vinta, grigia pari, rossa persa; la più recente a destra.</summary>
        static void Forma(Rect r, int squadra)
        {
            int quante = Mathf.Min(5, s_passate.Count);
            for (int k = 0; k < quante; k++)
                foreach (var p in s_passate[k].partite)
                {
                    if (p.casa != squadra && p.ospite != squadra) continue;
                    int d = p.casa == squadra ? p.golC - p.golO : p.golO - p.golC;
                    var b = new Rect(r.xMax - (k * 21f + 26f) * u, r.center.y - 9f * u, 18f * u, 18f * u);
                    Fondo(b, d > 0 ? Verde : d < 0 ? Rosso : Grigio, 9f);
                    Scrivi(d > 0 ? "V" : d < 0 ? "P" : "N", b, 12f, Color.white, TextAnchor.MiddleCenter);
                    break;
                }
        }

        // ------------------------------------------------------------------ i biglietti giocati

        void Biglietti(Rect r)
        {
            m_primo = 4;
            int n = s_schedine.Count;
            if (n == 0)
            {
                Intestazione(r, Icona.Schedine, "I miei biglietti", null, 0f);
                Vuoto(Qui(r, 0f, 37f, 0f, 0f), Icona.Schedine, "Non hai ancora giocato: tocca una quota nel palinsesto.");
                return;
            }
            const float alta = 57f;
            int stanno = Mathf.Max(1, Mathf.FloorToInt((r.height / u - 37f) / alta)), pagine = (n + stanno - 1) / stanno;
            m_guarda = Mathf.Clamp(m_guarda, 0, n - 1);
            if (m_cercato) { m_cercato = false; m_appenaAperto = true; m_pagina = m_guarda / stanno; }
            if (pagine > 1)
            {
                int prima = m_pagina;
                Sfoglia(r, pagine);
                if (m_pagina != prima) m_guarda = m_pagina * stanno;
            }
            else m_pagina = 0;
            Intestazione(r, Icona.Schedine, "I miei biglietti", null, pagine > 1 ? 158f : 0f);
            for (int k = 0; k < stanno; k++)
            {
                int i = m_pagina * stanno + k;
                if (i >= n) break;
                var s = s_schedine[i];
                var q = Qui(r, 0f, 37f + k * alta, 0f, alta - 6f);
                bool premuto = Menu.Tocca(Presa(q, 0f, 3f, 0f, 3f), true, true, out bool scelta);
                // con le frecce il biglietto si vede subito; col mouse quando lo si tocca
                if (premuto || (scelta && Hud.Adesso && !q.Contains(Event.current.mousePosition))) m_guarda = i;
                if (premuto && s.stato == 1 && Sportello) Menu.Scegli(m_riscuoti);
                if (!Hud.Adesso) continue;
                if (scelta) Contorno(q, 7f);
                Fondo(q, i == m_guarda ? Color.Lerp(Sole, Color.white, 0.62f) : Color.white, 7f);
                string stato; Color col;
                switch (s.stato)
                {
                    case 1: stato = "VINCENTE"; col = Verde; break;
                    case 2: stato = "PERDENTE"; col = Rosso; break;
                    case 3: stato = "PAGATO"; col = Grigio; break;
                    default: stato = s.giornata == s_giornata && ProgressoDi(s) <= 0f ? "IN ATTESA" : "IN GIOCO"; col = Bet; break;
                }
                if (s.stato == 0) col = Scuro;
                float fine = q.width / u;
                Targhetta(Qui(q, fine - 112f, 12f, 102f, 27f), stato, col, Color.white, 14f);
                Scrivi(Hud.Euro(s.vincita), Qui(q, fine - 212f, 0f, 92f, 0f), 20f, s.stato == 2 ? Grigio : Inchiostro, TextAnchor.MiddleRight);
                Scrivi($"{s.codice}   <color=#646a79>giornata {s.giornata}</color>", Qui(q, 12f, 4f, fine - 230f, 23f), 17f, Inchiostro);
                Scrivi($"{Tipo(s.giocate.Count)}, {Hud.Euro(s.importo)} a {Virgola(s.quota)}", Qui(q, 12f, 26f, fine - 230f, 20f), 14.5f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            }
        }

        static string Tipo(int n) => n == 1 ? "singola" : "multipla da " + n;

        int m_riscuoti;     // il numero del tasto "Riscuoti"

        /// <summary>A destra, il biglietto scelto: le giocate una per una e, se ha vinto, il tasto per riscuotere.</summary>
        void Biglietto(Rect r)
        {
            var s = s_schedine[Mathf.Clamp(m_guarda, 0, s_schedine.Count - 1)];
            // una multipla da cinque è lunga: se non ci sta tutta, il biglietto si guarda un po' più da lontano
            float vero = u, alto = AltoScontrino(s, true), piccolo = Mathf.Min(1f, (r.height / u - 58f) / alto);
            u = vero * piccolo;
            Scontrino(Qui(r, (LargaColonna / piccolo - 252f) * 0.5f, 0f, 252f, alto), s, true);
            u = vero;
            var sotto = Qui(r, 0f, r.height / u - 50f, 0f, 50f);
            m_riscuoti = Menu.Prossima;
            if (s.stato == 1 && Sportello)
            {
                m_primo = m_riscuoti;
                if (Bottone(sotto, "RISCUOTI " + Hud.Euro(s.vincita), Verde, Color.white, 22f, Icona.Soldi)) Riscuoti(s);
            }
            else if (s.stato == 1) { Fondo(sotto, VerdeTenue, 7f); Scrivi("Si riscuote alla cassa o al totem", Qui(sotto, 10f, 0f, -10f, 0f), 16f, new Color32(12, 92, 46, 255), TextAnchor.MiddleCenter); }
            else
            {
                Fondo(sotto, Color.white, 7f);
                int prese = 0;
                float prog = ProgressoDi(s);
                foreach (var g in s.giocate) if (Stato(s.partite[g.partita], g.esito, prog) > 0) prese++;
                Scrivi(s.stato == 3 ? "Già pagato" : s.stato == 2 ? $"Prese {prese} su {s.giocate.Count}: non basta" : prog <= 0f ? "Si gioca tra poco" : $"Per ora prese {prese} su {s.giocate.Count}",
                    Qui(sotto, 10f, 0f, -10f, 0f), 16f, Inchiostro, TextAnchor.MiddleCenter);
            }
        }

        // ------------------------------------------------------------------ la schedina da giocare

        void Compila(Rect r, Fase fase)
        {
            bool aperte = fase == Fase.Scommesse;
            int n = m_bozza.Count;
            Fondo(r, Color.white, 8f);
            var testa = Qui(r, 0f, 0f, 0f, 36f);
            Fondo(testa, Scuro, 8f);
            Fondo(Qui(testa, 0f, 18f, 0f, 0f), Scuro);
            Simbolo(Icona.Schedine, new Vector2(testa.x + 22f * u, testa.center.y), 22f, Color.white);
            Scrivi("Schedina", Qui(testa, 40f, 0f, 110f, 0f), 19f, Color.white);
            if (n > 0) Targhetta(Qui(testa, LargaColonna - 122f, 7f, 112f, 22f), n == 1 ? "SINGOLA" : "MULTIPLA × " + n, Sole, Inchiostro, 13.5f);

            float fine = r.height / u, basso = fine - 236f;
            if (n == 0)
            {
                Simbolo(aperte ? Icona.Schedine : Icona.Chiuso, new Vector2(r.center.x, r.y + (basso * 0.5f - 14f) * u), 70f, Linea);
                Hud.Testo(aperte ? "Tocca una quota per metterla in schedina" : "Scommesse chiuse: si riapre con la prossima giornata",
                    Qui(r, 30f, basso * 0.5f + 32f, -30f, 48f), 16f * u, Grigio, TextAnchor.UpperCenter, Hud.Mano.Piana, true);
            }
            int togli = -1;
            float alta = Mathf.Min(46f, (basso - 42f) / NumPartite);
            for (int i = 0; i < n; i++)
            {
                var g = m_bozza[i];
                var p = s_partite[g.partita];
                var q = Qui(r, 7f, 41f + i * alta, -7f, alta - 4f);
                if (Menu.Tocca(q, true, true, out bool scelta)) togli = i;
                if (!Hud.Adesso) continue;
                if (scelta) Contorno(q, 6f);
                Fondo(q, Tasto, 6f);
                Scrivi($"{Nome(p.casa)} - {Nome(p.ospite)}", Qui(q, 9f, 1f, -86f, alta * 0.5f - 3f), 14f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
                Scrivi(EsitiLunghi[g.esito], Qui(q, 9f, alta * 0.5f - 4.5f, -86f, alta * 0.5f - 3f), 16f, Inchiostro);
                Scrivi(p.qt[g.esito], Qui(q, q.width / u - 82f, 0f, 48f, 0f), 19f, Inchiostro, TextAnchor.MiddleRight);
                Simbolo(Icona.Togli, new Vector2(q.xMax - 16f * u, q.center.y), 14f, scelta ? Rosso : Grigio);
            }
            if (togli >= 0) m_bozza.RemoveAt(togli);

            // sotto: quota, importo, vincita e il tasto grande
            float quota = QuotaTotale();
            Fondo(Qui(r, 12f, basso, -12f, 1f), Linea);
            Voce(r, basso + 5f, 24f, "Quota totale", n > 0 ? Virgola(quota) : "-", 18f, Inchiostro);
            Scrivi("Importo", Qui(r, 12f, basso + 33f, 90f, 40f), 16f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            var casella = Qui(r, LargaColonna - 180f, basso + 33f, 168f, 40f);
            Importo(casella);
            for (int i = 0; i < s_monete.Length; i++)
            {
                float w = (LargaColonna - 24f + 5f) / s_monete.Length;
                var moneta = Qui(r, 12f + i * w, basso + 80f, w - 5f, 32f);
                if (Bottone(moneta, s_monete[i], Tasto, Inchiostro, 15.5f, presa: Presa(moneta, 2f, 3f, 2f, 18f))) Aggiungi(i);       // col dito: anche sulla riga della vincita, sotto
            }
            int importo = Mathf.Clamp(m_importo, MinImporto, MaxImporto);
            Voce(r, basso + 117f, 32f, "Vincita possibile", n > 0 ? Hud.Euro(Vincita(importo, quota)) : "-", 26f, Verde);
            bool soldi = Credito >= importo;
            string gioca = !aperte ? "CHIUSO" : n > 0 && !soldi ? "CREDITO BASSO" : "SCOMMETTI " + Hud.Euro(importo);
            if (Bottone(Qui(r, 12f, basso + 152f, -12f, 48f), gioca, Verde, Color.white, 22f, aperte ? (n > 0 && !soldi ? Icona.Soldi : Icona.Stampa) : Icona.Chiuso, aperte && n > 0 && soldi)) Gioca();
            var svuota = Qui(r, 12f, basso + 205f, -12f, 24f);
            if (Bottone(svuota, "Svuota", Color.white, Grigio, 14f, Icona.Cestino, n > 0, Presa(svuota, 0f, 2f, 0f, 20f))) m_bozza.Clear();
        }

        static void Voce(Rect r, float y, float alta, string nome, string valore, float corpo, Color c)
        {
            Scrivi(nome, Qui(r, 12f, y, 130f, alta), 16f, Grigio, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            Scrivi(valore, Qui(r, 146f, y, -12f, alta), corpo, c, TextAnchor.MiddleRight);
        }

        static readonly string[] s_monete = { "+2", "+5", "+10", "+50", "C" };
        static readonly int[] s_moneteValgono = { 2, 5, 10, 50, 0 };

        void Aggiungi(int i)
        {
            m_scritto = -9f;
            m_importo = s_moneteValgono[i] == 0 ? MinImporto : Mathf.Min(MaxImporto, m_importo + s_moneteValgono[i]);
        }

        bool Scrive => Time.unscaledTime - m_scritto < 2.5f;

        /// <summary>L'importo: "meno" e "più" ai lati, sinistra e destra con tastiera e pad, oppure i numeri della tastiera.
        /// Col dito non si scrive: mezza casella toglie e mezza aggiunge, e si prende anche sulla scritta accanto.</summary>
        void Importo(Rect r)
        {
            var e = Event.current;
            if (e.type == EventType.KeyDown)
            {
                if (e.character >= '0' && e.character <= '9')
                {
                    int v = (Scrive ? m_importo : 0) * 10 + (e.character - '0');
                    if (v > 0) { m_importo = Mathf.Min(MaxImporto, v); m_scritto = Time.unscaledTime; }
                    e.Use();
                }
                else if (e.keyCode == KeyCode.Backspace) { m_importo /= 10; m_scritto = Time.unscaledTime; e.Use(); }
            }
            bool premuto = Menu.Tocca(Presa(r, 60f, 12f, 8f, 3f), true, true, out bool scelta, true);
            int passo = Menu.Lato(scelta);
            if (premuto && e.type != EventType.Repaint)
                passo = Tocco.Mostra ? (e.mousePosition.x < r.center.x ? -1 : 1)
                    : e.mousePosition.x < r.x + r.width * 0.3f ? -1 : e.mousePosition.x > r.x + r.width * 0.7f ? 1 : 0;
            if (passo != 0)
            {
                m_scritto = -9f;
                int k = m_importo;
                if (passo > 0) { foreach (int v in Importi) if (v > k) { m_importo = v; break; } }
                else for (int i = Importi.Length - 1; i >= 0; i--) if (Importi[i] < k) { m_importo = Importi[i]; break; }
            }
            if (!Scrive) m_importo = Mathf.Clamp(m_importo, MinImporto, MaxImporto);
            if (!Hud.Adesso) return;
            if (scelta) Contorno(r, 7f);
            Fondo(r, Buio, 7f);
            Fondo(Qui(r, 3f, 3f, 36f, -3f), ScuroTasto, 5f);
            Fondo(Qui(r, r.width / u - 39f, 3f, 36f, -3f), ScuroTasto, 5f);
            Scrivi("−", Qui(r, 3f, 2f, 36f, -5f), 24f, Color.white, TextAnchor.MiddleCenter);
            Scrivi("+", Qui(r, r.width / u - 39f, 2f, 36f, -5f), 24f, Color.white, TextAnchor.MiddleCenter);
            Scrivi(Hud.Euro(m_importo), Qui(r, 42f, 0f, -42f, 0f), 23f, m_importo < MinImporto ? Rosso : VerdeLuce, TextAnchor.MiddleCenter);
        }

        // ------------------------------------------------------------------ il biglietto

        const float TempoStampa = 1.5f;

        /// <summary>La colonna mentre esce il biglietto: la conferma in alto, il resto è della carta.</summary>
        void Stampata(Rect r)
        {
            float da = Time.unscaledTime - m_stampa;
            bool pronto = da > TempoStampa;
            var q = Qui(r, 0f, 0f, 0f, 58f);
            Fondo(q, pronto ? Verde : Scuro, 8f);
            Simbolo(pronto ? Icona.Ok : Icona.Stampa, new Vector2(q.x + 29f * u, q.center.y), 32f, Color.white);
            Scrivi(pronto ? "Scommessa accettata" : "Stampa in corso...", Qui(q, 55f, 8f, -10f, 24f), 19f, Color.white);
            Scrivi(pronto ? "Ritira il biglietto. In bocca al lupo!" : "Non spingere la macchina", Qui(q, 55f, 31f, -10f, 19f), 14f, Color.white, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            int questo = Menu.Prossima;
            var ritira = Qui(r, 0f, 66f, 0f, 38f);
            bool preso = Bottone(ritira, "Ritira e gioca ancora", Color.white, Inchiostro, 16f, Icona.Schedine, pronto, Presa(ritira, 0f, 4f, 0f, 20f));
            if (!preso && !(da > 9f && Hud.Adesso)) return;     // dopo un po' lo si ritira da soli
            m_stampata = null;
            if (Menu.Scelta == questo) Menu.Scegli(m_primo);
        }

        /// <summary>La carta che sale dalla fessura della stampante, a scatti, una riga alla volta.</summary>
        void Rotolo(Rect m)
        {
            if (!Hud.Adesso || m_stampata == null) return;
            var s = m_stampata;
            float cx = m.xMax - 176f * u, giu = Mathf.Round(m.yMax - Fessura * u);
            float alto = AltoScontrino(s, false), fuori = Mathf.Clamp01((Time.unscaledTime - m_stampa) / TempoStampa);
            fuori = Mathf.Ceil(fuori * 26f) / 26f;
            float h = Mathf.Round(alto * u * fuori);
            var vede = new Rect(Mathf.Round(cx - 126f * u), giu - h, Mathf.Round(252f * u), h);
            if (h < 2f) return;
            GUI.BeginClip(vede);
            Scontrino(new Rect(0f, 0f, vede.width, Mathf.Round(alto * u)), s, false);
            GUI.EndClip();
            Fondo(new Rect(vede.x, giu - 7f * u, vede.width, 7f * u), new Color(0f, 0f, 0f, 0.16f));       // l'ombra della fessura
            Fondo(new Rect(vede.x, giu - 3f * u, vede.width, 3f * u), new Color(0f, 0f, 0f, 0.30f));
        }

        static float AltoScontrino(Schedina s, bool segna) => 107f + s.giocate.Count * 31f + 84f + (segna ? 44f : 0f) + 74f;

        static readonly string[] s_mercati = { "ESITO FINALE", "ESITO FINALE", "ESITO FINALE", "UNDER/OVER 2,5", "UNDER/OVER 2,5", "GOAL/NO GOAL", "GOAL/NO GOAL" };

        /// <summary>Il biglietto stampato, come quelli veri: dove, quando, le giocate, quanto si vince, il codice a barre.
        /// segna: accanto a ogni giocata com'è andata, e il timbro in fondo.</summary>
        static void Scontrino(Rect r, Schedina s, bool segna)
        {
            if (!Hud.Adesso) return;
            var carta = Hud.Immagine("bet_carta");
            if (segna) Fondo(new Rect(r.x + 4f * u, r.y + 12f * u, r.width, r.height - 8f * u), new Color(0f, 0f, 0f, 0.18f), 4f);
            if (carta != null) GUI.DrawTextureWithTexCoords(r, carta, new Rect(0f, 1f - Mathf.Min(1f, r.height / u / 512f), 1f, Mathf.Min(1f, r.height / u / 512f)));
            else Fondo(r, Color.white);
            var logo = Hud.Immagine("bet_logo_nero");
            if (logo != null) GUI.DrawTexture(Qui(r, 66f, 15f, 120f, 120f * logo.height / logo.width), logo);
            const Hud.Mano M = Hud.Mano.Stampante;
            float y = 50f;
            void Centro(string testo, float corpo, float alta) { Scrivi(testo, Qui(r, 12f, y, -12f, alta), corpo, Inchiostro, TextAnchor.MiddleCenter, M); y += alta; }
            void Due(string a, string b, float corpo, float alta)
            {
                Rect q = Qui(r, 14f, y, -14f, alta);
                float wb = Hud.LargaRiga(b, corpo * u, M) + 2f;
                Scrivi(b, new Rect(q.xMax - wb, q.y, wb, q.height), corpo, Inchiostro, TextAnchor.MiddleRight, M);
                Scrivi(a, new Rect(q.x, q.y, q.width - wb - 6f * u, q.height), corpo, Inchiostro, TextAnchor.MiddleLeft, M);
                y += alta;
            }
            void Taglio() { for (float x = 14f; x < r.width / u - 16f; x += 7f) Fondo(Qui(r, x, y + 4f, 4f, 1f), Inchiostro); y += 10f; }

            Centro(s.dove, 12f, 15f);
            Centro($"GIORNATA {s.giornata}  ORE {s.ora}", 12f, 15f);
            Centro(s.codice, 15f, 18f);
            Taglio();                                                   // 107
            float prog = segna ? ProgressoDi(s) : 0f;
            foreach (var g in s.giocate)
            {
                var p = s.partite[g.partita];
                float su = y;
                Due($"{101 + g.partita} {Nome(p.casa)}-{Nome(p.ospite)}", segna && prog > 0f ? $"{Gol(p.tempiC, prog)}-{Gol(p.tempiO, prog)}" : "", 12f, 14f);
                int st = segna ? Stato(p, g.esito, prog) : 0;
                if (segna && prog > 0f) Simbolo(st > 0 ? Icona.Ok : st < 0 ? Icona.No : Icona.Attesa, new Vector2(r.xMax - 23f * u, r.y + (su + 21f) * u), 15f, st > 0 ? Verde : st < 0 ? Rosso : Grigio);
                var q = Qui(r, 14f, y, segna && prog > 0f ? -36f : -14f, 15f);
                float wq = Hud.LargaRiga(p.qt[g.esito], 13.5f * u, M) + 2f;
                Scrivi(p.qt[g.esito], new Rect(q.xMax - wq, q.y, wq, q.height), 13.5f, Inchiostro, TextAnchor.MiddleRight, M);
                Scrivi($"{s_mercati[g.esito]}: {Esiti[g.esito]}", new Rect(q.x, q.y, q.width - wq - 5f * u, q.height), 13.5f, Inchiostro, TextAnchor.MiddleLeft, M);
                y += 17f;
            }
            Taglio();
            Due(s.giocate.Count == 1 ? "SINGOLA, QUOTA" : $"MULTIPLA {s.giocate.Count} EVENTI, QUOTA", Virgola(s.quota), 12.5f, 17f);
            Due("IMPORTO", Hud.Euro(s.importo), 12.5f, 17f);
            Due("VINCITA", Hud.Euro(s.vincita), 21f, 27f);
            y += 13f;                                                   // + 84
            if (segna)
            {
                string timbro = s.stato == 1 ? "VINCENTE" : s.stato == 2 ? "NON VINCENTE" : s.stato == 3 ? "PAGATO" : "IN GIOCO";
                Color c = s.stato == 1 ? Verde : s.stato == 2 ? Rosso : s.stato == 3 ? new Color32(40, 80, 170, 255) : Grigio;
                float w = Hud.LargaRiga(timbro, 22f * u) + 24f * u;
                var t = new Rect(r.center.x - w * 0.5f, r.y + (y - 2f) * u, w, 32f * u);
                var m0 = GUI.matrix;
                GUIUtility.RotateAroundPivot(-3f, t.center);
                Fondo(t, c, 5f);
                Fondo(new Rect(t.x + 2.5f * u, t.y + 2.5f * u, t.width - 5f * u, t.height - 5f * u), new Color32(250, 248, 240, 255), 3f);
                Scrivi(timbro, t, 22f, c, TextAnchor.MiddleCenter);
                GUI.matrix = m0;
                y += 44f;
            }
            // il codice a barre: sempre lo stesso per lo stesso biglietto
            int seme = 17;
            foreach (char ch in s.codice) seme = seme * 31 + ch;
            for (float x = 34f; x < 214f;)
            {
                seme = seme * 1103515245 + 12345;
                int b = (seme >> 16) & 3, vuoto = (seme >> 19) & 1;
                Fondo(Qui(r, x, y, b * 0.8f + 1f, 30f), Inchiostro);
                x += b * 0.8f + 3f + vuoto * 1.5f;
            }
            y += 34f;
            Centro("VIETATO AI MINORI. PUÒ CAUSARE DIPENDENZA,", 9f, 12f);
            Centro("DEBITI E CUGINI CHE TI CHIEDONO SOLDI", 9f, 12f);
        }

        // ------------------------------------------------------------------ i messaggi, dentro il terminale

        /// <summary>Il messaggio più vecchio in r, gli altri aspettano il loro turno. Falso se non ce ne sono.</summary>
        bool Messaggio(Rect r)
        {
            if (m_avvisi.Count == 0) return false;
            if (!Hud.Adesso) return true;
            Aspettano(1);
            var a = m_avvisi[0];
            Fondo(r, a.colore, 7f);
            Scrivi(a.testo, new Rect(r.x + 12f * u, r.y, r.width - 24f * u, r.height), 16f, Color.white, TextAnchor.MiddleCenter);
            return true;
        }
    }
}
