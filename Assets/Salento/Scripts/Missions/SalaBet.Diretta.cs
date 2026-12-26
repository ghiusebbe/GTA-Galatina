using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La diretta SalentoBet a tutto schermo: il televisore della sala ingrandito, con la grafica da TV sopra. E quello che si vede
    /// girando per la sala o fuori: il riquadretto della giornata, la freccia che dice dove andare, i messaggi.
    /// </summary>
    public partial class SalaBet
    {
        static readonly Color s_tv = new Color32(24, 25, 31, 240), s_tvRiga = new Color32(46, 48, 58, 255);

        // ------------------------------------------------------------------ la diretta

        void Diretta()
        {
            var fase = FaseOra(out float t);
            float W = Screen.width, H = Screen.height, prog = Progresso(t);
            Menu.Inizia("salabet_diretta");
            Fondo(new Rect(0f, 0f, W, H), Color.black);
            // il televisore è 16:9; la grafica è disegnata su 1280 x 720 u, qualunque sia lo schermo
            float w = Mathf.Round(Mathf.Min(W, H * 16f / 9f)), h = Mathf.Round(w * 9f / 16f);
            u = w / 1280f;
            var tv = new Rect(Mathf.Round((W - w) * 0.5f), Mathf.Round((H - h) * 0.5f), w, h);
            var p = s_partite[s_evidenza];
            int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);

            if (Hud.Adesso)
            {
                var filmato = SalaSlotInterno.TvCalcio;
                // mentre si gioca la schedina, o finché il filmato non parte: fondo neutro (non il campetto a quadretti della TV)
                if (fase == Fase.Scommesse || !(filmato is RenderTexture)) Neutro(tv);
                else if (SalaSlotInterno.TvSpecchio) GUI.DrawTextureWithTexCoords(tv, filmato, new Rect(1f, 0f, -1f, 1f));
                else GUI.DrawTexture(tv, filmato, ScaleMode.StretchToFill);

                Tabellone(tv, p, c, o, fase == Fase.Scommesse ? Orologio(TempoGioco - t) : fase == Fase.Diretta ? Minuto(prog) : "FIN");
                Marchio(tv, fase);
                bool mie = LeMie(tv, fase, prog);
                float dg = Time.unscaledTime - m_golQuando;
                // al centro, nello spazio che le schedine a destra lasciano libero
                var mezzo = Qui(tv, 28f, 0f, mie ? -310f : -28f, 0f);
                if (fase == Fase.Scommesse) Presentazione(mezzo, p, t);
                else if (fase == Fase.Risultati) Finale(mezzo, p);
                else if (dg < 3.4f) FasciaGol(tv, p, c, o, dg);
                else if (prog >= 0.5f && prog < 0.57f) Sottopancia(tv, "FINE PRIMO TEMPO", p, c, o);
                var striscia = Qui(tv, 0f, 624f, 0f, 36f);
                if (!Messaggio(striscia)) AltriCampi(striscia, prog);
            }

            var barra = Qui(tv, 0f, 660f, 0f, 60f);
            Fondo(barra, Buio);
            // col dito i quattro tasti si prendono per tutta l'altezza della barra, e un po' sopra (Presa)
            bool InBarra(float x, string testo, Color faccia, Icona icona)
            {
                var b = Qui(barra, x, 10f, 180f, 40f);
                return Bottone(b, testo, faccia, Color.white, 17f, icona, true, Presa(b, 4f, 20f, 4f, 10f));
            }
            if (InBarra(20f, "Partita prima", ScuroTasto, Icona.Prima)) CambiaPartita(-1);
            if (InBarra(210f, "Partita dopo", ScuroTasto, Icona.Dopo)) CambiaPartita(1);
            if (InBarra(890f, "Terminale", Bet, Icona.Schedine)) { m_schermo = Schermo.Terminale; m_appenaAperto = true; }
            if (InBarra(1080f, "Chiudi", ScuroTasto, Icona.Esci)) m_schermo = Schermo.Chiuso;
            Menu.Chiudi();
        }

        void CambiaPartita(int verso)
        {
            s_evidenza = (s_evidenza + verso + NumPartite) % NumPartite;
            m_golQuando = -99f;
        }

        /// <summary>Il fondo prima del fischio: il campo di sera, sfocato (Tools/terminale_salentobet.py).</summary>
        static void Neutro(Rect r)
        {
            var campo = Hud.Immagine("bet_campo");
            if (campo != null) GUI.DrawTexture(r, campo, ScaleMode.StretchToFill);
            else Fondo(r, new Color32(34, 35, 41, 255));
        }

        static void Ombra(Rect r, float raggio) => Fondo(new Rect(r.x + 5f * u, r.y + 5f * u, r.width, r.height), new Color(0f, 0f, 0f, 0.35f), raggio);

        /// <summary>In alto a sinistra: sigle coi colori, punteggio e minuto; sotto, campionato e giornata.</summary>
        void Tabellone(Rect tv, Partita p, int c, int o, string orologio)
        {
            var r = Qui(tv, 28f, 24f, 436f, 72f);
            Ombra(r, 8f);
            Fondo(r, s_tv, 8f);
            var bar = Qui(r, 0f, 0f, 0f, 48f);
            Fondo(bar, Color.white, 8f);
            Colori(Qui(bar, 14f, 14f, 15f, 20f), p.casa);
            Scrivi(Sigla(p.casa), Qui(bar, 34f, 0f, 76f, 0f), 30f, Inchiostro, TextAnchor.MiddleCenter);
            var gol = Qui(bar, 114f, 0f, 108f, 0f);
            Fondo(gol, Bet);
            Scrivi(Punti(c, o), gol, 33f, Color.white, TextAnchor.MiddleCenter);
            Scrivi(Sigla(p.ospite), Qui(bar, 226f, 0f, 76f, 0f), 30f, Inchiostro, TextAnchor.MiddleCenter);
            Colori(Qui(bar, 307f, 14f, 15f, 20f), p.ospite);
            Fondo(Qui(bar, 336f, 0f, 0f, 0f), Scuro, 8f);
            Fondo(Qui(bar, 336f, 0f, 20f, 0f), Scuro);
            Scrivi(orologio, Qui(bar, 340f, 0f, -4f, 0f), 29f, Color.white, TextAnchor.MiddleCenter);
            Scrivi("Salento League", Qui(r, 14f, 48f, 180f, 0f), 15f, Color.white);
            Scrivi(Giornata(s_giornata), Qui(r, 200f, 48f, -14f, 0f), 15f, Chiaro, TextAnchor.MiddleRight, Hud.Mano.Piana);
        }

        static readonly string[] s_punteggi = new string[100];
        static string Punti(int c, int o)
        {
            int k = Mathf.Min(9, c) * 10 + Mathf.Min(9, o);
            return s_punteggi[k] ?? (s_punteggi[k] = c + " - " + o);
        }

        /// <summary>In alto a destra: il logo e, mentre si gioca, LIVE.</summary>
        static void Marchio(Rect tv, Fase fase)
        {
            var logo = Hud.Immagine("logo_salentobet");
            float w = logo != null ? 52f * logo.width / logo.height : 200f;
            var r = Qui(tv, 1252f - w, 24f, w, 52f);
            if (logo != null) GUI.DrawTexture(r, logo);
            var live = new Rect(r.xMax - 84f * u, r.yMax + 6f * u, 84f * u, 24f * u);
            Fondo(live, fase == Fase.Diretta ? Color.white : s_tv, 12f);
            if (fase != Fase.Diretta) { Scrivi(fase == Fase.Scommesse ? "TRA POCO" : "FINE", Qui(live, 6f, 0f, -6f, 0f), 14f, Color.white, TextAnchor.MiddleCenter); return; }
            if (Lampeggia) Fondo(Qui(live, 11f, 7f, 10f, 10f), Bet, 5f);
            Scrivi("LIVE", Qui(live, 26f, 0f, -8f, 0f), 15f, Bet, TextAnchor.MiddleCenter);
        }

        /// <summary>Le proprie schedine di questa giornata, a destra, quante ce ne stanno. Falso se non ce ne sono.</summary>
        bool LeMie(Rect tv, Fase fase, float prog)
        {
            float y = 122f;
            foreach (var s in s_schedine)
            {
                if (s.giornata != s_giornata) continue;
                float alta = 38f + s.giocate.Count * 25f;
                if (y + alta > 610f) break;
                var r = Qui(tv, 990f, y, 262f, alta);
                Fondo(r, Color.white, 7f);
                var testa = Qui(r, 0f, 0f, 0f, 30f);
                Fondo(testa, Bet, 7f);
                Fondo(Qui(testa, 0f, 15f, 0f, 0f), Bet);
                Scrivi("La tua schedina", Qui(testa, 10f, 0f, 130f, 0f), 15f, Color.white);
                Scrivi(Hud.Euro(s.vincita), Qui(testa, 142f, 0f, -10f, 0f), 16f, Color.white, TextAnchor.MiddleRight);
                for (int i = 0; i < s.giocate.Count; i++)
                {
                    var g = s.giocate[i];
                    var q = s_partite[g.partita];
                    var riga = Qui(r, 0f, 33f + i * 25f, 0f, 25f);
                    int st = fase == Fase.Scommesse ? 0 : Stato(q, g.esito, prog);
                    Simbolo(st > 0 ? Icona.Ok : st < 0 ? Icona.No : Icona.Attesa, new Vector2(riga.x + 18f * u, riga.center.y), 18f, st == 1 ? Verde : st == 2 ? new Color32(116, 190, 96, 255) : st < 0 ? Rosso : Grigio);
                    Scrivi(Sigla(q.casa) + "-" + Sigla(q.ospite), Qui(riga, 34f, 0f, 92f, 0f), 15f, Inchiostro);
                    Scrivi(Punti(Gol(q.tempiC, prog), Gol(q.tempiO, prog)), Qui(riga, 128f, 0f, 60f, 0f), 15f, Grigio, TextAnchor.MiddleCenter);
                    Scrivi(Esiti[g.esito], Qui(riga, 194f, 0f, -12f, 0f), 16f, Inchiostro, TextAnchor.MiddleRight);
                }
                y += alta + 8f;
            }
            return y > 122f;
        }

        /// <summary>Prima del fischio: la partita con le squadre e le quote, e il conto alla rovescia.</summary>
        void Presentazione(Rect posto, Partita p, float t)
        {
            var r = new Rect(Mathf.Round(posto.center.x - 400f * u), Mathf.Round(posto.center.y - 150f * u), Mathf.Round(800f * u), Mathf.Round(286f * u));
            Ombra(r, 10f);
            Fondo(r, s_tv, 10f);
            var testa = Qui(r, 0f, 0f, 0f, 44f);
            Fondo(testa, Bet, 10f);
            Fondo(Qui(testa, 0f, 22f, 0f, 0f), Bet);
            Scrivi("Prossima partita", Qui(testa, 20f, 0f, 380f, 0f), 21f, Color.white);
            var tra = Qui(testa, 604f, 8f, 180f, 28f);
            Targhetta(tra, "si gioca tra " + Orologio(TempoGioco - t), Color.white, Bet, 16f);
            Colori(Qui(r, 24f, 66f, 26f, 36f), p.casa);
            Scrivi(Nome(p.casa), Qui(r, 62f, 58f, 290f, 34f), 33f, Color.white);
            Scrivi("in casa", Qui(r, 62f, 91f, 290f, 20f), 15f, Chiaro, TextAnchor.MiddleLeft, Hud.Mano.Piana);
            Scrivi("vs", Qui(r, 360f, 62f, 80f, 44f), 30f, Rosso, TextAnchor.MiddleCenter, Hud.Mano.Corsivo);
            Colori(Qui(r, 750f, 66f, 26f, 36f), p.ospite);
            Scrivi(Nome(p.ospite), Qui(r, 448f, 58f, 290f, 34f), 33f, Color.white, TextAnchor.MiddleRight);
            Scrivi("fuori casa", Qui(r, 448f, 91f, 290f, 20f), 15f, Chiaro, TextAnchor.MiddleRight, Hud.Mano.Piana);
            const float w = (800f - 48f - 6f * 8f) / NumEsiti;
            for (int i = 0; i < NumEsiti; i++)
            {
                var q = Qui(r, 24f + i * (w + 8f), 136f, w, 88f);
                Fondo(q, Color.white, 7f);
                var su = Qui(q, 0f, 0f, 0f, 30f);
                Fondo(su, s_tvRiga, 7f);
                Fondo(Qui(su, 0f, 15f, 0f, 0f), s_tvRiga);
                Scrivi(Esiti[i], su, 18f, Color.white, TextAnchor.MiddleCenter);
                Scrivi(p.qt[i], Qui(q, 4f, 30f, -4f, 0f), 30f, Bet, TextAnchor.MiddleCenter);
            }
            Scrivi("Vietato ai minori di 18 anni", Qui(r, 24f, 236f, -24f, 38f), 15f, Chiaro, TextAnchor.MiddleCenter, Hud.Mano.Piana);
        }

        /// <summary>Una scritta col punteggio, in basso a sinistra sopra gli altri campi.</summary>
        static void Sottopancia(Rect tv, string titolo, Partita p, int c, int o)
        {
            var r = Qui(tv, 28f, 560f, 480f, 46f);
            Ombra(r, 7f);
            Fondo(r, Color.white, 7f);
            var a = Qui(r, 0f, 0f, 214f, 0f);
            Fondo(a, Bet, 7f);
            Fondo(Qui(a, 107f, 0f, 0f, 0f), Bet);
            Scrivi(titolo, Qui(a, 10f, 0f, -10f, 0f), 19f, Color.white, TextAnchor.MiddleCenter);
            Scrivi(Sigla(p.casa) + "  " + Punti(c, o) + "  " + Sigla(p.ospite), Qui(r, 224f, 0f, -10f, 0f), 27f, Inchiostro, TextAnchor.MiddleCenter);
        }

        /// <summary>Dopo il fischio finale: il risultato e gli altri campi della giornata.</summary>
        static void Finale(Rect posto, Partita p)
        {
            var r = new Rect(Mathf.Round(posto.center.x - 320f * u), Mathf.Round(posto.center.y - 150f * u), Mathf.Round(640f * u), Mathf.Round(254f * u));
            Ombra(r, 10f);
            Fondo(r, s_tv, 10f);
            var testa = Qui(r, 0f, 0f, 0f, 40f);
            Fondo(testa, Bet, 10f);
            Fondo(Qui(testa, 0f, 20f, 0f, 0f), Bet);
            Scrivi("Risultato finale", testa, 21f, Color.white, TextAnchor.MiddleCenter);
            var q = Qui(r, 16f, 50f, -16f, 54f);
            Fondo(q, Color.white, 7f);
            Colori(Qui(q, 14f, 16f, 16f, 22f), p.casa);
            Scrivi(Nome(p.casa), Qui(q, 40f, 0f, 198f, 0f), 25f, Inchiostro);
            var gol = Qui(q, 246f, 0f, 116f, 0f);
            Fondo(gol, Bet);
            Scrivi(Punti(p.golC, p.golO), gol, 35f, Color.white, TextAnchor.MiddleCenter);
            Scrivi(Nome(p.ospite), Qui(q, 370f, 0f, 198f, 0f), 25f, Inchiostro, TextAnchor.MiddleRight);
            Colori(Qui(q, 578f, 16f, 16f, 22f), p.ospite);
            float y = 112f;
            for (int i = 0; i < NumPartite; i++)
            {
                if (i == s_evidenza) continue;
                var a = s_partite[i];
                var riga = Qui(r, 16f, y, -16f, 28f);
                Fondo(riga, s_tvRiga, 5f);
                Scrivi(Nome(a.casa) + " - " + Nome(a.ospite), Qui(riga, 14f, 0f, 460f, 0f), 17f, Color.white);
                Scrivi(Punti(a.golC, a.golO), Qui(riga, 490f, 0f, -14f, 0f), 19f, Color.white, TextAnchor.MiddleRight);
                y += 33f;
            }
        }

        /// <summary>Il gol: una fascia rossa che entra da sinistra coi colori di chi ha segnato, il minuto e il punteggio nuovo.</summary>
        void FasciaGol(Rect tv, Partita p, int c, int o, float dg)
        {
            const float L = 660f;
            float dentro = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(dg / 0.25f)) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((dg - 3.05f) / 0.3f)));
            GUI.BeginClip(tv);
            var r = Qui(new Rect(0f, 0f, tv.width, tv.height), -L + dentro * (L + 28f), 502f, L, 104f);
            Fondo(r, Bet, 9f);
            Colori(Qui(r, 18f, 26f, 38f, 52f), m_golSquadra);
            float k = 1f + 0.16f * Mathf.Max(0f, 1f - (dg - 0.25f) * 4f);
            Scrivi("GOL!", Qui(r, 74f, 4f, 230f, 66f), 58f * k, Color.white);
            Scrivi(m_golChi + "  " + (m_golMinuto > 0 ? Minuto(m_golMinuto / 90f + 0.001f) : ""), Qui(r, 76f, 68f, 330f, 26f), 20f, Color.white);
            var q = Qui(r, 424f, 20f, 216f, 64f);
            Fondo(q, Color.white, 7f);
            Scrivi(Sigla(p.casa) + " " + Punti(c, o) + " " + Sigla(p.ospite), Qui(q, 8f, 0f, -8f, 0f), 28f, Inchiostro, TextAnchor.MiddleCenter);
            GUI.EndClip();
        }

        static readonly System.Text.StringBuilder s_giro = new System.Text.StringBuilder();

        /// <summary>I punteggi degli altri campi, che scorrono in basso.</summary>
        static void AltriCampi(Rect r, float prog)
        {
            Fondo(r, s_tv);
            var a = Qui(r, 0f, 0f, 152f, 0f);
            Fondo(a, Bet);
            Scrivi("Altri campi", a, 18f, Color.white, TextAnchor.MiddleCenter);
            s_giro.Length = 0;
            for (int i = 0; i < NumPartite; i++)
            {
                if (i == s_evidenza) continue;
                var q = s_partite[i];
                s_giro.Append(Nome(q.casa)).Append("  ").Append(Punti(Gol(q.tempiC, prog), Gol(q.tempiO, prog))).Append("  ").Append(Nome(q.ospite)).Append("          ");
            }
            string giro = s_giro.ToString();
            var clip = Rect.MinMaxRect(a.xMax, r.y, r.xMax, r.yMax);
            float lungo = Hud.LargaRiga(giro + ".", 19f * u), x0 = -Mathf.Repeat(Time.unscaledTime * 70f * u, lungo);
            GUI.BeginClip(clip);
            for (float x = x0; x < clip.width; x += lungo) Scrivi(giro, new Rect(x, 0f, lungo, clip.height), 19f, Color.white);
            GUI.EndClip();
        }

        // ------------------------------------------------------------------ in sala e fuori: sopra il gioco, fra gli altri pezzi della HUD

        /// <summary>In sala, o con una schedina in gioco: quanto manca, o i punteggi delle proprie partite.</summary>
        void Riquadretto()
        {
            var fase = FaseOra(out float t);
            int mie = MieSchedine(), righe = 0;
            bool sala = SalaSlotInterno.Dentro;
            if (!sala && !(fase == Fase.Diretta && mie > 0)) return;
            float prog = Progresso(t);
            if (fase != Fase.Scommesse) for (int i = 0; i < NumPartite; i++) if (mie > 0 ? InSchedina(i) : i == s_evidenza) righe++;
            var r = new Rect(Mathf.Round(Screen.width - 300f * u), Mathf.Round(170f * u), Mathf.Round(280f * u), Mathf.Round((40f + (righe > 0 ? 27f * righe + 5f : 0f)) * u));       // sotto i soldi e le stelle
            // col tocco, se i pulsanti del pollice destro lo spingono fino all'angolo in basso, lì no: sopra c'è il dito. Si riprova alla loro
            // sinistra, dalla stessa altezza e solo nella metà alta dello schermo (più giù coprirebbe la strada); se non c'è posto nemmeno lì, niente
            float cima = r.y, fondo = Tocco.Mostra ? Screen.height * 0.8f : float.MaxValue;
            if (!Hud.Posa(Hud.Posto.Partite, ref r, 1, 0f, fondo))
            {
                // solo se è sceso troppo: se il posto c'era, ma per questo fotogramma è di un altro, si aspetta lì senza saltare di qua e di là
                if (!Tocco.Mostra || Tocco.LargoADestra <= 0f || r.yMax <= fondo) return;
                r.x = Mathf.Round(Screen.width - Tocco.LargoADestra - 300f * u);
                r.y = cima;
                if (r.x < Screen.safeArea.xMin || !Hud.Posa(Hud.Posto.Partite, ref r, 1, 0f, Screen.height * 0.5f)) return;
            }
            Fondo(r, s_tv, 8f);
            var testa = Qui(r, 0f, 0f, 0f, 40f);
            if (fase != Fase.Diretta || Lampeggia) Fondo(Qui(testa, 12f, 14f, 12f, 12f), Bet, 6f);
            Scrivi(fase == Fase.Scommesse ? "SalentoBet, si gioca tra" : fase == Fase.Diretta ? "In diretta" : "Risultati", Qui(testa, 32f, 0f, 176f, 0f), 16.5f, Color.white);
            Scrivi(fase == Fase.Scommesse ? Orologio(TempoGioco - t) : fase == Fase.Diretta ? Minuto(prog) : "FIN", Qui(testa, 210f, 0f, -12f, 0f), 23f, Color.white, TextAnchor.MiddleRight);
            float y = 40f;
            for (int i = 0; i < NumPartite && righe > 0; i++)
            {
                if (mie > 0 ? !InSchedina(i) : i != s_evidenza) continue;
                var p = s_partite[i];
                var riga = Qui(r, 6f, y, -6f, 25f);
                Fondo(riga, s_tvRiga, 5f);
                Colori(Qui(riga, 8f, 6f, 10f, 13f), p.casa);
                Scrivi(Sigla(p.casa) + " - " + Sigla(p.ospite), Qui(riga, 26f, 0f, 130f, 0f), 16f, Color.white);
                Scrivi(Punti(Gol(p.tempiC, prog), Gol(p.tempiO, prog)), Qui(riga, 170f, 0f, -10f, 0f), 17f, Color.white, TextAnchor.MiddleRight);
                y += 27f;
            }
        }

        /// <summary>La freccia che dice dove andare: al televisore dei risultati, poi alla cassa se si è vinto;
        /// fuori, verso la sala. Sopra il punto se si vede, sul bordo dello schermo se è dietro o di lato.</summary>
        void Guida()
        {
            bool vedere = DaVedere(), ritira = DaRiscuotere() > 0;
            if (!vedere && !ritira) return;
            Vector3? meta;
            string cosa;
            if (SalaSlotInterno.Dentro)
            {
                meta = vedere ? SalaSlotInterno.TvRisultati : SalaSlotInterno.Cassa;
                cosa = vedere ? (RisultatiInTv(out _, out _) ? "Guarda i risultati" : "Risultati tra poco") : "Ritira la vincita";
            }
            else
            {
                meta = SalaSlotInterno.Ingresso;
                cosa = vedere ? "Risultati in sala" : "Ritira la vincita";
            }
            var cam = Camera.main;
            var ped = Ped.Instance;
            if (!meta.HasValue || cam == null || ped == null || ped.IsInPlane) return;
            float W = Screen.width, H = Screen.height;
            int metri = Mathf.RoundToInt(Vector3.Distance(ped.transform.position, meta.Value));
            string testo = metri > 8 ? $"{cosa}, {metri} m" : cosa;
            Vector3 sp = cam.WorldToScreenPoint(meta.Value);
            var px = new Vector2(sp.x, H - sp.y);
            float salta = 6f * u * Mathf.Sin(Time.unscaledTime * 6f), larga = Hud.LargaRiga(testo, 17f * u) + 26f * u, bordo = 70f * u;
            if (sp.z > 0f && px.x > bordo && px.x < W - bordo && px.y > bordo && px.y < H - bordo)
            {
                bool sotto = SalaSlotInterno.Dentro && vedere;   // il televisore: etichetta sotto lo schermo, freccia in su
                // tutto insieme: la scritta (30 u), un po' d'aria e la freccia che saltella (34 u, più 6 di qua e di là)
                var tutto = new Rect(px.x - larga * 0.5f, sotto ? px.y : px.y - 80f * u, larga, 80f * u);
                if (!Hud.Posa(Hud.Posto.Guida, ref tutto, px.y > H * 0.5f ? -1 : 1)) return;
                Targhetta(new Rect(tutto.x, sotto ? tutto.yMax - 30f * u : tutto.y, larga, 30f * u), testo, Bet, Color.white, 17f);
                Simbolo(Icona.Freccia, new Vector2(tutto.center.x, (sotto ? tutto.y + 24f * u : tutto.yMax - 24f * u) + salta), 34f, Bet, sotto ? 0f : 180f);
                return;
            }
            // dietro o di lato: freccia sul bordo dello schermo, girata verso il punto
            var centro = new Vector2(W * 0.5f, H * 0.5f);
            Vector2 dir = px - centro;
            if (sp.z < 0f) dir = -dir;
            if (dir.sqrMagnitude < 1f) dir = Vector2.down;
            dir.Normalize();
            float sx = dir.x != 0f ? (centro.x - bordo) / Mathf.Abs(dir.x) : float.MaxValue;
            float sy = dir.y != 0f ? (centro.y - bordo) / Mathf.Abs(dir.y) : float.MaxValue;
            // il bordo è pieno di HUD: la freccia rientra verso il centro finché trova posto
            float fuori = Mathf.Min(sx, sy), raggio = 30f * u;
            Vector2 punto = centro;
            Rect b = default;
            for (int i = 0; ; i++, fuori *= 0.9f)
            {
                if (i == 12) return;
                punto = centro + dir * fuori;
                // la scritta sta dietro la freccia, verso il centro, quanto basta per non toccarla
                float dietro = Mathf.Min((larga * 0.5f + 34f * u) / Mathf.Max(0.01f, Mathf.Abs(dir.x)), 49f * u / Mathf.Max(0.01f, Mathf.Abs(dir.y)));
                b = new Rect(punto.x - dir.x * dietro - larga * 0.5f, punto.y - dir.y * dietro - 15f * u, larga, 30f * u);
                if (b.x < 10f * u || b.xMax > W - 10f * u) continue;
                var tutto = Rect.MinMaxRect(Mathf.Min(b.x, punto.x - raggio), Mathf.Min(b.y, punto.y - raggio), Mathf.Max(b.xMax, punto.x + raggio), Mathf.Max(b.yMax, punto.y + raggio));
                if (Hud.Posa(Hud.Posto.Guida, ref tutto, 0)) break;
            }
            float angolo = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg + 90f;   // l'icona guarda in su
            Simbolo(Icona.Freccia, punto + dir * salta, 42f, Bet, angolo);
            Targhetta(b, testo, Bet, Color.white, 17f);
        }

        /// <summary>I messaggi da quello di posto "da" in poi non sono sullo schermo: il loro tempo si ferma.</summary>
        void Aspettano(int da)
        {
            for (int i = da; i < m_avvisi.Count; i++) { var a = m_avvisi[i]; a.fino += Time.unscaledDeltaTime; m_avvisi[i] = a; }
        }

        /// <summary>I messaggi della sala mentre si gioca, in alto in mezzo.</summary>
        void Avvisi()
        {
            if (m_avvisi.Count == 0) return;
            float larga = Mathf.Min(620f * u, Hud.LargoInMezzo);
            var r = new Rect((Screen.width - larga) * 0.5f, 108f * u, larga, (m_avvisi.Count * 44f - 6f) * u);
            if (!Hud.Posa(Hud.Posto.Esiti, ref r, 1)) { Aspettano(0); return; }
            for (int i = 0; i < m_avvisi.Count; i++)
            {
                var a = m_avvisi[i];
                var q = Qui(r, 0f, i * 44f, 0f, 38f);
                Fondo(q, s_tv, 8f);
                Fondo(Qui(q, 0f, 0f, 14f, 0f), a.colore, 7f);
                Fondo(Qui(q, 7f, 0f, 7f, 0f), s_tv);
                Scrivi(a.testo, Qui(q, 20f, 0f, -14f, 0f), 18.5f, Color.white, TextAnchor.MiddleCenter);
            }
        }
    }
}
