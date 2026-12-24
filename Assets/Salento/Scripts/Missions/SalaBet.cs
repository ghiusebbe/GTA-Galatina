using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il terminale SalentoBet della sala slot: i virtualini di calcio giocati come in una sala vera.
    /// Ogni evento è una giornata di cinque partite fra le dieci squadre virtuali e va avanti da solo, anche fuori:
    /// - scommesse aperte (TempoGioco): palinsesto con le quote (1, X, 2, Under e Over 2,5, Goal e No Goal), si compila la schedina
    ///   (singola o multipla, una scelta per partita), si sceglie l'importo e si gioca: la stampante fa uscire lo scontrino;
    /// - diretta (TempoDiretta = 90 minuti): sui televisori della sala e a tutto schermo con la grafica da TV
    ///   (punteggio, minuto, GOOOL, gli altri campi che scorrono, la propria schedina che si colora);
    /// - risultati (TempoRisultati): come in sala, escono poco dopo il fischio finale (Pubblica secondi) sul
    ///   televisore del palinsesto; nella giornata dopo quel televisore alterna il palinsesto e gli ultimi risultati.
    ///   Chi ha giocato non sa subito com'è andata: il gioco gli indica dove guardare (una freccia verso il televisore,
    ///   o verso la sala se è fuori); quando li vede scopre se la schedina è vincente, e la freccia passa alla cassa.
    ///   Le schedine vincenti si riscuotono alla cassa o al totem.
    /// Si apre dai banconi, dai totem, dalla cassa e dai televisori (SalaSlotInterno). Le quote vengono dalla forza
    /// delle squadre (gol attesi, Poisson) con il margine del banco; il risultato si estrae con le stesse probabilità.
    /// Schedine, classifica e risultati restano finché si gioca: non vanno nel salvataggio.
    /// Qui ci sono il palinsesto, le giocate e i risultati; il disegno è in SalaBet.Terminale.cs (la macchina con lo schermo a
    /// tocco) e SalaBet.Diretta.cs (la televisione a tutto schermo e le scritte mentre si gira per la sala).
    /// </summary>
    public partial class SalaBet : MonoBehaviour
    {
        const float TempoGioco = 75f, TempoDiretta = 90f, TempoRisultati = 30f, Pubblica = 6f;
        const float Totale = TempoGioco + TempoDiretta + TempoRisultati;
        const int NumPartite = 5, MaxVincita = 50000;
        const float Margine = 1.12f;
        const int MinImporto = 2, MaxImporto = 250;
        static readonly int[] Importi = { 2, 5, 10, 25, 50, 100, 250 };      // i passi di "meno" e "più"
        const int NumEsiti = 7;
        static readonly string[] Esiti = { "1", "X", "2", "UN", "OV", "GG", "NG" };
        static readonly string[] EsitiLunghi = { "Vince la casa", "Pareggio", "Vince l'ospite", "Under 2,5", "Over 2,5", "Goal", "No goal" };
        // sigle da TV, nello stesso ordine di SalentoActivities.SquadreVirtuali
        static readonly string[] Sigle = { "GAL", "LEC", "GLP", "NAR", "MAG", "OTR", "TRI", "COP", "SOL", "CUT" };
        // colori sociali inventati (maglia, bordo), stesso ordine: per il tabellone della diretta
        static readonly Color32[] Maglia =
        {
            new Color32(196, 30, 42, 255), new Color32(238, 196, 28, 255), new Color32(214, 52, 40, 255), new Color32(128, 22, 44, 255),
            new Color32(32, 140, 212, 255), new Color32(22, 66, 156, 255), new Color32(232, 112, 22, 255), new Color32(22, 128, 62, 255),
            new Color32(112, 42, 142, 255), new Color32(36, 36, 40, 255),
        };
        static readonly Color32[] Bordo =
        {
            new Color32(255, 255, 255, 255), new Color32(200, 30, 40, 255), new Color32(240, 200, 30, 255), new Color32(255, 255, 255, 255),
            new Color32(255, 255, 255, 255), new Color32(255, 220, 60, 255), new Color32(24, 24, 24, 255), new Color32(255, 255, 255, 255),
            new Color32(255, 255, 255, 255), new Color32(240, 200, 30, 255),
        };

        public enum Fase { Scommesse, Diretta, Risultati }
        public enum Banco { Bancone, Totem, Cassa, Tv }
        enum Schermo { Chiuso, Terminale, Diretta }
        enum Scheda { Palinsesto, Risultati, Classifica, Schedine }

        class Partita
        {
            public int casa, ospite;
            public readonly float[] q = new float[NumEsiti];
            public readonly string[] qt = new string[NumEsiti];   // le quote scritte: "1,85"
            public int golC, golO;
            public float[] tempiC, tempiO;   // quando segna, da 0 (fischio d'inizio) a 1 (90')
            public float attesiC, attesiO;   // gol attesi (Poisson): dicono anche chi attacca di più
        }

        struct Giocata { public int partita, esito; public float quota; }

        class Schedina
        {
            public string codice, dove, ora;
            public Partita[] partite;   // quelle della sua giornata, anche quando è passata
            public int giornata, importo, vincita;
            public float quota;
            public readonly List<Giocata> giocate = new List<Giocata>();
            public int stato;   // 0 in gioco, 1 vincente da riscuotere, 2 perdente, 3 riscossa
            public bool vista;  // il giocatore ha visto i risultati (in TV o al terminale) e sa com'è andata
        }

        // ---- lo stato della sala: uno solo, resta anche uscendo
        static int s_giornata = 1, s_numero = 1, s_evidenza;
        static Partita[] s_partite, s_ultime;   // la giornata di ora e quella finita prima
        static int s_giornataUltime;
        static float s_inizio;
        static bool s_risolta;
        static readonly List<Schedina> s_schedine = new List<Schedina>();
        static readonly List<(int giornata, Partita[] partite)> s_passate = new List<(int, Partita[])>();   // le ultime, dalla più recente
        static float[] s_forza;
        static int[] s_punti, s_gf, s_gs, s_giocate, s_vinte, s_pari;

        public static SalaBet Instance;
        /// <summary>Il terminale o la diretta sono aperti: il giocatore non si muove e il mouse è libero.</summary>
        public static bool Aperto => Instance != null && Instance.m_schermo != Schermo.Chiuso;
        /// <summary>Vero se è aperta la diretta a tutto schermo (la regia alza il volume della folla).</summary>
        public static bool InDiretta => Instance != null && Instance.m_schermo == Schermo.Diretta;

        Schermo m_schermo;
        Scheda m_scheda;
        Banco m_banco;
        readonly List<Giocata> m_bozza = new List<Giocata>();
        int m_importo = 10;
        float m_stampa = -99f;
        Schedina m_stampata;
        Fase m_faseVista;
        readonly int[] m_golVisti = new int[NumPartite];
        float m_golQuando = -99f;
        string m_golChi = "";
        int m_golSquadra = -1, m_golMinuto;
        readonly List<(string testo, Color colore, float fino)> m_avvisi = new List<(string, Color, float)>();

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        // ------------------------------------------------------------------ per la sala (SalaSlotInterno)

        /// <summary>Apre il terminale (o la diretta, dai televisori). Dalla cassa e dai totem si riscuote.</summary>
        public void Apri(Banco banco)
        {
            m_banco = banco;
            // dal televisore: la diretta, e negli ultimi 20 secondi prima del fischio la scheda della partita con le quote
            var fase = FaseOra(out float t);
            m_schermo = banco == Banco.Tv && (fase == Fase.Diretta || fase == Fase.Scommesse && TempoGioco - t < 20f) ? Schermo.Diretta : Schermo.Terminale;
            m_scheda = (banco == Banco.Cassa || banco == Banco.Totem) && DaRiscuotere() > 0 ? Scheda.Schedine : Scheda.Palinsesto;
            m_stampata = null;
            m_appenaAperto = true;
            m_guarda = 0;
            CercaVincente();
            SalentoAudio.PlayUi("hit");
        }

        public void Chiudi() { m_schermo = Schermo.Chiuso; }

        /// <summary>Per il televisore della partita: la partita in evidenza, il punteggio e a che punto è.</summary>
        public static bool InTv(out string casa, out string ospite, out int gc, out int go, out float prog, out Fase fase, out float mancano)
        {
            Prepara();
            fase = FaseOra(out float t);
            var p = s_partite[s_evidenza];
            casa = Nome(p.casa); ospite = Nome(p.ospite);
            prog = Progresso(t);
            gc = Gol(p.tempiC, prog); go = Gol(p.tempiO, prog);
            mancano = TempoGioco - t;
            return true;
        }

        /// <summary>Quello che serve alla regia dei filmati (RegiaCalcio) per montare la partita in evidenza.</summary>
        public struct Momento
        {
            public Fase fase;
            public float ora, durata;            // secondi veri dal fischio d'inizio, e quanto dura la diretta
            public float attesiCasa, attesiOspite;
            public int golCasa, golOspite;       // il punteggio adesso
            public float prossimoGol;            // fra quanti secondi segna qualcuno (negativo: nessuno)
            public bool golDiCasa;
            public int chiave;                   // cambia quando cambia partita in evidenza o fase
        }

        public static Momento InRegia()
        {
            Prepara();
            var m = new Momento { fase = FaseOra(out float t), durata = TempoDiretta, prossimoGol = -1f };
            var p = s_partite[s_evidenza];
            float prog = Progresso(t);
            m.ora = t - TempoGioco;
            m.attesiCasa = p.attesiC; m.attesiOspite = p.attesiO;
            m.golCasa = Gol(p.tempiC, prog); m.golOspite = Gol(p.tempiO, prog);
            float prossimo = 2f;
            foreach (float g in p.tempiC) if (g > prog && g < prossimo) { prossimo = g; m.golDiCasa = true; }
            foreach (float g in p.tempiO) if (g > prog && g < prossimo) { prossimo = g; m.golDiCasa = false; }
            if (prossimo <= 1f && m.fase == Fase.Diretta) m.prossimoGol = (prossimo - prog) * TempoDiretta;
            m.chiave = (s_giornata * NumPartite + s_evidenza) * 3 + (int)m.fase;
            return m;
        }

        static string s_testoTv;
        static int s_testoTvChiave = -1;

        /// <summary>I risultati ufficiali che il televisore del palinsesto sta mostrando adesso, se li mostra:
        /// dopo il fischio finale (passati Pubblica secondi) e, nella giornata dopo, a pagine alterne col palinsesto.</summary>
        static bool RisultatiInTv(out Partita[] partite, out int giornata)
        {
            var fase = FaseOra(out float t);
            partite = null; giornata = 0;
            if (fase == Fase.Risultati && t >= TempoGioco + TempoDiretta + Pubblica) { partite = s_partite; giornata = s_giornata; }
            else if (fase == Fase.Scommesse && s_ultime != null && Mathf.FloorToInt(t / 8f) % 2 == 1) { partite = s_ultime; giornata = s_giornataUltime; }
            return partite != null;
        }

        /// <summary>Per il televisore del palinsesto: le partite con le quote, la diretta, i risultati in arrivo o quelli ufficiali.</summary>
        public static string TestoPalinsesto()
        {
            Prepara();
            var fase = FaseOra(out float t);
            bool risultati = RisultatiInTv(out var fatte, out int giornata);
            bool attesa = fase == Fase.Risultati && !risultati;
            int chiave = s_giornata * 10000 + (risultati ? 9000 + giornata : attesa ? 8000 + Mathf.FloorToInt(t * 2f) % 4
                : fase == Fase.Scommesse ? Mathf.CeilToInt(TempoGioco - t) : 500 + Mathf.FloorToInt(Progresso(t) * 90f));
            if (chiave == s_testoTvChiave) return s_testoTv;
            s_testoTvChiave = chiave;
            var sb = new System.Text.StringBuilder();
            if (risultati)
            {
                sb.Append("RISULTATI UFFICIALI  ·  GIORNATA ").Append(giornata).Append('\n');
                foreach (var p in fatte)
                    sb.Append('\n').Append(Nome(p.casa)).Append("  ").Append(p.golC).Append(" - ").Append(p.golO).Append("  ").Append(Nome(p.ospite));
                sb.Append("\n\nCONTROLLA LA TUA SCHEDINA");
            }
            else if (attesa)
            {
                sb.Append("\n\n\nGIORNATA ").Append(s_giornata).Append(" FINITA\n\nRISULTATI IN ARRIVO").Append('.', Mathf.FloorToInt(t * 2f) % 4);
            }
            else if (fase == Fase.Scommesse)
            {
                sb.Append("GIORNATA ").Append(s_giornata).Append("  ·  SI GIOCA TRA ").Append(Orologio(TempoGioco - t)).Append('\n');
                foreach (var p in s_partite)
                {
                    sb.Append('\n').Append(Nome(p.casa)).Append(" - ").Append(Nome(p.ospite)).Append('\n');
                    sb.Append("1: ").Append(p.qt[0]).Append("   X: ").Append(p.qt[1])
                      .Append("   2: ").Append(p.qt[2]);
                }
            }
            else
            {
                float prog = Progresso(t);
                sb.Append("IN DIRETTA  ·  ").Append(Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90)).Append("'  ·  GIORNATA ").Append(s_giornata).Append('\n');
                foreach (var p in s_partite)
                    sb.Append('\n').Append(Nome(p.casa)).Append("  ").Append(Gol(p.tempiC, prog)).Append(" - ")
                      .Append(Gol(p.tempiO, prog)).Append("  ").Append(Nome(p.ospite));
            }
            s_testoTv = sb.ToString();
            return s_testoTv;
        }

        // ------------------------------------------------------------------ il palinsesto

        static void Prepara()
        {
            if (s_partite != null) return;
            int n = SalentoActivities.SquadreVirtuali.Count;
            s_forza = new float[n];
            for (int i = 0; i < n; i++) s_forza[i] = 0.72f + ((i * 7 + 3) % 10) * 0.06f;   // fissa: c'è chi è più forte
            s_punti = new int[n]; s_gf = new int[n]; s_gs = new int[n]; s_giocate = new int[n]; s_vinte = new int[n]; s_pari = new int[n];
            NuovoEvento(Time.time);
        }

        static void NuovoEvento(float ora)
        {
            if (s_partite != null) { s_ultime = s_partite; s_giornataUltime = s_giornata; s_giornata++; }
            int n = SalentoActivities.SquadreVirtuali.Count;
            var ordine = new List<int>(n);
            for (int i = 0; i < n; i++) ordine.Insert(Random.Range(0, ordine.Count + 1), i);
            s_partite = new Partita[NumPartite];
            for (int k = 0; k < NumPartite; k++)
            {
                var p = new Partita { casa = ordine[(2 * k) % n], ospite = ordine[(2 * k + 1) % n] };
                float fc = s_forza[p.casa] * Random.Range(0.9f, 1.1f), fo = s_forza[p.ospite] * Random.Range(0.9f, 1.1f);
                float lc = 1.45f * fc / fo, lo = 1.15f * fo / fc;   // gol attesi: in casa si segna un po' di più
                float p1 = 0f, px = 0f, p2 = 0f, pOv = 0f, pGol = 0f;
                for (int h = 0; h <= 8; h++)
                    for (int a = 0; a <= 8; a++)
                    {
                        float pr = Poisson(lc, h) * Poisson(lo, a);
                        if (h > a) p1 += pr; else if (h == a) px += pr; else p2 += pr;
                        if (h + a >= 3) pOv += pr;
                        if (h > 0 && a > 0) pGol += pr;
                    }
                p.q[0] = Quota(p1); p.q[1] = Quota(px); p.q[2] = Quota(p2); p.q[3] = Quota(1f - pOv); p.q[4] = Quota(pOv); p.q[5] = Quota(pGol); p.q[6] = Quota(1f - pGol);
                for (int e = 0; e < NumEsiti; e++) p.qt[e] = Virgola(p.q[e]);
                p.attesiC = lc; p.attesiO = lo;
                p.golC = Estrai(lc); p.golO = Estrai(lo);
                p.tempiC = Tempi(p.golC); p.tempiO = Tempi(p.golO);
                s_partite[k] = p;
            }
            s_inizio = ora;
            s_risolta = false;
            s_evidenza = 0;
            s_testoTvChiave = -1;
        }

        static float Poisson(float l, int k)
        {
            float p = Mathf.Exp(-l);
            for (int i = 1; i <= k; i++) p *= l / i;
            return p;
        }

        static int Estrai(float l)
        {
            float soglia = Mathf.Exp(-l), p = 1f;
            int k = 0;
            do { k++; p *= Random.value; } while (p > soglia && k < 9);
            return k - 1;
        }

        static float Quota(float p) => Mathf.Clamp(Mathf.Round(1f / (Mathf.Max(p, 0.01f) * Margine) * 20f) / 20f, 1.05f, 30f);

        /// <summary>"1,85": con la virgola, qualunque sia la lingua del computer.</summary>
        static string Virgola(float q)
        {
            if (q >= 1000f) return Hud.Migliaia(Mathf.FloorToInt(q));
            int c = Mathf.RoundToInt(q * 100f);
            return Hud.Numero(c / 100) + "," + (c % 100).ToString("00");
        }

        static float[] Tempi(int gol)
        {
            var t = new float[gol];
            for (int i = 0; i < gol; i++) t[i] = Random.Range(0.02f, 0.98f);
            System.Array.Sort(t);
            return t;
        }

        static Fase FaseOra(out float t)
        {
            t = Time.time - s_inizio;
            return t < TempoGioco ? Fase.Scommesse : t < TempoGioco + TempoDiretta ? Fase.Diretta : Fase.Risultati;
        }

        static float Progresso(float t) => Mathf.Clamp01((t - TempoGioco) / TempoDiretta);

        static int Gol(float[] tempi, float prog)
        {
            int n = 0;
            for (int i = 0; i < tempi.Length; i++) if (tempi[i] <= prog) n++;
            return n;
        }

        static string Nome(int i)
        {
            var s = SalentoActivities.SquadreVirtuali;
            return i >= 0 && i < s.Count ? s[i] : "?";
        }

        static string Sigla(int i) => i >= 0 && i < Sigle.Length ? Sigle[i] : Nome(i).Substring(0, Mathf.Min(3, Nome(i).Length)).ToUpper();

        static string Orologio(float secondi)
        {
            int s = Mathf.Max(0, Mathf.CeilToInt(secondi));
            return (s / 60) + ":" + (s % 60).ToString("00");
        }

        /// <summary>1 presa per sempre, -1 persa, 2 per ora sì (potrebbe ancora cambiare), 0 ancora no.</summary>
        static int Stato(Partita p, int esito, float prog)
        {
            int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);
            bool finita = prog >= 1f, ok;
            switch (esito)
            {
                case 3: if (c + o >= 3) return -1; ok = true; break;
                case 4: if (c + o >= 3) return 1; ok = false; break;
                case 5: if (c > 0 && o > 0) return 1; ok = false; break;
                case 6: if (c > 0 && o > 0) return -1; ok = true; break;
                default: ok = esito == 0 ? c > o : esito == 1 ? c == o : o > c; break;
            }
            return finita ? (ok ? 1 : -1) : prog <= 0f || !ok ? 0 : 2;
        }

        /// <summary>A che punto è la giornata di una schedina: 1 se è già passata.</summary>
        static float ProgressoDi(Schedina s) => s.giornata != s_giornata ? 1f : Progresso(FaseOra(out float t) == Fase.Scommesse ? 0f : t);

        static int DaRiscuotere()
        {
            int n = 0;
            foreach (var s in s_schedine) if (s.stato == 1 && s.vista) n++;
            return n;
        }

        // ------------------------------------------------------------------ ciclo

        void Update()
        {
            Prepara();
            var fase = FaseOra(out float t);
            if (!s_risolta && t >= TempoGioco + TempoDiretta + Pubblica) Risolvi();
            if (t >= Totale) { NuovoEvento(Time.time); fase = FaseOra(out t); }

            if (fase != m_faseVista)
            {
                if (fase == Fase.Diretta)
                {
                    InEvidenza();
                    for (int i = 0; i < NumPartite; i++) m_golVisti[i] = 0;
                    if (MieSchedine() > 0 && m_schermo != Schermo.Diretta) Avviso("Fischio d'inizio! Segui la diretta sui televisori.", Bet);
                    if (m_schermo == Schermo.Terminale && m_banco == Banco.Tv) m_schermo = Schermo.Diretta;
                }
                else if (fase == Fase.Scommesse)
                {
                    m_bozza.Clear();
                    m_pagina = 0;
                    if (m_schermo == Schermo.Diretta) m_schermo = Schermo.Terminale;
                }
                m_faseVista = fase;
            }

            if (fase == Fase.Diretta) ControllaGol(Progresso(t));
            ControllaVisti();

            if (m_schermo != Schermo.Chiuso)
            {
                var ped = Ped.Instance;
                if (ped == null || ped.IsDead || !SalaSlotInterno.Dentro) m_schermo = Schermo.Chiuso;
                else if (Comandi.Giu(KeyCode.Escape))
                {
                    if (m_schermo == Schermo.Diretta && m_banco != Banco.Tv) m_schermo = Schermo.Terminale;
                    else m_schermo = Schermo.Chiuso;
                }
            }
            for (int i = m_avvisi.Count - 1; i >= 0; i--) if (Time.unscaledTime > m_avvisi[i].fino) m_avvisi.RemoveAt(i);
        }

        /// <summary>In evidenza (televisori, diretta, scheda prima del fischio) la prima partita della propria schedina, se c'è.</summary>
        static void InEvidenza()
        {
            s_evidenza = 0;
            foreach (var s in s_schedine)
                if (s.giornata == s_giornata && s.giocate.Count > 0) { s_evidenza = s.giocate[0].partita; break; }
        }

        int MieSchedine()
        {
            int n = 0;
            foreach (var s in s_schedine) if (s.giornata == s_giornata) n++;
            return n;
        }

        bool InSchedina(int partita)
        {
            foreach (var s in s_schedine)
                if (s.giornata == s_giornata)
                    foreach (var g in s.giocate) if (g.partita == partita) return true;
            return false;
        }

        void ControllaGol(float prog)
        {
            for (int i = 0; i < NumPartite; i++)
            {
                var p = s_partite[i];
                int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);
                if (c + o <= m_golVisti[i]) continue;
                bool casa = c > 0 && (p.tempiC[c - 1] >= (o > 0 ? p.tempiO[o - 1] : -1f));
                m_golVisti[i] = c + o;
                string chi = Nome(casa ? p.casa : p.ospite);
                if (i == s_evidenza)
                {
                    m_golQuando = Time.unscaledTime;
                    m_golChi = chi;
                    m_golSquadra = casa ? p.casa : p.ospite;
                    m_golMinuto = Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90);
                }
                if (InSchedina(i) && (m_schermo != Schermo.Diretta || i != s_evidenza))
                    Avviso($"GOL {chi}!  {Nome(p.casa)} {c} - {o} {Nome(p.ospite)}", Bet);
            }
        }

        void Risolvi()
        {
            s_risolta = true;
            foreach (var p in s_partite)
            {
                s_giocate[p.casa]++; s_giocate[p.ospite]++;
                s_gf[p.casa] += p.golC; s_gs[p.casa] += p.golO;
                s_gf[p.ospite] += p.golO; s_gs[p.ospite] += p.golC;
                if (p.golC == p.golO) { s_punti[p.casa]++; s_punti[p.ospite]++; s_pari[p.casa]++; s_pari[p.ospite]++; }
                else { int chi = p.golC > p.golO ? p.casa : p.ospite; s_punti[chi] += 3; s_vinte[chi]++; }
            }
            s_passate.Insert(0, (s_giornata, s_partite));
            if (s_passate.Count > 10) s_passate.RemoveAt(10);

            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            bool giocato = false;
            foreach (var s in s_schedine)
            {
                if (s.giornata != s_giornata || s.stato != 0) continue;
                bool vinta = true;
                foreach (var g in s.giocate) if (Stato(s.partite[g.partita], g.esito, 1f) != 1) { vinta = false; break; }
                s.stato = vinta ? 1 : 2;
                if (!vinta) save?.RecordBet(s.importo, 0);
                giocato = true;
            }
            // come in sala: l'esito non arriva da solo, si va a vedere il tabellone
            if (giocato)
                Avviso(SalaSlotInterno.Dentro ? $"Risultati della giornata {s_giornata} sul televisore in fondo alla sala!"
                    : $"Sono usciti i risultati della giornata {s_giornata}: vai in sala SalentoBet a vederli", Bet);
        }

        /// <summary>Schedine giocate e già risolte, di cui il giocatore non ha ancora visto il risultato.</summary>
        static bool DaVedere()
        {
            foreach (var s in s_schedine) if (!s.vista && (s.stato == 1 || s.stato == 2)) return true;
            return false;
        }

        /// <summary>Il giocatore guarda il televisore dei risultati da vicino (o ha il terminale o la diretta aperti
        /// mentre i risultati sono usciti): scopre com'è andata.</summary>
        void ControllaVisti()
        {
            if (!DaVedere() || !SalaSlotInterno.Dentro) return;
            bool visti = m_schermo == Schermo.Terminale && (m_scheda == Scheda.Schedine || m_scheda == Scheda.Risultati);
            if (!visti && RisultatiInTv(out _, out _))
            {
                if (m_schermo == Schermo.Diretta) visti = true;
                else if (m_schermo == Schermo.Chiuso)
                {
                    var cam = Camera.main;
                    Vector3? tv = SalaSlotInterno.TvRisultati;
                    if (cam != null && tv.HasValue)
                    {
                        Vector3 d = tv.Value - cam.transform.position;
                        visti = d.magnitude < 9f && Vector3.Dot(cam.transform.forward, d.normalized) > 0.85f;
                    }
                }
            }
            if (!visti) return;
            int vinte = 0, perse = 0, soldi = 0;
            foreach (var s in s_schedine)
            {
                if (s.vista || s.stato == 0) continue;
                s.vista = true;
                if (s.stato == 1) { vinte++; soldi += s.vincita; }
                else if (s.stato == 2) perse++;
            }
            if (vinte > 0)
            {
                string dove = Aperto && Sportello ? "Ritira qui" : "Vai alla cassa a ritirare";
                Avviso($"{(vinte == 1 ? "Schedina VINCENTE!" : vinte + " schedine VINCENTI!")} {dove} {Hud.Euro(soldi)}", Verde);
                SalentoAudio.PlayUi("ui_ok");
            }
            if (perse > 0) Avviso(perse == 1 ? "La schedina è perdente. Sarà per la prossima!" : $"{perse} schedine perdenti. Sarà per la prossima!", Rosso);
        }

        void Avviso(string testo, Color colore)
        {
            m_avvisi.Add((testo, colore, Time.unscaledTime + 5f));
            while (m_avvisi.Count > 3) m_avvisi.RemoveAt(0);
        }

        // ------------------------------------------------------------------ giocare

        void Scegli(int partita, int esito)
        {
            for (int i = 0; i < m_bozza.Count; i++)
                if (m_bozza[i].partita == partita)
                {
                    bool stessa = m_bozza[i].esito == esito;
                    m_bozza.RemoveAt(i);
                    if (stessa) return;   // toccata due volte: si toglie
                    break;
                }
            m_bozza.Add(new Giocata { partita = partita, esito = esito, quota = s_partite[partita].q[esito] });
            m_bozza.Sort((a, b) => a.partita.CompareTo(b.partita));
        }

        int Scelta(int partita)
        {
            foreach (var g in m_bozza) if (g.partita == partita) return g.esito;
            return -1;
        }

        float QuotaTotale()
        {
            float q = 1f;
            foreach (var g in m_bozza) q *= g.quota;
            return Mathf.Round(q * 100f) / 100f;
        }

        int Vincita(int importo, float quota) => Mathf.Min(MaxVincita, Mathf.RoundToInt(importo * quota));

        void Gioca()
        {
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (save == null || m_bozza.Count == 0 || FaseOra(out _) != Fase.Scommesse) return;
            int importo = Mathf.Clamp(m_importo, MinImporto, MaxImporto);
            if (!save.TrySpend(importo)) { Avviso("Non hai abbastanza soldi per questa schedina!", Rosso); return; }
            var s = new Schedina
            {
                codice = $"SB{s_giornata:00}-{s_numero++:0000}",
                dove = Postazione + ", " + Sala,
                ora = SalentoAtmosphere.Instance != null ? SalentoAtmosphere.Instance.TimeFormatted : "",
                partite = s_partite,
                giornata = s_giornata,
                importo = importo,
                quota = QuotaTotale(),
            };
            s.giocate.AddRange(m_bozza);
            s.vincita = Vincita(importo, s.quota);
            s_schedine.Insert(0, s);
            while (s_schedine.Count > 20)
            {
                int ultima = s_schedine.Count - 1;
                if (s_schedine[ultima].stato <= 1) break;   // in gioco o vincente non riscossa: non si butta
                s_schedine.RemoveAt(ultima);
            }
            m_bozza.Clear();
            m_guarda = 0;
            m_stampata = s;
            InEvidenza();   // la scheda prima del fischio mostra subito la partita giocata
            m_stampa = Time.unscaledTime;
            SalentoAudio.PlayUi("ui_ok");
        }

        /// <summary>Fra i biglietti, guarda il primo da riscuotere: Invio dopo Invio si ritira tutto.</summary>
        void CercaVincente()
        {
            for (int i = 0; i < s_schedine.Count; i++) if (s_schedine[i].stato == 1 && s_schedine[i].vista) { m_guarda = i; break; }
            m_cercato = true;
        }

        void Riscuoti(Schedina s)
        {
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (save == null || s.stato != 1) return;
            save.RecordBet(s.importo, s.vincita);
            s.stato = 3;
            CercaVincente();
            Avviso($"Hai ritirato {Hud.Euro(s.vincita)}. Complimenti!", Verde);
            SalentoAudio.PlayUi("ui_ok");
        }
    }
}
