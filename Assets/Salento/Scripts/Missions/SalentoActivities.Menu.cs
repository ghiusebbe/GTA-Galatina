using System;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// I pannelli delle attività: sala slot, bar, ferramenta, officina a piedi, bacheca delle taglie, biglietteria del treno.
    /// Il telaio (cornice, elenchi, tasti) è in <see cref="Menu"/>.
    /// </summary>
    public partial class SalentoActivities
    {
        static readonly string[] s_schedeSala = { "Virtualini", "Slot", "Corsa dei cavalli" };
        bool m_mostraContinua;      // la giocata della missione è finita: la scelta va su "Continua"

        void Pannello(MissionManager mm)
        {
            var save = mm.Save;
            var qui = m_openSpot;
            bool sala = m_missionBetMode || qui.type == ActivityType.Betting, bar = !sala && qui.type == ActivityType.Food && !qui.pesce;
            string titolo = m_missionBetMode ? "Sala slot SalentoBet" : SenzaCoda(qui.title), sopra = m_missionBetMode ? "La missione" : qui.type == ActivityType.Train ? "Ferrovie del Sud Estremo" : qui.town;
            var r = Menu.Apri(m_missionBetMode ? (object)"scommessa_missione" : qui, sala ? m_betTab : 0, titolo, sopra, 1240f, 900f, save.money);

            if (sala) PaginaSala(save, r);
            else if (bar) PaginaCibo(save, r, s_bancone);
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
            else Cavalli(r, ferma);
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

        static readonly System.Globalization.NumberFormatInfo s_italiano = new System.Globalization.NumberFormatInfo { NumberDecimalSeparator = "," };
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
                    if (!Menu.Bottone(new Rect(r.x + nomi + spazio + k * (larga + spazio), y, larga, alta), quota.ToString("0.0", s_italiano), ferma, s_segni[k], i == m_selectedMatch && k == m_selectedPick)) continue;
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
                // sul telefono tutto è più grande e al tabellone resta una riga sola: la barra del tempo non ci sta, il minuto va accanto ai nomi
                bool barra = gioca && !(Tocco.Attivo && tab.height < 80f * u);
                string casa = gioca ? m_simMatchHome : sel.home, fuori = gioca ? m_simMatchAway : sel.away;
                if (barra) tab.height -= 34f * u;                    // sotto ci sta il tempo che passa
                float mezzo = 200f * u, cap = Mathf.Min(40f * u, tab.height * 0.5f), fianco = (tab.width - mezzo) * 0.5f - 30f * u;
                Hud.Testo(casa, new Rect(tab.x + 20f * u, tab.y, fianco, tab.height), 30f * u, Hud.Panna, TextAnchor.MiddleRight);
                Hud.Testo(fuori, new Rect(tab.center.x + mezzo * 0.5f + 10f * u, tab.y, fianco, tab.height), 30f * u, Hud.Azzurro);
                Hud.Scritta(gioca ? Hud.Numero(m_simHomeGoals) + " - " + Hud.Numero(m_simAwayGoals) : "-", tab.center.x, tab.center.y + cap * 0.5f, cap, Hud.Tufo, 0.5f);
                if (gioca && !barra)
                    Hud.Testo(Hud.Numero(Mathf.Clamp(Mathf.FloorToInt(m_simProgress * 90f), 1, 90)) + "'", new Rect(tab.x + 10f * u, tab.y, 66f * u, tab.height), 26f * u, Hud.Tufo, TextAnchor.MiddleRight);
                if (barra)
                {
                    var tempo = new Rect(tab.x + 90f * u, tab.yMax + 8f * u, tab.width - 120f * u, 6f * u);
                    Hud.Testo(Hud.Numero(Mathf.Clamp(Mathf.FloorToInt(m_simProgress * 90f), 1, 90)) + "'", new Rect(tab.x + 10f * u, tempo.center.y - 16f * u, 66f * u, 32f * u), 26f * u, Hud.Tufo, TextAnchor.MiddleRight);
                    Menu.Tinta(tempo, new Color32(70, 52, 38, 255));
                    Menu.Tinta(new Rect(tempo.x, tempo.y, tempo.width * m_simProgress, tempo.height), Hud.Tufo);
                    Menu.Tinta(new Rect(tempo.center.x - u, tempo.y - 5f * u, 2f * u, tempo.height + 10f * u), Menu.Tenue);
                    Palline(tempo, m_golCasa, m_simHomeGoals, Hud.Panna);
                    Palline(tempo, m_golFuori, m_simAwayGoals, Hud.Azzurro);
                    tab.height += 34f * u;
                }
            }
            Esito(new Rect(r.x, tab.yMax, r.width, scritta), "Over 2,5: almeno tre gol in tutto. Gol: segnano tutte e due.");
        }

        /// <summary>Sulla riga del tempo, un pallino per ogni gol già fatto, del colore di chi l'ha segnato.</summary>
        static void Palline(Rect tempo, float[] quando, int gol, Color colore)
        {
            float d = 18f * Hud.U;
            for (int i = 0; i < gol; i++)
            {
                var r = new Rect(tempo.x + tempo.width * quando[i] - d * 0.5f, tempo.center.y - d * 0.5f, d, d);
                Hud.Arrotondato(new Rect(r.x - d * 0.12f, r.y - d * 0.12f, d * 1.24f, d * 1.24f), new Color32(14, 9, 6, 255), d * 0.62f);
                Hud.Arrotondato(r, colore, d * 0.5f);
            }
        }

        static Texture2D s_slotFoglio;

        /// <summary>La slot nel pannello: gli stessi rulli e la stessa tabella dei premi della macchina nella sala (props/slot_taranta).</summary>
        void Slot(Rect r, bool ferma)
        {
            float u = Hud.U, y = r.y, premi = Mathf.Min(r.width, 760f * u) * 190f / 1264f, alta = Mathf.Min(330f * u, r.height - premi - (AltoGioca + 80f) * u);
            if (s_slotFoglio == null) s_slotFoglio = Resources.Load<Texture2D>("Salento/Textures/props/slot_taranta");
            if (m_slotRulli == null) m_slotRulli = new SlotRulli(SlotRegole.Leggi());
            if (Hud.Adesso && s_slotFoglio != null)
            {
                const float Vede = 1.9f;                       // quante caselle si vedono: quella che conta in mezzo, e un po' delle altre
                float spazio = 10f * u, larga = alta / Vede * 1.25f, tutto = larga * 3f + spazio * 2f, x = r.center.x - tutto * 0.5f;
                Hud.Arrotondato(new Rect(x - 14f * u, y, tutto + 28f * u, alta), new Color32(14, 9, 6, 255), 14f * u);
                for (int i = 0; i < 3; i++)
                {
                    var rullo = new Rect(x + i * (larga + spazio), y + 10f * u, larga, alta - 20f * u);
                    float vede = Vede * rullo.height / alta, su = m_slotRulli.giro[i] + vede * 0.5f;
                    GUI.DrawTextureWithTexCoords(rullo, s_slotFoglio, new Rect((i * 256f + 1f) / 2048f, 1f - su / SlotRulli.Celle, 254f / 2048f, vede / SlotRulli.Celle));
                    // il rullo è tondo: sopra e sotto si scurisce
                    for (int k = 0; k < 9; k++)
                    {
                        float h = rullo.height * 0.03f;
                        var buio = new Color(0f, 0f, 0f, 0.62f * (1f - k / 9f) * (1f - k / 9f));
                        Menu.Tinta(new Rect(rullo.x, rullo.y + k * h, rullo.width, h), buio);
                        Menu.Tinta(new Rect(rullo.x, rullo.yMax - (k + 1) * h, rullo.width, h), buio);
                    }
                }
                // la riga che conta
                float linea = y + alta * 0.5f, d = 16f * u;
                Menu.Tinta(new Rect(x - 14f * u - d, linea - 3f * u, d, 6f * u), Hud.Tufo);
                Menu.Tinta(new Rect(x + tutto + 14f * u, linea - 3f * u, d, 6f * u), Hud.Tufo);
                float w = premi * 1264f / 190f;
                GUI.DrawTextureWithTexCoords(new Rect(r.center.x - w * 0.5f, y + alta + 12f * u, w, premi), s_slotFoglio, new Rect(784f / 2048f, 1f - (876f + 190f) / 2048f, 1264f / 2048f, 190f / 2048f));
            }
            y += alta + premi + 26f * u;
            if (Gioca(new Rect(r.x, y, r.width, AltoGioca * u), "Gira per " + Hud.Euro(m_stake), ferma, false)) StartSlotSpin();
            Esito(new Rect(r.x, y + AltoGioca * u + 8f * u, r.width, 44f * u), null);
        }

        /// <summary>La corsa dei cavalli nel pannello: la stessa diretta del televisore della sala (CavalliTv), coi cavalli accanto.</summary>
        void Cavalli(Rect r, bool ferma)
        {
            float u = Hud.U, spazio = 12f * u, alta = r.height - (AltoGioca + 16f) * u, larga = Mathf.Min(alta * 16f / 9f, r.width - 250f * u);
            var regole = CavalliRegole.Leggi();
            m_diretta ??= new DirettaCavalli(regole);
            var tv = new Rect(r.x, r.y, larga, larga * 9f / 16f);
            int puntata = m_simRunning || m_simResolved ? m_simStake : m_stake;
            if (Hud.Adesso && m_diretta.Pronta)
            {
                m_diretta.Disegna(m_corsa, new DirettaCavalli.Quadro
                {
                    mio = m_cavallo, tempo = Time.time, passo = Time.deltaTime, sinistra = "Punti " + Hud.Euro(puntata), destra = "Se vince prendi " + Hud.Euro(regole.Paga(puntata, m_cavallo)),
                    esito = !m_simResolved ? null : m_simWon ? "Hai vinto " + Hud.Euro(m_simPayout) : "Hai perso " + Hud.Euro(m_simStake), festa = m_simResolved && m_simWon
                });
                m_diretta.InPannello(tv);
            }
            else if (!m_diretta.Pronta) Esito(tv, "Scegli un cavallo e la puntata.");

            float x = tv.xMax + 16f * u, passo = (tv.height + spazio) / regole.cavalli.Count;
            for (int i = 0; i < regole.cavalli.Count; i++)
            {
                var p = regole.cavalli[i];
                var b = new Rect(x, r.y + i * passo, r.xMax - x - 3f * u, passo - spazio);
                if (Menu.Bottone(b, p.Volte, ferma, p.nome, i == m_cavallo))
                {
                    if (m_simResolved) ResetBetSim();       // si torna alla partenza
                    m_cavallo = i;
                }
                if (Hud.Adesso) Hud.Arrotondato(new Rect(b.x + 12f * u, b.y + 14f * u, 8f * u, b.height - 28f * u), p.Tinta, 4f * u);
            }
            if (Gioca(new Rect(r.x, r.yMax - AltoGioca * u, r.width, AltoGioca * u), $"Punta {Hud.Euro(m_stake)} per vincerne {Hud.Euro(regole.Paga(m_stake, m_cavallo))}", ferma, false)) StartCavalliBet();
        }

        // ------------------------------------------------------------------ bar e ristorante

        struct Piatto { public string nome, sotto; public int prezzo; public float vita, alcol; public bool caffe, pasticciotto; }

        static readonly Piatto[] s_bancone =
        {
            new Piatto { nome = "Pasticciotto caldo De Paolis", sotto = "Crema calda e pasta frolla: +35 vita", prezzo = 5, vita = 35f, pasticciotto = true },
            new Piatto { nome = "Caffè Quinta in ghiaccio", sotto = "Con latte di mandorla: +25 vita, corri più forte e passa la sbornia", prezzo = 4, vita = 25f, caffe = true },
            new Piatto { nome = "Rustico leccese", sotto = "Sfoglia, besciamella e pomodoro: +50 vita", prezzo = 6, vita = 50f },
            new Piatto { nome = "Birra Ruffo ghiacciata", sotto = "Na Ruffo e passa la calura: +20 vita, ma dà alla testa", prezzo = 5, vita = 20f, alcol = 0.17f },
            new Piatto { nome = "Pranzo completo salentino", sotto = "Orecchiette, ciceri e tria, dolce: vita al massimo", prezzo = 15, vita = 200f },
        }, s_pesce =
        {
            new Piatto { nome = "Ricci di mare", sotto = "Aperti al momento, col pane: +30 vita", prezzo = 10, vita = 30f },
            new Piatto { nome = "Crudo di gambero viola", sotto = "Di Gallipoli, olio e limone: +40 vita", prezzo = 14, vita = 40f },
            new Piatto { nome = "Linguine allo scoglio", sotto = "Cozze, vongole e gamberi: +60 vita", prezzo = 14, vita = 60f },
            new Piatto { nome = "Pranzo di pesce completo", sotto = "Antipasti, primo, frittura e dolce: vita al massimo", prezzo = 30, vita = 200f },
            new Piatto { nome = "Caffè in ghiaccio", sotto = "Con latte di mandorla: +25 vita, corri più forte e passa la sbornia", prezzo = 5, vita = 25f, caffe = true },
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
                bool ferma = piena && !p.caffe && !p.pasticciotto && p.alcol <= 0f;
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
            bool girava = Sbornia.Livello > 0.35f;
            // al bancone non si crolla: quello succede al tavolo del patrunu
            Sbornia.Livello = p.caffe ? Mathf.Max(0f, Sbornia.Livello - 0.5f) : p.alcol > 0f ? Mathf.Max(Sbornia.Livello, Mathf.Min(0.9f, Sbornia.Livello + p.alcol)) : Sbornia.Livello;
            SetStatus(p.caffe ? girava ? "Ti si schiariscono le idee, e corri più forte!" : "Che bello fresco: per 30 secondi corri più forte!"
                : p.alcol > 0f && Sbornia.Livello > 0.35f ? "Buona! Ma il bancone si sta muovendo..." : "Buono!");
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
            car.nonRubata = true;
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
        int m_metaToccata = -1;     // col tocco: il paese toccato una volta (alla seconda si parte)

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
            if (Menu.AppenaAperto) m_metaToccata = -1;
            for (int i = 0; i < m_mete.Count; i++)
            {
                if (!Menu.Voce(i, m_mete[i].dove.town, null, m_mete[i].prezzo, Hud.Tufo)) continue;
                // col dito non si passa sopra a guardare: il primo tocco fa vedere a destra dove si va e quanto costa,
                // il secondo parte (come "Compra il biglietto" in fondo, che arriva qui nel passaggio di disegno)
                if (Tocco.Mostra && !Hud.Adesso && m_metaToccata != i) { m_metaToccata = i; SetStatus("Tocca di nuovo per partire"); continue; }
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
            if (m_battuta != null) Hud.Paragrafo(m_battuta, W * 0.5f, H * 0.5f + cap * 1.05f, Mathf.Min(W * 0.8f, 1100f * u), 40f * u, new Color(1f, 1f, 1f, m_nero), true);
        }
    }
}
