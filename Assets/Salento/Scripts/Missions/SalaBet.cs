using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il terminale SalentoBet della sala slot: i virtualini di calcio giocati come in una sala vera.
    /// Ogni evento è una giornata di cinque partite fra le dieci squadre virtuali e va avanti da solo, anche fuori:
    /// - scommesse aperte (TempoGioco): palinsesto con le quote (1, X, 2, Over 2.5, Gol), si compila la schedina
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
    /// L'interfaccia è disegnata su 1280 x 720 "virtuali" e ingrandita allo schermo (GUI.matrix).
    /// </summary>
    public class SalaBet : MonoBehaviour
    {
        const float TempoGioco = 75f, TempoDiretta = 90f, TempoRisultati = 30f, Pubblica = 6f;
        const float Totale = TempoGioco + TempoDiretta + TempoRisultati;
        const int NumPartite = 5, MaxVincita = 50000;
        const float Margine = 1.12f;
        static readonly int[] Importi = { 2, 5, 10, 25, 50, 100, 250 };
        static readonly string[] Esiti = { "1", "X", "2", "OVER", "GOL" };
        static readonly string[] EsitiLunghi = { "1 (vince la casa)", "X (pareggio)", "2 (vince l'ospite)", "Over 2.5 (3 gol o più)", "Gol (segnano tutte e due)" };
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
            public readonly float[] q = new float[5];
            public int golC, golO;
            public float[] tempiC, tempiO;   // quando segna, da 0 (fischio d'inizio) a 1 (90')
            public float attesiC, attesiO;   // gol attesi (Poisson): dicono anche chi attacca di più
        }

        struct Giocata { public int partita, esito; public float quota; }

        class Schedina
        {
            public string codice;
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
        static readonly List<string> s_risultati = new List<string>();
        static float[] s_forza;
        static int[] s_punti, s_gf, s_gs, s_giocate;

        public static SalaBet Instance;
        /// <summary>Il terminale o la diretta sono aperti: il giocatore non si muove e il mouse è libero.</summary>
        public static bool Aperto => Instance != null && Instance.m_schermo != Schermo.Chiuso;
        /// <summary>Vero se è aperta la diretta a tutto schermo (la regia alza il volume della folla).</summary>
        public static bool InDiretta => Instance != null && Instance.m_schermo == Schermo.Diretta;

        Schermo m_schermo;
        Scheda m_scheda;
        Banco m_banco;
        readonly List<Giocata> m_bozza = new List<Giocata>();
        int m_importo = 2;
        float m_stampa = -99f;
        Schedina m_stampata;
        Fase m_faseVista;
        readonly int[] m_golVisti = new int[NumPartite];
        float m_golQuando = -99f;
        string m_golChi = "";
        int m_golSquadra = -1, m_golMinuto;
        Texture2D m_logoBet;   // Resources/Salento/Hud/logo_salentobet.png (Nano Banana, prompt H25); senza, una targa disegnata
        readonly List<(string testo, Color colore, float fino)> m_avvisi = new List<(string, Color, float)>();
        Vector2 m_scorri;
        readonly Rect[] m_righe = new Rect[NumPartite];
        readonly Rect[] m_righeSchedine = new Rect[32];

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
            m_scheda = banco == Banco.Cassa && DaRiscuotere() > 0 ? Scheda.Schedine : Scheda.Palinsesto;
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
                    sb.Append("1: ").Append(p.q[0].ToString("0.00")).Append("   X: ").Append(p.q[1].ToString("0.00"))
                      .Append("   2: ").Append(p.q[2].ToString("0.00"));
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
            s_punti = new int[n]; s_gf = new int[n]; s_gs = new int[n]; s_giocate = new int[n];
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
                p.q[0] = Quota(p1); p.q[1] = Quota(px); p.q[2] = Quota(p2); p.q[3] = Quota(pOv); p.q[4] = Quota(pGol);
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

        /// <summary>1 vinta per sempre, -1 persa, 2 per ora sì (1, X, 2 durante la partita), 0 ancora niente.</summary>
        static int StatoGiocata(Giocata g, float prog)
        {
            var p = s_partite[g.partita];
            int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);
            bool finita = prog >= 1f;
            switch (g.esito)
            {
                case 3: return c + o >= 3 ? 1 : finita ? -1 : 0;
                case 4: return c > 0 && o > 0 ? 1 : finita ? -1 : 0;
                default:
                    bool ok = g.esito == 0 ? c > o : g.esito == 1 ? c == o : o > c;
                    if (finita) return ok ? 1 : -1;
                    return prog <= 0f ? 0 : ok ? 2 : 0;
            }
        }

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
                    if (MieSchedine() > 0) Avviso("Fischio d'inizio! Segui la diretta sui televisori.", Giallo);
                    if (m_schermo == Schermo.Terminale && m_banco == Banco.Tv) m_schermo = Schermo.Diretta;
                }
                else if (fase == Fase.Scommesse)
                {
                    m_bozza.Clear();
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
                    Avviso($"GOL {chi}!  {Nome(p.casa)} {c} - {o} {Nome(p.ospite)}", Giallo);
            }
        }

        void Risolvi()
        {
            s_risolta = true;
            var sb = new System.Text.StringBuilder();
            foreach (var p in s_partite)
            {
                s_giocate[p.casa]++; s_giocate[p.ospite]++;
                s_gf[p.casa] += p.golC; s_gs[p.casa] += p.golO;
                s_gf[p.ospite] += p.golO; s_gs[p.ospite] += p.golC;
                if (p.golC > p.golO) s_punti[p.casa] += 3;
                else if (p.golC < p.golO) s_punti[p.ospite] += 3;
                else { s_punti[p.casa]++; s_punti[p.ospite]++; }
                sb.Length = 0;
                sb.Append("G").Append(s_giornata).Append("   ").Append(Nome(p.casa)).Append("  ").Append(p.golC)
                  .Append(" - ").Append(p.golO).Append("  ").Append(Nome(p.ospite));
                s_risultati.Insert(0, sb.ToString());
            }
            while (s_risultati.Count > 30) s_risultati.RemoveAt(s_risultati.Count - 1);

            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            bool giocato = false;
            foreach (var s in s_schedine)
            {
                if (s.giornata != s_giornata || s.stato != 0) continue;
                bool vinta = true;
                foreach (var g in s.giocate) if (StatoGiocata(g, 1f) != 1) { vinta = false; break; }
                s.stato = vinta ? 1 : 2;
                if (!vinta) save?.RecordBet(s.importo, 0);
                giocato = true;
            }
            // come in sala: l'esito non arriva da solo, si va a vedere il tabellone
            if (giocato)
                Avviso(SalaSlotInterno.Dentro ? $"Risultati della giornata {s_giornata} sul televisore in fondo alla sala!"
                    : $"Sono usciti i risultati della giornata {s_giornata}: vai in sala SalentoBet a vederli", Giallo);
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
                Avviso(vinte == 1 ? $"Schedina VINCENTE! Vai alla cassa a ritirare € {soldi:N0}" : $"{vinte} schedine VINCENTI! Vai alla cassa a ritirare € {soldi:N0}", Verde);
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
            int importo = Importi[m_importo];
            if (!save.TrySpend(importo)) { Avviso("Non hai abbastanza soldi per questa schedina!", Rosso); return; }
            var s = new Schedina
            {
                codice = $"SB{s_giornata:00}-{s_numero++:0000}",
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
            m_stampata = s;
            InEvidenza();   // la scheda prima del fischio mostra subito la partita giocata
            m_stampa = Time.unscaledTime;
            SalentoAudio.PlayUi("ui_ok");
        }

        void Riscuoti(Schedina s)
        {
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (save == null || s.stato != 1) return;
            save.RecordBet(s.importo, s.vincita);
            s.stato = 3;
            Avviso($"Hai ritirato € {s.vincita:N0}. Complimenti!", Verde);
            SalentoAudio.PlayUi("ui_ok");
        }

        // ------------------------------------------------------------------ disegno

        static readonly Color Notte = new Color32(24, 25, 30, 250), Blu = new Color32(36, 37, 44, 255), BluRiga = new Color32(30, 31, 37, 255),
            Giallo = new Color32(215, 38, 46, 255), Verde = new Color32(70, 210, 100, 255), Rosso = new Color32(236, 70, 64, 255),
            Carta = new Color32(247, 245, 236, 255), Inchiostro = new Color32(28, 30, 42, 255), Grigio = new Color32(170, 180, 200, 255);

        static readonly Dictionary<int, Texture2D> s_tinte = new Dictionary<int, Texture2D>();
        static Texture2D Tinta(Color c)
        {
            Color32 k = c;
            int chiave = k.r << 24 | k.g << 16 | k.b << 8 | k.a;
            if (!s_tinte.TryGetValue(chiave, out var t) || t == null)
            {
                t = new Texture2D(1, 1) { hideFlags = HideFlags.DontSave };
                t.SetPixel(0, 0, c);
                t.Apply();
                s_tinte[chiave] = t;
            }
            return t;
        }

        static void Pieno(Rect r, Color c) => GUI.DrawTexture(r, Tinta(c));

        static void Cornice(Rect r, Color c, float s)
        {
            Pieno(new Rect(r.x, r.y, r.width, s), c); Pieno(new Rect(r.x, r.yMax - s, r.width, s), c);
            Pieno(new Rect(r.x, r.y, s, r.height), c); Pieno(new Rect(r.xMax - s, r.y, s, r.height), c);
        }

        GUIStyle m_logo, m_logoSub, m_titolo, m_testo, m_piccolo, m_cifra, m_quota, m_quotaSel, m_tab, m_tabSel,
            m_bottone, m_gioca, m_carta, m_cartaForte, m_cartaGrande, m_centro;
        Font m_font;

        readonly Dictionary<(int, int, bool, TextAnchor, bool), GUIStyle> m_etichette = new Dictionary<(int, int, bool, TextAnchor, bool), GUIStyle>();

        /// <summary>Uno stile di testo, preparato una volta sola e poi riusato (niente stili nuovi a ogni fotogramma).</summary>
        GUIStyle Etichetta(int misura, Color colore, bool grassetto = false, TextAnchor a = TextAnchor.MiddleLeft, Font font = null)
        {
            Color32 c = colore;
            var chiave = (misura, c.r << 24 | c.g << 16 | c.b << 8 | c.a, grassetto, a, font != null);
            if (!m_etichette.TryGetValue(chiave, out var s))
            {
                s = NuovaEtichetta(misura, colore, grassetto, a, font);
                m_etichette[chiave] = s;
            }
            return s;
        }

        GUIStyle NuovaEtichetta(int misura, Color colore, bool grassetto = false, TextAnchor a = TextAnchor.MiddleLeft, Font font = null)
        {
            var s = new GUIStyle(GUI.skin.label) { fontSize = misura, richText = true, alignment = a, wordWrap = false, clipping = TextClipping.Clip };
            if (grassetto) s.fontStyle = FontStyle.Bold;
            if (font != null) s.font = font;
            s.normal.textColor = colore;
            return s;
        }

        GUIStyle Pulsante(int misura, Color fondo, Color testo, Color sopra, Font font = null)
        {
            var s = new GUIStyle(GUI.skin.button) { fontSize = misura, fontStyle = FontStyle.Bold, richText = true, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            if (font != null) { s.font = font; s.fontStyle = FontStyle.Normal; }
            s.normal.background = Tinta(fondo); s.hover.background = Tinta(sopra); s.active.background = Tinta(Giallo);
            s.focused.background = Tinta(fondo);
            s.normal.textColor = s.hover.textColor = s.focused.textColor = testo;
            s.active.textColor = Color.white;
            s.border = new RectOffset(0, 0, 0, 0);
            s.margin = new RectOffset(3, 3, 3, 3);
            return s;
        }

        void Stili()
        {
            if (m_logo != null) return;
            m_font = Resources.Load<Font>("Salento/Hud/PassionOne-Bold");
            m_logoBet = Resources.Load<Texture2D>("Salento/Hud/logo_salentobet");
            m_logo = Etichetta(40, Color.white, false, TextAnchor.MiddleLeft, m_font);
            m_logoSub = Etichetta(18, Color.white, true);
            m_titolo = Etichetta(24, Color.white, false, TextAnchor.MiddleLeft, m_font);
            m_testo = Etichetta(16, Color.white);
            m_piccolo = Etichetta(13, Grigio);
            m_cifra = NuovaEtichetta(40, Color.white, false, TextAnchor.MiddleCenter, m_font);   // il suo colore cambia: stile suo
            m_centro = Etichetta(16, Color.white, true, TextAnchor.MiddleCenter);
            m_quota = Pulsante(17, new Color32(52, 54, 63, 255), Color.white, new Color32(74, 76, 88, 255));
            m_quotaSel = Pulsante(17, Giallo, Color.white, new Color32(232, 62, 70, 255));
            m_tab = Pulsante(16, new Color32(40, 41, 48, 255), Grigio, new Color32(62, 64, 74, 255));
            m_tabSel = Pulsante(16, Giallo, Color.white, Giallo);
            m_bottone = Pulsante(15, new Color32(52, 54, 63, 255), Color.white, new Color32(74, 76, 88, 255));
            m_gioca = Pulsante(30, Giallo, Color.white, new Color32(232, 62, 70, 255), m_font);
            m_carta = Etichetta(15, Inchiostro);
            m_cartaForte = Etichetta(15, Inchiostro, true);
            m_cartaGrande = Etichetta(26, Inchiostro, false, TextAnchor.MiddleLeft, m_font);
        }

        void OnGUI()
        {
            if (s_partite == null) return;
            Stili();
            float k = Screen.height / 720f;
            float VW = Screen.width / k;
            var matrice = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(k, k, 1f));
            GUI.depth = -50;

            if (m_schermo == Schermo.Terminale) Terminale(VW);
            else if (m_schermo == Schermo.Diretta) Diretta(VW);
            else if (Hud.Adesso)
            {
                if (PlayerController.UiOpen || PlayerController.CutsceneActive) Aspettano();
                else { Riquadretto(VW, k); Avvisi(VW, k); }
            }

            if (Aperto)
            {
                Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, Screen.width, Screen.height));
                if (Time.unscaledTime - m_stampa < 3.4f && m_stampata != null) Scontrino(VW);
                Avvisi(VW, 0f);
            }
            GUI.matrix = matrice;
        }

        // ---- il terminale: palinsesto a sinistra, la schedina di carta a destra
        void Terminale(float VW)
        {
            var fase = FaseOra(out float t);
            float w = Mathf.Min(1220f, VW - 30f);
            var area = new Rect((VW - w) * 0.5f, 16f, w, 688f);
            Pieno(new Rect(0f, 0f, VW, 720f), new Color(0.05f, 0.05f, 0.06f, 0.88f));   // sotto, la sala e l'HUD del gioco non si vedono
            Pieno(area, Notte);
            Cornice(area, Giallo, 3f);

            // testata: marchio, fase con il conto alla rovescia, portafoglio
            var testa = new Rect(area.x + 3, area.y + 3, area.width - 6, 74);
            Pieno(testa, Blu);
            Pieno(new Rect(testa.x, testa.yMax, testa.width, 3), Giallo);
            if (m_logoBet != null)
            {
                float lw = 52f * m_logoBet.width / Mathf.Max(1f, m_logoBet.height);
                GUI.DrawTexture(new Rect(testa.x + 16, testa.y + 11, lw, 52), m_logoBet, ScaleMode.ScaleToFit);
                GUI.Label(new Rect(testa.x + 26 + lw, testa.y + 22, 120, 30), "<i>virtual</i>", m_logoSub);
            }
            else
            {
                GUI.Label(new Rect(testa.x + 18, testa.y + 4, 230, 66), "<i>salento<b>bet</b></i>", m_logo);
                GUI.Label(new Rect(testa.x + 222, testa.y + 30, 140, 30), "<i>virtual</i>", m_logoSub);
            }
            var mezzo = new Rect(testa.center.x - 190, testa.y + 6, 380, 62);
            Pieno(mezzo, Notte);
            if (fase == Fase.Scommesse)
            {
                float m = TempoGioco - t;
                GUI.Label(new Rect(mezzo.x + 14, mezzo.y + 6, 180, 24), $"GIORNATA {s_giornata}", m_logoSub);
                GUI.Label(new Rect(mezzo.x + 14, mezzo.y + 32, 190, 24), "<color=#a9abb3>scommesse aperte</color>", m_testo);
                m_cifra.normal.textColor = m < 10f && Mathf.Repeat(Time.unscaledTime, 1f) < 0.5f ? Rosso : Color.white;
                GUI.Label(new Rect(mezzo.xMax - 160, mezzo.y, 150, 62), Orologio(m), m_cifra);
            }
            else
            {
                float prog = Progresso(t);
                bool viva = fase == Fase.Diretta;
                if (viva && Mathf.Repeat(Time.unscaledTime, 1f) < 0.6f) Pieno(new Rect(mezzo.x + 16, mezzo.y + 25, 12, 12), Rosso);
                GUI.Label(new Rect(mezzo.x + 36, mezzo.y + 6, 220, 24), viva ? "IN DIRETTA" : "RISULTATI", m_logoSub);
                GUI.Label(new Rect(mezzo.x + 36, mezzo.y + 32, 230, 24), $"<color=#a9abb3>giornata {s_giornata} · scommesse chiuse</color>", m_testo);
                m_cifra.normal.textColor = Color.white;
                GUI.Label(new Rect(mezzo.xMax - 160, mezzo.y, 150, 62), viva ? Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90) + "'" : Orologio(Totale - t), m_cifra);
            }
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            GUI.Label(new Rect(testa.xMax - 230, testa.y + 8, 212, 24), "<color=#a9abb3>CREDITO</color>", Etichetta(14, Color.white, true, TextAnchor.MiddleRight));
            GUI.Label(new Rect(testa.xMax - 230, testa.y + 30, 212, 40), $"<color=#46d264>€ {(save != null ? save.money : 0):N0}</color>", Etichetta(30, Color.white, false, TextAnchor.MiddleRight, m_font));

            PadMenu.Inizio("salabet_" + (int)m_scheda + "_" + (int)fase);

            // schede
            GUILayout.BeginArea(new Rect(area.x + 14, testa.yMax + 10, area.width - 28, 42));
            GUILayout.BeginHorizontal();
            SchedaBtn("PALINSESTO", Scheda.Palinsesto);
            SchedaBtn("RISULTATI", Scheda.Risultati);
            SchedaBtn("CLASSIFICA", Scheda.Classifica);
            int vinc = DaRiscuotere();
            SchedaBtn(vinc > 0 ? $"LE MIE SCHEDINE  <color=#46d264>●{vinc}</color>" : $"LE MIE SCHEDINE ({s_schedine.Count})", Scheda.Schedine);
            GUILayout.FlexibleSpace();
            if (fase == Fase.Diretta && PadMenu.Pulsante("<color=#ff6a5a>●</color> GUARDA LA DIRETTA", m_bottone, GUILayout.Width(220), GUILayout.Height(36)))
                m_schermo = Schermo.Diretta;
            if (PadMenu.Pulsante($"ESCI [{Comandi.Nome(KeyCode.Escape)}]", m_bottone, GUILayout.Width(140), GUILayout.Height(36)))
                m_schermo = Schermo.Chiuso;
            GUILayout.EndHorizontal();
            GUILayout.EndArea();

            float corpoY = testa.yMax + 58;
            float carta = 360f;
            var sinistra = new Rect(area.x + 14, corpoY, area.width - carta - 42, area.yMax - corpoY - 14);
            var destra = new Rect(sinistra.xMax + 14, corpoY, carta, sinistra.height);

            GUILayout.BeginArea(sinistra);
            switch (m_scheda)
            {
                case Scheda.Palinsesto: Palinsesto(fase, t, sinistra.width); break;
                case Scheda.Risultati: Risultati(); break;
                case Scheda.Classifica: Classifica(); break;
                default: MieSchedineLista(); break;
            }
            GUILayout.EndArea();

            SchedinaDiCarta(destra, fase, t);
            PadMenu.Fine();
        }

        void SchedaBtn(string testo, Scheda s)
        {
            if (PadMenu.Pulsante(testo, m_scheda == s ? m_tabSel : m_tab, GUILayout.Height(36), GUILayout.MinWidth(130)))
            {
                m_scheda = s;
                m_scorri = Vector2.zero;
            }
        }

        void Palinsesto(Fase fase, float t, float larga)
        {
            bool aperte = fase == Fase.Scommesse;
            float prog = Progresso(t);
            GUILayout.BeginHorizontal();
            GUILayout.Label("CALCIO VIRTUALE  ·  CAMPIONATO DEL SALENTO", m_titolo, GUILayout.Height(30));
            GUILayout.FlexibleSpace();
            GUILayout.Label(aperte ? "tocca una quota per metterla in schedina" : "<color=#ff8a80>scommesse chiuse: si riapre alla prossima giornata</color>", m_piccolo, GUILayout.Height(30));
            GUILayout.EndHorizontal();

            float qw = 74f, nome = larga - qw * 5f - 40f;
            GUILayout.BeginHorizontal();
            GUILayout.Label("", m_piccolo, GUILayout.Width(nome));
            for (int e = 0; e < 5; e++) GUILayout.Label(Esiti[e], Etichetta(14, Grigio, true, TextAnchor.MiddleCenter), GUILayout.Width(qw));
            GUILayout.EndHorizontal();

            for (int i = 0; i < NumPartite; i++)
            {
                var p = s_partite[i];
                var riga = GUILayoutUtility.GetRect(larga, 74f);
                // nel passaggio di Layout GetRect non sa ancora dove sta la riga, e BeginArea si ricorderebbe quel posto
                // sbagliato (le quote finivano tutte in cima): si usa quello del disegno prima
                if (Event.current.type == EventType.Layout) riga = m_righe[i]; else m_righe[i] = riga;
                Pieno(riga, i % 2 == 0 ? BluRiga : Blu);
                if (Scelta(i) >= 0) Pieno(new Rect(riga.x, riga.y, 5, riga.height), Giallo);
                GUI.Label(new Rect(riga.x + 14, riga.y + 8, 40, 20), $"#{i + 1}", m_piccolo);
                GUI.Label(new Rect(riga.x + 14, riga.y + 24, nome - 20, 26), $"<b>{Nome(p.casa)}</b>", m_testo);
                GUI.Label(new Rect(riga.x + 14, riga.y + 46, nome - 20, 26), $"<b>{Nome(p.ospite)}</b>", m_testo);
                if (!aperte)
                {
                    int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);
                    var stile = Etichetta(26, fase == Fase.Diretta ? Giallo : Color.white, false, TextAnchor.MiddleRight, m_font);
                    GUI.Label(new Rect(riga.x + nome - 70, riga.y + 20, 56, 30), c.ToString(), stile);
                    GUI.Label(new Rect(riga.x + nome - 70, riga.y + 42, 56, 30), o.ToString(), stile);
                }
                // le quote: pulsanti veri (mouse e pad), messi sopra la riga
                GUI.enabled = aperte;
                GUILayout.BeginArea(new Rect(riga.x + nome, riga.y + 14, qw * 5f + 30f, 50f));
                GUILayout.BeginHorizontal();
                int sel = Scelta(i);
                for (int e = 0; e < 5; e++)
                    if (PadMenu.Pulsante(p.q[e].ToString("0.00"), sel == e ? m_quotaSel : m_quota, GUILayout.Width(qw - 6f), GUILayout.Height(42)))
                    {
                        Scegli(i, e);
                        SalentoAudio.PlayUi("hit");
                    }
                GUILayout.EndHorizontal();
                GUILayout.EndArea();
                GUI.enabled = true;
                GUILayout.Space(4);
            }
            GUILayout.Space(6);
            GUILayout.Label("<color=#a9abb3>1 vince la casa · X pareggio · 2 vince l'ospite · OVER 3 gol o più · GOL segnano tutte e due. Più partite = multipla: le quote si moltiplicano.</color>", m_piccolo);
        }

        void Risultati()
        {
            GUILayout.Label("ULTIMI RISULTATI", m_titolo, GUILayout.Height(32));
            if (s_risultati.Count == 0) { GUILayout.Label("Ancora nessuna giornata finita: guarda la prima diretta!", m_testo); return; }
            m_scorri = GUILayout.BeginScrollView(m_scorri);
            for (int i = 0; i < s_risultati.Count; i++)
            {
                var r = GUILayoutUtility.GetRect(10f, 30f, GUILayout.ExpandWidth(true));
                Pieno(r, i % 2 == 0 ? BluRiga : Blu);
                GUI.Label(new Rect(r.x + 12, r.y, r.width - 24, r.height), s_risultati[i], m_testo);
            }
            GUILayout.EndScrollView();
        }

        void Classifica()
        {
            GUILayout.Label("CLASSIFICA", m_titolo, GUILayout.Height(32));
            int n = s_punti.Length;
            var ordine = new List<int>(n);
            for (int i = 0; i < n; i++) ordine.Add(i);
            ordine.Sort((a, b) => s_punti[b] != s_punti[a] ? s_punti[b].CompareTo(s_punti[a]) : (s_gf[b] - s_gs[b]).CompareTo(s_gf[a] - s_gs[a]));
            var intest = GUILayoutUtility.GetRect(10f, 24f, GUILayout.ExpandWidth(true));
            var gr = Etichetta(13, Grigio, true);
            GUI.Label(new Rect(intest.x + 12, intest.y, 300, 24), "#   SQUADRA", gr);
            GUI.Label(new Rect(intest.xMax - 300, intest.y, 60, 24), "G", gr);
            GUI.Label(new Rect(intest.xMax - 220, intest.y, 80, 24), "GOL", gr);
            GUI.Label(new Rect(intest.xMax - 90, intest.y, 60, 24), "PUNTI", gr);
            for (int k = 0; k < n; k++)
            {
                int i = ordine[k];
                var r = GUILayoutUtility.GetRect(10f, 38f, GUILayout.ExpandWidth(true));
                Pieno(r, k % 2 == 0 ? BluRiga : Blu);
                if (k == 0 && s_punti[i] > 0) Pieno(new Rect(r.x, r.y, 5, r.height), Giallo);
                GUI.Label(new Rect(r.x + 12, r.y, 40, r.height), (k + 1).ToString(), m_testo);
                GUI.Label(new Rect(r.x + 44, r.y, 300, r.height), $"<b>{Nome(i)}</b>", m_testo);
                GUI.Label(new Rect(r.xMax - 300, r.y, 60, r.height), s_giocate[i].ToString(), m_testo);
                GUI.Label(new Rect(r.xMax - 220, r.y, 80, r.height), $"{s_gf[i]}:{s_gs[i]}", m_testo);
                GUI.Label(new Rect(r.xMax - 90, r.y, 60, r.height), $"<b>{s_punti[i]}</b>", m_testo);
            }
        }

        void MieSchedineLista()
        {
            bool sportello = m_banco == Banco.Cassa || m_banco == Banco.Totem;
            GUILayout.BeginHorizontal();
            GUILayout.Label("LE MIE SCHEDINE", m_titolo, GUILayout.Height(32));
            GUILayout.FlexibleSpace();
            GUILayout.Label(sportello ? "le vincenti si riscuotono qui" : "<color=#ff8a80>le vincenti si riscuotono alla cassa o al totem</color>", m_piccolo, GUILayout.Height(32));
            GUILayout.EndHorizontal();
            if (s_schedine.Count == 0) { GUILayout.Label("Non hai ancora giocato. Scegli le quote nel palinsesto!", m_testo); return; }
            float prog = Progresso(FaseOra(out float t) == Fase.Scommesse ? 0f : t);
            m_scorri = GUILayout.BeginScrollView(m_scorri);
            for (int i = 0; i < s_schedine.Count; i++)
            {
                var s = s_schedine[i];
                var r = GUILayoutUtility.GetRect(10f, 58f, GUILayout.ExpandWidth(true));
                if (i < m_righeSchedine.Length) { if (Event.current.type == EventType.Layout) r = m_righeSchedine[i]; else m_righeSchedine[i] = r; }   // vedi Palinsesto
                Pieno(r, i % 2 == 0 ? BluRiga : Blu);
                string stato; Color col;
                switch (s.stato)
                {
                    case 1: stato = "VINCENTE"; col = Verde; break;
                    case 2: stato = "PERDENTE"; col = Rosso; break;
                    case 3: stato = "RISCOSSA"; col = Grigio; break;
                    default: stato = s.giornata == s_giornata && FaseOra(out _) == Fase.Scommesse ? "IN ATTESA" : "IN GIOCO"; col = Giallo; break;
                }
                Pieno(new Rect(r.x, r.y, 5, r.height), col);
                GUI.Label(new Rect(r.x + 14, r.y + 4, 260, 24), $"<b>{s.codice}</b>  <color=#a9abb3>giornata {s.giornata}</color>", m_testo);
                string tipo = s.giocate.Count == 1 ? "singola" : $"multipla da {s.giocate.Count}";
                GUI.Label(new Rect(r.x + 14, r.y + 28, 420, 24), $"<color=#a9abb3>{tipo} · € {s.importo} × {s.quota:0.00} = </color><b>€ {s.vincita:N0}</b>", m_testo);
                GUI.Label(new Rect(r.xMax - 330, r.y, 130, r.height), $"<b>{stato}</b>", Etichetta(17, col, true, TextAnchor.MiddleCenter));
                if (s.stato == 1 && sportello)
                {
                    GUILayout.BeginArea(new Rect(r.xMax - 190, r.y + 9, 180, 42));
                    if (PadMenu.Pulsante($"RISCUOTI € {s.vincita:N0}", m_quotaSel, GUILayout.Height(38))) Riscuoti(s);
                    GUILayout.EndArea();
                }
                else if (s.stato == 0 && s.giornata == s_giornata)
                {
                    int ok = 0;
                    foreach (var g in s.giocate) if (StatoGiocata(g, prog) > 0) ok++;
                    GUI.Label(new Rect(r.xMax - 190, r.y, 180, r.height), $"<color=#a9abb3>{ok} su {s.giocate.Count} ok</color>", Etichetta(15, Color.white, false, TextAnchor.MiddleCenter));
                }
                GUILayout.Space(3);
            }
            GUILayout.EndScrollView();
        }

        // ---- la schedina di carta: giocate, quota totale, importo, vincita, GIOCA
        void SchedinaDiCarta(Rect r, Fase fase, float t)
        {
            Pieno(new Rect(r.x + 5, r.y + 5, r.width, r.height), new Color(0f, 0f, 0f, 0.35f));
            Pieno(r, Carta);
            var testa = new Rect(r.x, r.y, r.width, 44);
            Pieno(testa, Giallo);
            string tipo = m_bozza.Count <= 1 ? "SINGOLA" : $"MULTIPLA ×{m_bozza.Count}";
            GUI.Label(new Rect(testa.x + 14, testa.y, 200, 44), "<i>schedina</i>", Etichetta(26, Color.white, true));
            GUI.Label(new Rect(testa.xMax - 160, testa.y, 146, 44), tipo, Etichetta(15, Color.white, true, TextAnchor.MiddleRight));

            GUILayout.BeginArea(new Rect(r.x + 12, testa.yMax + 8, r.width - 24, r.height - testa.height - 16));
            int togli = -1;
            if (m_bozza.Count == 0)
            {
                GUILayout.Space(30);
                GUILayout.Label(fase == Fase.Scommesse ? "La schedina è vuota.\n\nScegli una o più quote\nnel palinsesto a sinistra." : "Scommesse chiuse.\n\nSi riapre alla prossima giornata.",
                    Etichetta(16, new Color32(110, 110, 120, 255), false, TextAnchor.MiddleCenter));
            }
            for (int i = 0; i < m_bozza.Count; i++)
            {
                var g = m_bozza[i];
                var p = s_partite[g.partita];
                GUILayout.BeginHorizontal();
                GUILayout.BeginVertical();
                GUILayout.Label($"{Nome(p.casa)} - {Nome(p.ospite)}", m_carta, GUILayout.Height(20));
                GUILayout.Label($"<b>{EsitiLunghi[g.esito]}</b>", m_carta, GUILayout.Height(20));
                GUILayout.EndVertical();
                GUILayout.FlexibleSpace();
                GUILayout.Label($"<b>{g.quota:0.00}</b>", Etichetta(18, Inchiostro, true, TextAnchor.MiddleRight), GUILayout.Width(52), GUILayout.Height(40));
                if (PadMenu.Pulsante("togli", m_bottone, GUILayout.Width(52), GUILayout.Height(30))) togli = i;
                GUILayout.EndHorizontal();
                var linea = GUILayoutUtility.GetRect(10f, 1f, GUILayout.ExpandWidth(true));
                for (float x = linea.x; x < linea.xMax; x += 8f) Pieno(new Rect(x, linea.y, 4f, 1f), new Color32(160, 160, 170, 255));
                GUILayout.Space(2);
            }
            if (togli >= 0) m_bozza.RemoveAt(togli);
            GUILayout.FlexibleSpace();

            float quota = QuotaTotale();
            int importo = Importi[m_importo];
            GUILayout.BeginHorizontal();
            GUILayout.Label("Quota totale", m_carta);
            GUILayout.FlexibleSpace();
            GUILayout.Label($"<b>{(m_bozza.Count > 0 ? quota.ToString("0.00") : "-")}</b>", Etichetta(18, Inchiostro, true, TextAnchor.MiddleRight));
            GUILayout.EndHorizontal();
            GUILayout.BeginHorizontal();
            GUILayout.Label("Importo", m_carta, GUILayout.Height(34));
            GUILayout.FlexibleSpace();
            if (PadMenu.Pulsante("−", m_bottone, GUILayout.Width(38), GUILayout.Height(34))) m_importo = Mathf.Max(0, m_importo - 1);
            GUILayout.Label($"<b>€ {importo}</b>", Etichetta(20, Inchiostro, true, TextAnchor.MiddleCenter), GUILayout.Width(80), GUILayout.Height(34));
            if (PadMenu.Pulsante("+", m_bottone, GUILayout.Width(38), GUILayout.Height(34))) m_importo = Mathf.Min(Importi.Length - 1, m_importo + 1);
            GUILayout.EndHorizontal();
            GUILayout.Space(4);
            GUILayout.BeginHorizontal();
            GUILayout.Label("Vincita potenziale", m_cartaForte, GUILayout.Height(36));
            GUILayout.FlexibleSpace();
            GUILayout.Label(m_bozza.Count > 0 ? $"€ {Vincita(importo, quota):N0}" : "-", Etichetta(30, new Color32(20, 130, 60, 255), false, TextAnchor.MiddleRight, m_font), GUILayout.Height(36));
            GUILayout.EndHorizontal();
            GUILayout.Space(6);
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            GUI.enabled = fase == Fase.Scommesse && m_bozza.Count > 0 && save != null && save.money >= importo;
            string gioca = fase != Fase.Scommesse ? "CHIUSO" : save != null && save.money < importo ? "CREDITO INSUFFICIENTE" : $"GIOCA € {importo}";
            if (PadMenu.Pulsante(gioca, m_gioca, GUILayout.Height(58))) Gioca();
            GUI.enabled = true;
            if (m_bozza.Count > 0 && PadMenu.Pulsante("svuota la schedina", m_bottone, GUILayout.Height(28))) m_bozza.Clear();
            GUILayout.EndArea();
        }

        // ---- lo scontrino che esce dalla stampante
        void Scontrino(float VW)
        {
            float t = Time.unscaledTime - m_stampa;
            var s = m_stampata;
            float h = 250f + s.giocate.Count * 40f;
            float esce = Mathf.Clamp01(t / 1.1f);
            esce = 1f - (1f - esce) * (1f - esce);
            float alfa = Mathf.Clamp01((3.4f - t) / 0.4f);
            GUI.color = new Color(1f, 1f, 1f, alfa);
            Pieno(new Rect(0, 0, VW, 720f), new Color(0f, 0f, 0f, 0.45f));
            var fessura = new Rect(VW * 0.5f - 175f, 90f, 350f, 16f);
            Pieno(fessura, new Color32(30, 30, 36, 255));
            float y = fessura.yMax - h + h * esce;
            GUI.BeginClip(new Rect(fessura.x + 25f, fessura.yMax - 2f, 300f, 720f));
            var foglio = new Rect(0f, y - fessura.yMax, 300f, h);
            Pieno(foglio, Carta);
            for (float x = 0; x < 300f; x += 12f) Pieno(new Rect(x, foglio.yMax, 6f, 5f), Carta);   // bordo strappato
            float ry = foglio.y + 12f;
            var centro = Etichetta(14, Inchiostro, true, TextAnchor.MiddleCenter);
            GUI.Label(new Rect(0, ry, 300f, 34f), "SalentoBet", Etichetta(30, Inchiostro, false, TextAnchor.MiddleCenter, m_font)); ry += 34f;
            GUI.Label(new Rect(0, ry, 300f, 18f), "CALCIO VIRTUALE · GIORNATA " + s.giornata, centro); ry += 20f;
            GUI.Label(new Rect(0, ry, 300f, 18f), "scontrino " + s.codice, Etichetta(13, Inchiostro, false, TextAnchor.MiddleCenter)); ry += 26f;
            foreach (var g in s.giocate)
            {
                var p = s_partite[g.partita];
                GUI.Label(new Rect(16f, ry, 268f, 18f), $"{Nome(p.casa)} - {Nome(p.ospite)}", Etichetta(13, Inchiostro)); ry += 18f;
                GUI.Label(new Rect(16f, ry, 200f, 18f), "esito " + Esiti[g.esito], Etichetta(13, Inchiostro, true));
                GUI.Label(new Rect(16f, ry, 268f, 18f), g.quota.ToString("0.00"), Etichetta(13, Inchiostro, true, TextAnchor.MiddleRight)); ry += 22f;
            }
            ry += 6f;
            GUI.Label(new Rect(16f, ry, 268f, 18f), $"importo € {s.importo}   quota {s.quota:0.00}", Etichetta(13, Inchiostro)); ry += 22f;
            GUI.Label(new Rect(16f, ry, 268f, 30f), $"VINCITA POTENZIALE € {s.vincita:N0}", Etichetta(16, Inchiostro, true)); ry += 38f;
            int seme = s.codice.GetHashCode();
            for (int i = 0; i < 46; i++)   // codice a barre
            {
                int b = (seme >> (i % 28)) & 3;
                if (b != 0) Pieno(new Rect(30f + i * 5.2f, ry, b, 36f), Inchiostro);
            }
            ry += 40f;
            GUI.Label(new Rect(0, ry, 300f, 18f), "Gioca responsabile. Vietato ai minori.", Etichetta(12, Inchiostro, false, TextAnchor.MiddleCenter));
            GUI.EndClip();
            if (t > 1.2f) GUI.Label(new Rect(0, 600f, VW, 40f), "Buona fortuna! Lo scontrino è in «Le mie schedine».", Etichetta(22, Giallo, false, TextAnchor.MiddleCenter, m_font));
            GUI.color = Color.white;
        }

        // ---- la diretta a tutto schermo: il televisore della sala, ingrandito, con la grafica da TV sopra
        void Diretta(float VW)
        {
            var fase = FaseOra(out float t);
            float prog = Progresso(t);
            Pieno(new Rect(0, 0, VW, 720f), Color.black);
            var tv = SalaSlotInterno.TvCalcio;
            float w = Mathf.Min(VW, 720f * 16f / 9f);
            var schermo = new Rect((VW - w) * 0.5f, (720f - w * 9f / 16f) * 0.5f, w, w * 9f / 16f);
            // mentre si gioca la schedina, o finché il filmato non parte: fondo neutro (non il campetto a quadretti della TV)
            if (fase == Fase.Scommesse || !(tv is RenderTexture)) Neutro(schermo);
            else if (tv != null)
            {
                if (SalaSlotInterno.TvSpecchio) GUI.DrawTextureWithTexCoords(schermo, tv, new Rect(1f, 0f, -1f, 1f));
                else GUI.DrawTexture(schermo, tv, ScaleMode.StretchToFill);
            }

            var p = s_partite[s_evidenza];
            int c = Gol(p.tempiC, prog), o = Gol(p.tempiO, prog);
            int minuto = Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90);
            Tabellone(schermo, p, c, o, fase == Fase.Scommesse ? Orologio(TempoGioco - t) : fase == Fase.Diretta ? minuto + "'" : "FIN");
            Marchio(schermo, fase, t);
            if (fase == Fase.Scommesse) Presentazione(schermo, p, t);
            else if (fase == Fase.Diretta && prog >= 0.5f && prog < 0.57f) Sottopancia(schermo, "FINE PRIMO TEMPO", p, c, o);
            else if (fase == Fase.Risultati) Finale(schermo, p);

            // gli altri campi che scorrono in basso
            var striscia = new Rect(schermo.x, schermo.yMax - 92, schermo.width, 34);
            Pieno(striscia, BetScuro);
            Pieno(new Rect(striscia.x, striscia.y, 150, striscia.height), BetRosso);
            GUI.Label(new Rect(striscia.x, striscia.y, 150, striscia.height), "<i>altri campi</i>", Etichetta(16, Color.white, true, TextAnchor.MiddleCenter));
            GUI.BeginClip(new Rect(striscia.x + 150, striscia.y, striscia.width - 150, striscia.height));
            var sb = new System.Text.StringBuilder();
            for (int i = 0; i < NumPartite; i++)
            {
                if (i == s_evidenza) continue;
                var q = s_partite[i];
                sb.Append(Sigla(q.casa)).Append(' ').Append(Gol(q.tempiC, prog)).Append('-').Append(Gol(q.tempiO, prog)).Append(' ').Append(Sigla(q.ospite)).Append("      ");
            }
            string giro = sb.ToString();
            float lungo = giro.Length * 10.5f;
            float x0 = -Mathf.Repeat(Time.unscaledTime * 70f, lungo);
            var tick = Etichetta(18, Color.white, true);
            GUI.Label(new Rect(x0, 0, lungo, striscia.height), giro, tick);
            GUI.Label(new Rect(x0 + lungo, 0, lungo, striscia.height), giro, tick);
            GUI.EndClip();

            // la propria schedina, a destra
            float sy = schermo.y + 120;
            foreach (var s in s_schedine)
            {
                if (s.giornata != s_giornata || sy > schermo.yMax - 200) continue;
                float h = 34f + s.giocate.Count * 24f;
                var box = new Rect(schermo.xMax - 290, sy, 260, h);
                Pieno(box, Color.white);
                Pieno(new Rect(box.x, box.y, box.width, 26), BetRosso);
                GUI.Label(new Rect(box.x + 8, box.y, 160, 26), "<i>la tua schedina</i>", Etichetta(13, Color.white, true));
                GUI.Label(new Rect(box.xMax - 100, box.y, 92, 26), $"€ {s.vincita:N0}", Etichetta(14, Color.white, true, TextAnchor.MiddleRight));
                float gy = box.y + 30;
                foreach (var g in s.giocate)
                {
                    var q = s_partite[g.partita];
                    int st = fase == Fase.Scommesse ? 0 : StatoGiocata(g, prog);
                    Color pallino = st == 1 ? Verde : st == 2 ? new Color32(150, 210, 120, 255) : st == -1 ? Rosso : new Color32(200, 160, 40, 255);
                    Pieno(new Rect(box.x + 8, gy + 6, 10, 10), pallino);
                    GUI.Label(new Rect(box.x + 24, gy, 170, 22), $"{Sigla(q.casa)}-{Sigla(q.ospite)}  {Gol(q.tempiC, prog)}-{Gol(q.tempiO, prog)}", Etichetta(13, Inchiostro));
                    GUI.Label(new Rect(box.xMax - 70, gy, 62, 22), Esiti[g.esito], Etichetta(13, Inchiostro, true, TextAnchor.MiddleRight));
                    gy += 24f;
                }
                sy += h + 8f;
            }

            // GOOOL!
            float dg = Time.unscaledTime - m_golQuando;
            if (dg < 3.4f) FasciaGol(schermo, p, c, o, dg);

            // comandi in basso
            PadMenu.Inizio("salabet_diretta");
            GUILayout.BeginArea(new Rect(schermo.x + 20, schermo.yMax - 52, schermo.width - 40, 44));
            GUILayout.BeginHorizontal();
            if (PadMenu.Pulsante("◀ partita", m_bottone, GUILayout.Width(120), GUILayout.Height(38))) CambiaPartita(-1);
            if (PadMenu.Pulsante("partita ▶", m_bottone, GUILayout.Width(120), GUILayout.Height(38))) CambiaPartita(1);
            GUILayout.FlexibleSpace();
            if (PadMenu.Pulsante("TERMINALE", m_bottone, GUILayout.Width(140), GUILayout.Height(38))) m_schermo = Schermo.Terminale;
            if (PadMenu.Pulsante($"CHIUDI [{Comandi.Nome(KeyCode.Escape)}]", m_bottone, GUILayout.Width(150), GUILayout.Height(38))) m_schermo = Schermo.Chiuso;
            GUILayout.EndHorizontal();
            GUILayout.EndArea();
            PadMenu.Fine();
        }

        // ---- la grafica della diretta, nello stile del logo SalentoBet: rosso pieno, bianco e grigio antracite, piatta

        static readonly Color BetRosso = new Color32(215, 38, 46, 255), BetScuro = new Color32(26, 27, 32, 236),
            BetRiga = new Color32(44, 46, 54, 240), BetGrigio = new Color32(150, 152, 160, 255);

        static Color MagliaDi(int i) => i >= 0 && i < Maglia.Length ? (Color)Maglia[i] : Grigio;
        static Color BordoDi(int i) => i >= 0 && i < Bordo.Length ? (Color)Bordo[i] : Color.white;

        /// <summary>Lo stemmino della squadra: la maglia con la riga del bordo.</summary>
        static void Colori(Rect r, int squadra)
        {
            Pieno(r, MagliaDi(squadra));
            Pieno(new Rect(r.x, r.y + r.height * 0.4f, r.width, r.height * 0.2f), BordoDi(squadra));
        }

        /// <summary>Il fondo neutro prima del fischio: grigio scuro con una luce morbida al centro e il filo rosso in basso.</summary>
        static void Neutro(Rect r)
        {
            Pieno(r, new Color32(34, 35, 41, 255));
            for (int i = 1; i <= 6; i++)
            {
                float k = i / 6f;
                Pieno(new Rect(r.x + r.width * k * 0.35f, r.y + r.height * k * 0.3f, r.width * (1f - k * 0.7f), r.height * (1f - k * 0.6f)), new Color(1f, 1f, 1f, 0.018f));
            }
            Pieno(new Rect(r.x, r.yMax - 6, r.width, 6), BetRosso);
        }

        static void Ombra(Rect r) => Pieno(new Rect(r.x + 5, r.y + 5, r.width, r.height), new Color(0f, 0f, 0f, 0.35f));

        /// <summary>In alto a sinistra: campionato e giornata, poi sigle coi colori, punteggio e minuto.</summary>
        void Tabellone(Rect schermo, Partita p, int c, int o, string orologio)
        {
            var bar = new Rect(schermo.x + 28, schermo.y + 26, 432, 46);
            Ombra(new Rect(bar.x, bar.y, bar.width, bar.height + 22));
            Pieno(bar, Color.white);
            Colori(new Rect(bar.x, bar.y, 10, bar.height), p.casa);
            var sig = Etichetta(28, Inchiostro, false, TextAnchor.MiddleCenter, m_font);
            GUI.Label(new Rect(bar.x + 12, bar.y, 100, bar.height), Sigla(p.casa), sig);
            Pieno(new Rect(bar.x + 114, bar.y, 104, bar.height), BetRosso);
            GUI.Label(new Rect(bar.x + 114, bar.y, 104, bar.height), $"{c}  -  {o}", Etichetta(32, Color.white, false, TextAnchor.MiddleCenter, m_font));
            GUI.Label(new Rect(bar.x + 220, bar.y, 100, bar.height), Sigla(p.ospite), sig);
            Colori(new Rect(bar.x + 322, bar.y, 10, bar.height), p.ospite);
            Pieno(new Rect(bar.xMax - 100, bar.y, 100, bar.height), BetScuro);
            GUI.Label(new Rect(bar.xMax - 100, bar.y, 100, bar.height), orologio, Etichetta(28, Color.white, false, TextAnchor.MiddleCenter, m_font));
            var sotto = new Rect(bar.x, bar.yMax, bar.width, 22);
            Pieno(sotto, BetScuro);
            GUI.Label(new Rect(sotto.x + 10, sotto.y, sotto.width - 20, sotto.height),
                $"<i>salento league</i>  ·  giornata {s_giornata}  ·  evento {s_giornata:000}{s_evidenza + 1}", Etichetta(12, Color.white, true));
        }

        /// <summary>In alto a destra: il logo SalentoBet (quello di Nano Banana se c'è, se no la targa rossa) e LIVE.</summary>
        void Marchio(Rect schermo, Fase fase, float t)
        {
            Rect targa;
            if (m_logoBet != null)
            {
                float h = 56f, w = h * m_logoBet.width / Mathf.Max(1f, m_logoBet.height);
                targa = new Rect(schermo.xMax - 28 - w, schermo.y + 22, w, h);
                GUI.DrawTexture(targa, m_logoBet, ScaleMode.ScaleToFit);
            }
            else
            {
                targa = new Rect(schermo.xMax - 28 - 230, schermo.y + 22, 230, 52);
                Pieno(targa, BetRosso);
                GUI.Label(targa, "<i>salento<b>bet</b></i>", Etichetta(30, Color.white, true, TextAnchor.MiddleCenter));
            }
            var live = new Rect(targa.xMax - 92, targa.yMax + 6, 92, 24);
            Pieno(live, fase == Fase.Diretta ? Color.white : BetScuro);
            if (fase == Fase.Diretta && Mathf.Repeat(Time.unscaledTime, 1f) < 0.6f) Pieno(new Rect(live.x + 10, live.y + 7, 10, 10), BetRosso);
            GUI.Label(new Rect(live.x + 22, live.y, live.width - 26, live.height),
                fase == Fase.Diretta ? "LIVE" : fase == Fase.Scommesse ? Orologio(TempoGioco - t) : "FINE",
                Etichetta(14, fase == Fase.Diretta ? BetRosso : Color.white, true, TextAnchor.MiddleCenter));
        }

        /// <summary>Prima del fischio: la scheda della partita con le squadre e le quote, e il conto alla rovescia.</summary>
        void Presentazione(Rect schermo, Partita p, float t)
        {
            var card = new Rect(schermo.center.x - 400, schermo.center.y - 150, 800, 280);
            Ombra(card);
            Pieno(card, BetScuro);
            var testa = new Rect(card.x, card.y, card.width, 42);
            Pieno(testa, BetRosso);
            GUI.Label(new Rect(testa.x + 18, testa.y, 420, testa.height), $"<i>prossimo evento</i>  ·  giornata {s_giornata}", Etichetta(19, Color.white, true));
            Pieno(new Rect(testa.xMax - 190, testa.y + 7, 176, testa.height - 14), Color.white);
            GUI.Label(new Rect(testa.xMax - 190, testa.y + 7, 176, testa.height - 14), $"si gioca tra {Orologio(TempoGioco - t)}", Etichetta(15, BetRosso, true, TextAnchor.MiddleCenter));
            // le due squadre
            float y = card.y + 60;
            Colori(new Rect(card.x + 24, y, 14, 62), p.casa);
            GUI.Label(new Rect(card.x + 50, y, 300, 40), Nome(p.casa).ToUpper(), Etichetta(34, Color.white, false, TextAnchor.MiddleLeft, m_font));
            GUI.Label(new Rect(card.x + 50, y + 38, 300, 24), "in casa", Etichetta(13, BetGrigio));
            GUI.Label(new Rect(card.center.x - 50, y, 100, 62), "<i>vs</i>", Etichetta(34, BetRosso, true, TextAnchor.MiddleCenter));
            Colori(new Rect(card.xMax - 38, y, 14, 62), p.ospite);
            GUI.Label(new Rect(card.xMax - 350, y, 300, 40), Nome(p.ospite).ToUpper(), Etichetta(34, Color.white, false, TextAnchor.MiddleRight, m_font));
            GUI.Label(new Rect(card.xMax - 350, y + 38, 300, 24), "fuori casa", Etichetta(13, BetGrigio, false, TextAnchor.MiddleRight));
            // le quote: bianche, col numero rosso
            float qw = (card.width - 48 - 4 * 10) / 5f, qy = card.y + 150;
            for (int i = 0; i < 5; i++)
            {
                var box = new Rect(card.x + 24 + i * (qw + 10), qy, qw, 74);
                Pieno(box, Color.white);
                Pieno(new Rect(box.x, box.y, box.width, 22), BetRiga);
                GUI.Label(new Rect(box.x, box.y, box.width, 22), Esiti[i], Etichetta(13, Color.white, true, TextAnchor.MiddleCenter));
                GUI.Label(new Rect(box.x, box.y + 22, box.width, 52), p.q[i].ToString("0.00"), Etichetta(32, BetRosso, false, TextAnchor.MiddleCenter, m_font));
            }
            GUI.Label(new Rect(card.x, card.yMax - 34, card.width, 30), "Gioca responsabile  ·  vietato ai minori di 18 anni", Etichetta(12, BetGrigio, false, TextAnchor.MiddleCenter));
        }

        /// <summary>Il sottopancia: una scritta con il punteggio, in basso a sinistra sopra gli altri campi.</summary>
        void Sottopancia(Rect schermo, string titolo, Partita p, int c, int o)
        {
            var r = new Rect(schermo.x + 28, schermo.yMax - 150, 470, 44);
            Ombra(r);
            Pieno(r, Color.white);
            Pieno(new Rect(r.x, r.y, 210, r.height), BetRosso);
            GUI.Label(new Rect(r.x, r.y, 210, r.height), titolo, Etichetta(17, Color.white, true, TextAnchor.MiddleCenter));
            GUI.Label(new Rect(r.x + 222, r.y, 240, r.height), $"{Sigla(p.casa)}  {c} - {o}  {Sigla(p.ospite)}", Etichetta(26, Inchiostro, false, TextAnchor.MiddleLeft, m_font));
        }

        /// <summary>Dopo il fischio finale: il risultato e gli altri campi della giornata.</summary>
        void Finale(Rect schermo, Partita p)
        {
            var card = new Rect(schermo.center.x - 310, schermo.center.y - 150, 620, 104 + (NumPartite - 1) * 28);
            Ombra(card);
            Pieno(card, BetScuro);
            Pieno(new Rect(card.x, card.y, card.width, 38), BetRosso);
            GUI.Label(new Rect(card.x, card.y, card.width, 38), "<i>risultato finale</i>", Etichetta(20, Color.white, true, TextAnchor.MiddleCenter));
            float y = card.y + 46;
            Pieno(new Rect(card.x + 16, y, card.width - 32, 48), Color.white);
            Colori(new Rect(card.x + 16, y, 10, 48), p.casa);
            GUI.Label(new Rect(card.x + 36, y, 210, 48), Nome(p.casa).ToUpper(), Etichetta(24, Inchiostro, false, TextAnchor.MiddleLeft, m_font));
            Pieno(new Rect(card.center.x - 60, y, 120, 48), BetRosso);
            GUI.Label(new Rect(card.center.x - 60, y, 120, 48), $"{Gol(p.tempiC, 1f)} - {Gol(p.tempiO, 1f)}", Etichetta(34, Color.white, false, TextAnchor.MiddleCenter, m_font));
            GUI.Label(new Rect(card.xMax - 246, y, 210, 48), Nome(p.ospite).ToUpper(), Etichetta(24, Inchiostro, false, TextAnchor.MiddleRight, m_font));
            Colori(new Rect(card.xMax - 26, y, 10, 48), p.ospite);
            y += 56;
            for (int i = 0; i < NumPartite; i++)
            {
                if (i == s_evidenza) continue;
                var q = s_partite[i];
                Pieno(new Rect(card.x + 16, y + 2, card.width - 32, 24), BetRiga);
                GUI.Label(new Rect(card.x + 28, y, 240, 28), $"{Nome(q.casa)} - {Nome(q.ospite)}", Etichetta(15, Color.white, true));
                GUI.Label(new Rect(card.xMax - 128, y, 100, 28), $"{Gol(q.tempiC, 1f)} - {Gol(q.tempiO, 1f)}", Etichetta(17, Color.white, true, TextAnchor.MiddleRight));
                y += 28;
            }
        }

        /// <summary>Il gol: una fascia rossa che entra da sinistra coi colori di chi ha segnato, il minuto e il punteggio nuovo.</summary>
        void FasciaGol(Rect schermo, Partita p, int c, int o, float dg)
        {
            const float W = 640f, H = 100f;
            float dentro = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(dg / 0.25f)) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((dg - 3.05f) / 0.3f)));
            var r = new Rect(schermo.x - W + dentro * (W + 28), schermo.yMax - 214, W, H);
            Ombra(r);
            Pieno(r, BetRosso);
            Colori(new Rect(r.x, r.y, 14, r.height), m_golSquadra);
            float k = 1f + 0.18f * Mathf.Max(0f, 1f - (dg - 0.25f) * 4f);
            GUI.Label(new Rect(r.x + 32, r.y - 6, 240, 72), "<i>GOL!</i>", Etichetta(Mathf.RoundToInt(64 * k), Color.white, true, TextAnchor.MiddleLeft));
            GUI.Label(new Rect(r.x + 34, r.y + 60, 330, 34), $"{m_golChi.ToUpper()}  ·  {m_golMinuto}'", Etichetta(17, Color.white, true));
            Pieno(new Rect(r.xMax - 214, r.y + 18, 196, 64), Color.white);
            GUI.Label(new Rect(r.xMax - 214, r.y + 18, 196, 64), $"{Sigla(p.casa)} {c}-{o} {Sigla(p.ospite)}", Etichetta(28, Inchiostro, false, TextAnchor.MiddleCenter, m_font));
        }

        void CambiaPartita(int verso)
        {
            s_evidenza = (s_evidenza + verso + NumPartite) % NumPartite;
            m_golQuando = -99f;
        }

        /// <summary>Un rettangolo di questa interfaccia (a 720 righe) cerca posto fra i pezzi della HUD, che è in pixel.</summary>
        static bool Posa(Hud.Posto chi, ref Rect r, int verso, float k)
        {
            var v = new Rect(r.x * k, r.y * k, r.width * k, r.height * k);
            if (!Hud.Posa(chi, ref v, verso)) return false;
            r.y = v.y / k;
            return true;
        }

        // ---- fuori dal terminale: il riquadretto della diretta (se hai giocato) e il conto alla rovescia in sala
        void Riquadretto(float VW, float k)
        {
            Guida(VW, k);
            var fase = FaseOra(out float t);
            int mie = MieSchedine();
            bool dentro = SalaSlotInterno.Dentro;
            if (!(dentro || (fase == Fase.Diretta && mie > 0))) return;
            float prog = Progresso(t);
            int righe = 0;
            if (fase != Fase.Scommesse) for (int i = 0; i < NumPartite; i++) if (mie > 0 ? InSchedina(i) : i == s_evidenza) righe++;
            var r = new Rect(VW - 300f, 170f, 280f, 36f + 26f * righe);       // sotto i soldi e le stelle
            if (!Posa(Hud.Posto.Partite, ref r, 1, k)) return;
            r.height = 36f;
            Pieno(r, Notte);
            Pieno(new Rect(r.x, r.y, 4, r.height), Giallo);
            if (fase == Fase.Scommesse)
            {
                GUI.Label(new Rect(r.x + 12, r.y, 180, r.height), $"Virtualini · giornata {s_giornata}", m_testo);
                GUI.Label(new Rect(r.xMax - 80, r.y, 70, r.height), Orologio(TempoGioco - t), Etichetta(22, Giallo, false, TextAnchor.MiddleRight, m_font));
                return;
            }
            if (fase == Fase.Diretta && Mathf.Repeat(Time.unscaledTime, 1f) < 0.6f) Pieno(new Rect(r.x + 12, r.y + 13, 10, 10), Rosso);
            GUI.Label(new Rect(r.x + 28, r.y, 180, r.height), fase == Fase.Diretta ? "IN DIRETTA" : "RISULTATI", Etichetta(15, Color.white, true));
            GUI.Label(new Rect(r.xMax - 80, r.y, 70, r.height), fase == Fase.Diretta ? Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90) + "'" : "FIN", Etichetta(22, Giallo, false, TextAnchor.MiddleRight, m_font));
            float y = r.yMax;
            for (int i = 0; i < NumPartite; i++)
            {
                if (mie > 0 ? !InSchedina(i) : i != s_evidenza) continue;
                var p = s_partite[i];
                var riga = new Rect(r.x, y, r.width, 26f);
                Pieno(riga, new Color32(30, 31, 37, 235));
                GUI.Label(new Rect(riga.x + 12, riga.y, 200, riga.height), $"{Sigla(p.casa)} - {Sigla(p.ospite)}", Etichetta(15, Color.white, true));
                GUI.Label(new Rect(riga.xMax - 80, riga.y, 70, riga.height), $"{Gol(p.tempiC, prog)} - {Gol(p.tempiO, prog)}", Etichetta(16, Color.white, true, TextAnchor.MiddleRight));
                y += 26f;
            }
        }

        /// <summary>La freccia che dice dove andare: al televisore dei risultati, poi alla cassa se si è vinto;
        /// fuori, verso la sala. Sopra il punto se si vede, sul bordo dello schermo se è dietro o di lato.</summary>
        void Guida(float VW, float k)
        {
            bool vedere = DaVedere(), ritira = DaRiscuotere() > 0;
            if (!vedere && !ritira) return;
            Vector3? meta;
            string cosa;
            if (SalaSlotInterno.Dentro)
            {
                meta = vedere ? SalaSlotInterno.TvRisultati : SalaSlotInterno.Cassa;
                cosa = vedere ? (RisultatiInTv(out _, out _) ? "GUARDA I RISULTATI" : "RISULTATI TRA POCO") : "RITIRA LA VINCITA";
            }
            else
            {
                meta = SalaSlotInterno.Ingresso;
                cosa = vedere ? "RISULTATI IN SALA" : "RITIRA LA VINCITA";
            }
            var cam = Camera.main;
            var ped = Ped.Instance;
            if (!meta.HasValue || cam == null || ped == null || ped.IsInPlane) return;
            int metri = Mathf.RoundToInt(Vector3.Distance(ped.transform.position, meta.Value));
            string testo = metri > 8 ? $"{cosa}  ·  {metri} m" : cosa;
            Vector3 sp = cam.WorldToScreenPoint(meta.Value);
            var px = new Vector2(sp.x / k, 720f - sp.y / k);
            float salta = 6f * Mathf.Sin(Time.unscaledTime * 6f);
            var etichetta = Etichetta(15, Color.white, true, TextAnchor.MiddleCenter);
            float larga = 22f + testo.Length * 8.6f;
            const float bordo = 70f;
            bool davanti = sp.z > 0f && px.x > bordo && px.x < VW - bordo && px.y > bordo && px.y < 720f - bordo;
            if (davanti)
            {
                bool sotto = SalaSlotInterno.Dentro && vedere;   // il televisore: etichetta sotto lo schermo, freccia in su
                var freccia = new Rect(px.x - 20f, sotto ? px.y + 2f + salta : px.y - 40f + salta, 40f, 34f);
                var box = new Rect(px.x - larga * 0.5f, sotto ? freccia.yMax - 4f : freccia.y - 26f, larga, 30f);
                var tutto = new Rect(box.x, Mathf.Min(box.y, freccia.y), larga, 60f);
                float y0 = tutto.y;
                if (!Posa(Hud.Posto.Guida, ref tutto, px.y > 360f ? -1 : 1, k)) return;
                box.y += tutto.y - y0; freccia.y += tutto.y - y0;
                Pieno(box, Giallo);
                GUI.Label(box, testo, etichetta);
                GUI.Label(freccia, sotto ? "▲" : "▼", Etichetta(28, Giallo, true, TextAnchor.MiddleCenter));
                return;
            }
            // dietro o di lato: freccia sul bordo dello schermo, girata verso il punto
            var centro = new Vector2(VW * 0.5f, 360f);
            Vector2 dir = px - centro;
            if (sp.z < 0f) dir = -dir;
            if (dir.sqrMagnitude < 1f) dir = Vector2.down;
            dir.Normalize();
            float sx = dir.x != 0f ? (VW * 0.5f - bordo) / Mathf.Abs(dir.x) : float.MaxValue;
            float sy = dir.y != 0f ? (360f - bordo) / Mathf.Abs(dir.y) : float.MaxValue;
            // il bordo è pieno di HUD: la freccia rientra verso il centro finché trova posto
            float fuori = Mathf.Min(sx, sy);
            Vector2 punto = centro;
            Rect b = default;
            for (int i = 0; i < 12; i++, fuori *= 0.9f)
            {
                punto = centro + dir * fuori;
                // la scritta sta dietro la freccia, verso il centro, quanto basta per non toccarla
                float dietro = Mathf.Min((larga * 0.5f + 34f) / Mathf.Max(0.01f, Mathf.Abs(dir.x)), 49f / Mathf.Max(0.01f, Mathf.Abs(dir.y)));
                b = new Rect(punto.x - dir.x * dietro - larga * 0.5f, punto.y - dir.y * dietro - 15f, larga, 30f);
                if (b.x < 10f || b.xMax > VW - 10f) { if (i == 11) return; continue; }
                var tutto = Rect.MinMaxRect(Mathf.Min(b.x, punto.x - 30f), Mathf.Min(b.y, punto.y - 30f), Mathf.Max(b.xMax, punto.x + 30f), Mathf.Max(b.yMax, punto.y + 30f));
                if (Posa(Hud.Posto.Guida, ref tutto, 0, k)) break;
                if (i == 11) return;
            }
            var matrice = GUI.matrix;
            float angolo = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg + 90f;   // "▲" guarda in su
            GUIUtility.RotateAroundPivot(angolo, punto);
            GUI.Label(new Rect(punto.x - 24f, punto.y - 24f - salta, 48f, 48f), "▲", Etichetta(40, Giallo, true, TextAnchor.MiddleCenter));
            GUI.matrix = matrice;
            Pieno(b, Giallo);
            GUI.Label(b, testo, etichetta);
        }

        /// <summary>I messaggi non hanno posto sullo schermo: il loro tempo si ferma.</summary>
        void Aspettano()
        {
            for (int i = 0; i < m_avvisi.Count; i++) { var a = m_avvisi[i]; a.fino += Time.unscaledDeltaTime; m_avvisi[i] = a; }
        }

        /// <summary>I messaggi della sala. k: scala verso la HUD quando si gioca, 0 dentro il terminale.</summary>
        void Avvisi(float VW, float k)
        {
            if (m_avvisi.Count == 0) return;
            float y = 520f, largo = 600f;
            if (k > 0f)
            {
                largo = Mathf.Min(largo, Hud.LargoInMezzo / k);
                var posto = new Rect((VW - largo) * 0.5f, 108f, largo, m_avvisi.Count * 44f - 6f);
                if (!Posa(Hud.Posto.Esiti, ref posto, 1, k)) { Aspettano(); return; }
                y = posto.yMax - 38f;
            }
            for (int i = m_avvisi.Count - 1; i >= 0; i--)
            {
                var a = m_avvisi[i];
                var r = new Rect((VW - largo) * 0.5f, y, largo, 38f);
                Pieno(r, new Color(0.09f, 0.1f, 0.12f, 0.92f));
                Pieno(new Rect(r.x, r.y, 6, r.height), a.colore);
                GUI.Label(new Rect(r.x + 16, r.y, r.width - 24, r.height), a.testo, Etichetta(17, Color.white, true, TextAnchor.MiddleCenter));
                y -= 44f;
            }
        }
    }
}
