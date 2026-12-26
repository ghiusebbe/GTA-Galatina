using System;
using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il patrunu, il gioco delle puteche: in quattro attorno a un tavolo d'osteria, con le carte, un rsulu di mieru e una lavagna. Come la
    /// briscola si gioca senza pannelli, coi propri occhi. La primiera più alta fa il patrunu, la seconda il sutta; il patrunu manda ogni
    /// bicchiere a qualcuno e il sutta dice se passa. Chi non beve mai resta all'urmu, chi beve troppo crolla sul tavolo: gli altri si
    /// dividono la posta. Le regole sono in Patrunu.cs, tavoli, compagni e battute in patrunu.json; oggetti e inquadrature in
    /// TavoloPatrunu.Scena.cs; quello che il vino fa a chi gioca, anche dopo essersi alzato, in Core/Sbornia.cs.
    /// </summary>
    [DefaultExecutionOrder(80)]
    public partial class TavoloPatrunu : TavoloCarte
    {
        const int Posti = Patrunu.Posti, Bicchieri = Patrunu.Bicchieri;

        [Serializable] class Risveglio { public string luogo, titolo, sotto; }
        [Serializable]
        class Tavolo
        {
            public string luogo;
            public float x, z, gira;
            public List<string> giocatori = new List<string>();
            public List<Risveglio> risvegli = new List<Risveglio>();
            [NonSerialized] public Transform radice;
        }
        [Serializable]
        class Giocatore
        {
            public string id, nome;
            public int modello;
            public float bravura = 0.6f, sete = 0.5f, regge = 6f, manica;
            [NonSerialized] public float dormeFino;      // ha bevuto troppo: fino ad allora dorme
        }
        [Serializable] class Frase { public string chi, quando, text, it; }
        [Serializable] class Dati { public List<Tavolo> tavoli = new List<Tavolo>(); public List<Giocatore> giocatori = new List<Giocatore>(); public List<Frase> frasi = new List<Frase>(); public List<Umore> umori = new List<Umore>(); }

        const float Arriva = 70f, Lascia = 90f, Raggio = 2.1f, Sonno = 240f;
        // il vino vuole calma (chiesto dall'utente: era troppo veloce): i gesti durano una volta e mezza, e le battute il tempo di leggerle
        protected override float Calma => 1.5f;
        const float ReggeIo = 7f;                  // i bicchieri che regge chi gioca

        Dati m_dati;
        Tavolo m_tavolo;
        // un posto per persona: 0 = chi gioca, poi in senso antiorario (1 a destra, 2 di fronte, 3 a sinistra)
        readonly Giocatore[] m_chi = new Giocatore[Posti];
        readonly Ped[] m_ped = new Ped[Posti];
        readonly PosaCarte[] m_posa = new PosaCarte[Posti];
        protected override PosaCarte Mano(int k) => m_posa[k];
        protected override Quaternion Lato(int k) => Verso(k);
        readonly float[] m_vita = new float[Posti];
        float m_guardaTra, m_fuggitoFino, m_chiacchieraTra;
        string m_presenti;                         // la riga sotto il nome del tavolo

        Patrunu m_gioco;
        bool m_inGioco;                            // coi soldi puntati e la serata in corso
        int m_taglio = 1, m_ultimaPunta, m_scelta = -1, m_mazziere;
        bool m_daMouse;                            // l'ultima scelta è col mouse: la visuale non si gira sotto la freccia

        /// <summary>Si può sedere adesso: chi vende lì accanto lascia a lui il tasto.</summary>
        public static bool Vicino { get; private set; }

        void OnDestroy() { Vicino = false; PlayerController.Seduto = false; }

        // ------------------------------------------------------------------ i tavoli e chi ci sta

        void Update()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            var mm = MissionManager.Instance;
            Vicino = false;
            if (world == null || !world.IsBuilt || ped == null || mm == null || SalentoActivities.Instance == null) return;
            if (m_seduto) { AlTavolo(ped, mm); return; }
            if (Time.time >= m_guardaTra)
            {
                m_guardaTra = Time.time + 0.5f;
                Popola(ped, mm);
            }
            if (!AlCompleto) return;
            for (int k = 1; k < Posti; k++) if (Colpito(k)) { Scappano(ped); return; }

            Vector3 d = ped.transform.position - m_radice.position;
            bool vicino = d.x * d.x + d.z * d.z < Raggio * Raggio && Mathf.Abs(d.y) < 2f;
            Chiacchierano(ped, d.sqrMagnitude < 25f);
            Vicino = vicino && mm.ActiveMission == null && !PlayerController.UiOpen && !PlayerController.CutsceneActive && !PlayerController.TelefonoAperto && !ped.IsDead
                && !ped.IsInCraft && !ped.IsSwimming && !SalentoGame.InArresto && !Ricercato && mm.NearbyAvailableMission == null;
            if (Vicino && Comandi.Giu(SalentoActivities.Instance.interactKey))
            {
                m_inGioco = false;
                Comincia(ped, Serata(ped));
            }
        }

        bool AlCompleto => m_ped[1] != null && m_ped[2] != null && m_ped[3] != null;
        bool Colpito(int k) => m_ped[k] == null || m_ped[k].IsDead || m_ped[k].Health < m_vita[k] - 0.5f;

        /// <summary>Quando nessuno gioca si guardano fra loro, o guardano chi arriva; chi ha bevuto troppo dorme finché non gli passa.</summary>
        void Chiacchierano(Ped ped, bool arriva)
        {
            bool cambia = Time.time > m_chiacchieraTra;
            if (cambia) m_chiacchieraTra = Time.time + UnityEngine.Random.Range(2.5f, 6f);
            for (int k = 1; k < Posti; k++)
            {
                m_posa[k].Crolla = Mathf.MoveTowards(m_posa[k].Crolla, Time.time < m_chi[k].dormeFino ? 1f : 0f, Time.deltaTime * 0.6f);
                Palpebre(k);
                if (arriva) m_posa[k].Guarda = ped.transform.position + Vector3.up * 1.55f;
                else if (cambia) m_posa[k].Guarda = Faccia((k + 1 + UnityEngine.Random.Range(0, 3)) % Posti);
            }
        }

        void Popola(Ped ped, MissionManager mm)
        {
            if (m_dati == null)
            {
                var t = Resources.Load<TextAsset>("Salento/patrunu");
                m_dati = t != null ? JsonUtility.FromJson<Dati>(t.text) : new Dati();
            }
            Vector3 qui = ped.transform.position;
            Tavolo meglio = null;
            float vicino = Arriva * Arriva;
            foreach (var t in m_dati.tavoli)
            {
                if (!Dove(t, out var p, out _)) continue;
                float d = (p - qui).sqrMagnitude;
                if (d < vicino) { vicino = d; meglio = t; }
            }
            if (m_tavolo != null && meglio != m_tavolo && (meglio != null || (m_tavolo.radice.position - qui).sqrMagnitude > Lascia * Lascia)) Sparecchia();
            if (meglio != null && m_tavolo == null && Prepara())
            {
                Costruisci(meglio);
                m_tavolo = meglio;
                m_radice = meglio.radice;
                Apparecchia();
            }
            if (m_tavolo == null || Time.time < m_fuggitoFino) return;
            // se uno di loro serve a una missione, o è diventato quello con cui si gioca, il tavolo si rifà senza di lui
            for (int k = 1; k < Posti; k++) if (m_chi[k] != null && Impegnato(m_chi[k], mm)) { Togli(); break; }
            if (!AlCompleto) Chiama(mm);
        }

        /// <summary>Davanti alla puteca: x e z sono dalla porta, z negativa = verso la strada.</summary>
        static bool Dove(Tavolo t, out Vector3 p, out Quaternion giro)
        {
            giro = Quaternion.identity;
            if (t.radice != null) { p = t.radice.position; return true; }
            if (!SalentoWorld.Instance.TryGetPoi(t.luogo, out p, out giro)) return false;
            p += giro * new Vector3(t.x, 0f, t.z);
            return true;
        }

        static bool Impegnato(Giocatore g, MissionManager mm) => g.modello == Looks.PlayerModel || mm.NelCast(g.nome, out _);

        void Chiama(MissionManager mm)
        {
            Togli();
            for (int k = 1; k < Posti; k++) if (!Siede(k, mm)) { Togli(); return; }
            Presenti();
        }

        /// <summary>Al posto k si siede il primo della lista che è libero e sobrio.</summary>
        bool Siede(int k, MissionManager mm)
        {
            foreach (string id in m_tavolo.giocatori)
            {
                var g = m_dati.giocatori.Find(x => x.id == id);
                if (g == null || Time.time < g.dormeFino || Array.IndexOf(m_chi, g) >= 0 || Impegnato(g, mm)) continue;
                if (m_ped[k] != null) Destroy(m_ped[k].gameObject);
                Vector3 sedile = Mondo(Da(k, new Vector3(0f, 0f, -Sedile)));
                Quaternion giro = m_radice.rotation * Verso(k);
                m_chi[k] = g;
                m_ped[k] = Ped.Spawn(g.modello, sedile, giro, g.modello);
                if (m_ped[k] == null) return false;
                m_vita[k] = m_ped[k].Health;
                m_posa[k] = PosaCarte.Siedi(m_ped[k], sedile, giro);
                if (m_posa[k] == null) return false;
                m_posa[k].Manica = g.manica;
                m_volto[k] = Core.Faccia.Of(m_ped[k]);
                Mani(m_posa[k]);
                return true;
            }
            return false;
        }

        void Presenti() => m_presenti = $"Ci sono {m_chi[3].nome}, {m_chi[2].nome} e {m_chi[1].nome}. Vino e carte, da {s_tagli[0]} a {s_tagli[s_tagli.Length - 1]} euro";

        void Togli()
        {
            for (int k = 1; k < Posti; k++)
            {
                if (m_ped[k] != null) Destroy(m_ped[k].gameObject);
                m_ped[k] = null;
                m_posa[k] = null;
                m_volto[k] = null;
                m_chi[k] = null;
            }
        }

        /// <summary>Se ne colpiscono uno si alzano tutti e scappano; il tavolo resta vuoto per un po'.</summary>
        void Scappano(Ped da)
        {
            m_fuggitoFino = Time.time + 180f;
            for (int k = 1; k < Posti; k++)
            {
                if (m_ped[k] == null) continue;
                m_posa[k].Alzati(false);
                if (!m_ped[k].IsDead)
                {
                    var w = m_ped[k].gameObject.AddComponent<SalentoWalker>();
                    w.Init(m_ped[k], m_chi[k].modello);
                    w.PanicFrom(da.transform.position, 8f);
                    PedestrianManager.Adopt(w);
                }
                else Destroy(m_ped[k].gameObject, 60f);
                m_ped[k] = null;
                m_posa[k] = null;
                m_volto[k] = null;
                m_chi[k] = null;
            }
        }

        void Sparecchia()
        {
            Togli();
            FermaVoli();
            if (m_tavolo.radice != null) Destroy(m_tavolo.radice.gameObject);      // con tutto quello che c'è sopra; si rifà quando ci si torna vicino
            m_tavolo = null;
            m_radice = null;
        }

        // ------------------------------------------------------------------ sedersi e alzarsi

        /// <summary>Fine: tutto com'era prima di sedersi. rendi = la serata è finita per colpa di altri, la puntata torna in tasca.</summary>
        void InPiedi(Ped ped, bool rendi)
        {
            if (rendi && m_inGioco && MissionManager.Instance != null) MissionManager.Instance.Save.AddMoney(s_tagli[m_taglio]);
            m_inGioco = false;
            m_sicuroFino = 0f;
            StopAllCoroutines();      // anche le mani e le carte rimaste a metà
            m_gioco = null;
            for (int k = 0; k < Posti; k++) if (m_posa[k] != null) { Mani(m_posa[k]); Tace(k); }
            if (m_volto[0] != null) m_volto[0].Chiusi = 0f;
            m_posa[0] = null;
            m_volto[0] = null;
            m_fretta = 1f;
            InOrdine();
            TornaInPiedi(ped);
        }

        void Mani(PosaCarte p)
        {
            p.Piano = m_radice.position.y + Piano;
            p.Tende = p.Impugna = p.Beve = p.Sbronzo = 0f;
            p.Libera();
        }

        void AlTavolo(Ped ped, MissionManager mm)
        {
            bool loro = Colpito(1) || Colpito(2) || Colpito(3);
            if (loro || Disturbato(ped) || mm.ActiveMission != null)
            {
                InPiedi(ped, true);
                if (loro) Scappano(ped);
                return;
            }
            if (m_inGioco)      // ci si alza in ogni momento: Esc due volte, e la puntata resta sul tavolo
            {
                if (ConfermaTasto || ToccoOvunque) m_sicuroFino = 0f;      // col tocco: un dito fuori dalla riga, e si resta
                if (Comandi.Giu(KeyCode.Escape))
                {
                    if (Time.time < m_sicuroFino) { Rinuncia(ped); return; }
                    m_sicuro = $"Ti alzi e lasci {m_ultimaPunta} euro";
                    m_sicuroFino = Time.time + 4f;
                }
            }
            Sfuma();
            if (m_siDanno && (ConfermaTasto || ToccoOvunque)) m_fretta = 3.5f;      // chi ha fretta manda avanti il mazziere
            MuoviVoli(Time.deltaTime);
            for (int k = 0; k < Posti; k++) if (m_posa[k] != null) Palpebre(k);
            var g = m_gioco;
            if (g == null) return;
            Sbornia.Livello = g.ebbrezza[0];
            for (int k = 1; k < Posti; k++)      // chi ha bevuto ondeggia, ogni bicchiere un po' di più
                m_posa[k].Sbronzo = Mathf.MoveTowards(m_posa[k].Sbronzo, Mathf.Clamp01((g.ebbrezza[k] - 0.3f) / 0.6f), Time.deltaTime * 0.3f);
        }

        /// <summary>Gli occhi: chiusi chi dorme, a mezz'asta chi ha bevuto.</summary>
        void Palpebre(int k) { if (m_volto[k] != null) m_volto[k].Chiusi = m_posa[k].Crolla > 0.5f ? 1f : m_posa[k].Sbronzo * 0.4f; }

        void LateUpdate()
        {
            if (!m_seduto || m_cam == null || m_io == null) return;
            TieniMouse();
            MuoviCamera(Time.deltaTime);
        }

        protected override string Smetti => "Ti alzi";
        protected override bool SiAlzaSempre => m_inGioco;      // a serata cominciata ci si alza in ogni momento: col tocco la riga resta

        IEnumerator Serata(Ped ped)
        {
            yield return FaiBuio();
            Cambi();
            if (!AlPosto(ped, Mondo(new Vector3(0f, 0f, -Sedile)), m_radice.rotation)) { InPiedi(ped, true); yield break; }
            m_posa[0] = m_io;
            m_volto[0] = Core.Faccia.Of(ped);
            Mani(m_io);
            Guardano(Mondo(new Vector3(0f, Piano, 0f)));
            for (int k = 1; k < Posti; k++) m_posa[k].Guarda = Faccia(0);
            ScegliLato();
            Inquadra(Vista.Fianco, true);
            m_neroMeta = 0f;
            yield return Pausa(0.35f);
            int chi = 1 + UnityEngine.Random.Range(0, 3);
            yield return Attesa(Dice(chi, PrimaVolta ? "saluta" : "torna"));
            if (PrimaVolta)
            {
                // le regole le racconta uno di loro, solo la prima volta
                Inquadra(Vista.Gente);
                m_io.Guarda = Faccia(2);
                for (int i = 1; i <= 3; i++) yield return Attesa(Dice(2, "regole" + i) + 0.6f);
            }
            m_mazziere = UnityEngine.Random.Range(0, Posti);
            while (true)
            {
                yield return Punta(ped);
                yield return Partita(ped);
                m_mazziere = (m_mazziere + 1) % Posti;
                if (!Dormono) continue;
                // chi dorme lo portano a casa, e si siede un altro
                yield return FaiBuio();
                Cambi();
                m_neroMeta = 0f;
            }
        }

        IEnumerator FaiBuio() { m_neroMeta = 1f; while (m_nero < 1f) yield return null; }

        bool Dormono { get { for (int k = 1; k < Posti; k++) if (Time.time < m_chi[k].dormeFino) return true; return false; } }

        /// <summary>A schermo nero: al posto di chi dorme si siede chi è sobrio; se non c'è nessuno, si sveglia lui.</summary>
        void Cambi()
        {
            var mm = MissionManager.Instance;
            for (int k = 1; k < Posti; k++)
                if (Time.time < m_chi[k].dormeFino && !Siede(k, mm)) m_chi[k].dormeFino = 0f;
            for (int k = 1; k < Posti; k++) if (m_posa[k] != null) m_posa[k].Crolla = 0f;
            Presenti();
        }

        /// <summary>I soldi sul tavolo: ognuno mette la stessa banconota. Si sceglie quale e si comincia, o ci si alza.</summary>
        IEnumerator Punta(Ped ped)
        {
            var save = MissionManager.Instance.Save;
            InOrdine();
            Lavagna(null);
            Inquadra(Vista.Tavolo);
            Guardano(Mondo(new Vector3(0f, Piano, 0f)));
            m_taglio = Mathf.Clamp(m_ultimaPunta == 0 ? 1 : m_taglio, 0, s_tagli.Length - 1);
            while (m_taglio > 0 && s_tagli[m_taglio] > save.money) m_taglio--;
            bool cambiato = true;
            while (true)
            {
                bool basta = save.money >= s_tagli[m_taglio];
                if (cambiato)
                {
                    MostraSoldi(m_taglio);
                    Invito(basta ? $"Punta {s_tagli[m_taglio]} euro, il piatto è {s_tagli[m_taglio] * Posti}" : "Non hai neanche 5 euro", basta ? TastoConferma : KeyCode.None,
                        basta ? "Cambia puntata" : null, true);
                    cambiato = false;
                }
                yield return null;
                if (Comandi.Giu(KeyCode.Escape)) { yield return Esci(ped); yield break; }
                int nuovo = Mathf.Clamp(m_taglio + Passo(), 0, s_tagli.Length - 1);
                if (nuovo != m_taglio && s_tagli[nuovo] <= save.money)
                {
                    m_taglio = nuovo;
                    cambiato = true;
                    SalentoAudio.PlayUi("carta");
                }
                if (basta && Conferma && save.TrySpend(s_tagli[m_taglio])) break;
            }
            m_ultimaPunta = s_tagli[m_taglio];
            m_inGioco = true;
            Zitto();
        }

        static int Passo()
        {
            // col tocco "<" e ">" li vede già PassoMenu, un passo quando il dito si posa e poi la ripetizione:
            // letti anche qui sotto, il dito ancora giù al fotogramma dopo darebbe un secondo passo
            if (Tocco.Attivo) return Math.Sign(Comandi.PassoMenu().x + Rotella());
            if (Comandi.Giu(KeyCode.A)) return -1;
            if (Comandi.Giu(KeyCode.D)) return 1;
            return Math.Sign(Comandi.PassoMenu().x + Rotella());
        }

        void Rinuncia(Ped ped)
        {
            m_inGioco = false;
            m_sicuroFino = 0f;
            StopAllCoroutines();
            Dice(m_gioco != null ? Sveglio(m_gioco) : 2, "lascia");
            MissionManager.Instance.Save.RecordPatrunu(m_ultimaPunta, 0, false, m_gioco != null ? m_gioco.bevuti[0] : 0, false);
            m_corso = StartCoroutine(Esci(ped));
        }

        IEnumerator Esci(Ped ped)
        {
            Zitto();
            yield return FaiBuio();
            InPiedi(ped, false);
            m_nero = 0.999f;       // si riapre da in piedi, vedi OnGUI
        }

        // ------------------------------------------------------------------ la serata

        IEnumerator Partita(Ped ped)
        {
            var g = m_gioco = new Patrunu(m_mazziere, new System.Random(Environment.TickCount));
            g.regge[0] = ReggeIo;
            g.ebbrezza[0] = Mathf.Min(Sbornia.Livello, 0.7f);      // chi arriva già allegro parte da lì
            for (int k = 1; k < Posti; k++)
            {
                g.regge[k] = m_chi[k].regge;
                g.bravura[k] = m_chi[k].bravura;
                g.sete[k] = m_chi[k].sete;
            }
            Array.Clear(m_lamentato, 0, Posti);
            while (!g.Finita)
            {
                g.Dai();
                yield return DaiLeCarte(g);
                yield return Primiere(g);
                yield return Versa(g);
                while (!g.ManoFinita)
                {
                    yield return UnBicchiere(g);
                    if (g.Crollato(0)) { yield return CrolloIo(ped); yield break; }
                }
                yield return Pausa(0.3f);
            }
            yield return Finale(g);
        }

        readonly List<int>[] m_sue = { new List<int>(10), new List<int>(10), new List<int>(10), new List<int>(10) };      // le carte sul tavolo davanti a ognuno
        readonly int[] m_stese = new int[Posti];   // quante di quelle, le ultime, sono scoperte: di solito quattro, meno se manca un seme
        int m_mazzoDi;                             // davanti a chi sta il mazzo
        int m_attese;                              // quanti devono ancora finire quello che stanno facendo con le carte
        bool m_siDanno;

        /// <summary>
        /// Le carte di prima tornano a chi dà, che le mescola e ne fa dieci a testa, a mazzetti di cinque: a chi sta vicino le mette davanti,
        /// a chi sta lontano le fa scivolare sul tavolo. Appena uno ha le sue le raccoglie e se le apre in mano.
        /// </summary>
        IEnumerator DaiLeCarte(Patrunu g)
        {
            int d = g.Mazziere;
            m_siDanno = true;
            Lavagna(g, true);
            Guardano(Mondo(Da(d, new Vector3(0f, Piano, -0.2f))));
            bool ce = m_mazzoDi != d;
            for (int k = 0; k < Posti; k++) if (m_sue[k].Count > 0) ce = true;
            m_verso = d;
            Inquadra(Vista.Carte);
            if (ce) yield return TornanoA(d, g);
            ChiDorme(g);
            if (d == 0) Inquadra(Vista.Mazzo);      // mescola chi gioca: si guarda le mani
            yield return PrendeEMescola(d);
            Inquadra(Vista.Carte);
            yield return Pausa(0.15f);
            m_attese = 0;
            for (int giro = 0; giro < 2; giro++)
                for (int j = 1; j <= Posti; j++)
                {
                    int k = (d + j) % Posti;
                    if (g.mano[k].Count == 0) continue;
                    // vicino a chi le riceve, un po' storte: quelle che arrivano di lato restano girate verso chi le ha date
                    Posto arrivo = Da(k, Piatta((!DormeASinistra(k) ? -0.09f : k == d ? 0.085f : 0f) + Caso(0.012f), -0.205f + Caso(0.012f), 180f + (j == 1 ? -40f : j == 3 ? 40f : 0f) + Caso(9f), 0.001f + giro * 5f * Spesso, true));
                    Vector3 lascia = j == 2 ? (DormeASinistra(k) ? new Vector3(0.21f, 0f, -0.02f) : new Vector3(0.185f, 0f, -0.115f)) : j == 3 ? new Vector3(-0.165f, 0f, -0.135f) : Vector3.zero;
                    if (j != 2 && j != 3) lascia = Quaternion.Inverse(Verso(d)) * arrivo.p;      // fin lì ci arriva la mano
                    m_posa[d].Guarda = Mondo(arrivo.p);
                    yield return Dai(d, g.mano[k], giro * 5, 5, lascia, arrivo);
                    if (giro == 1 && k != d) { m_attese++; StartCoroutine(Raccoglie(k, g)); }
                }
            if (m_nelMazzo > 0)
            {
                // qualcuno dorme e avanzano carte: il mazzo resta accanto a chi l'ha dato
                yield return PosaIlMazzo(d, Da(d, Piatta(Scarti(d).x, Scarti(d).y, 0f, 0.0005f)));
            }
            else { Ritira(d); m_posa[d].LasciaSinistra(Durata(0.5f)); }
            m_attese++;
            StartCoroutine(Raccoglie(d, g));
            while (m_attese > 0) yield return null;
            m_siDanno = false;
            m_fretta = 1f;
        }

        static float Caso(float quanto) => UnityEngine.Random.Range(-quanto, quanto);

        IEnumerator Raccoglie(int k, Patrunu g)
        {
            if (k != g.Mazziere) yield return Pausa(0.4f + UnityEngine.Random.value * 0.3f);      // il mazzetto si ferma, e la mano che l'ha dato se ne va
            if (k == 0) Inquadra(Vista.Mano);
            yield return Apre(k, g.mano[k]);
            m_attese--;
        }

        /// <summary>Finita una mano, ognuno rimette insieme le sue carte e le spinge a chi deve darle adesso; quelle di chi dorme gliele tolgono i vicini.</summary>
        IEnumerator TornanoA(int d, Patrunu g)
        {
            m_attese = 0;
            int sotto = 0;
            // quelle avanzate erano una pila sola: tornano carte, tutte uguali viste da dietro
            var resto = m_sue[m_mazzoDi];
            for (int i = 0, avanzate = m_nelMazzo; i < 40 && avanzate > 0; i++)
            {
                if (m_carte[i].gameObject.activeSelf) continue;
                resto.Insert(0, i);
                Metti(m_carte[i], InScarti(m_mazzoDi, --avanzate));
                m_carte[i].gameObject.SetActive(true);
            }
            Mazzo(0);
            ChiDorme(g);
            for (int chi = 0; chi < Posti; chi++)
            {
                if (g.Crollato(chi)) continue;
                m_attese++;
                StartCoroutine(Restituisce(chi, d, sotto));
                for (int k = 0; k < Posti; k++) sotto += Tocca(chi, k, true) + Tocca(chi, k, false);
            }
            while (m_attese > 0) yield return null;
            yield return FineVoli();
            // chi dà le mette pari, e la mano resta sul mazzo
            MazzoDavanti(d);
            Mazzo(0);
            Artiglia(d, m_mazzo, 0.5f);
            yield return Attende(d, 0.4f);
            int n = 0;
            for (int k = 0; k < Posti; k++) { foreach (int c in m_sue[k]) Vola(m_carte[c], InMucchio(d, n++), 0.34f, 0f); m_sue[k].Clear(); m_stese[k] = 0; }
            SalentoAudio.PlayUi("sfiora");
            yield return FineVoli();
            for (int i = 0; i < 40; i++) m_carte[i].gameObject.SetActive(false);
            m_mazzoDi = d;
            MazzoDavanti(d);
        }

        // chi dorme ha le braccia distese sul tavolo: chi gli sta accanto si tiene le carte più strette
        readonly bool[] m_dorme = new bool[Posti];
        void ChiDorme(Patrunu g) { for (int k = 0; k < Posti; k++) m_dorme[k] = g.Crollato(k); }
        bool DormeASinistra(int k) => m_dorme[(k + Posti - 1) % Posti];
        bool DormeADestra(int k) => m_dorme[(k + 1) % Posti];

        /// <summary>Il mazzo intero davanti a chi deve darlo.</summary>
        void MazzoDavanti(int d) { Mazzo(40); Metti(m_mazzo, Da(d, Piatta(Mucchio(d), -0.215f, 0f, 0.0005f))); }
        Posto InMucchio(int d, int sotto) => Da(d, Piatta(Mucchio(d), -0.215f, 0f, 0.001f + sotto * Spesso, true));
        float Mucchio(int d) => DormeADestra(d) ? 0f : 0.075f;

        Vector2 Scarti(int k) => DormeASinistra(k) && !DormeADestra(k) ? new Vector2(0.005f, -0.193f) : new Vector2(-0.222f, -0.198f);
        Posto InScarti(int k, int sotto) { Vector2 v = Scarti(k); return Da(k, Piatta(v.x, v.y, 180f, 0.001f + sotto * Spesso, true)); }

        /// <summary>Quante carte di k deve spingere 'chi': tutte se sono le sue; a chi dorme un vicino toglie gli scarti, l'altro la fila.</summary>
        int Tocca(int chi, int k, bool scarti)
        {
            int fila = Mathf.Min(m_stese[k], m_sue[k].Count), quante = scarti ? m_sue[k].Count - fila : fila;
            if (!m_dorme[k]) return chi != k ? 0 : quante;
            int a = (k + (scarti ? Posti - 1 : 1)) % Posti, b = (k + (scarti ? 1 : Posti - 1)) % Posti;
            return chi == (m_dorme[a] ? b : a) ? quante : 0;
        }

        IEnumerator Restituisce(int chi, int d, int sotto)
        {
            yield return Pausa(UnityEngine.Random.value * 0.35f);
            for (int giro = 0; giro < Posti; giro++)
            {
                int k = (chi + giro) % Posti;      // prima le sue
                int scarti = Tocca(chi, k, true), fila = Tocca(chi, k, false);
                if (k == chi)
                {
                    if (scarti + fila > 0) yield return Spinge(chi, k, 0, scarti + fila, d, sotto);
                }
                else
                {
                    if (scarti > 0) yield return Spinge(chi, k, 0, scarti, d, sotto);
                    if (fila > 0) yield return Spinge(chi, k, m_sue[k].Count - fila, fila, d, sotto + scarti);
                }
                sotto += scarti + fila;
            }
            Ritira(chi);
            m_attese--;
        }

        /// <summary>'chi' chiude in un mazzetto coperto le carte di k, da 'prima' in poi, e le manda a chi deve darle, girando al largo dai bicchieri.</summary>
        IEnumerator Spinge(int chi, int k, int prima, int quante, int d, int sotto)
        {
            bool stesa = prima + quante == m_sue[k].Count && m_stese[k] > 0, sua = k == chi;      // c'è anche la fila, scoperta: si chiude, si gira e va sopra
            int fila = stesa ? Mathf.Min(m_stese[k], quante) : 0, chiuse = quante - fila;
            var cose = new Transform[quante];                                     // dalla più bassa alla più alta, com'è il mazzetto chiuso
            for (int i = 0; i < quante; i++) cose[i] = m_carte[m_sue[k][prima + (i < chiuse ? i : chiuse + quante - 1 - i)]];
            var sopra = cose[quante - 1];
            if (stesa)
            {
                var gira = new Transform[fila];
                for (int i = 0; i < fila; i++) gira[i] = cose[quante - 1 - i];
                Transform ultima = gira[fila - 1];
                Pinza(chi, ultima, 0f, Riposa);
                float bordo = Bordo(chi, ultima.localRotation);
                Posto qui = Qui(ultima);
                yield return Solleva(chi, gira, fila - 1, Spesso, bordo);
                Posto mucchio = sua ? InScarti(k, chiuse) : Da(chi, Piatta(k == (chi + 1) % Posti ? 0.205f : -0.205f, -0.07f, 180f, 0.001f, true));
                Posto alta = Sollevata(new Posto(qui.p + Verso(chi) * new Vector3(-0.045f, 0.004f, -0.006f), qui.q), bordo);
                if (Vector3.Dot(qui.q * Vector3.right, mucchio.q * Vector3.right) < 0f) mucchio = Capovolta(mucchio);
                yield return Cade(chi, gira, fila - 1, Spesso, 0.75f, mucchio, bordo, true, alta, InAria(chi, alta, Sollevata(mucchio, bordo), 0.045f));
                yield return Pausa(0.08f);
            }
            // la mano ci si appoggia sopra e le spinge
            Artiglia(chi, sopra, Riposa * 1.1f, (quante - 1) * Spesso);
            yield return Attende(chi);
            Posto parte = Qui(sopra), arrivo = InMucchio(d, sotto + quante - 1);
            int dove = (d - chi + Posti) % Posti;
            Vector3 lascia = dove == 1 ? new Vector3(0.17f, 0f, -0.14f) : dove != 2 ? Vector3.zero : DormeADestra(d) || (stesa && !sua) ? new Vector3(-0.24f, 0f, -0.045f) : new Vector3(-0.195f, 0f, -0.13f);
            arrivo.p += new Vector3(Caso(0.012f), 0f, Caso(0.012f));
            bool porta = dove == 0 || dove == 3;
            Vector3 meta = porta ? arrivo.p : Verso(chi) * lascia;
            meta.y = porta ? arrivo.p.y : parte.p.y;
            // il mazzetto gira quanto gira il braccio; a metterle dritte ci pensa chi le riceve
            Vector3 spalla = Verso(chi) * new Vector3(0.18f, 0f, -0.52f), prende = parte.p - spalla, porge = meta - spalla;
            prende.y = porge.y = 0f;
            arrivo.q = Quaternion.AngleAxis(Vector3.SignedAngle(prende, porge, Vector3.up) + Caso(8f), Vector3.up) * parte.q;
            float lungo = (meta - parte.p).magnitude, dura = 0.3f + lungo * 1.1f;
            SalentoAudio.PlayUi("carta");
            yield return Fino(Sposta(cose, quante - 1, -Spesso, dura, porta ? 0f : 1.4f, new Posto(meta, arrivo.q)));
            if (!porta) Scivola(chi, cose, new Posto(arrivo.p - Vector3.up * ((quante - 1) * Spesso), arrivo.q), 0.0012f, lungo * 1.4f / dura);
        }

        /// <summary>Ognuno stende le quattro carte migliori, una per seme; le altre vanno nel mucchio. Poi la lavagna dice chi comanda.</summary>
        IEnumerator Primiere(Patrunu g)
        {
            var mia = g.mano[0];
            Invito($"Cala la primiera: {g.punti[0]}", TastoConferma);
            for (float t = 0f; ; t += Dt * 3f)      // le quattro buone si alzano da sole dal ventaglio
            {
                for (int i = 0; i < 10; i++) Metti(m_carte[mia[i]], InMano(0, i, 10, Buona(g, 0, mia[i]) ? Dolce(Mathf.Clamp01(t)) : 0f));
                if (t > 0.4f && Conferma) break;
                yield return null;
            }
            Zitto();
            m_verso = 2;
            Inquadra(Vista.Carte);
            m_attese = 0;
            for (int k = 0; k < Posti; k++) if (g.mano[k].Count > 0) { m_attese++; StartCoroutine(Stende(g, k, k == 0 ? 0f : 0.15f + UnityEngine.Random.value * 0.9f)); }
            while (m_attese > 0) yield return null;
            yield return FineVoli();
            yield return Pausa(0.35f);
            Lavagna(g);
            Inquadra(Vista.Lavagna);
            Guardano(Mondo(s_lavagna.p + Vector3.up));
            SalentoAudio.PlayUi("gesso");
            yield return Attesa(3f);
            bool io = g.Capo == 0;
            float dura = !io ? Dice(g.Capo, "patrunu", -1, g.punti[g.Capo]) : UnityEngine.Random.value < 0.5f ? Dice(0, "io_patrunu") : Dice(Sveglio(g), "patrunu_io");
            Cede(g.Capo);
            yield return Attesa(dura);
            yield return FineVoli();
        }

        static bool Buona(Patrunu g, int k, int carta) => g.fila[k, carta / 10] == carta;

        /// <summary>Le quattro buone si calano una alla volta, scoperte; le altre si chiudono in mano e si posano accanto, coperte.</summary>
        IEnumerator Stende(Patrunu g, int k, float dopo)
        {
            yield return Pausa(dopo);
            var p = m_posa[k];
            var resta = new List<int>(g.mano[k]);
            var sue = m_sue[k];
            p.Guarda = Mondo(InFila(k, 1).p);
            for (int s = 0, n = 0; s < 4; s++)
            {
                int c = g.fila[k, s];
                if (c < 0) continue;
                Posto a = InFila(k, n++);
                a.p += new Vector3(Caso(0.003f), 0f, Caso(0.005f));
                a.q = Quaternion.Euler(0f, Caso(4f), 0f) * a.q;
                resta.Remove(c);
                sue.Add(c);
                m_stese[k] = n;
                yield return Cala(k, m_carte[c], a, () => { for (int i = 0; i < resta.Count; i++) Vola(m_carte[resta[i]], InMano(k, i, resta.Count, 0f), 0.3f, 0f); }, true);
            }
            int m = resta.Count, sotto = k == g.Mazziere ? m_nelMazzo : 0;
            var cose = new Transform[m];
            for (int i = 0; i < m; i++) { cose[i] = m_carte[resta[i]]; Vola(cose[i], InMano(k, i, m, 0f, 0f), Riposa, 0f); }
            Transform ultima = cose[m - 1];
            Pinza(k, ultima, 0.012f, Riposa);
            float bordo = Bordo(k, ultima.localRotation);
            yield return Attende(k, 0.97f);
            p.LasciaSinistra(Durata(0.55f));
            Posto scarti = InScarti(k, sotto), su = Qui(ultima);
            su.p += su.q * new Vector3(0f, 0.035f, 0.02f);
            yield return Cade(k, cose, m - 1, Spesso, 0.8f, scarti, bordo, false, su, InAria(k, su, Sollevata(scarti, bordo), 0.01f, 0.55f));
            resta.Reverse();      // capovolte: l'ultima è quella che tocca il tavolo
            sue.InsertRange(0, resta);
            yield return Pausa(0.2f);
            p.Guarda = Mondo(new Vector3(0f, Piano, 0f));
            m_attese--;
        }

        /// <summary>La destra va a stringere quello che c'è in 'presa', e gli resta attaccata finché non la si ritira.</summary>
        IEnumerator Afferra(int k, Func<Posto> presa, float grosso)
        {
            var p = m_posa[k];
            int mia = ++m_destra[k];
            p.Passa(Durata(Riposa * 1.4f));
            p.Impugna = p.Tende = 1f;
            p.Grosso = grosso;
            do
            {
                Segue(p, presa());
                yield return null;
                if (p == null || !m_seduto || m_destra[k] != mia) yield break;
            }
            while (p.Arrivo < 1f);
            Segue(p, presa());
        }

        static void Segue(PosaCarte p, Posto a) { p.Destra = a.p; p.Asse = a.q * Vector3.up; }

        /// <summary>Il patrunu prende il rsulu e riempie i quattro bicchieri.</summary>
        IEnumerator Versa(Patrunu g)
        {
            int k = g.Capo;
            var p = m_posa[k];
            Inquadra(k == 0 ? Vista.Tavolo : Vista.Gente);
            Guardano(Mondo(new Vector3(0f, Piano, 0f)));
            yield return Afferra(k, Manico, PosaCarte.GrossoManico);
            System.Array.Clear(m_preso, 0, Bicchieri);
            for (int b = 0; b < Bicchieri; b++)
            {
                Vector3 dove = AlCentro(b).p;
                yield return Porta(m_rsulu, p, b == 0 ? 0.66f : 0.52f, Versando(k, dove, 25f), Versando(k, dove, 72f));
                SalentoAudio.PlayUi("versa");
                for (float t = 0f; t < 1f; t += Dt / 0.5f) { Riempi(b, t); Filo(dove, Becco); Segue(p, Manico()); yield return null; }
                Riempi(b, 1f);
                m_filo.gameObject.SetActive(false);
            }
            Posto posata = Brocca(k), dritta = Versando(k, AlCentro(Bicchieri - 1).p, 25f);
            yield return Porta(m_rsulu, p, 0.72f, dritta, InAria(k, dritta, posata, 0.02f, 0.6f), posata);
            SalentoAudio.PlayUi("tocco");
            Ritira(k);
            yield return Pausa(0.15f);
        }

        /// <summary>Un oggetto che passa per certi posti con la mano che lo tiene.</summary>
        IEnumerator Porta(Transform cosa, PosaCarte p, float dura, params Posto[] via)
        {
            object viaggio = Sposta(new[] { cosa }, 0, 0f, dura, 0f, via);
            while (Strada(viaggio) < 1f) { Segue(p, cosa == m_rsulu ? Manico() : Vetro(cosa)); yield return null; }
            Segue(p, cosa == m_rsulu ? Manico() : Vetro(cosa));
        }

        // ------------------------------------------------------------------ un bicchiere

        IEnumerator UnBicchiere(Patrunu g)
        {
            int b = Comodo(g.Tocca), beve;
            m_preso[b] = true;
            var vetro = m_vetri[b];
            while (true)
            {
                int tocca = g.Tocca, offerto = g.Offerto, altro = tocca == g.Capo ? g.Sutta : g.Capo, detto;
                if (tocca == 0)
                {
                    yield return Scegli(g, vetro);
                    detto = m_scelta;
                }
                else
                {
                    detto = g.Pensa();
                    Inquadra(Vista.Gente);
                    m_verso = tocca;
                    m_io.Guarda = Faccia(tocca);
                    m_posa[tocca].Guarda = detto == tocca || offerto >= 0 ? Mondo(vetro.localPosition) : Faccia(detto);
                    if (offerto < 0) yield return Afferra(tocca, () => Vetro(vetro), PosaCarte.GrossoBicchiere);
                    else yield return Pausa(0.3f);
                    // le risposte che contano gli prendono più tempo
                    yield return Pausa(0.35f + UnityEngine.Random.value * (offerto >= 0 && detto != offerto ? 0.8f : 0.4f));
                }
                string quando = detto == tocca ? offerto < 0 ? "mie" : offerto == tocca ? "passa_mie" : "rifiuta"
                    : detto == offerto ? "passa"
                    : (offerto < 0 ? "offre" : "contro") + (detto == altro ? "_tie" : "");
                beve = g.Dici(detto);
                float dura = Dice(tocca, quando, detto);
                m_verso = detto;
                float da = Time.time;
                if (offerto < 0)
                {
                    if (tocca != 0) yield return Porta(vetro, m_posa[tocca], 0.62f, Scavalca(Qui(vetro), Offerto(tocca, detto)));
                    SalentoAudio.PlayUi("tocco");
                    Ritira(tocca);
                }
                else if (detto != offerto)
                {
                    // gliel'hanno negato: il bicchiere ce l'ha davanti lui, e tocca a lui passarlo
                    m_posa[tocca].Guarda = Faccia(detto);
                    m_posa[offerto].Guarda = Mondo(vetro.localPosition);
                    yield return Pausa(0.45f);
                    yield return Afferra(offerto, () => Vetro(vetro), PosaCarte.GrossoBicchiere);
                    m_posa[offerto].Guarda = Faccia(detto);
                    yield return Porta(vetro, m_posa[offerto], 0.62f, Scavalca(Qui(vetro), Offerto(offerto, detto)));
                    SalentoAudio.PlayUi("tocco");
                    Ritira(offerto);
                }
                // il tempo di leggere chi l'ha detto e a chi tocca; con il tasto si va avanti
                yield return Attesa(Mathf.Max(0.7f, (tocca == 0 ? Mathf.Min(1.6f, dura) : Mathf.Max(2.7f, dura)) - (Time.time - da)));
                if (beve >= 0) break;
            }
            yield return Bevi(g, b, beve);
        }

        /// <summary>Tocca a chi gioca: la mano è già sul bicchiere, e lo spinge verso quello che si sta scegliendo.</summary>
        IEnumerator Scegli(Patrunu g, Transform vetro)
        {
            Inquadra(Vista.Gente);
            Guardano(Faccia(0));
            m_puntatore = true;
            Vector3 freccia = Input.mousePosition;
            if (g.Offerto >= 0) m_scelta = g.Offerto;
            else if (m_scelta < 1 || !g.Puo(m_scelta)) for (int i = Posti - 1; i > 0; i--) if (g.Puo(i)) m_scelta = i;
            bool inMano = g.Offerto < 0;      // se risponde, il bicchiere sta già davanti a un altro: basta dirlo
            if (inMano) StartCoroutine(Afferra(0, () => Vetro(vetro), PosaCarte.GrossoBicchiere));
            float da = Time.time;
            bool detto = false;
            int mostrata = -1, portata = -1;
            while (true)
            {
                // un dito sulle righe dei tasti non sceglie chi c'è dietro (lì in basso vorrebbe dire "me lo bevo io")
                int passo = Passo(), sotto = Comandi.UsaPad || SulleRighe ? -1 : SottoLaFreccia(g);
                if (passo != 0) { m_scelta = Accanto(g, m_scelta, passo); m_daMouse = false; }
                bool mossa = (Input.mousePosition - freccia).sqrMagnitude > 4f, clic = sotto >= 0 && Input.GetMouseButtonDown(0);
                // col dito non c'è una freccia da passarci sopra: il primo tocco guarda quella persona e dice che cosa succede, il secondo decide
                bool guarda = clic && Tocco.Attivo && sotto != m_scelta;
                if (sotto >= 0 && (mossa || clic)) { m_scelta = sotto; m_daMouse = true; freccia = Input.mousePosition; }
                if (guarda) clic = false;
                if (m_scelta != mostrata)
                {
                    if (mostrata >= 0) SalentoAudio.PlayUi("sfiora");
                    mostrata = m_scelta;
                    m_verso = m_scelta;
                    m_sicuroFino = 0f;
                    m_io.Guarda = m_scelta == 0 ? Mondo(new Vector3(0f, Piano, 0f)) : Faccia(m_scelta);
                    Invito(Domanda(g, m_scelta), TastoConferma, Comandi.UsaPad ? "Scegli chi beve" : Tocco.Mostra ? "Scegli chi beve, anche toccandolo" : "Scegli chi beve, anche col mouse");
                }
                if (inMano && m_scelta != portata && m_io.Arrivo >= 1f)      // prima lo prende, poi lo porta
                {
                    portata = m_scelta;
                    Sposta(new[] { vetro }, 0, 0f, 0.42f, 0f, Scavalca(Qui(vetro), Porto(portata)));
                }
                if (inMano) Segue(m_io, Vetro(vetro));
                // col tocco non subito: la riga che decide compare dove un attimo prima c'era "Avanti", e quel dito era per la battuta di prima
                if ((ConfermaTasto || clic) && !InVolo && (!inMano || m_io.Arrivo >= 1f) && (!Tocco.Attivo || Time.time - da > 0.35f)) break;
                if (!detto && Time.time - da > 14f) { detto = true; Dice(Sveglio(g), "aspetta"); }
                yield return null;
            }
            Zitto();
            if (inMano) yield return Porta(vetro, m_io, 0.26f, Offerto(0, m_scelta));
        }

        // da sinistra a destra come si vedono, e per ultimo chi gioca
        static readonly int[] s_fila = { 3, 2, 1, 0 };

        static int Accanto(Patrunu g, int da, int passo)
        {
            int i = Array.IndexOf(s_fila, da);
            for (int j = i + passo; j >= 0 && j < Posti; j += passo) if (g.Puo(s_fila[j])) return s_fila[j];
            return da;
        }

        string Domanda(Patrunu g, int k)
        {
            if (k == g.Offerto) return k == 0 ? "«Quistu passa»: bevi tu" : $"«Quistu passa»: beve {m_chi[k].nome}{Stato(g, k)}";
            if (g.Offerto < 0) return k == 0 ? "Te lo bevi tu" : $"Offri a {m_chi[k].nome}{Stato(g, k)}";
            return k == 0 ? "«Nu passa»: te lo bevi tu" : $"«Nu passa»: meglio a {m_chi[k].nome}{Stato(g, k)}";
        }

        static string Stato(Patrunu g, int k)
        {
            int n = g.bevuti[k];
            return n == 0 ? " (a secco)" : $" ({n} {(n == 1 ? "bicchiere" : "bicchieri")}{(g.ebbrezza[k] > 0.65f ? ", barcolla" : "")})";
        }

        /// <summary>Chi deve berlo prende il bicchiere che ha davanti, lo manda giù e lo rimette in mezzo, vuoto.</summary>
        IEnumerator Bevi(Patrunu g, int b, int k)
        {
            var vetro = m_vetri[b];
            var p = m_posa[k];
            m_verso = k;
            for (int i = 0; i < Posti; i++) if (i != k) m_posa[i].Guarda = Faccia(k);
            Inquadra(k == 0 ? Vista.Tavolo : Vista.Gente);
            if (k == 0)
            {
                Invito("Bevi", TastoConferma);
                for (float t = 0f; t < 0.2f || !Conferma; t += Time.deltaTime) yield return null;
                Zitto();
            }
            p.Guarda = p.transform.position + p.transform.forward * 2f + Vector3.up * 1.25f;
            yield return Afferra(k, () => Vetro(vetro), PosaCarte.GrossoBicchiere);
            if (k == 0) Inquadra(Vista.Beve);
            Posto da = new Posto(vetro.position, vetro.rotation);
            for (float t = 0f; t < 1f; t += Dt / 0.55f) { AllaBocca(vetro, p, da, Dolce(t), 28f * t); yield return null; }
            bool sorso = false;
            for (float t = 0f; t < 1f; t += Dt / 1.15f)
            {
                if (!sorso && t > 0.12f) { sorso = true; SalentoAudio.PlayUi("sorsi"); }
                p.Beve = Dolce(Mathf.Clamp01(t * 1.6f));
                AllaBocca(vetro, p, da, 1f, 28f + 50f * Dolce(Mathf.Clamp01(t * 1.3f)));
                Riempi(b, 1f - Mathf.Clamp01(t * 1.15f));
                yield return null;
            }
            Riempi(b, 0f);
            Posto mezzo = AlCentro(b);
            da = new Posto(Mondo(mezzo.p), m_radice.rotation * mezzo.q);
            for (float t = 1f; t > 0f; t -= Dt / 0.5f) { p.Beve = Dolce(t); AllaBocca(vetro, p, da, Dolce(t), 60f * t * t); yield return null; }
            p.Beve = 0f;
            Metti(vetro, mezzo);
            SalentoAudio.PlayUi("posa");
            Ritira(k);
            bool crollato = g.Beve(k);
            Lavagna(g);
            if (k == 0) Inquadra(Vista.Gente);
            if (crollato && k != 0) yield return Crolla(g, k);
            else if (k != 0) Commenta(g, k);
            yield return Attesa(crollato ? 0.3f : 1.4f);
            yield return Protesta(g);
        }

        void Commenta(Patrunu g, int k)
        {
            float quanto = g.ebbrezza[k];
            if (quanto > 0.55f && UnityEngine.Random.value < 0.6f) Dice(k, "brillo");
            else if (UnityEngine.Random.value < 0.4f) Dice(k, "beve");
        }

        readonly bool[] m_lamentato = new bool[Posti];

        /// <summary>Dalla seconda mano, chi non ha ancora bevuto comincia a lamentarsi (una volta sola).</summary>
        IEnumerator Protesta(Patrunu g)
        {
            if (g.Mano < 2 || g.Assegnati < Bicchieri) yield break;
            for (int k = 1; k < Posti; k++)
            {
                if (g.bevuti[k] > 0 || m_lamentato[k]) continue;
                m_lamentato[k] = true;
                m_verso = k;
                yield return Attesa(Dice(k, "urmu"));
                yield break;
            }
        }

        int Sveglio(Patrunu g, int tranne = 0)
        {
            int k = 1 + UnityEngine.Random.Range(0, 3);
            for (int i = 0; i < 3 && (k == tranne || g.Crollato(k)); i++) k = k % 3 + 1;
            return k;
        }

        IEnumerator Crolla(Patrunu g, int k)
        {
            var p = m_posa[k];
            m_chi[k].dormeFino = Time.time + Sonno;
            yield return Pausa(0.5f);
            bool tonfo = false;
            for (float t = 0f; t < 1f; t += Dt / 0.85f)
            {
                p.Crolla = t * t;
                if (!tonfo && t > 0.9f) { tonfo = true; SalentoAudio.PlayUi("tonfo"); }
                yield return null;
            }
            p.Crolla = 1f;
            p.Sbronzo = 0f;
            yield return Pausa(0.4f);
            int chi = Sveglio(g, k);
            if (g.InPiedi > 1 && !g.Crollato(chi)) yield return Attesa(Dice(chi, "crolla", k));
            SalentoAudio.PlayUi("russa");
        }

        /// <summary>Troppo mieru: la testa finisce sul tavolo, e ci si sveglia da un'altra parte.</summary>
        IEnumerator CrolloIo(Ped ped)
        {
            var save = MissionManager.Instance.Save;
            var g = m_gioco;
            save.RecordPatrunu(m_ultimaPunta, 0, false, g.bevuti[0], true);
            m_inGioco = false;
            for (int k = 1; k < Posti; k++) m_posa[k].Guarda = Faccia(0);
            yield return Pausa(0.5f);
            // due volte gli occhi si chiudono, alla terza non si riaprono
            m_neroMeta = 0.8f;
            yield return Pausa(0.35f);
            m_neroMeta = 0f;
            Dice(Sveglio(g), "crolla_io");
            for (float t = 0f; t < 1f; t += Dt / 1.3f)
            {
                m_io.Crolla = t * t;
                m_storto = Dolce(t);
                if (t > 0.6f) m_neroMeta = 1f;
                yield return null;
            }
            SalentoAudio.PlayUi("tonfo");
            yield return FaiBuio();
            yield return Pausa(0.6f);
            SalentoAudio.PlayUi("russa");
            yield return Pausa(1.2f);
            var dove = m_tavolo.risvegli;
            InPiedi(ped, false);
            if (dove.Count > 0)
            {
                var r = dove[UnityEngine.Random.Range(0, dove.Count)];
                SalentoActivities.Instance.Risveglia(r.luogo, r.titolo, r.sotto);
            }
            else m_nero = 0.999f;
            Sbornia.Livello = 0.45f;
        }

        // ------------------------------------------------------------------ la fine

        IEnumerator Finale(Patrunu g)
        {
            int posta = m_ultimaPunta, n = g.Vincitori;
            bool vinto = g.Vince(0);
            int quota = n > 0 ? posta * Posti / n : posta;
            MissionManager.Instance.Save.RecordPatrunu(posta, vinto || n == 0 ? quota : 0, vinto, g.bevuti[0], false);
            m_inGioco = false;
            Inquadra(Vista.Lavagna);
            yield return Attesa(3f);
            Inquadra(Vista.Gente);
            int chi = -1;
            for (int j = 0, da = UnityEngine.Random.Range(0, 3); j < 3; j++)
            {
                int k = 1 + (da + j) % 3;
                if (!g.Crollato(k) && (chi < 0 || (g.Vince(k) && !g.Vince(chi)))) chi = k;
            }
            m_verso = chi < 0 ? 2 : chi;
            Guardano(Faccia(0));
            float dura = chi < 0 ? 0f : Dice(chi, g.Vince(chi) ? "vince" : "perde");
            // chi ha bevuto ed è rimasto sveglio si riprende i soldi
            int s = 0;
            for (int i = 0; i < Posti; i++)
            {
                int k = i;
                if (n > 0) { do k = s++ % Posti; while (!g.Vince(k)); }
                var soldi = m_soldi[i];
                Vola(soldi, Da(k, Piatta(0.03f + i * 0.02f, -0.37f, 12f * i, 0.002f + i * 0.001f)), 0.7f, 0.05f, () => soldi.gameObject.SetActive(false));
            }
            if (vinto) SalentoAudio.PlayUi("ui_ok");
            Invito(n == 0 ? "Dormono tutti: la puntata torna a te"
                : !vinto ? $"Non hai mai bevuto, resti all'urmu: -{posta} euro"
                : n == 1 ? $"Sei rimasto solo tu: +{quota - posta} euro"
                : quota == posta ? "Siete rimasti in piedi tutti: ognuno riprende i suoi"
                : $"Il piatto si divide in {n}: +{quota - posta} euro", KeyCode.None);
            yield return Pausa(Mathf.Max(3.4f, dura));
            Zitto();
            m_gioco = null;
        }

        // ------------------------------------------------------------------ parole

        readonly List<Frase> m_adatte = new List<Frase>();
        readonly HashSet<Frase> m_dette = new HashSet<Frase>();

        /// <summary>
        /// Una battuta adatta al momento, di chi sta al posto 'chi' (0 = chi gioca); le stesse tornano solo quando sono finite tutte.
        /// 'nome' = di chi si parla. Risponde quanto dura.
        /// </summary>
        float Dice(int chi, string quando, int nome = -1, int punti = 0)
        {
            string id = chi == 0 ? "io" : m_chi[chi].id;
            for (int giro = 0; giro < 2; giro++)
            {
                m_adatte.Clear();
                foreach (var f in m_dati.frasi)
                    if (f.quando == quando && (f.chi == id || (chi != 0 && string.IsNullOrEmpty(f.chi))) && !m_dette.Contains(f)) m_adatte.Add(f);
                if (m_adatte.Count > 0) break;
                m_dette.RemoveWhere(f => f.quando == quando);
            }
            if (m_adatte.Count == 0) return 0f;
            var scelta = m_adatte[UnityEngine.Random.Range(0, m_adatte.Count)];
            m_dette.Add(scelta);
            string Metti(string s) => s.Replace("{io}", Looks.PlayerName).Replace("{nome}", nome < 0 ? "" : nome == 0 ? Looks.PlayerName : m_chi[nome].nome).Replace("{punti}", punti.ToString());
            var riga = new DialogueLine { speaker = chi == 0 ? Looks.PlayerName : m_chi[chi].nome, text = Metti(scelta.text), it = Metti(scelta.it) };
            MissionManager.Instance.ShowSubtitle(riga);
            for (int k = 1; k < Posti; k++) if (k != chi && m_posa[k].Beve <= 0f) m_posa[k].Guarda = Faccia(chi);
            Parla(chi, riga, m_dati.umori, quando);
            return riga.Durata;
        }

        static bool PrimaVolta => MissionManager.Instance.Save.patrunuPlayed == 0;

        /// <summary>Si aspetta, ma chi ha già letto va avanti col tasto.</summary>
        IEnumerator Attesa(float s)
        {
            // alla prima serata si dice che si può andare avanti
            // (col tocco sempre: senza la riga da toccare non ci sarebbe modo)
            bool dillo = (PrimaVolta || Tocco.Mostra) && s > 1.5f && m_invito == null;
            if (dillo) Invito("Avanti", TastoConferma);
            for (float t = 0f; t < s; t += Time.deltaTime)
            {
                yield return null;
                if (t > 0.35f && ConfermaTasto) break;
            }
            if (dillo) Zitto();
        }

        void Guardano(Vector3 dove) { for (int k = 0; k < Posti; k++) if (m_posa[k] != null) m_posa[k].Guarda = dove; }

        void OnGUI()
        {
            if (!Hud.Adesso) return;
            if (!m_seduto)
            {
                if (m_nero > 0f && Event.current.type == EventType.Repaint) { m_nero = Mathf.Max(0f, m_nero - Time.deltaTime * 4f); Buio(); }
                if (Vicino) Hud.InvitoLuogo("Tavolo del patrunu", Hud.Tufo, m_presenti, SalentoActivities.Instance.interactKey, "Siediti");
                return;
            }
            Suggerimenti();
            if (m_nero > 0f) Buio();
        }
    }
}
