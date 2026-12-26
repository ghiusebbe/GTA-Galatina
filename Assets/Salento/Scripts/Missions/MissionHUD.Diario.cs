using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il diario (J): la storia, le attività, i tamburelli, i vestiti di Uccio, i numeri della partita e i comandi. Il telaio è in
    /// <see cref="Menu"/>.
    /// </summary>
    public partial class MissionHUD
    {
        static readonly string[] s_schedeDiario = { "Storia", "Attività", "Tamburelli", "Vestiti", "Numeri", "Comandi" };
        bool m_journal;
        int m_schedaDiario;
        bool m_lascia;      // "Abbandona" premuto una volta: aspetta la conferma

        void Diario(MissionManager mm)
        {
            var r = Menu.Apri("diario", m_schedaDiario, "Diario", "Storie de la Terra d'Otrantu", 1240f, 900f, mm.Save.money);
            m_schedaDiario = Menu.Schede(ref r, s_schedeDiario, m_schedaDiario);
            if (m_schedaDiario != 0) m_lascia = false;
            switch (m_schedaDiario)
            {
                case 0: PaginaStoria(mm, r); break;
                case 1: PaginaAttivita(r); break;
                case 2: PaginaTamburelli(mm.Save, r); break;
                case 3: PaginaVestiti(mm.Save, r); break;
                case 4: PaginaNumeri(mm.Save, r); break;
                default: PaginaComandi(r); break;
            }
            if (Menu.Comando(KeyCode.Escape, "Chiudi")) m_journal = false;
            if (m_lascia) Menu.Messaggio("Sicuro? Perdi quello che hai fatto in questa missione.");
            else if (m_schedaDiario == 5 && Tocco.Mostra) Menu.Messaggio(ColTocco);
            Menu.Chiudi();
        }

        // ------------------------------------------------------------------ storia

        static (string testo, Color colore) Stato(MissionManager mm, MissionData m)
        {
            if (mm.ActiveMission == m) return ("In corso", Hud.Azzurro);
            if (mm.Save.IsCompleted(m.id) && !m.repeatable) return ("Fatta", Hud.Verde);
            if (mm.IsAvailable(m)) return (m.repeatable ? "Si può rifare" : "Da fare", Hud.Tufo);
            return mm.Save.IsCompleted(m.id) ? ("Fatta", Hud.Verde) : ("Da scoprire", Menu.Ferma);
        }

        void PaginaStoria(MissionManager mm, Rect r)
        {
            float u = Hud.U;
            var missioni = mm.Missions;
            int righe = 0, capitolo = -1;
            for (int i = 0; i < missioni.Count; i++)
            {
                if (missioni[i].chapter != capitolo) righe++;
                capitolo = missioni[i].chapter;
                righe++;
            }
            if (Menu.AppenaAperto && Hud.Adesso)
            {
                // si apre sulla missione in corso, o sulla prima da fare
                m_lascia = false;
                int voce = -1;
                for (int i = 0; i < missioni.Count; i++)
                    if (mm.ActiveMission == missioni[i] || (voce < 0 && mm.ActiveMission == null && mm.IsAvailable(missioni[i]))) voce = i;
                Menu.Scegli(Mathf.Max(0, voce));
            }

            var elenco = new Rect(r.x, r.y, Mathf.Min(470f * u, r.width * 0.44f), r.height);
            Menu.Elenco(elenco, righe, Tocco.Attivo ? 60f : 50f);      // col dito le righe un po' più alte: si scorre strisciando
            bool lascia = false;
            capitolo = -1;
            int riga = 0;
            for (int i = 0; i < missioni.Count; i++)
            {
                var m = missioni[i];
                if (m.chapter != capitolo)
                {
                    capitolo = m.chapter;
                    Menu.Titoletto(riga++, m.IsSide ? "Missioni secondarie" : "Capitolo " + Hud.Numero(m.chapter), m.IsSide ? "colonne verdi" : null);
                }
                var (testo, colore) = Stato(mm, m);
                bool premuta = Menu.Voce(riga++, colore == Menu.Ferma ? "???" : m.title, null, null, colore, true, 14f);
                Menu.Pallino(colore);
                // il clic sceglie e basta: per abbandonare serve Invio, o il comando in fondo
                if (premuta && mm.ActiveMission == m && Hud.Adesso) lascia = true;
            }

            if (missioni.Count == 0) return;
            var scelta = missioni[Mathf.Clamp(Menu.Scelta, 0, missioni.Count - 1)];
            PaginaMissione(mm, scelta, Rect.MinMaxRect(elenco.xMax + 36f * u, r.y, r.xMax, r.yMax));

            Menu.ComandoScegli();
            if (mm.ActiveMission != scelta) { m_lascia = false; return; }
            if (!Menu.Comando(KeyCode.Return, m_lascia ? "Sì, abbandona" : "Abbandona") && !lascia) return;
            if (m_lascia)
            {
                mm.AbortMission();
                m_journal = false;
            }
            m_lascia = !m_lascia;
        }

        static void PaginaMissione(MissionManager mm, MissionData m, Rect r)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, y = r.y;
            var (testo, colore) = Stato(mm, m);
            bool nota = colore != Menu.Ferma;
            if (nota && !string.IsNullOrEmpty(m.dialectTitle) && m.dialectTitle != m.title)
            {
                Hud.Riga(m.dialectTitle, r.x, y + 28f * u, 35f * u * Mathf.Min(1f, r.width / Mathf.Max(1f, Hud.LargaRiga(m.dialectTitle, 35f * u, Hud.Mano.Penna))), Hud.Rosso, 0f, Hud.Mano.Penna);
                y += 42f * u;
            }
            y += Hud.ScrittaACapo(nota ? m.title : "???", r.x, y, r.width, 40f * u, Hud.Tufo) + 10f * u;

            float alta = 46f * u;
            Menu.Dato(new Rect(r.x, y, r.width, alta), m.IsSide ? "Missione secondaria" : "Capitolo " + Hud.Numero(m.chapter), testo, colore);
            y += alta;
            if (nota && !string.IsNullOrEmpty(m.giver)) { Menu.Dato(new Rect(r.x, y, r.width, alta), "Chi te la dà", m.giver, Hud.Panna); y += alta; }
            if (nota && m.reward > 0)
            {
                Menu.Dato(new Rect(r.x, y, r.width, alta), "Ricompensa", null, Hud.Panna);
                Hud.Scritta(Hud.Euro(m.reward), r.xMax, y + alta * 0.5f + 13f * u, 28f * u, Hud.Tufo, 1f);
                y += alta;
            }
            y += 18f * u;
            string racconto = nota ? m.summary : m.IsSide ? "Questa non l'hai ancora trovata." : "Non ci sei ancora arrivato: vai avanti con la storia.";
            Hud.Testo(racconto, Rect.MinMaxRect(r.x, y, r.xMax, r.yMax), 28f * u, Menu.Tenue, TextAnchor.UpperLeft, Hud.Mano.Forte, true);
        }

        // ------------------------------------------------------------------ attività

        void PaginaAttivita(Rect r)
        {
            var acts = SalentoActivities.Instance;
            if (acts == null) return;
            var mappa = SalentoMinimap.Instance;
            Menu.Elenco(r, acts.Spots.Count, 72f);
            for (int i = 0; i < acts.Spots.Count; i++)
            {
                var s = acts.Spots[i];
                string cosa = s.type switch
                {
                    SalentoActivities.ActivityType.Betting => "Virtualini di calcio, slot e corsa dei cavalli",
                    SalentoActivities.ActivityType.Food => s.pesce ? "Cucina di mare, sull'acqua" : "Si mangia, si beve e si gioca a briscola",
                    SalentoActivities.ActivityType.Weapons => "Armi e giubbotto rinforzato",
                    SalentoActivities.ActivityType.Bounty => "Le taglie del Maresciallo Greco",
                    SalentoActivities.ActivityType.Train => "In treno da un paese all'altro, pagando il biglietto",
                    _ => "Riparazioni, noleggio e modifiche"
                };
                Menu.Voce(i, s.title, cosa, s.town, Hud.Tufo, true, 40f);
                if (mappa != null) mappa.Icona(Menu.Quadro, s.type);
            }
            Menu.ComandoScegli("Scorri");
            if (!Hud.Adesso) return;
            Menu.Messaggio(Comandi.UsaPad || Tocco.Attivo ? "Sono nelle colonne viola" : "Sono nelle colonne viola: si entra con E");
        }

        void PaginaTamburelli(SalentoSave s, Rect r)
        {
            var acts = SalentoActivities.Instance;
            if (acts == null) return;
            float u = Hud.U, spazio = 10f * u, sopra = 44f * u;
            int presi = 0, n = acts.Collectibles.Count, righe = Mathf.Max(1, (n + 1) / 2);
            for (int i = 0; i < n; i++) if (s.IsCollected(acts.Collectibles[i].id)) presi++;
            Hud.Testo("€200 per ognuno, e altri €3.000 quando li trovi tutti", new Rect(r.x, r.y, r.width * 0.75f, sopra - 8f * u), 25f * u, Menu.Tenue);
            Hud.Scritta(Hud.Numero(presi) + "/" + Hud.Numero(n), r.xMax, r.y + 30f * u, 34f * u, Hud.Tufo, 1f);
            float larga = (r.width - spazio) * 0.5f, alta = Mathf.Min(104f * u, (r.height - sopra + spazio) / righe - spazio);
            for (int i = 0; i < n; i++)
            {
                var c = acts.Collectibles[i];
                bool preso = s.IsCollected(c.id);
                Menu.Voce(new Rect(r.x + (i % 2) * (larga + spazio), r.y + sopra + (i / 2) * (alta + spazio), larga, alta), true, c.title, preso ? c.note : "Ancora da trovare", null, Hud.Tufo, preso, 24f);
                Menu.Pallino(preso ? Hud.Verde : Menu.Ferma);
            }
            Menu.ComandoScegli();
        }

        // ------------------------------------------------------------------ vestiti

        void PaginaVestiti(SalentoSave s, Rect r)
        {
            float u = Hud.U, spazio = 14f * u, sopra = 44f * u, alta = 76f * u, larga = (r.width - spazio) * 0.5f;
            Hud.Testo(Looks.PlayerModel == 0 ? "Il guardaroba di Uccio: si cambia subito" : "Il guardaroba di Uccio: li mette quando torni a giocare con lui", new Rect(r.x, r.y, r.width, sopra - 8f * u), 25f * u, Menu.Tenue);
            string addosso = string.IsNullOrEmpty(s.uccioOutfit) ? "uccio" : s.uccioOutfit;
            var vestiti = Looks.UccioOutfits;
            for (int i = 0; i < vestiti.Length; i++)
            {
                var (id, nome) = vestiti[i];
                bool questo = addosso == id;
                if (Menu.AppenaAperto && questo && Hud.Adesso) Menu.Scegli(i);
                if (!Menu.Voce(new Rect(r.x + (i % 2) * (larga + spazio), r.y + sopra + (i / 2) * (alta + spazio), larga, alta), true, nome, null, questo ? "Addosso" : null, Hud.Verde)) continue;
                if (!Looks.SetPlayerOutfit(id)) continue;
                s.uccioOutfit = id;
                s.Store();
                // Se Uccio è dentro un'auto chiusa, mantiene nascosto il corpo dentro l'abitacolo
                var p = Ped.Instance;
                if (p != null && p.IsInVehicle && !p.CurrentVehicle.ShowsDriver)
                    foreach (var ren in p.GetComponentsInChildren<Renderer>()) ren.enabled = false;
            }
            Menu.ComandoScegli();
            if (!Tocco.Mostra) Menu.Comando(KeyCode.Return, "Indossa");      // col tocco il vestito si tocca, e questa scritta non si preme
        }

        // ------------------------------------------------------------------ numeri e comandi

        static void PaginaNumeri(SalentoSave s, Rect r)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, alta = Mathf.Min(54f * u, r.height / 15f);
            var riga = new Rect(r.x, r.y, r.width, alta);
            void Dato(string nome, string valore, Color colore) { Menu.Dato(riga, nome, valore, colore); riga.y += alta; }
            Dato("Giocate in sala slot", $"{s.betsPlaced}, vinte {s.betsWon}", Hud.Panna);
            Dato("Bilancio della sala slot", Hud.Bilancio(s.totalBetProfit), s.totalBetProfit >= 0 ? Hud.Verde : Hud.Rosso);
            Dato("Partite a briscola", $"{s.briscolaPlayed}, vinte {s.briscolaWon}", Hud.Panna);
            Dato("Bilancio della briscola", Hud.Bilancio(s.totalBriscolaProfit), s.totalBriscolaProfit >= 0 ? Hud.Verde : Hud.Rosso);
            Dato("Serate a patrunu", $"{s.patrunuPlayed}, vinte {s.patrunuWon}", Hud.Panna);
            Dato("Bilancio del patrunu", Hud.Bilancio(s.totalPatrunuProfit), s.totalPatrunuProfit >= 0 ? Hud.Verde : Hud.Rosso);
            Dato("Mieru bevuto", $"{s.bicchieriMieru} {(s.bicchieriMieru == 1 ? "bicchiere" : "bicchieri")}, {s.sbornie} {(s.sbornie == 1 ? "sbornia" : "sbornie")}", Hud.Panna);
            Dato("Auto portate a Don Mimmo", s.autoPortate == 0 ? "0" : $"{s.autoPortate}, {Hud.Euro(s.autoGuadagno)}", Hud.Panna);
            Dato("Clienti da tassista abusivo", s.taxiClienti == 0 ? "0" : $"{s.taxiClienti}, {Hud.Euro(s.taxiGuadagno)}", Hud.Panna);
            int miei = Parcheggi.Miei(s);
            Dato("Parcheggi", $"{miei} su {Parcheggi.R.parcheggi.Count}" + (s.parcheggiIncasso > 0 ? $", {Hud.Euro(s.parcheggiIncasso)} ritirati" : ""), miei > 0 ? Hud.Verde : Hud.Panna);
            Dato("Taglie riscosse", Hud.Numero(s.bountiesCompleted), Hud.Panna);
            Dato("Pasticciotti mangiati", Hud.Numero(s.pasticciottiEaten), Hud.Panna);
            Dato("Auto: motore", $"livello {s.carTurboLevel} di 3", Hud.Tufo);
            Dato("Auto: assetto", s.carHandlingLevel > 0 ? "sportivo" : "di serie", Hud.Tufo);
            Dato("Auto: carrozzeria", s.carArmorLevel > 0 ? "rinforzata" : "di serie", Hud.Tufo);
        }

        // tasto: come lo chiama Comandi; tastiera: solo quando sulla tastiera se ne scrive un altro
        static readonly (string cosa, KeyCode tasto, string tastiera)[] s_aPiedi =
        {
            ("Cammina", KeyCode.W, null), ("Gira la visuale", KeyCode.Mouse2, null), ("Corri", KeyCode.LeftShift, null), ("Salta, o salta la battuta", KeyCode.Space, null),
            ("Accovacciati", KeyCode.C, null), ("Spara, o tira un pugno", KeyCode.Mouse0, null), ("Mira", KeyCode.Mouse1, null), ("Cambia arma (tieni: la ruota)", KeyCode.Q, null),
            ("Sali su un mezzo", KeyCode.F, null), ("Missioni e attività", KeyCode.Y, "Y E"), ("Telefono", KeyCode.T, null), ("Mappa grande", KeyCode.Tab, null), ("Diario", KeyCode.J, null), ("Pausa", KeyCode.Pause, null),
        }, s_allaGuida =
        {
            ("Gas", KeyCode.Mouse0, "W"), ("Freno e retromarcia", KeyCode.Mouse1, "S"), ("Sterza", KeyCode.W, "A D"), ("Freno a mano", KeyCode.Space, null),
            ("Guarda indietro", KeyCode.C, null), ("Cambia telecamera", KeyCode.V, null), ("Cambia radio (tieni: la ruota)", KeyCode.R, null), ("Clacson", KeyCode.H, null),
            ("Consegne, corse a tempo, taxi", KeyCode.L, null), ("Scendi", KeyCode.F, null), ("Telefono", KeyCode.T, null), ("Mappa grande", KeyCode.Tab, null), ("Diario", KeyCode.J, null), ("Pausa", KeyCode.Pause, null),
        };

        const string DallaPausa = "dalla pausa";       // il diario sul pad non ha un pulsante suo
        /// <summary>Sotto la pagina dei comandi, a chi gioca col tocco: lì i comandi sono sullo schermo, la tabella è per chi collega tastiera o pad.</summary>
        const string ColTocco = "Col tocco: la leva a sinistra, la visuale trascinando il dito, il resto coi pulsanti";

        /// <summary>Tastiera e pad uno accanto all'altro; in chiaro quello che si sta usando (col tocco nessuno dei due).</summary>
        static void PaginaComandi(Rect r)
        {
            if (!Hud.Adesso) return;
            float stacco = 48f * Hud.U, larga = (r.width - stacco) * 0.5f;
            Tasti("A piedi", s_aPiedi, new Rect(r.x, r.y, larga, r.height));
            Tasti("Alla guida", s_allaGuida, new Rect(r.x + larga + stacco, r.y, larga, r.height));
        }

        static void Tasti(string titolo, (string cosa, KeyCode tasto, string tastiera)[] righe, Rect r)
        {
            float u = Hud.U, y = r.y + 34f * u, passo = Mathf.Min(52f * u, (r.height - 48f * u) / righe.Length), alto = Mathf.Min(30f * u, passo * 0.72f);
            float tasti = 0f, pad = Hud.LargaRiga(DallaPausa, 21f * u, Hud.Mano.Corsivo) + 2f * u, nome = 22f * u;
            foreach (var (_, tasto, tastiera) in righe)
            {
                tasti = Mathf.Max(tasti, Hud.LargaTasto(tastiera ?? Comandi.NomeTastiera(tasto), alto, false));
                if (tasto != KeyCode.J) pad = Mathf.Max(pad, Hud.LargaTasto(Comandi.NomePad(tasto), alto, true));
            }
            float xPad = r.xMax - pad * 0.5f, xTasti = r.xMax - pad - 18f * u - tasti * 0.5f, testo = xTasti - tasti * 0.5f - 12f * u - r.x;
            Hud.Riga(titolo, r.x, y, 34f * u, Hud.Rosso, 0f, Hud.Mano.Penna);
            Hud.Riga("Tastiera", xTasti, y, nome, Comandi.UsaPad || Tocco.Attivo ? Menu.Tenue : Hud.Tufo, 0.5f);
            Hud.Riga("Pad", xPad, y, nome, Comandi.UsaPad ? Hud.Tufo : Menu.Tenue, 0.5f);
            y += 12f * u;
            foreach (var (cosa, tasto, tastiera) in righe)
            {
                float yc = y + passo * 0.5f;
                Hud.Testo(cosa, new Rect(r.x, y, testo, passo), 26f * u, Hud.Panna);
                Al(tastiera ?? Comandi.NomeTastiera(tasto), xTasti, false);
                if (tasto == KeyCode.J) Hud.Testo(DallaPausa, new Rect(r.xMax - pad, y, pad, passo), 21f * u, Menu.Tenue, TextAnchor.MiddleCenter, Hud.Mano.Corsivo);
                else Al(Comandi.NomePad(tasto), xPad, true);
                y += passo;
                Menu.Tinta(new Rect(r.x, y - Mathf.Max(1f, u), r.width, Mathf.Max(1f, u)), new Color(1f, 0.92f, 0.78f, 0.1f));
                void Al(string scritta, float x, bool delPad) => Hud.Tasto(scritta, x - Hud.LargaTasto(scritta, alto, delPad) * 0.5f, yc - 2f * u, alto, 1f, delPad);
            }
        }
    }
}
