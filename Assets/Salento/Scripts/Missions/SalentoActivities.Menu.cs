using System;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// I pannelli delle attività: sala slot, bar e briscola, ferramenta, officina a piedi, bacheca delle taglie, biglietteria del treno.
    /// Il telaio (cornice, elenchi, tasti) è in <see cref="Menu"/>.
    /// </summary>
    public partial class SalentoActivities
    {
        static readonly string[] s_schedeSala = { "Virtualini", "Slot", "Corsa delle Apette" }, s_schedeBar = { "Bancone", "Tavolo di briscola" };
        static readonly Color[] s_coloriPiloti = { new Color32(236, 178, 60, 255), new Color32(240, 240, 232, 255), new Color32(222, 84, 66, 255), new Color32(110, 178, 92, 255) };
        bool m_mostraContinua;      // la giocata della missione è finita: la scelta va su "Continua"

        void Pannello(MissionManager mm)
        {
            var save = mm.Save;
            var qui = m_openSpot;
            bool sala = m_missionBetMode || qui.type == ActivityType.Betting, bar = !sala && qui.type == ActivityType.Food && !qui.pesce;
            string titolo = m_missionBetMode ? "Sala slot SalentoBet" : SenzaCoda(qui.title), sopra = m_missionBetMode ? "La missione" : qui.type == ActivityType.Train ? "Ferrovie del Sud Estremo" : qui.town;
            var r = Menu.Apri(m_missionBetMode ? (object)"scommessa_missione" : qui, sala ? m_betTab : bar ? m_foodTab : 0, titolo, sopra, 1240f, 900f, save.money);

            if (sala) PaginaSala(save, r);
            else if (bar)
            {
                m_foodTab = Menu.Schede(ref r, s_schedeBar, m_foodTab);
                if (m_foodTab == 1) PaginaBriscola(save, r);
                else PaginaCibo(save, r, s_bancone);
            }
            else if (qui.type == ActivityType.Food) PaginaCibo(save, r, s_pesce);
            else if (qui.type == ActivityType.Weapons) PaginaArmi(save, r);
            else if (qui.type == ActivityType.Bounty) PaginaTaglie(save, r);
            else if (qui.type == ActivityType.Train) PaginaTreno(save, r);
            else PaginaOfficina(save, r);
            if (!IsOpen || m_viaggio != null) return;      // comprando si può essere usciti

            if (!m_missionBetMode && !m_simRunning && Menu.Comando(KeyCode.Escape, "Esci")) { ClosePanel(); return; }
            if (!string.IsNullOrEmpty(m_statusMsg) && Time.time < m_statusUntil) Menu.Messaggio(m_statusMsg);
            else if (!sala && !bar && qui.type == ActivityType.Garage) Menu.Messaggio("Per vernice, pezzi e motore entra al volante");
            Menu.Chiudi();
        }

        /// <summary>"Sala Slot SalentoBet — Virtualini" diventa "Sala Slot SalentoBet".</summary>
        static string SenzaCoda(string titolo)
        {
            int i = titolo.IndexOf(" — ", StringComparison.Ordinal);
            return i < 0 ? titolo : titolo.Substring(0, i);
        }

        static void Puntata(Rect r, int[] valori, int minimo, ref int punta, bool attiva)
        {
            int mossa = Menu.Regola(r, "Puntata", Hud.Euro(punta), attiva);
            if (mossa == 0) return;
            int i = Array.IndexOf(valori, punta);
            for (int k = 0; k < valori.Length; k++)
            {
                i = (i + mossa + valori.Length) % valori.Length;
                if (valori[i] >= minimo) break;
            }
            punta = valori[i];
        }

        // ------------------------------------------------------------------ sala slot

        void PaginaSala(SalentoSave save, Rect r)
        {
            float u = Hud.U;
            bool ferma = !m_simRunning;
            int scheda = Menu.Schede(ref r, s_schedeSala, m_betTab, ferma);
            if (scheda != m_betTab) { m_betTab = scheda; ResetBetSim(); }

            var riga = new Rect(r.x, r.y - 6f * u, r.width, 32f * u);
            if (m_missionBetMode)
            {
                Hud.Testo(m_missionPrompt, new Rect(riga.x, riga.y, riga.width - 230f * u, riga.height), 25f * u, Hud.Azzurro);
                Hud.Testo("Almeno " + Hud.Euro(m_missionMinStake), new Rect(riga.xMax - 210f * u, riga.y, 210f * u, riga.height), 25f * u, Hud.Azzurro, TextAnchor.MiddleRight);
            }
            else
            {
                Hud.Testo($"Giocate {save.betsPlaced}, vinte {save.betsWon}", new Rect(riga.x, riga.y, riga.width * 0.6f, riga.height), 24f * u, Menu.Tenue);
                Hud.Testo(Hud.Bilancio(save.totalBetProfit), new Rect(riga.x + riga.width * 0.6f, riga.y, riga.width * 0.4f, riga.height), 24f * u, save.totalBetProfit >= 0 ? Hud.Verde : Hud.Rosso, TextAnchor.MiddleRight);
            }
            r.yMin = riga.yMax + 10f * u;

            if (m_betTab == 0) Virtualini(r, ferma);
            else if (m_betTab == 1) Slot(r, ferma);
            else Apette(r, ferma);
            Menu.ComandoScegli();
            Menu.ComandoConferma("Conferma");
        }

        /// <summary>La puntata, il bottone per giocare e, quando la giocata della missione è finita, quello per continuare.</summary>
        bool Gioca(Rect r, string testo, bool ferma, bool altre)
        {
            float u = Hud.U, alta = 60f * u, spazio = 14f * u, larga = (r.width - spazio) * 0.5f;
            Puntata(new Rect(r.x, r.y, larga, alta), s_stakes, m_missionBetMode ? m_missionMinStake : 0, ref m_stake, ferma);
            var destra = new Rect(r.x + larga + spazio, r.y, larga, alta);
            if (altre && Menu.Bottone(destra, "Altre partite", ferma))
            {
                ResetBetSim();
                RollVirtualBoard();
            }
            var sotto = new Rect(altre ? r.x : destra.x, altre ? r.y + alta + spazio : r.y, altre ? r.width : larga, alta);
            if (!m_missionBetDone || !m_missionBetMode) return Menu.Bottone(sotto, testo, ferma);

            // nella missione basta una giocata: si può rifare, o andare avanti
            float meta = (sotto.width - spazio) * 0.5f;
            bool gioca = Menu.Bottone(new Rect(sotto.x, sotto.y, meta, alta), "Rigioca " + Hud.Euro(m_stake), ferma);
            if (m_mostraContinua && ferma && Hud.Adesso) { Menu.Scegli(Menu.Prossima); m_mostraContinua = false; }
            if (Menu.Bottone(new Rect(sotto.x + meta + spazio, sotto.y, meta, alta), "Continua la missione", ferma))
            {
                var cb = m_missionBetCallback;
                m_missionBetMode = false;
                m_missionBetCallback = null;
                cb?.Invoke(m_simWon, m_simPayout);
                return false;
            }
            return gioca;
        }

        const float AltoGioca = 60f, AltoGiocaDoppio = 134f;

        /// <summary>L'esito in fondo: la scritta che scorre durante la partita, e com'è finita.</summary>
        void Esito(Rect r, string spiegazione)
        {
            bool niente = string.IsNullOrEmpty(m_simTicker);
            Hud.Testo(niente ? spiegazione : m_simTicker, r, (niente ? 24f : 30f) * Hud.U, niente ? Menu.Tenue : !m_simResolved ? Hud.Tufo : m_simWon ? Hud.Verde : Hud.Rosso, TextAnchor.MiddleCenter);
        }

        static readonly string[] s_segni = { "1", "X", "2", "Over 2,5", "Gol" };

        void Virtualini(Rect r, bool ferma)
        {
            float u = Hud.U, spazio = 10f * u, nomi = r.width * 0.36f, alta = 64f * u, larga = (r.width - nomi - 5f * spazio) / 5f, y = r.y;
            for (int i = 0; i < m_matches.Length; i++)
            {
                var m = m_matches[i];
                Hud.Testo(m.home, new Rect(r.x, y + 2f * u, nomi, 30f * u), 26f * u, i == m_selectedMatch ? Hud.Tufo : Hud.Panna);
                Hud.Testo(m.away, new Rect(r.x, y + 32f * u, nomi, 30f * u), 26f * u, i == m_selectedMatch ? Hud.Tufo : Hud.Panna);
                for (int k = 0; k < 5; k++)
                {
                    float quota = k == 0 ? m.odd1 : k == 1 ? m.oddX : k == 2 ? m.odd2 : k == 3 ? m.oddOver : m.oddGoal;
                    if (!Menu.Bottone(new Rect(r.x + nomi + spazio + k * (larga + spazio), y, larga, alta), quota.ToString("0.0"), ferma, s_segni[k], i == m_selectedMatch && k == m_selectedPick)) continue;
                    m_selectedMatch = i;
                    m_selectedPick = k;
                }
                y += alta + spazio;
            }
            y += 4f * u;
            var sel = m_matches[m_selectedMatch];
            float odd = m_selectedPick switch { 0 => sel.odd1, 1 => sel.oddX, 2 => sel.odd2, 3 => sel.oddOver, _ => sel.oddGoal };
            if (Gioca(new Rect(r.x, y, r.width, AltoGioca * u), $"Gioca {Hud.Euro(m_stake)} per vincerne {Hud.Euro(Mathf.RoundToInt(m_stake * odd))}", ferma, true)) StartVirtualFootball();
            y += AltoGiocaDoppio * u + 12f * u;

            // il tabellone
            float resta = r.yMax - y, scritta = Mathf.Min(38f * u, resta * 0.4f);
            var tab = new Rect(r.x, y, r.width, resta - scritta);
            if (Hud.Adesso)
            {
                Hud.Arrotondato(tab, new Color32(14, 9, 6, 255), 10f * u);
                bool gioca = m_simRunning || m_simResolved;
                string casa = gioca ? m_simMatchHome : sel.home, fuori = gioca ? m_simMatchAway : sel.away;
                float mezzo = 200f * u, cap = Mathf.Min(40f * u, tab.height * 0.5f);
                Hud.Testo(casa, new Rect(tab.x + 20f * u, tab.y, (tab.width - mezzo) * 0.5f - 30f * u, tab.height), 30f * u, Hud.Panna, TextAnchor.MiddleRight);
                Hud.Testo(fuori, new Rect(tab.center.x + mezzo * 0.5f + 10f * u, tab.y, (tab.width - mezzo) * 0.5f - 30f * u, tab.height), 30f * u, Hud.Panna);
                Hud.Scritta(gioca ? Hud.Numero(m_simHomeGoals) + " - " + Hud.Numero(m_simAwayGoals) : "-", tab.center.x, tab.center.y + cap * 0.5f, cap, Hud.Tufo, 0.5f);
            }
            Esito(new Rect(r.x, tab.yMax, r.width, scritta), "Over 2,5: almeno tre gol in tutto. Gol: segnano tutte e due.");
        }

        void Slot(Rect r, bool ferma)
        {
            float u = Hud.U, spazio = 14f * u, larga = (r.width - 2f * spazio) / 3f, resto = (124f + AltoGioca) * u + 56f * u, alta = Mathf.Min(240f * u, r.height - resto), y = r.y;
            if (Hud.Adesso)
                for (int i = 0; i < 3; i++)
                {
                    var rullo = new Rect(r.x + i * (larga + spazio), y, larga, alta);
                    Hud.Arrotondato(rullo, new Color32(14, 9, 6, 255), 14f * u);
                    Hud.Arrotondato(new Rect(rullo.x + 5f * u, rullo.y + 5f * u, rullo.width - 10f * u, rullo.height - 10f * u), new Color32(250, 240, 218, 255), 10f * u);
                    int s = m_slotDisplay[i];
                    float cap = 46f * u, w = Hud.LargaScritta(s_slotSymbols[s], cap);
                    cap *= Mathf.Min(s == 5 ? 1.8f : 1f, (rullo.width - 44f * u) / w);
                    Hud.Scritta(s_slotSymbols[s], rullo.center.x, rullo.center.y + cap * 0.5f, cap, s_coloriRulli[s], 0.5f);
                }
            y += alta + 16f * u;
            Hud.Testo("Tre uguali: 777 paga 20 volte, taranta 10, pasticciotto e tamburello 4, limone e campana 3.", new Rect(r.x, y, r.width, 32f * u), 24f * u, Menu.Tenue, TextAnchor.MiddleCenter);
            Hud.Testo("Due uguali: 1,4 volte.", new Rect(r.x, y + 32f * u, r.width, 32f * u), 24f * u, Menu.Tenue, TextAnchor.MiddleCenter);
            y += 80f * u;
            if (Gioca(new Rect(r.x, y, r.width, AltoGioca * u), "Gira per " + Hud.Euro(m_stake), ferma, false)) StartSlotSpin();
            Esito(new Rect(r.x, y + AltoGioca * u + 8f * u, r.width, 44f * u), null);
        }

        static readonly Color[] s_coloriRulli =
        {
            new Color32(244, 214, 60, 255), new Color32(238, 160, 48, 255), new Color32(236, 190, 120, 255), new Color32(110, 190, 230, 255), new Color32(240, 92, 70, 255), new Color32(255, 70, 60, 255),
        };

        void Apette(Rect r, bool ferma)
        {
            float u = Hud.U, spazio = 12f * u, nomi = r.width * 0.42f, alta = Mathf.Min(66f * u, (r.height - (AltoGioca + 64f) * u) / 4f - spazio), y = r.y;
            for (int i = 0; i < 4; i++)
            {
                if (Menu.Bottone(new Rect(r.x + 3f * u, y, nomi, alta), $"{s_racers[i]}  x{s_racerOdds[i]:0.0}", ferma, null, i == m_selectedRacer)) m_selectedRacer = i;
                if (Hud.Adesso)
                {
                    // la pista: chi corre lascia la scia del suo colore, in fondo c'è il traguardo
                    var pista = new Rect(r.x + nomi + 20f * u, y + alta * 0.5f - 13f * u, r.width - nomi - 20f * u, 26f * u);
                    Hud.Arrotondato(pista, new Color32(14, 9, 6, 255), 13f * u);
                    for (int k = 0; k < 6; k++) Menu.Tinta(new Rect(pista.xMax - 30f * u + (k % 2) * 6f * u, pista.y + 4f * u + k / 2 * 6f * u, 6f * u, 6f * u), Hud.Panna);
                    float testa = pista.x + 13f * u + Mathf.Clamp01(m_racerPos[i]) * (pista.width - 26f * u), d = 26f * u;
                    var scia = s_coloriPiloti[i];
                    Hud.Arrotondato(new Rect(pista.x + 4f * u, pista.center.y - 5f * u, testa - pista.x, 10f * u), new Color(scia.r * 0.5f, scia.g * 0.5f, scia.b * 0.5f), 5f * u);
                    Hud.Arrotondato(new Rect(testa - d * 0.5f, pista.center.y - d * 0.5f, d, d), new Color32(14, 9, 6, 255), d * 0.5f);
                    Hud.Arrotondato(new Rect(testa - d * 0.5f + 3f * u, pista.center.y - d * 0.5f + 3f * u, d - 6f * u, d - 6f * u), scia, d * 0.5f);
                }
                y += alta + spazio;
            }
            y += 6f * u;
            if (Gioca(new Rect(r.x, y, r.width, AltoGioca * u), $"Punta {Hud.Euro(m_stake)} per vincerne {Hud.Euro(Mathf.RoundToInt(m_stake * s_racerOdds[m_selectedRacer]))}", ferma, false)) StartApetteBet();
            Esito(new Rect(r.x, y + AltoGioca * u + 8f * u, r.width, 40f * u), "Scegli un pilota e la puntata.");
        }

        // ------------------------------------------------------------------ bar e ristorante

        struct Piatto { public string nome, sotto; public int prezzo; public float vita; public bool caffe, pasticciotto; }

        static readonly Piatto[] s_bancone =
        {
            new Piatto { nome = "Pasticciotto caldo De Paolis", sotto = "Crema calda e pasta frolla: +35 vita", prezzo = 5, vita = 35f, pasticciotto = true },
            new Piatto { nome = "Caffè Quinta in ghiaccio", sotto = "Con latte di mandorla: +25 vita, e per 30 secondi corri più forte", prezzo = 4, vita = 25f, caffe = true },
            new Piatto { nome = "Rustico leccese", sotto = "Sfoglia, besciamella e pomodoro: +50 vita", prezzo = 6, vita = 50f },
            new Piatto { nome = "Birra Ruffo ghiacciata", sotto = "Na Ruffo e passa la calura: +20 vita", prezzo = 5, vita = 20f },
            new Piatto { nome = "Pranzo completo salentino", sotto = "Orecchiette, ciceri e tria, dolce: vita al massimo", prezzo = 15, vita = 200f },
        }, s_pesce =
        {
            new Piatto { nome = "Ricci di mare", sotto = "Aperti al momento, col pane: +30 vita", prezzo = 10, vita = 30f },
            new Piatto { nome = "Crudo di gambero viola", sotto = "Di Gallipoli, olio e limone: +40 vita", prezzo = 14, vita = 40f },
            new Piatto { nome = "Linguine allo scoglio", sotto = "Cozze, vongole e gamberi: +60 vita", prezzo = 14, vita = 60f },
            new Piatto { nome = "Pranzo di pesce completo", sotto = "Antipasti, primo, frittura e dolce: vita al massimo", prezzo = 30, vita = 200f },
            new Piatto { nome = "Caffè in ghiaccio", sotto = "Con latte di mandorla: +25 vita, e per 30 secondi corri più forte", prezzo = 5, vita = 25f, caffe = true },
        };

        void PaginaCibo(SalentoSave save, Rect r, Piatto[] menu)
        {
            float u = Hud.U, fondo = 62f * u;
            var ped = Ped.Instance;
            bool piena = ped != null && ped.Health >= ped.MaxHealth - 0.5f;
            var area = new Rect(r.x, r.y, r.width, r.height - fondo);
            Menu.Elenco(area, menu.Length, Mathf.Min(88f, area.height / u / menu.Length));
            for (int i = 0; i < menu.Length; i++)
            {
                var p = menu[i];
                bool ferma = piena && !p.caffe && !p.pasticciotto;
                if (Menu.Voce(i, p.nome, p.sotto, ferma ? "Vita piena" : Hud.Euro(p.prezzo), Hud.Tufo, !ferma)) Mangia(save, ped, p);
            }
            if (ped != null && Hud.Adesso)
            {
                float y = r.yMax - 24f * u, w = Hud.LargaRiga("Vita", 27f * u) + 18f * u;
                Hud.Testo("Vita", new Rect(r.x, y - 20f * u, w, 40f * u), 27f * u, Hud.Panna);
                Hud.Barra(new Rect(r.x + w, y - 12f * u, 420f * u, 24f * u), ped.Health / Mathf.Max(1f, ped.MaxHealth), 0f, Hud.Rosso, u);
                Hud.Testo($"{Mathf.CeilToInt(ped.Health)} su {Mathf.CeilToInt(ped.MaxHealth)}", new Rect(r.x + w + 436f * u, y - 20f * u, 160f * u, 40f * u), 27f * u, Hud.Panna);
                if (!m_openSpot.pesce) Hud.Testo("Pasticciotti mangiati: " + Hud.Numero(save.pasticciottiEaten), new Rect(r.xMax - 340f * u, y - 20f * u, 340f * u, 40f * u), 25f * u, Menu.Tenue, TextAnchor.MiddleRight);
            }
            Menu.ComandoScegli();
            Menu.ComandoConferma("Compra");
        }

        void Mangia(SalentoSave save, Ped ped, in Piatto p)
        {
            if (!save.TrySpend(p.prezzo)) { SetStatus("Non hai abbastanza soldi!"); return; }
            if (ped != null)
            {
                ped.Health = Mathf.Min(ped.MaxHealth, ped.Health + p.vita);
                var pc = p.caffe ? ped.GetComponent<PlayerController>() : null;
                if (pc != null) pc.speedBoostUntil = Time.time + 30f;
            }
            if (p.pasticciotto) { save.pasticciottiEaten++; save.Store(); }
            SetStatus(p.caffe ? "Che bello fresco: per 30 secondi corri più forte!" : "Buono!");
        }

        // ------------------------------------------------------------------ briscola

        void PaginaBriscola(SalentoSave save, Rect r)
        {
            float u = Hud.U;
            Menu.ComandoScegli();
            Menu.ComandoConferma(m_briscolaActive ? "Cala" : "Conferma");
            if (!m_briscolaActive)
            {
                float y0 = r.y;
                Hud.Testo("Quaranta carte napoletane, tre in mano: vince chi supera i 60 punti su 120.", new Rect(r.x, y0, r.width, 34f * u), 26f * u, Menu.Tenue);
                Hud.Testo($"Partite giocate {save.briscolaPlayed}, vinte {save.briscolaWon}", new Rect(r.x, y0 + 36f * u, r.width, 34f * u), 26f * u, Menu.Tenue);
                y0 += 90f * u;
                if (m_briscolaOver)
                {
                    Hud.Testo(m_briscolaLog, new Rect(r.x, y0, r.width, 50f * u), 38f * u, Hud.Panna, TextAnchor.MiddleCenter);
                    Hud.Testo(m_ginoQuip, new Rect(r.x, y0 + 54f * u, r.width, 40f * u), 28f * u, Hud.Panna, TextAnchor.MiddleCenter, Hud.Mano.Corsivo);
                    y0 += 118f * u;
                }
                Puntata(new Rect(r.x, y0, r.width, 60f * u), s_briscolaStakes, 0, ref m_briscolaStake, true);
                if (Menu.AppenaAperto && Hud.Adesso) Menu.Scegli(1);
                if (Menu.Bottone(new Rect(r.x, y0 + 74f * u, r.width, 64f * u), $"Siediti con {Rivale}: {Hud.Euro(m_briscolaStake)} per vincerne {Hud.Euro(m_briscolaStake * 2)}")) StartBriscola(save);
                return;
            }

            // sopra: la briscola, la carta sul tavolo, i punti; sotto: le tre carte in mano e com'è andata l'ultima presa
            float alta = Mathf.Min(196f * u, (r.height - 92f * u) * 0.5f), larga = alta * 0.7f, col = r.width / 3f, y = r.y;
            Hud.Testo("Briscola", new Rect(r.x, y, col, 32f * u), 25f * u, Menu.Tenue);
            Hud.Testo("Sul tavolo", new Rect(r.x + col, y, col, 32f * u), 25f * u, Menu.Tenue);
            Hud.Testo("Punti", new Rect(r.x + 2f * col, y, col, 32f * u), 25f * u, Menu.Tenue);
            y += 36f * u;
            Carta(new Rect(r.x, y, larga, alta), m_trumpCard, false);
            Hud.Testo($"Nel mazzo:\n{m_deck.Count} carte", new Rect(r.x + larga + 16f * u, y, col - larga - 30f * u, alta), 25f * u, Hud.Panna, TextAnchor.MiddleLeft, Hud.Mano.Forte, true);
            if (m_cpuLedCardReady) Carta(new Rect(r.x + col, y, larga, alta), m_cpuLedCard, false);
            else if (Hud.Adesso) Hud.Arrotondato(new Rect(r.x + col, y, larga, alta), new Color(1f, 0.92f, 0.78f, 0.07f), 12f * u);
            Hud.Testo(m_cpuLedCardReady ? $"{Rivale} ha calato: rispondi" : "Tocca a te: cala la prima carta", new Rect(r.x + col + larga + 16f * u, y, col - larga - 30f * u, alta), 25f * u, Hud.Panna, TextAnchor.MiddleLeft, Hud.Mano.Forte, true);
            Menu.Dato(new Rect(r.x + 2f * col, y + alta * 0.5f - 56f * u, col, 54f * u), "Tu", Hud.Numero(m_playerPts), Hud.Verde);
            Menu.Dato(new Rect(r.x + 2f * col, y + alta * 0.5f + 2f * u, col, 54f * u), Rivale, Hud.Numero(m_cpuPts), Hud.Rosso);
            y += alta + 14f * u;
            Hud.Testo("Le tue carte", new Rect(r.x, y, col, 32f * u), 25f * u, Menu.Tenue);
            y += 38f * u;
            alta = Mathf.Min(alta, r.yMax - y - 4f * u); larga = alta * 0.7f;
            int calata = -1;
            for (int i = 0; i < m_playerHand.Count; i++)
            {
                var posto = new Rect(r.x + 4f * u + i * (larga + 20f * u), y, larga, alta);
                if (Menu.Tocca(posto, true, true, out bool scelta)) calata = i;
                Carta(posto, m_playerHand[i], scelta);
            }
            float x = r.x + 3f * (larga + 20f * u) + 20f * u;
            if (!string.IsNullOrEmpty(m_briscolaLog)) Hud.Testo(m_briscolaLog, new Rect(x, y, r.xMax - x, alta * 0.5f), 27f * u, Hud.Panna, TextAnchor.LowerLeft, Hud.Mano.Forte, true);
            Hud.Testo(m_ginoQuip, new Rect(x, y + alta * 0.5f + 8f * u, r.xMax - x, alta * 0.5f - 8f * u), 26f * u, Menu.Tenue, TextAnchor.UpperLeft, Hud.Mano.Corsivo, true);
            if (calata >= 0) PlayBriscolaCard(save, calata);
        }

        static readonly Color[] s_semi = { new Color32(186, 124, 20, 255), new Color32(190, 52, 42, 255), new Color32(44, 98, 150, 255), new Color32(64, 122, 54, 255) };

        /// <summary>Una carta: color panna, col valore grande e il seme scritto, che ha il suo colore.</summary>
        static void Carta(Rect r, BriscolaCard c, bool scelta)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, b = (scelta ? 6f : 3f) * u;
            var seme = s_semi[c.suit];
            Hud.Arrotondato(new Rect(r.x - b, r.y - b, r.width + 2f * b, r.height + 2f * b), scelta ? Hud.Tufo : (Color)new Color32(14, 9, 6, 255), 14f * u);
            Hud.Arrotondato(r, scelta ? new Color32(255, 250, 236, 255) : new Color32(240, 230, 208, 255), 11f * u);
            float h = r.height, bordo = 10f * u;
            bool figura = c.rank == 1 || c.rank >= 8;
            Hud.Testo(NomeCarta(c.rank), new Rect(r.x + bordo, r.y + h * 0.1f, r.width - 2f * bordo, h * 0.42f), h * (figura ? 0.24f : 0.42f), seme, TextAnchor.MiddleCenter);
            Hud.Testo(s_suitNames[c.suit], new Rect(r.x + bordo, r.y + h * 0.54f, r.width - 2f * bordo, h * 0.2f), h * 0.15f, seme, TextAnchor.MiddleCenter);
            int punti = s_rankPoints[c.rank];
            if (punti > 0) Hud.Testo(Hud.Numero(punti) + " punti", new Rect(r.x + bordo, r.y + h * 0.77f, r.width - 2f * bordo, h * 0.16f), h * 0.115f, Menu.Inchiostro, TextAnchor.MiddleCenter);
        }

        // ------------------------------------------------------------------ ferramenta

        static readonly (int id, string nome, string sotto, int prezzo)[] s_armi =
        {
            (0, "Pugni", "Sempre pronti: 12 danni", 0), (336, "Mazza", "Colpo secco da vicino: 28 danni", 50), (346, "Pistola", "Precisa, a media distanza: 22 danni", 250),
            (350, "Doppietta", "Da vicino non perdona: 80 danni", 600), (352, "Mitraglietta", "Raffica rapidissima: 10 danni a colpo", 1200), (357, "Fucile da caccia", "Lunga distanza: 75 danni", 1500),
        };

        /// <summary>Quanto costa un'arma in ferramenta.</summary>
        public static int PrezzoArma(int id) => System.Array.Find(s_armi, a => a.id == id).prezzo;

        void PaginaArmi(SalentoSave save, Rect r)
        {
            var ped = Ped.Instance;
            Menu.Elenco(r, s_armi.Length + 1, Mathf.Max(66f, Mathf.Min(86f, r.height / Hud.U / (s_armi.Length + 1))));
            for (int i = 0; i < s_armi.Length; i++)
            {
                var (id, nome, sotto, prezzo) = s_armi[i];
                bool sua = save.HasWeapon(id), inMano = ped != null && ped.Weapon == id;
                bool premuta = Menu.Voce(i, nome, sotto, inMano ? "In mano" : sua ? "È tua" : Hud.Euro(prezzo), inMano ? Hud.Verde : sua ? Hud.Azzurro : Hud.Tufo, true, 72f);
                Menu.Figura(Hud.Arma(id), true);
                if (!premuta || inMano) continue;
                if (!sua)
                {
                    if (!save.TrySpend(prezzo)) { SetStatus("Non hai abbastanza soldi!"); continue; }
                    save.OwnWeapon(id);
                }
                if (ped != null) ped.Weapon = id;
                save.SetEquippedWeapon(id);
                SetStatus((sua ? "In mano: " : "Comprata: ") + nome);
            }
            bool giubbotto = save.maxHealthBonus >= 50, integro = giubbotto && ped != null && ped.Health >= 149.5f;
            int costa = giubbotto ? 100 : 300;
            if (Menu.Voce(s_armi.Length, "Giubbotto rinforzato", giubbotto ? "Lo rimette a nuovo, e ti cura del tutto" : "Porta la vita massima a 150, e ti cura del tutto", integro ? "Integro" : Hud.Euro(costa), Hud.Tufo, !integro, 72f))
            {
                if (!save.TrySpend(costa)) SetStatus("Non hai abbastanza soldi!");
                else
                {
                    save.maxHealthBonus = 50;
                    save.Store();
                    if (ped != null) { ped.MaxHealth = 150f; ped.Health = 150f; }
                    SetStatus("Giubbotto addosso: vita 150");
                }
            }
            Menu.ComandoScegli();
            Menu.ComandoConferma("Prendi");
        }

        // ------------------------------------------------------------------ officina (a piedi)

        static readonly (int modello, string nome, string sotto, int prezzo)[] s_noleggi =
        {
            (462, "Piaggo Vespetta 125", "Agile nei vicoli del centro", 25), (600, "Piaggo Apetta Car", "Tre ruote, mille storie", 35), (401, "Fiet Cinquino", "Piccola, entra in ogni vicolo", 40),
            (410, "Fiet Pandora", "La macchina di casa, va ovunque", 50), (407, "Fiet Pandora 4x4", "Per le strade bianche tra gli ulivi", 70), (466, "Lancetta Epsilon", "Sportiva anni '90, grinta da rally", 95),
            (516, "Alfa Remo 157", "Veloce sulle statali", 120), (411, "Alfa Remo Duettino", "Scoperta, per la litoranea al tramonto", 160), (418, "Fiet Ducatone", "Furgone robusto da carico", 140),
            (531, "Lamborghina Trattore R1", "Lento ma inarrestabile", 180), (521, "Ducatti Monstro", "Moto sportiva per la litoranea", 200), (580, "Maserotti Cinqueporte", "Lusso e 280 km/h in Piazza San Pietro", 450),
            (413, "Ferruri Testadura", "Bassa, larga e cattiva", 600),
        };

        void PaginaOfficina(SalentoSave save, Rect r)
        {
            var ped = Ped.Instance;
            Car auto = ped != null && ped.CurrentVehicle != null && !ped.CurrentVehicle.IsWrecked
                ? ped.CurrentVehicle
                : FindNearestCar(ped != null ? ped.transform.position : m_openSpot.worldPos, 18f);
            Menu.Elenco(r, s_noleggi.Length + 2, 74f);
            int salute = auto != null ? Mathf.RoundToInt(auto.Health / Mathf.Max(1f, auto.MaxHealth) * 100f) : 0;
            bool rotta = auto != null && auto.Health < auto.MaxHealth - 5f;
            if (Menu.Voce(0, auto != null ? "Ripara: " + (VehicleCatalog.GetName(auto.Model) ?? "il mezzo qui davanti") : "Ripara un mezzo",
                    auto == null ? "Portane uno qui davanti" : rotta ? $"È al {salute}%" : "È già a posto", Hud.Euro(40), Hud.Tufo, rotta))
            {
                if (!save.TrySpend(40)) SetStatus("Non hai abbastanza soldi!");
                else { auto.Repair(); SetStatus("Come nuova: don Mimmo ha fatto il miracolo."); }
            }
            Menu.Titoletto(1, "Noleggio", "escono già con le tue modifiche");
            for (int i = 0; i < s_noleggi.Length; i++)
            {
                var (modello, nome, sotto, prezzo) = s_noleggi[i];
                if (!Menu.Voce(i + 2, nome, sotto, Hud.Euro(prezzo), Hud.Tufo)) continue;
                if (!save.TrySpend(prezzo)) { SetStatus("Non hai abbastanza soldi!"); continue; }
                Noleggia(save, modello, nome);
                return;
            }
            Menu.ComandoScegli();
            Menu.ComandoConferma("Paga");
        }

        void Noleggia(SalentoSave save, int modello, string nome)
        {
            Vector3 sp = SalentoWorld.Instance.FindFreeSpot(m_openSpot.worldPos + new Vector3(0f, 0f, 5f), 2.5f);
            var car = Car.Create(modello, sp, TrafficManager.LungoLaVia(sp, Quaternion.identity));
            if (save.carTurboLevel > 0 || save.carArmorLevel > 0 || save.carHandlingLevel > 0)
                car.ApplyTuning(save.carTurboLevel, save.carArmorLevel, save.carHandlingLevel);
            save.ApplySavedCarModules(car);
            if (save.carPaintIdx >= 0 && save.carPaintIdx < s_paints.Length)
                car.Paint(s_paints[save.carPaintIdx].color);
            if (save.carWheelIdx >= 0 && save.carWheelIdx < s_wheelPaints.Length)
                car.PaintWheels(s_wheelPaints[save.carWheelIdx].color);
            if (MissionManager.Instance != null)
                MissionManager.Instance.ShowBigMessage(nome, $"Pronta qui fuori! Premi {Comandi.Nome(KeyCode.F)} per salire");
            ClosePanel();
        }

        // ------------------------------------------------------------------ bacheca delle taglie

        void PaginaTaglie(SalentoSave save, Rect r)
        {
            float u = Hud.U;
            Hud.Testo("Incarichi rapidi contro Li Fiacchi", new Rect(r.x, r.y, r.width * 0.6f, 36f * u), 26f * u, Menu.Tenue);
            Hud.Testo("Riscosse: " + Hud.Numero(save.bountiesCompleted), new Rect(r.x + r.width * 0.6f, r.y, r.width * 0.4f, 36f * u), 26f * u, Hud.Tufo, TextAnchor.MiddleRight);
            r.yMin += 48f * u;
            Menu.ComandoScegli();
            if (m_activeBounty >= 0)
            {
                var cur = s_bounties[m_activeBounty];
                float y = r.y + Hud.ScrittaACapo(cur.title, r.x, r.y, r.width, 44f * u, Hud.Tufo) + 14f * u;
                float alta = Hud.AltoParagrafo(cur.desc, r.width, 28f * u);
                Hud.Testo(cur.desc, new Rect(r.x, y, r.width, alta + 4f * u), 28f * u, Menu.Tenue, TextAnchor.UpperLeft, Hud.Mano.Forte, true);
                y += alta + 18f * u;
                Menu.Dato(new Rect(r.x, y, r.width, 54f * u), "Ne restano", Hud.Numero(CountAliveBountyTargets()), Hud.Rosso);
                Menu.Dato(new Rect(r.x, y + 54f * u, r.width, 54f * u), "Ricompensa", Hud.Euro(cur.reward), Hud.Tufo);
                if (Menu.Bottone(new Rect(r.x, y + 130f * u, r.width, 64f * u), "Lascia perdere questa taglia"))
                {
                    ClearBounty();
                    SetStatus("Taglia annullata.");
                }
                Menu.ComandoConferma("Conferma");
                return;
            }
            Menu.Elenco(r, s_bounties.Length, Mathf.Min(104f, r.height / u / s_bounties.Length));
            for (int i = 0; i < s_bounties.Length; i++)
            {
                var b = s_bounties[i];
                if (!Menu.Voce(i, b.title, b.desc, Hud.Euro(b.reward), Hud.Tufo)) continue;
                StartBounty(i);
                ClosePanel();
                return;
            }
            Menu.ComandoConferma("Accetta");
        }

        // ------------------------------------------------------------------ treno

        readonly List<(ActivitySpot dove, float km, string prezzo)> m_mete = new List<(ActivitySpot dove, float km, string prezzo)>();
        ActivitySpot m_metePer;
        Texture2D m_logoMeta;
        string m_logoMetaId;

        void PaginaTreno(SalentoSave save, Rect r)
        {
            float u = Hud.U;
            var qui = m_openSpot;
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0)
            {
                Hud.Testo("Ti stanno cercando: il capostazione non ti fa salire.\nPrima semina i Carabinieri.", r, 34f * u, Hud.Panna, TextAnchor.MiddleCenter, Hud.Mano.Forte, true);
                return;
            }
            if (m_metePer != qui)
            {
                m_metePer = qui;
                m_mete.Clear();
                foreach (var s in m_spots)
                    if (s.type == ActivityType.Train && s != qui) { float km = Km(qui, s); m_mete.Add((s, km, Hud.Euro(Prezzo(km)))); }
                m_mete.Sort((a, b) => string.Compare(a.dove.town, b.dove.town, StringComparison.CurrentCulture));
            }
            var elenco = new Rect(r.x, r.y, r.width * 0.46f, r.height);
            Menu.Elenco(elenco, m_mete.Count, 56f);
            for (int i = 0; i < m_mete.Count; i++)
            {
                if (!Menu.Voce(i, m_mete[i].dove.town, null, m_mete[i].prezzo, Hud.Tufo)) continue;
                if (!save.TrySpend(Prezzo(m_mete[i].km))) { SetStatus("Non hai abbastanza soldi per il biglietto!"); continue; }
                Viaggia(qui, m_mete[i].dove);
                ClosePanel();
                return;
            }
            Menu.ComandoScegli();
            Menu.ComandoConferma("Compra il biglietto");
            if (m_mete.Count == 0 || !Hud.Adesso) return;

            // a destra dove si va: il cartello del paese, quanto è lontano, quando si arriva
            var (dove, lontano, prezzo) = m_mete[Mathf.Clamp(Menu.Scelta, 0, m_mete.Count - 1)];
            string id = dove.id.Substring("act_treno_".Length);
            if (id != m_logoMetaId) { m_logoMetaId = id; m_logoMeta = Resources.Load<Texture2D>("Salento/Loghi/" + id); }
            float x = elenco.xMax + 40f * u, larga = r.xMax - x, dati = 4f * 54f * u, y = r.yMax - dati;
            var cartello = new Rect(x, r.y, larga, y - r.y - 20f * u);
            if (m_logoMeta != null) GUI.DrawTexture(cartello, m_logoMeta, ScaleMode.ScaleToFit, true);
            else
            {
                float cap = 74f * u, w = Hud.LargaScritta(dove.town, cap);
                cap = Mathf.Min(cap, cap * larga / Mathf.Max(1f, w));
                Hud.Scritta(dove.town, cartello.center.x, cartello.center.y + cap * 0.5f, cap, Hud.Tufo, 0.5f);
            }
            int min = Minuti(lontano), ora = SalentoAtmosphere.Instance != null ? Mathf.RoundToInt(SalentoAtmosphere.Instance.Hours * 60f) + min : 0;
            Menu.Dato(new Rect(x, y, larga, 54f * u), "Lontano", $"{lontano:0} km", Hud.Panna);
            Menu.Dato(new Rect(x, y + 54f * u, larga, 54f * u), "Viaggio", $"{min} minuti", Hud.Panna);
            Menu.Dato(new Rect(x, y + 108f * u, larga, 54f * u), "Arrivi alle", $"{ora / 60 % 24}:{ora % 60:00}", Hud.Panna);
            Menu.Dato(new Rect(x, y + 162f * u, larga, 54f * u), "Biglietto", prezzo, Hud.Tufo);
        }

        /// <summary>Lo schermo nero con le due scritte: il paese dove si va, o quanto tempo è passato.</summary>
        void Viaggio()
        {
            float u = Hud.U, W = Screen.width, H = Screen.height, cap = 96f * u;
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, W, H));
            if (!Hud.Adesso) return;
            Menu.Tinta(new Rect(0f, 0f, W, H), new Color(0f, 0f, 0f, m_nero));
            var tufo = Hud.Tufo; tufo.a = m_nero;
            var rosso = Hud.Rosso; rosso.a = m_nero;
            cap = Mathf.Min(cap, cap * W * 0.85f / Mathf.Max(1f, Hud.LargaScritta(m_viaggio, cap)));
            Hud.Riga(m_partenza, W * 0.5f, H * 0.5f - cap * 0.75f, 46f * u, rosso, 0.5f, Hud.Mano.Penna);
            Hud.Scritta(m_viaggio, W * 0.5f, H * 0.5f + cap * 0.65f, cap, tufo, 0.5f);
        }
    }
}
