using System;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Attività libere nel Salento (tasto E nei marcatori viola):
    /// - Sale Slot &amp; Virtualini (Virtualini di calcio virtuale con 1/X/2/Over 2.5/Gol, Slot Machine animata a 3 rulli,
    ///   Virtualini delle Apette) — usate anche dal passo missione "bet"
    /// - Pasticceria e Bar (pasticciotti caldi, caffè leccese con boost corsa, rustici, Birra Ruffo)
    /// - Ferramenta / Armeria (armi salvate e giubbotto rinforzato)
    /// - Officina e Garage (riparazioni e noleggio mezzi salentini)
    /// - Stazioni delle Ferrovie del Sud Estremo (biglietto e viaggio in treno fino alla stazione di un altro paese)
    /// - I 10 Tamburelli della Taranta (collezionabili sparsi nei monumenti del Salento)
    /// </summary>
    public class SalentoActivities : MonoBehaviour
    {
        public static SalentoActivities Instance { get; private set; }

        public KeyCode interactKey = KeyCode.E;
        public float interactRadius = 3.2f;

        public enum ActivityType { Betting, Food, Weapons, Garage, Bounty, Train }

        public class ActivitySpot
        {
            public string id, poi, title, town;
            public Vector2 offset;
            public ActivityType type;
            public Vector3 worldPos;
            public MissionMarker marker;
            public bool garage;   // officina con la serranda: al volante ci si entra da lì, non con E
            public bool pesce;    // ristorante sull'acqua: menu di mare al posto del bancone del bar
        }

        /// <summary>Il menu delle modifiche è aperto (lo guarda OfficinaGarage per sapere quando riportare l'auto in strada).</summary>
        public bool OfficinaAperta => m_shop.Active;

        public void ApriOfficina(string titolo, Car car)
        {
            var mm = MissionManager.Instance;
            if (mm != null) m_shop.Open(titolo, car, mm.Save);
        }

        public class CollectibleSpot
        {
            public string id, poi, title, note;
            public Vector2 offset;
            public Vector3 worldPos;
            public MissionMarker marker;
        }

        public IReadOnlyList<ActivitySpot> Spots => m_spots;
        public IReadOnlyList<CollectibleSpot> Collectibles => m_collectibles;
        public ActivitySpot NearbySpot { get; private set; }
        public bool IsOpen => m_openSpot != null || m_missionBetMode || m_shop.Active || m_viaggio != null;
        public Vector3? ActiveBountyTarget
        {
            get
            {
                if (m_activeBounty < 0) return null;
                for (int i = 0; i < m_bountyTargets.Count; i++)
                    if (m_bountyTargets[i] != null && !m_bountyTargets[i].IsDead)
                        return m_bountyTargets[i].transform.position;
                return null;
            }
        }

        readonly List<Vector3> m_activeBountyPositions = new List<Vector3>();
        public IReadOnlyList<Vector3> GetActiveBountyPositions()
        {
            m_activeBountyPositions.Clear();
            if (m_activeBounty >= 0)
            {
                for (int i = 0; i < m_bountyTargets.Count; i++)
                    if (m_bountyTargets[i] != null && !m_bountyTargets[i].IsDead)
                        m_activeBountyPositions.Add(m_bountyTargets[i].transform.position);
            }
            return m_activeBountyPositions;
        }

        readonly List<ActivitySpot> m_spots = new List<ActivitySpot>();
        readonly List<CollectibleSpot> m_collectibles = new List<CollectibleSpot>();
        bool m_built;

        ActivitySpot m_openSpot;
        string m_statusMsg;
        float m_statusUntil;

        // ---- stato Sala Slot & Virtualini ----
        int m_betTab; // 0 = Virtualini (Calcio), 1 = Slot Machine, 2 = Virtualini Apette
        int m_stake = 25;
        static readonly int[] s_stakes = { 5, 10, 25, 50, 100, 250 };

        // Virtualini di calcio (campionato virtuale da sala slot!)
        struct VirtualMatch
        {
            public string home, away;
            public float odd1, oddX, odd2, oddOver, oddGoal;
        }
        static readonly string[] s_teams =
        {
            "Galatina FC", "Lupi Lecce", "Gallipoli Mare", "Nardò Granata",
            "Maglie Sport", "Otranto Est", "Tricase", "Copertino", "Soleto", "Cutrofiano"
        };
        readonly VirtualMatch[] m_matches = new VirtualMatch[3];
        int m_virtualRound = 1;
        int m_selectedMatch;
        int m_selectedPick; // 0 = 1, 1 = X, 2 = 2, 3 = Over 2.5, 4 = Gol
        bool m_simRunning;
        float m_simProgress;
        int m_simHomeGoals, m_simAwayGoals;
        int m_simFinalHome, m_simFinalAway;
        string m_simMatchHome = "", m_simMatchAway = "";
        string m_simTicker = "";
        bool m_simResolved;
        bool m_simWon;
        int m_simPayout;
        int m_simStake;

        // Slot Machine a 3 rulli ("La Taranta d'Oro")
        static readonly string[] s_slotSymbols = { "LIMONE", "CAMPANA", "PASTICCIOTTO", "TAMBURELLO", "TARANTA", "777" };
        readonly int[] m_slotFinal = new int[3];
        readonly int[] m_slotDisplay = { 2, 3, 4 };
        float m_slotAnimTimer;

        // Virtualini Apette
        static readonly string[] s_racers = { "Apetta Turbo di Totò", "Vespetta Bianca", "Fiet Pandora '89", "Lamborghina Trattore" };
        static readonly float[] s_racerOdds = { 2.2f, 3.0f, 4.5f, 6.5f };
        int m_selectedRacer;
        readonly float[] m_racerPos = new float[4];
        readonly float[] m_racerSpeed = new float[4];
        int m_raceWinner = -1;

        // ---- stato Bar / Briscola Salentina ----
        int m_foodTab; // 0 = Bancone, 1 = Tavolo di Briscola
        struct BriscolaCard { public int suit, rank; } // suit: 0=Denari,1=Coppe,2=Spade,3=Bastoni; rank: 1..10
        static readonly string[] s_suitNames = { "Denari", "Coppe", "Spade", "Bastoni" };
        static readonly string[] s_suitColors = { "#ffd24d", "#ff7b7b", "#9fd8ff", "#88e088" };
        static readonly int[] s_rankPoints = { 0, 11, 0, 10, 0, 0, 0, 0, 2, 3, 4 };
        static readonly int[] s_rankPower = { 0, 10, 1, 9, 2, 3, 4, 5, 6, 7, 8 };
        readonly List<BriscolaCard> m_deck = new List<BriscolaCard>(40);
        readonly List<BriscolaCard> m_playerHand = new List<BriscolaCard>(3);
        readonly List<BriscolaCard> m_cpuHand = new List<BriscolaCard>(3);
        BriscolaCard m_trumpCard;
        bool m_briscolaActive;
        bool m_briscolaOver;
        bool m_playerLeads;
        int m_playerPts, m_cpuPts;
        int m_briscolaStake = 10;
        static readonly int[] s_briscolaStakes = { 5, 10, 25, 50, 100 };
        string m_briscolaSpotId;
        string m_briscolaLog = "";
        string m_ginoQuip = "";
        /// <summary>Contro chi si gioca a briscola: Gino, o Zi' Ntoni quando il giocatore è Gino.</summary>
        static string Rivale => Looks.PlayerModel == 7 ? "Zi' Ntoni" : "Gino";
        bool m_cpuLedCardReady;
        BriscolaCard m_cpuLedCard;

        // ---- stato Officina / Tuning Don Mimmo ----
        Vector2 m_garageScroll;
        readonly OfficinaModShop m_shop = new OfficinaModShop();   // al volante: officina alla GTA
        internal static readonly (string name, Color color)[] s_paints =
        {
            ("Bianco Calce", new Color(0.94f, 0.92f, 0.88f)),
            ("Rosso Corsa", new Color(0.76f, 0.12f, 0.12f)),
            ("Blu Ionio", new Color(0.14f, 0.36f, 0.62f)),
            ("Giallo Pietra", new Color(0.88f, 0.74f, 0.38f)),
            ("Verde Ulivo", new Color(0.28f, 0.44f, 0.24f)),
            ("Nero Notte", new Color(0.12f, 0.12f, 0.15f)),
            ("Argento", new Color(0.76f, 0.78f, 0.80f)),
            ("Amaranto", new Color(0.46f, 0.10f, 0.18f)),
        };
        internal static readonly (string name, Color color)[] s_wheelPaints =
        {
            ("Lega Argento", new Color(0.80f, 0.82f, 0.84f)),
            ("Nero Opaco", new Color(0.14f, 0.14f, 0.16f)),
            ("Oro Rally", new Color(0.85f, 0.68f, 0.22f)),
            ("Bronzo", new Color(0.56f, 0.42f, 0.26f)),
        };

        // ---- stato Bacheca Taglie (Maresciallo Greco) ----
        struct BountyContract
        {
            public string id, title, poi, desc;
            public Vector2 offset;
            public int count, weapon, reward;
        }
        static readonly BountyContract[] s_bounties =
        {
            new BountyContract { id = "b_cava", title = "Esattori alla Cava di Tufo", poi = "cava_tufo", offset = new Vector2(8f, -10f), count = 3, weapon = 336, reward = 300, desc = "Tre sgherri di Scrascia controllano un carico abusivo tra Cutrofiano e Melpignano." },
            new BountyContract { id = "b_soleto", title = "Corriere sotto la Guglia", poi = "soleto_guglia", offset = new Vector2(14f, -12f), count = 3, weapon = 346, reward = 350, desc = "Scagnozzi armati segnalati attorno alla Guglia di Raimondello a Soleto." },
            new BountyContract { id = "b_gallipoli", title = "Taglieggiatori al Porto", poi = "gallipoli_porto", offset = new Vector2(10f, -10f), count = 4, weapon = 346, reward = 450, desc = "Estorsori in azione sul molo di Gallipoli: il Maresciallo Greco chiede una mano." },
            new BountyContract { id = "b_copertino", title = "Banda al Castello di Copertino", poi = "copertino_castello", offset = new Vector2(64f, 18f), count = 4, weapon = 350, reward = 550, desc = "Nucleo armato de Li Fiacchi avvistato davanti al ponte del Castello di Copertino." },
        };
        int m_activeBounty = -1;
        bool m_bountyAlerted;
        readonly List<Ped> m_bountyTargets = new List<Ped>();
        readonly List<MissionMarker> m_bountyMarkers = new List<MissionMarker>();

        // Modalità missione (passo "bet")
        bool m_missionBetMode;
        int m_missionMinStake;
        string m_missionPrompt;
        bool m_missionBetDone;
        Action<bool, int> m_missionBetCallback;

        // Stili IMGUI
        GUIStyle m_boxTitle, m_header, m_label, m_small, m_center, m_button;

        void Awake() => Instance = this;

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        // ------------------------------------------------------------------ inizializzazione punti

        void BuildSpots()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
            m_built = true;

            // Sale Slot & Virtualini, bar/pasticceria, ferramenta, officine
            AddSpot("act_bet_galatina", "galatina_scommesse", "Sala Slot SalentoBet — Virtualini", "Galatina", new Vector2(-4f, -0.7f), ActivityType.Betting);
            AddSpot("act_bet_lecce", "lecce_scommesse", "Sala Slot SalentoBet Lecce", "Lecce", new Vector2(-4f, 0.7f), ActivityType.Betting);
            AddSpot("act_bet_maglie", "maglie_scommesse", "Sala Slot SalentoBet Maglie", "Maglie", new Vector2(-4f, -0.2f), ActivityType.Betting);

            AddSpot("act_food_pasticceria", "galatina_pasticceria", "Pasticceria De Paolis", "Galatina", new Vector2(-5.5f, -1.5f), ActivityType.Food);
            AddSpot("act_food_bar", "galatina_bar", "Bar Sport", "Galatina", new Vector2(6f, 1.5f), ActivityType.Food);
            AddSpot("act_food_lecce", "lecce_santoronzo", "Chiosco di Sant'Oronzo", "Lecce", new Vector2(-12f, -14f), ActivityType.Food);
            // il luogo sta sulla banchina, all'imbocco della passerella; si mangia davanti alla porta della sala, sul pontile (37 cm dal piano della terra)
            AddSpot("act_food_mare", "gallipoli_malechiaro", "Ristorante Malechiaro", "Gallipoli", new Vector2(-32.5f, 2.9f), ActivityType.Food, 0.37f);

            AddSpot("act_wpn_galatina", "galatina_ferramenta", "Ferramenta Mesciu Cosimo", "Galatina", new Vector2(3.6f, 1.8f), ActivityType.Weapons);
            AddSpot("act_wpn_gallipoli", "gallipoli_mercato", "Bottega del Porto", "Gallipoli", new Vector2(6f, -4f), ActivityType.Weapons);

            AddSpot("act_gar_galatina", "galatina_officina", "Officina Don Mimmo", "Galatina", new Vector2(-2.2f, 3.8f), ActivityType.Garage);
            AddSpot("act_gar_gallipoli", "gallipoli_officina", "Officina del Porto", "Gallipoli", new Vector2(-4.2f, -0.2f), ActivityType.Garage);

            AddSpot("act_bounty_galatina", "galatina_villa", "Bacheca Taglie — Maresciallo Greco", "Galatina", new Vector2(11f, -8f), ActivityType.Bounty);
            AddSpot("act_bounty_lecce", "lecce_santoronzo", "Bacheca Taglie — Lecce", "Lecce", new Vector2(14f, 10f), ActivityType.Bounty);

            foreach (var s in world.Data.pois.FindAll(Ferrovia.EStazione))
                if (world.TryGetPoi(s.id, out _, out var rs))
                {
                    Vector3 b = rs * Ferrovia.Banchina(s);
                    AddSpot("act_treno_" + s.town, s.id, s.name, world.Data.towns.Find(t => t.id == s.town)?.name ?? s.town, new Vector2(b.x, b.z), ActivityType.Train);
                }

            // I 10 Tamburelli della Taranta (collezionabili)
            AddCollectible("tamb_galatina_piazza", "galatina_piazza", "Tamburello di San Pietro",
                "Piazza San Pietro: il 29 giugno qui suonano i tamburelli della festa.", new Vector2(12f, 8f));
            AddCollectible("tamb_santa_caterina", "galatina_santa_caterina", "Tamburello di Santa Caterina",
                "Basilica di Santa Caterina: affreschi del Trecento voluti dagli Orsini del Balzo.", new Vector2(-14f, -10f));
            AddCollectible("tamb_soleto", "soleto_guglia", "Tamburello dei Diavoli",
                "Guglia di Soleto: la leggenda dice che fu alzata in una notte dai diavoli.", new Vector2(10f, -12f));
            AddCollectible("tamb_corigliano", "corigliano_castello", "Tamburello della Grecìa",
                "Corigliano d'Otranto: qui gli anziani parlano ancora il griko.", new Vector2(18f, -24f));
            AddCollectible("tamb_melpignano", "melpignano_convento", "Tamburello del Concertone",
                "Melpignano: ogni agosto qui ballano centomila persone fino all'alba.", new Vector2(-18f, -15f));
            AddCollectible("tamb_lecce_oronz", "lecce_santoronzo", "Tamburello di Sant'Oronzo",
                "Piazza Sant'Oronzo: il cuore barocco di Lecce.", new Vector2(14f, 12f));
            AddCollectible("tamb_lecce_porta", "lecce_porta_napoli", "Tamburello di Porta Napoli",
                "Porta Napoli: l'arco di trionfo che apre le strade verso la provincia.", new Vector2(12f, -6f));
            AddCollectible("tamb_gallipoli", "gallipoli_porto", "Tamburello dello Ionio",
                "Gallipoli: 'Caddhripuli', la città bella sul mare Ionio.", new Vector2(12f, -8f));
            AddCollectible("tamb_otranto", "otranto_castello", "Tamburello d'Oriente",
                "Castello di Otranto: la città più a est d'Italia.", new Vector2(22f, -35f));
            AddCollectible("tamb_leuca", "leuca_faro", "Tamburello de Finibus Terrae",
                "Faro di Leuca: dove lo Ionio incontra l'Adriatico.", new Vector2(-12f, -18f));

            RollVirtualBoard();
        }

        /// <param name="alto">Per i posti su un pontile: altezza dal piano della terra (lì sotto c'è il mare e la ricerca del posto libero porterebbe a riva).</param>
        void AddSpot(string id, string poi, string title, string town, Vector2 offset, ActivityType type, float alto = 0f)
        {
            var world = SalentoWorld.Instance;
            if (!world.TryGetPoi(poi, out var p, out _)) return;
            Vector3 wp = p + new Vector3(offset.x, 0f, offset.y);
            // in banchina il punto è già quello giusto, e la pensilina sopra lo farebbe spostare sui binari
            wp = alto > 0f ? Rilievo.A(wp) + Vector3.up * alto : type == ActivityType.Train ? Rilievo.A(wp) : world.FindFreeSpot(wp, 1f);
            var spot = new ActivitySpot
            {
                id = id, poi = poi, title = title, town = town, offset = offset, pesce = alto > 0f && type == ActivityType.Food,
                type = type, worldPos = wp, garage = world.Data.pois.Exists(x => x.id == poi && x.garage),
                marker = MissionMarker.Create(wp, 2.2f, MissionMarker.Kind.Activity, title)
            };
            m_spots.Add(spot);
        }

        void AddCollectible(string id, string poi, string title, string note, Vector2 offset)
        {
            var world = SalentoWorld.Instance;
            var save = MissionManager.Instance?.Save;
            if (!world.TryGetPoi(poi, out var p, out _)) return;
            Vector3 wp = world.FindFreeSpot(p + new Vector3(offset.x, 0f, offset.y), 0.8f);
            var c = new CollectibleSpot { id = id, poi = poi, title = title, note = note, offset = offset, worldPos = wp };
            if (save == null || !save.IsCollected(id))
                c.marker = MissionMarker.Create(wp, 1.2f, MissionMarker.Kind.Collectible, title);
            m_collectibles.Add(c);
        }

        // ------------------------------------------------------------------ API per MissionManager (passo "bet")

        public void OpenBettingForMission(int minStake, string prompt, Action<bool, int> onResolved)
        {
            m_missionBetMode = true;
            m_missionMinStake = Mathf.Max(5, minStake);
            m_missionPrompt = string.IsNullOrEmpty(prompt) ? "Gioca una schedina ai virtualini in sala slot!" : prompt;
            m_missionBetDone = false;
            m_missionBetCallback = onResolved;
            m_openSpot = null;
            m_betTab = 0;
            m_stake = Mathf.Max(m_stake, m_missionMinStake);
            ResetBetSim();
            RollVirtualBoard();
        }

        public void CancelMissionBet()
        {
            if (m_simRunning && m_simStake > 0 && MissionManager.Instance != null)
                MissionManager.Instance.Save.AddMoney(m_simStake); // rimborsa puntata se annullata a metà giro
            m_missionBetMode = false;
            m_missionBetDone = false;
            m_missionBetCallback = null;
            m_simRunning = false;
        }

        // ------------------------------------------------------------------ ciclo

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (!m_built) BuildSpots();

            var ped = Ped.Instance;
            var mm = MissionManager.Instance;
            if (ped == null || mm == null) return;
            if (ped.IsDead && m_openSpot != null) ClosePanel();
            if (m_shop.Active) m_shop.Tick();

            if (m_simRunning)
                UpdateSimulation();

            if (m_activeBounty >= 0)
                UpdateBounty(ped, mm);

            if (m_openSpot != null && !m_missionBetMode && !m_simRunning && Salento.Core.Comandi.Giu(KeyCode.Escape))
                ClosePanel();

            // raccogli Tamburelli della Taranta automaticamente (solo da vivo e senza menu aperti)
            Vector3 pp = ped.transform.position;
            if (!ped.IsDead && !PlayerController.UiOpen)
            {
                for (int i = 0; i < m_collectibles.Count; i++)
                {
                    var c = m_collectibles[i];
                    if (c.marker == null) continue;
                    float dx = pp.x - c.worldPos.x, dz = pp.z - c.worldPos.z;
                    if (dx * dx + dz * dz < 2.8f * 2.8f)
                    {
                        Destroy(c.marker.gameObject);
                        c.marker = null;
                        if (mm.Save.Collect(c.id, 200))
                        {
                            SalentoAudio.PlayUi("ui_ok");
                            int count = mm.Save.collectibles.Count;
                            int total = m_collectibles.Count;
                            mm.ShowBigMessage($"TAMBURELLO TROVATO ({count}/{total})", $"+ € 200 — {c.title}");
                            mm.ShowSubtitle(new DialogueLine { speaker = "Diario", text = c.note, duration = 6f });
                            if (count >= total)
                            {
                                mm.Save.AddMoney(3000);
                                mm.ShowBigMessage("TUTTI I TAMBURELLI TROVATI!", "+ € 3.000 — Maestro della Pizzica");
                            }
                        }
                    }
                }
            }

            if (!PlayerController.UiOpen && !IsOpen && mm.ActiveMission == null && !ped.IsDead)
            {
                var cand = FindNearbySpot(pp);
                // Negozi/Bar/Slot/Bacheca si aprono a piedi; solo l'Officina è accessibile anche da dentro l'auto
                if (cand != null && (cand.type != ActivityType.Garage || cand.garage) && ped.IsInCraft)
                    cand = null;
                else if (cand != null && (ped.IsInBoat || ped.IsInPlane))
                    cand = null;

                NearbySpot = cand;
                if (NearbySpot != null && Salento.Core.Comandi.Giu(interactKey) && NearbySpot.type == ActivityType.Garage
                    && ped.CurrentVehicle != null && !ped.CurrentVehicle.IsWrecked)
                {
                    // al volante si entra nell'officina vera: telecamera attorno all'auto e menu dei pezzi
                    m_shop.Open(NearbySpot.title, ped.CurrentVehicle, mm.Save);
                }
                else if (NearbySpot != null && Salento.Core.Comandi.Giu(interactKey) && NearbySpot.type == ActivityType.Betting
                         && SalaSlotInterno.Entra(NearbySpot))
                {
                    // nelle sale slot si entra a piedi: dentro si gioca alle slot, ai totem, alla cassa (SalaSlotInterno)
                    ped.TriggerInteract();
                }
                else if (NearbySpot != null && Salento.Core.Comandi.Giu(interactKey))
                {
                    ped.TriggerInteract();
                    SalentoAudio.PlayUi("hit");
                    m_openSpot = NearbySpot;
                    m_statusMsg = null;
                    m_foodTab = 0;
                    m_garageScroll = Vector2.zero;
                    if (m_openSpot.type == ActivityType.Betting)
                    {
                        ResetBetSim();
                        RollVirtualBoard();
                    }
                    else if (m_openSpot.type == ActivityType.Food && m_briscolaActive && m_briscolaSpotId != m_openSpot.id)
                    {
                        // Se si entra in un bar diverso, azzera la partita lasciata a metà altrove
                        m_briscolaActive = false;
                        m_briscolaOver = false;
                        m_briscolaLog = "";
                    }
                }
            }
            else
            {
                NearbySpot = null;
            }
        }

        ActivitySpot FindNearbySpot(Vector3 pp)
        {
            float r2 = interactRadius * interactRadius;
            for (int i = 0; i < m_spots.Count; i++)
            {
                var s = m_spots[i];
                float dx = pp.x - s.worldPos.x, dz = pp.z - s.worldPos.z;
                // anche in altezza: dentro la sala slot (sotto terra) il marcatore della porta di sopra non conta
                if (dx * dx + dz * dz <= r2 && Mathf.Abs(pp.y - s.worldPos.y) < 4f) return s;
            }
            return null;
        }

        /// <summary>Dentro la sala slot (SalaSlotInterno): apre il pannello della sala su una scheda
        /// (0 = virtualini di calcio, 1 = slot, 2 = Apette).</summary>
        public void ApriSala(ActivitySpot sala, int scheda)
        {
            if (sala == null || IsOpen) return;
            SalentoAudio.PlayUi("hit");
            m_openSpot = sala;
            m_statusMsg = null;
            m_betTab = Mathf.Clamp(scheda, 0, 2);
            ResetBetSim();
        }

        // ---- per gli schermi della sala slot (SalaSlotInterno)
        public static IReadOnlyList<string> SquadreVirtuali => s_teams;
        public static IReadOnlyList<string> PilotiApette => s_racers;

        /// <summary>La corsa delle Apette su cui il giocatore ha puntato, se c'è: copia le posizioni (0..1).</summary>
        public bool ApetteInTv(float[] posizioni)
        {
            if (!(m_simRunning && m_betTab == 2)) return false;
            for (int i = 0; i < posizioni.Length && i < m_racerPos.Length; i++) posizioni[i] = m_racerPos[i];
            return true;
        }


        void ClosePanel()
        {
            m_openSpot = null;
            m_simRunning = false;
            m_statusMsg = null;
        }

        // ------------------------------------------------------------------ treno

        string m_viaggio;      // scritta sullo schermo nero durante il viaggio; null = non si viaggia
        float m_nero;

        static float Km(ActivitySpot a, ActivitySpot b)
        {
            var w = SalentoWorld.Instance;
            var ta = w.Data.GetTown(a.id.Substring("act_treno_".Length));
            var tb = w.Data.GetTown(b.id.Substring("act_treno_".Length));
            return w.Projection.RealMetersBetween(ta.lat, ta.lon, tb.lat, tb.lon).magnitude / 1000f;
        }

        /// <summary>Biglietto: 4 euro più 70 centesimi al chilometro (chilometri veri, non quelli accorciati della mappa).</summary>
        static int Prezzo(float km) => 4 + Mathf.RoundToInt(km * 0.7f);

        /// <summary>Con le fermate, la littorina fa una quarantina di chilometri all'ora.</summary>
        static int Minuti(float km) => 5 + Mathf.RoundToInt(km * 1.5f);

        void DrawTrainUI(SalentoSave save)
        {
            GUILayout.Label("FERROVIE DEL SUD ESTREMO", m_boxTitle);
            GUILayout.Label($"Biglietteria di {m_openSpot.town} · dove vai?", m_small);
            GUILayout.Space(8);
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0)
            {
                GUILayout.Label("Ti stanno cercando: il capostazione non ti fa salire. Prima semina la polizia.", m_center);
                return;
            }
            var qui = m_openSpot;
            var mete = m_spots.FindAll(s => s.type == ActivityType.Train && s != qui);
            mete.Sort((a, b) => string.Compare(a.town, b.town, StringComparison.CurrentCulture));
            for (int i = 0; i < mete.Count; i++)
            {
                if (i % 3 == 0) GUILayout.BeginHorizontal();      // tre per riga: con 19 stazioni, a due non ci stanno
                float km = Km(qui, mete[i]);
                if (PadMenu.Pulsante($"<b>{mete[i].town}</b>\n€ {Prezzo(km)} · {Minuti(km)} min", m_button, GUILayout.Height(46), GUILayout.MinWidth(200)))
                {
                    if (save.TrySpend(Prezzo(km))) { StartCoroutine(Viaggia(qui, mete[i])); ClosePanel(); GUIUtility.ExitGUI(); }
                    SetStatus("Non hai abbastanza soldi per il biglietto!");
                }
                if (i % 3 == 2 || i == mete.Count - 1) GUILayout.EndHorizontal();
            }
        }

        System.Collections.IEnumerator Viaggia(ActivitySpot da, ActivitySpot a)
        {
            float km = Km(da, a);
            m_viaggio = $"{da.town}  →  {a.town}";
            SalentoAudio.PlayUi("ui_ok");
            for (m_nero = 0f; m_nero < 1f; m_nero += Time.unscaledDeltaTime * 2f) yield return null;
            m_nero = 1f;
            yield return null;      // lo schermo nero si vede prima che il gioco si fermi a costruire il paese
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            world.LoadTownsAround(a.worldPos, 50f);
            yield return new WaitForSecondsRealtime(1.2f);
            if (ped != null && !ped.IsDead)
            {
                var cc = ped.GetComponent<CharacterController>();
                if (cc != null) cc.enabled = false;
                world.TryGetPoi(a.poi, out _, out var rot);
                ped.transform.SetPositionAndRotation(Rilievo.A(a.worldPos) + Vector3.up * 0.4f, rot);
                if (cc != null) cc.enabled = true;
                Physics.SyncTransforms();
                if (SalentoAtmosphere.Instance != null)
                {
                    int ora = Mathf.RoundToInt(SalentoAtmosphere.Instance.Hours * 60f) + Minuti(km);
                    SalentoGame.SetHour(ora / 60 % 24, ora % 60);
                }
            }
            for (; m_nero > 0f; m_nero -= Time.unscaledDeltaTime * 2f) yield return null;
            m_viaggio = null;
        }

        void DrawViaggio(float W, float H)
        {
            GUI.color = new Color(0f, 0f, 0f, m_nero);
            GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
            GUI.color = new Color(1f, 1f, 1f, m_nero);
            GUI.Label(new Rect(0, H * 0.44f, W, 60), m_viaggio, m_boxTitle);
            GUI.color = Color.white;
        }

        // ------------------------------------------------------------------ logica Sala Slot & Virtualini

        void ResetBetSim()
        {
            m_simRunning = false;
            m_simResolved = false;
            m_simProgress = 0f;
            m_simHomeGoals = m_simAwayGoals = 0;
            m_simTicker = "";
            for (int i = 0; i < 4; i++) m_racerPos[i] = 0f;
            m_raceWinner = -1;
        }

        void RollVirtualBoard()
        {
            var used = new HashSet<int>();
            for (int i = 0; i < m_matches.Length; i++)
            {
                int a = NextUnique(used, s_teams.Length);
                int b = NextUnique(used, s_teams.Length);
                float strength = UnityEngine.Random.Range(-0.35f, 0.35f);
                float o1 = Mathf.Round(Mathf.Clamp(2.1f - strength * 1.4f, 1.4f, 3.8f) * 10f) / 10f;
                float o2 = Mathf.Round(Mathf.Clamp(2.4f + strength * 1.4f, 1.5f, 4.2f) * 10f) / 10f;
                float ox = Mathf.Round(UnityEngine.Random.Range(2.8f, 3.5f) * 10f) / 10f;
                float ov = Mathf.Round(UnityEngine.Random.Range(1.7f, 2.3f) * 10f) / 10f;
                float og = Mathf.Round(UnityEngine.Random.Range(1.6f, 2.2f) * 10f) / 10f;
                m_matches[i] = new VirtualMatch
                {
                    home = s_teams[a], away = s_teams[b],
                    odd1 = o1, oddX = ox, odd2 = o2, oddOver = ov, oddGoal = og
                };
            }
            m_selectedMatch = 0;
            m_selectedPick = 0;
        }

        static int NextUnique(HashSet<int> used, int max)
        {
            for (int k = 0; k < 40; k++)
            {
                int v = UnityEngine.Random.Range(0, max);
                if (used.Add(v)) return v;
            }
            return 0;
        }

        void StartVirtualFootball()
        {
            var save = MissionManager.Instance.Save;
            int stake = m_missionBetMode ? Mathf.Max(m_stake, m_missionMinStake) : m_stake;
            if (!save.TrySpend(stake)) { SetStatus("Non hai abbastanza soldi per questa puntata!"); return; }

            var m = m_matches[m_selectedMatch];
            float p1 = 1f / m.odd1, px = 1f / m.oddX, p2 = 1f / m.odd2;
            float sum = p1 + px + p2;
            float r = UnityEngine.Random.value * sum;
            int outcome = r < p1 ? 0 : (r < p1 + px ? 1 : 2);

            if (outcome == 0) { m_simFinalHome = UnityEngine.Random.Range(1, 5); m_simFinalAway = UnityEngine.Random.Range(0, m_simFinalHome); }
            else if (outcome == 1) { m_simFinalHome = m_simFinalAway = UnityEngine.Random.Range(0, 3); }
            else { m_simFinalAway = UnityEngine.Random.Range(1, 5); m_simFinalHome = UnityEngine.Random.Range(0, m_simFinalAway); }

            bool won;
            float odd;
            switch (m_selectedPick)
            {
                case 0: won = outcome == 0; odd = m.odd1; break;
                case 1: won = outcome == 1; odd = m.oddX; break;
                case 2: won = outcome == 2; odd = m.odd2; break;
                case 3: won = (m_simFinalHome + m_simFinalAway) >= 3; odd = m.oddOver; break;
                default: won = m_simFinalHome > 0 && m_simFinalAway > 0; odd = m.oddGoal; break;
            }

            m_simWon = won;
            m_simPayout = won ? Mathf.RoundToInt(stake * odd) : 0;
            m_simStake = stake;
            m_simMatchHome = m.home;
            m_simMatchAway = m.away;
            m_simProgress = 0f;
            m_simHomeGoals = m_simAwayGoals = 0;
            m_simResolved = false;
            m_simRunning = true;
            m_simTicker = $"VIRTUALINO #{m_virtualRound} — Fischio d'inizio! {m.home} - {m.away}";
        }

        void StartSlotSpin()
        {
            var save = MissionManager.Instance.Save;
            int stake = m_missionBetMode ? Mathf.Max(m_stake, m_missionMinStake) : m_stake;
            if (!save.TrySpend(stake)) { SetStatus("Non hai abbastanza soldi per girare la slot!"); return; }

            // Estrazione bilanciata (~92% RTP: divertente ma senza diventare stampante infinita di soldi!)
            float roll = UnityEngine.Random.value;
            int payout = 0;
            if (roll < 0.008f)
            {
                m_slotFinal[0] = m_slotFinal[1] = m_slotFinal[2] = 5; // 777 JACKPOT!
                payout = stake * 20;
            }
            else if (roll < 0.033f)
            {
                m_slotFinal[0] = m_slotFinal[1] = m_slotFinal[2] = 4; // 3x TARANTA
                payout = stake * 10;
            }
            else if (roll < 0.115f)
            {
                int sym = UnityEngine.Random.Range(0, 4);
                m_slotFinal[0] = m_slotFinal[1] = m_slotFinal[2] = sym; // 3 uguali
                payout = stake * (sym >= 2 ? 4 : 3);
            }
            else if (roll < 0.28f)
            {
                int sym = UnityEngine.Random.Range(0, 5);
                int other = (sym + UnityEngine.Random.Range(1, 5)) % 5;
                m_slotFinal[0] = sym; m_slotFinal[1] = sym; m_slotFinal[2] = other; // 2 uguali
                payout = Mathf.RoundToInt(stake * 1.4f);
            }
            else
            {
                int a = UnityEngine.Random.Range(0, s_slotSymbols.Length);
                int b = (a + UnityEngine.Random.Range(1, 3)) % s_slotSymbols.Length;
                int c = (b + UnityEngine.Random.Range(1, 3)) % s_slotSymbols.Length;
                m_slotFinal[0] = a; m_slotFinal[1] = b; m_slotFinal[2] = c;
                payout = 0;
            }

            m_simStake = stake;
            m_simPayout = payout;
            m_simWon = payout > 0;
            m_simProgress = 0f;
            m_slotAnimTimer = 0f;
            m_simResolved = false;
            m_simRunning = true;
            m_simTicker = "I rulli girano... incrocia le dita!";
        }

        void StartApetteBet()
        {
            var save = MissionManager.Instance.Save;
            int stake = m_missionBetMode ? Mathf.Max(m_stake, m_missionMinStake) : m_stake;
            if (!save.TrySpend(stake)) { SetStatus("Non hai abbastanza soldi per questa puntata!"); return; }

            float sum = 0f;
            for (int i = 0; i < 4; i++) sum += 1f / s_racerOdds[i];
            float r = UnityEngine.Random.value * sum;
            m_raceWinner = 3;
            for (int i = 0; i < 4; i++)
            {
                float p = 1f / s_racerOdds[i];
                if (r < p) { m_raceWinner = i; break; }
                r -= p;
            }
            for (int i = 0; i < 4; i++)
            {
                m_racerPos[i] = 0f;
                m_racerSpeed[i] = i == m_raceWinner ? 0.295f : UnityEngine.Random.Range(0.20f, 0.245f);
            }
            m_simWon = m_raceWinner == m_selectedRacer;
            m_simPayout = m_simWon ? Mathf.RoundToInt(stake * s_racerOdds[m_selectedRacer]) : 0;
            m_simStake = stake;
            m_simProgress = 0f;
            m_simResolved = false;
            m_simRunning = true;
            m_simTicker = "Virtualino Apette — Motori accesi... VIA!";
        }

        void UpdateSimulation()
        {
            if (m_betTab == 0)
            {
                m_simProgress += Time.deltaTime / 3.4f;
                int minute = Mathf.Clamp(Mathf.FloorToInt(m_simProgress * 90f), 1, 90);
                int hNow = Mathf.Min(m_simFinalHome, Mathf.FloorToInt(m_simProgress * (m_simFinalHome + 0.65f)));
                int aNow = Mathf.Min(m_simFinalAway, Mathf.FloorToInt(m_simProgress * (m_simFinalAway + 0.45f)));
                var m = m_matches[m_selectedMatch];
                if (hNow > m_simHomeGoals)
                {
                    m_simHomeGoals = hNow;
                    m_simTicker = $"{minute}' — GOOOL {m.home}! ({m_simHomeGoals}-{m_simAwayGoals})";
                }
                else if (aNow > m_simAwayGoals)
                {
                    m_simAwayGoals = aNow;
                    m_simTicker = $"{minute}' — GOOOL {m.away}! ({m_simHomeGoals}-{m_simAwayGoals})";
                }
                else if (minute == 45)
                {
                    m_simTicker = $"45' — Intervallo virtualino: {m.home} {m_simHomeGoals} - {m_simAwayGoals} {m.away}";
                }

                if (m_simProgress >= 1f)
                {
                    m_simHomeGoals = m_simFinalHome;
                    m_simAwayGoals = m_simFinalAway;
                    m_virtualRound++;
                    FinishSim($"Finale virtualino: {m.home} {m_simFinalHome} - {m_simFinalAway} {m.away}");
                }
            }
            else if (m_betTab == 1)
            {
                m_simProgress += Time.deltaTime;
                m_slotAnimTimer += Time.deltaTime;
                if (m_slotAnimTimer >= 0.08f)
                {
                    m_slotAnimTimer = 0f;
                    for (int i = 0; i < 3; i++)
                    {
                        float stopAt = 0.85f + i * 0.65f;
                        m_slotDisplay[i] = m_simProgress >= stopAt
                            ? m_slotFinal[i]
                            : (m_slotDisplay[i] + 1) % s_slotSymbols.Length;
                    }
                }
                if (m_simProgress >= 2.35f)
                {
                    for (int i = 0; i < 3; i++) m_slotDisplay[i] = m_slotFinal[i];
                    string combo = $"{s_slotSymbols[m_slotFinal[0]]} · {s_slotSymbols[m_slotFinal[1]]} · {s_slotSymbols[m_slotFinal[2]]}";
                    FinishSim($"Slot [{combo}]");
                }
            }
            else if (m_betTab == 2)
            {
                m_simProgress += Time.deltaTime;
                int leader = 0;
                for (int i = 0; i < 4; i++)
                {
                    float jitter = Mathf.Sin(m_simProgress * (3.5f + i) + i * 2f) * 0.02f;
                    float maxPos = i == m_raceWinner ? 1f : 0.96f;
                    m_racerPos[i] = Mathf.Clamp(m_racerPos[i] + (m_racerSpeed[i] + jitter) * Time.deltaTime, 0f, maxPos);
                    if (m_racerPos[i] > m_racerPos[leader]) leader = i;
                }
                m_simTicker = $"In testa: {s_racers[leader]}!";
                if (m_racerPos[m_raceWinner] >= 1f || m_simProgress > 4.2f)
                {
                    m_racerPos[m_raceWinner] = 1f;
                    FinishSim($"Traguardo! Vince {s_racers[m_raceWinner]}!");
                }
            }
        }

        void FinishSim(string headline)
        {
            m_simRunning = false;
            m_simResolved = true;
            MissionManager.Instance.Save.RecordBet(m_simStake, m_simPayout);
            m_simTicker = m_simWon
                ? $"{headline} — CASSA! + € {m_simPayout:N0}"
                : $"{headline} — Persa (- € {m_simStake:N0})";
            if (m_missionBetMode) m_missionBetDone = true;
        }

        void SetStatus(string msg)
        {
            m_statusMsg = msg;
            m_statusUntil = Time.time + 3.5f;
        }

        // ------------------------------------------------------------------ interfaccia IMGUI

        void InitStyles()
        {
            if (m_boxTitle != null) return;
            m_boxTitle = new GUIStyle(GUI.skin.label) { fontSize = 24, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, richText = true };
            m_boxTitle.normal.textColor = new Color(1f, 0.85f, 0.25f);
            m_header = new GUIStyle(GUI.skin.label) { fontSize = 18, fontStyle = FontStyle.Bold, richText = true, wordWrap = true };
            m_header.normal.textColor = Color.white;
            m_label = new GUIStyle(GUI.skin.label) { fontSize = 15, richText = true, wordWrap = true };
            m_label.normal.textColor = Color.white;
            m_small = new GUIStyle(GUI.skin.label) { fontSize = 13, fontStyle = FontStyle.Italic, richText = true, wordWrap = true };
            m_small.normal.textColor = new Color(0.85f, 0.88f, 0.92f);
            m_center = new GUIStyle(GUI.skin.label) { fontSize = 19, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, richText = true, wordWrap = true };
            m_center.normal.textColor = Color.white;
            m_button = new GUIStyle(GUI.skin.button) { fontSize = 14, fontStyle = FontStyle.Bold, richText = true };
        }

        void OnGUI()
        {
            var mm = MissionManager.Instance;
            if (mm == null || SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            InitStyles();

            float W = Screen.width, H = Screen.height;

            if (NearbySpot != null && !IsOpen && mm.NearbyAvailableMission == null)
            {
                string sub = NearbySpot.type switch
                {
                    ActivityType.Betting => "Gioca ai virtualini di calcio, alle slot o alle Apette",
                    ActivityType.Food => NearbySpot.pesce ? "Cucina di mare, sull'acqua" : "Cibo salentino, caffè in ghiaccio e Tavolo di Briscola",
                    ActivityType.Weapons => "Attrezzi e difesa personale",
                    ActivityType.Bounty => "Incarichi rapidi e taglie del Maresciallo Greco",
                    ActivityType.Train => "Prendi il treno per un altro paese",
                    _ => Ped.Instance != null && Ped.Instance.IsInVehicle
                        ? "Vernice, pezzi ed elaborazioni per questo mezzo"
                        : NearbySpot.garage ? "Ripara o noleggia un mezzo — per le modifiche entra con l'auto dalla serranda"
                        : "Ripara o noleggia un mezzo — al volante: vernice, pezzi, motore"
                };
                DrawShadow(new Rect(W * 0.2f, H * 0.62f, W * 0.6f, 68),
                    $"<color=#d8a6ff><b>{NearbySpot.title}</b></color> — {sub}\nPremi <b>{Salento.Core.Comandi.Nome(interactKey)}</b> per entrare", m_center);
            }

            if (m_activeBounty >= 0 && !IsOpen && mm.ActiveMission == null)
            {
                int alive = CountAliveBountyTargets();
                var bc = s_bounties[m_activeBounty];
                DrawShadow(new Rect(W * 0.2f, H * 0.08f, W * 0.6f, 44),
                    $"<color=#ff9e66><b>TAGLIA:</b></color> {bc.title} — bersagli rimasti: <b>{alive}</b> (+ € {bc.reward})", m_center);
            }

            if (m_viaggio != null) { DrawViaggio(W, H); return; }
            if (m_shop.Active) { m_shop.Draw(); return; }
            if (!IsOpen) return;

            float pw = Mathf.Min(760f, W * 0.88f);
            float ph = Mathf.Min(580f, H * 0.88f);
            var rect = new Rect((W - pw) * 0.5f, (H - ph) * 0.5f, pw, ph);
            GUI.Box(rect, "");
            GUI.Box(rect, "");

            PadMenu.Inizio(m_missionBetMode ? (object)"scommessa_missione" : m_openSpot);
            GUILayout.BeginArea(new Rect(rect.x + 18, rect.y + 14, rect.width - 36, rect.height - 28));
            if (m_missionBetMode || (m_openSpot != null && m_openSpot.type == ActivityType.Betting))
                DrawBettingUI(mm.Save);
            else if (m_openSpot.type == ActivityType.Food)
                DrawFoodUI(mm.Save);
            else if (m_openSpot.type == ActivityType.Weapons)
                DrawWeaponsUI(mm.Save);
            else if (m_openSpot.type == ActivityType.Bounty)
                DrawBountyUI(mm.Save);
            else if (m_openSpot.type == ActivityType.Train)
                DrawTrainUI(mm.Save);
            else
                DrawGarageUI(mm.Save);

            if (!string.IsNullOrEmpty(m_statusMsg) && Time.time < m_statusUntil)
            {
                GUILayout.Space(4);
                GUILayout.Label($"<color=#ffd24d>{m_statusMsg}</color>", m_center);
            }

            GUILayout.FlexibleSpace();
            GUILayout.BeginHorizontal();
            GUILayout.Label($"Portafoglio: <b><color=#7CFC00>€ {mm.Save.money:N0}</color></b>", m_header);
            GUILayout.FlexibleSpace();
            if (m_missionBetMode)
            {
                if (m_missionBetDone && !m_simRunning && PadMenu.Pulsante("Continua missione →", m_button, GUILayout.Width(210), GUILayout.Height(34)))
                {
                    var cb = m_missionBetCallback;
                    bool won = m_simWon;
                    int pay = m_simPayout;
                    m_missionBetMode = false;
                    m_missionBetCallback = null;
                    cb?.Invoke(won, pay);
                }
            }
            else if (!m_simRunning && PadMenu.Pulsante("Esci [" + (PadMenu.Attivo ? Salento.Core.Comandi.Nome(KeyCode.Escape) : "Esc") + "]", m_button,
                         GUILayout.Width(150), GUILayout.Height(32)))
            {
                ClosePanel();
            }
            GUILayout.EndHorizontal();
            GUILayout.EndArea();
            PadMenu.Fine();
        }

        // ---- UI Sala Slot & Virtualini ----

        void DrawBettingUI(SalentoSave save)
        {
            GUILayout.Label("SALA SLOT SALENTOBET — SLOT & VIRTUALINI", m_boxTitle);
            if (m_missionBetMode)
                GUILayout.Label($"<color=#9fd8ff><b>MISSIONE:</b> {m_missionPrompt} (puntata minima € {m_missionMinStake})</color>", m_center);
            else
                GUILayout.Label($"Giocate: {save.betsPlaced}  ·  Vinte: {save.betsWon}  ·  Bilancio: {(save.totalBetProfit >= 0 ? "+" : "")}€ {save.totalBetProfit:N0}", m_small);

            GUILayout.Space(8);
            GUI.enabled = !m_simRunning;
            GUILayout.BeginHorizontal();
            if (TabButton("Virtualini (Calcio)", m_betTab == 0)) { m_betTab = 0; ResetBetSim(); }
            if (TabButton("Slot Machine", m_betTab == 1)) { m_betTab = 1; ResetBetSim(); }
            if (TabButton("Virtualini Apette", m_betTab == 2)) { m_betTab = 2; ResetBetSim(); }
            GUILayout.EndHorizontal();
            GUI.enabled = true;

            GUILayout.Space(10);

            if (m_betTab == 0) DrawVirtualiniTab();
            else if (m_betTab == 1) DrawSlotMachineTab();
            else DrawApetteTab();

            if (!string.IsNullOrEmpty(m_simTicker))
            {
                GUILayout.Space(8);
                string col = m_simResolved ? (m_simWon ? "#7CFC00" : "#ff7b7b") : "#ffd24d";
                GUILayout.Label($"<color={col}>{m_simTicker}</color>", m_center);
            }
        }

        void DrawVirtualiniTab()
        {
            GUILayout.Label($"<b>VIRTUALINI — Giornata #{m_virtualRound}</b>  <color=#cccccc>(1 Casa · X Pari · 2 Ospite · OV Over 2.5 · GG Gol)</color>", m_label);
            GUILayout.Space(4);
            GUI.enabled = !m_simRunning;
            for (int i = 0; i < m_matches.Length; i++)
            {
                var m = m_matches[i];
                GUILayout.BeginHorizontal();
                string prefix = i == m_selectedMatch ? "<color=#ffd24d>▶ </color>" : "   ";
                GUILayout.Label($"{prefix}<b>{m.home}</b> - <b>{m.away}</b>", m_label, GUILayout.Width(250));
                PickBtn(i, 0, $"1 {m.odd1:0.0}");
                PickBtn(i, 1, $"X {m.oddX:0.0}");
                PickBtn(i, 2, $"2 {m.odd2:0.0}");
                PickBtn(i, 3, $"OV {m.oddOver:0.0}");
                PickBtn(i, 4, $"GG {m.oddGoal:0.0}");
                GUILayout.EndHorizontal();
            }
            GUILayout.Space(8);
            DrawStakeRow();
            GUILayout.Space(8);
            GUILayout.BeginHorizontal();
            if (PadMenu.Pulsante("Prossimi virtualini", m_button, GUILayout.Width(175), GUILayout.Height(34)))
            {
                ResetBetSim();
                RollVirtualBoard();
            }
            GUILayout.FlexibleSpace();
            var sel = m_matches[m_selectedMatch];
            float odd = m_selectedPick switch
            {
                0 => sel.odd1, 1 => sel.oddX, 2 => sel.odd2, 3 => sel.oddOver, _ => sel.oddGoal
            };
            int pot = Mathf.RoundToInt(m_stake * odd);
            if (PadMenu.Pulsante($"Gioca virtualino € {m_stake} (vinci € {pot})", m_button, GUILayout.Width(340), GUILayout.Height(34)))
                StartVirtualFootball();
            GUILayout.EndHorizontal();
            GUI.enabled = true;

            if (m_simRunning || m_simResolved)
            {
                GUILayout.Space(6);
                int min = Mathf.Clamp(Mathf.RoundToInt(m_simProgress * 90f), 0, 90);
                string hName = string.IsNullOrEmpty(m_simMatchHome) ? sel.home : m_simMatchHome;
                string aName = string.IsNullOrEmpty(m_simMatchAway) ? sel.away : m_simMatchAway;
                GUILayout.Box($"<b><color=#ffd24d>[LIVE]</color>  {hName}  {m_simHomeGoals} - {m_simAwayGoals}  {aName}</b>   ({min}')", m_center, GUILayout.Height(36));
            }
        }

        void PickBtn(int matchIdx, int pick, string label)
        {
            bool active = m_selectedMatch == matchIdx && m_selectedPick == pick;
            string txt = active ? $"<color=#ffd24d>[{label}]</color>" : label;
            if (PadMenu.Pulsante(txt, m_button, GUILayout.Height(28)))
            {
                m_selectedMatch = matchIdx;
                m_selectedPick = pick;
            }
        }

        void DrawSlotMachineTab()
        {
            GUILayout.Label("<b>SLOT «LA TARANTA D'ORO»</b> — 3 simboli uguali = grande vincita, 2 uguali = 1.4x!", m_label);
            GUILayout.Label("777 = 20x (JACKPOT!) · TARANTA = 10x · PASTICCIOTTO / TAMBURELLO = 4x · LIMONE / CAMPANA = 3x", m_small);
            GUILayout.Space(12);
            GUILayout.BeginHorizontal();
            for (int i = 0; i < 3; i++)
            {
                string sym = s_slotSymbols[m_slotDisplay[i]];
                string col = sym == "777" ? "#ff5555" : sym == "TARANTA" ? "#ffd24d" : "#9fd8ff";
                GUILayout.Box($"\n<color={col}><b>{sym}</b></color>\n", m_center, GUILayout.Height(80));
            }
            GUILayout.EndHorizontal();
            GUILayout.Space(10);
            GUI.enabled = !m_simRunning;
            DrawStakeRow();
            GUILayout.Space(10);
            if (PadMenu.Pulsante($"GIRA LA SLOT (€ {m_stake})", m_button, GUILayout.Height(40)))
                StartSlotSpin();
            GUI.enabled = true;
        }

        void DrawApetteTab()
        {
            GUILayout.Label("<b>VIRTUALINI APETTE</b> — Scegli il pilota sulla schermata della sala:", m_label);
            GUILayout.Space(4);
            GUI.enabled = !m_simRunning;
            for (int i = 0; i < 4; i++)
            {
                GUILayout.BeginHorizontal();
                bool sel = i == m_selectedRacer;
                string btn = sel ? $"<color=#ffd24d>▶ {s_racers[i]} ({s_racerOdds[i]:0.0}x)</color>" : $"{s_racers[i]} ({s_racerOdds[i]:0.0}x)";
                if (PadMenu.Pulsante(btn, m_button, GUILayout.Width(280), GUILayout.Height(28)))
                    m_selectedRacer = i;

                int blocks = Mathf.RoundToInt(m_racerPos[i] * 22f);
                string track = new string('=', blocks) + "▶" + new string('.', Mathf.Max(0, 22 - blocks)) + "|";
                GUILayout.Label($"<color=#9fd8ff>{track}</color>", m_label);
                GUILayout.EndHorizontal();
            }
            GUILayout.Space(8);
            DrawStakeRow();
            GUILayout.Space(8);
            int pot = Mathf.RoundToInt(m_stake * s_racerOdds[m_selectedRacer]);
            if (PadMenu.Pulsante($"Punta € {m_stake} su {s_racers[m_selectedRacer]} (vinci € {pot})", m_button, GUILayout.Height(36)))
                StartApetteBet();
            GUI.enabled = true;
        }

        void DrawStakeRow()
        {
            GUILayout.BeginHorizontal();
            GUILayout.Label("Puntata:", m_label, GUILayout.Width(72));
            for (int i = 0; i < s_stakes.Length; i++)
            {
                int v = s_stakes[i];
                if (m_missionBetMode && v < m_missionMinStake) continue;
                string txt = m_stake == v ? $"<color=#ffd24d>[€{v}]</color>" : $"€{v}";
                if (PadMenu.Pulsante(txt, m_button, GUILayout.Height(28))) m_stake = v;
            }
            GUILayout.EndHorizontal();
        }

        // ---- UI Pasticceria, Bar & Briscola Salentina ----

        void DrawFoodUI(SalentoSave save)
        {
            GUILayout.Label(m_openSpot.title.ToUpperInvariant(), m_boxTitle);
            GUILayout.Space(4);
            if (m_openSpot.pesce) { DrawPesceUI(save); return; }
            GUILayout.BeginHorizontal();
            if (TabButton("Bancone (Cibo & Caffè)", m_foodTab == 0)) m_foodTab = 0;
            if (TabButton("Tavolo di Briscola", m_foodTab == 1)) m_foodTab = 1;
            GUILayout.EndHorizontal();
            GUILayout.Space(8);

            if (m_foodTab == 1)
            {
                DrawBriscolaUI(save);
                return;
            }

            GUILayout.Label("Sapori veri del Salento — mangia per recuperare vita (e col caffè in ghiaccio corri più veloce!).", m_small);
            GUILayout.Space(8);

            var ped = Ped.Instance;
            FoodRow(save, ped, "Pasticciotto caldo De Paolis", "Crema calda, pasta frolla (+35 Vita)", 5, 35, false, true);
            FoodRow(save, ped, "Caffè Quinta in ghiaccio", "Con latte di mandorla (+25 Vita + 30s scatto veloce!)", 4, 25, true, false);
            FoodRow(save, ped, "Rustico leccese", "Sfoglia, besciamella e pomodoro (+50 Vita)", 6, 50, false, false);
            FoodRow(save, ped, "Birra Ruffo ghiacciata", "Na Ruffo e passa la calura (+20 Vita)", 5, 20, false, false);
            FoodRow(save, ped, "Pranzo completo salentino", "Orecchiette, ciceri e tria, dolce (Vita al 100%)", 15, 200, false, false);

            GUILayout.Space(10);
            if (ped != null)
                GUILayout.Label($"Vita attuale: <b>{Mathf.CeilToInt(ped.Health)} / {Mathf.CeilToInt(ped.MaxHealth)}</b>  ·  Pasticciotti mangiati: <b>{save.pasticciottiEaten}</b>", m_label);
        }

        /// <summary>Il menu del ristorante sull'acqua di Gallipoli.</summary>
        void DrawPesceUI(SalentoSave save)
        {
            GUILayout.Label("Cucina di mare, sul pontile. Si mangia per recuperare vita.", m_small);
            GUILayout.Space(8);
            var ped = Ped.Instance;
            FoodRow(save, ped, "Ricci di mare", "Aperti al momento, col pane (+30 Vita)", 10, 30, false, false);
            FoodRow(save, ped, "Crudo di gambero viola", "Di Gallipoli, olio e limone (+40 Vita)", 14, 40, false, false);
            FoodRow(save, ped, "Linguine allo scoglio", "Cozze, vongole e gamberi (+60 Vita)", 14, 60, false, false);
            FoodRow(save, ped, "Pranzo di pesce completo", "Antipasti, primo, frittura e dolce (Vita al 100%)", 30, 200, false, false);
            FoodRow(save, ped, "Caffè in ghiaccio", "Con latte di mandorla (+25 Vita + 30s scatto veloce!)", 5, 25, true, false);
            GUILayout.Space(10);
            if (ped != null)
                GUILayout.Label($"Vita attuale: <b>{Mathf.CeilToInt(ped.Health)} / {Mathf.CeilToInt(ped.MaxHealth)}</b>", m_label);
        }

        // ---- Minigioco Briscola Salentina (40 carte napoletane, 1v1 contro Gino / anziani del bar) ----

        static string CardLabel(BriscolaCard c)
        {
            string r = c.rank switch { 1 => "Asso", 8 => "Fante", 9 => "Cavallo", 10 => "Re", _ => c.rank.ToString() };
            int pt = s_rankPoints[c.rank];
            string pts = pt > 0 ? $" ({pt}pt)" : "";
            return $"<color={s_suitColors[c.suit]}><b>{r} di {s_suitNames[c.suit]}</b>{pts}</color>";
        }

        void StartBriscola(SalentoSave save)
        {
            if (!save.TrySpend(m_briscolaStake)) { SetStatus("Non hai abbastanza soldi per questa puntata!"); return; }
            m_deck.Clear();
            for (int s = 0; s < 4; s++)
                for (int r = 1; r <= 10; r++)
                    m_deck.Add(new BriscolaCard { suit = s, rank = r });
            // Fisher-Yates shuffle
            for (int i = m_deck.Count - 1; i > 0; i--)
            {
                int j = UnityEngine.Random.Range(0, i + 1);
                var tmp = m_deck[i]; m_deck[i] = m_deck[j]; m_deck[j] = tmp;
            }
            m_playerHand.Clear();
            m_cpuHand.Clear();
            for (int i = 0; i < 3; i++)
            {
                m_playerHand.Add(DrawCard());
                m_cpuHand.Add(DrawCard());
            }
            m_trumpCard = m_deck[0]; // fondo mazzo visibile (briscola)
            m_playerPts = 0;
            m_cpuPts = 0;
            m_playerLeads = true;
            m_cpuLedCardReady = false;
            m_briscolaActive = true;
            m_briscolaOver = false;
            m_briscolaSpotId = m_openSpot != null ? m_openSpot.id : null;
            m_briscolaLog = $"Nuova partita! Briscola: {CardLabel(m_trumpCard)} — Tocca a te!";
            m_ginoQuip = Looks.PlayerModel == 7
                ? "Zi' Ntoni: «Ssèttate, Gino. Osce te mparu comu se perde.»"
                : Rivale + ": «Mena Uccio, famme vidire se a Turinu t'ài scordatu la briscula!»";
        }

        BriscolaCard DrawCard()
        {
            int idx = m_deck.Count - 1;
            var c = m_deck[idx];
            m_deck.RemoveAt(idx);
            return c;
        }

        bool FirstWinsTrick(BriscolaCard lead, BriscolaCard reply)
        {
            int tr = m_trumpCard.suit;
            if (reply.suit == lead.suit)
                return s_rankPower[lead.rank] > s_rankPower[reply.rank];
            if (reply.suit == tr)
                return false;
            return true;
        }

        int PickCpuCard(bool responding, BriscolaCard playerCard)
        {
            int tr = m_trumpCard.suit;
            if (!responding)
            {
                // di mano: gioca la carta di minor valore non-briscola
                int best = 0, bestScore = 999;
                for (int i = 0; i < m_cpuHand.Count; i++)
                {
                    var c = m_cpuHand[i];
                    int sc = s_rankPoints[c.rank] * 3 + (c.suit == tr ? 25 : 0) + s_rankPower[c.rank];
                    if (sc < bestScore) { bestScore = sc; best = i; }
                }
                return best;
            }

            // di risposta: se sul tavolo ci sono punti (o un carico), prova a prendere con la carta più economica
            int pPts = s_rankPoints[playerCard.rank];
            int winIdx = -1, winCost = 999;
            for (int i = 0; i < m_cpuHand.Count; i++)
            {
                var c = m_cpuHand[i];
                if (!FirstWinsTrick(playerCard, c))
                {
                    int cost = (c.suit == tr ? 20 : 0) + s_rankPoints[c.rank] * 2 + s_rankPower[c.rank];
                    if (pPts >= 4 || (c.suit == playerCard.suit && s_rankPoints[c.rank] >= 2))
                    {
                        if (cost < winCost) { winCost = cost; winIdx = i; }
                    }
                }
            }
            if (winIdx >= 0) return winIdx;

            // altrimenti liscia con la carta più bassa non-briscola
            int dump = 0, dumpScore = 999;
            for (int i = 0; i < m_cpuHand.Count; i++)
            {
                var c = m_cpuHand[i];
                int sc = s_rankPoints[c.rank] * 4 + (c.suit == tr ? 35 : 0) + s_rankPower[c.rank];
                if (sc < dumpScore) { dumpScore = sc; dump = i; }
            }
            return dump;
        }

        void PlayBriscolaCard(SalentoSave save, int handIdx)
        {
            if (!m_briscolaActive || m_briscolaOver || handIdx < 0 || handIdx >= m_playerHand.Count) return;

            var pCard = m_playerHand[handIdx];
            m_playerHand.RemoveAt(handIdx);

            BriscolaCard cCard;
            bool playerWonTrick;
            if (m_playerLeads)
            {
                int ci = PickCpuCard(true, pCard);
                cCard = m_cpuHand[ci];
                m_cpuHand.RemoveAt(ci);
                playerWonTrick = FirstWinsTrick(pCard, cCard);
            }
            else
            {
                cCard = m_cpuLedCard;
                m_cpuLedCardReady = false;
                playerWonTrick = !FirstWinsTrick(cCard, pCard);
            }

            int trickPts = s_rankPoints[pCard.rank] + s_rankPoints[cCard.rank];
            if (playerWonTrick)
            {
                m_playerPts += trickPts;
                m_playerLeads = true;
                m_briscolaLog = $"Tu: {CardLabel(pCard)} vs {Rivale}: {CardLabel(cCard)} → <color=#7CFC00><b>Prendi tu (+{trickPts} pt)!</b></color>";
                m_ginoQuip = trickPts >= 10
                    ? Rivale + ": «Mannaggia! M'ài pijatu lu caricu!»"
                    : Rivale + ": «Bona presa, " + Looks.PlayerName + "... ma la partita è longa!»";
            }
            else
            {
                m_cpuPts += trickPts;
                m_playerLeads = false;
                m_briscolaLog = $"Tu: {CardLabel(pCard)} vs {Rivale}: {CardLabel(cCard)} → <color=#ff8888><b>Prende {Rivale} (+{trickPts} pt)</b></color>";
                m_ginoQuip = trickPts >= 10
                    ? Rivale + ": «A casa mia! Stu caricu è miu!»"
                    : Rivale + ": «Liscio... e me la piju iu!»";
            }

            // pesca dal mazzo (chi ha preso pesca per primo)
            if (m_deck.Count >= 2)
            {
                if (m_playerLeads) { m_playerHand.Add(DrawCard()); m_cpuHand.Add(DrawCard()); }
                else { m_cpuHand.Add(DrawCard()); m_playerHand.Add(DrawCard()); }
            }

            if (m_playerHand.Count == 0)
            {
                m_briscolaOver = true;
                m_briscolaActive = false;
                bool won = m_playerPts > 60;
                bool draw = m_playerPts == 60;
                int payout = won ? m_briscolaStake * 2 : draw ? m_briscolaStake : 0;
                save.RecordBriscola(m_briscolaStake, payout, won);
                string lastTrick = $"Ultima mano — Tu: {CardLabel(pCard)} vs {Rivale}: {CardLabel(cCard)}\n";
                m_briscolaLog = lastTrick + (won
                    ? $"<color=#7CFC00><b>HAI VINTO {m_playerPts} a {m_cpuPts}! (+ € {payout})</b></color>"
                    : draw
                        ? $"<color=#ffd24d><b>PAREGGIO 60 a 60! Puntata restituita (€ {payout})</b></color>"
                        : $"<color=#ff7b7b><b>Vince {Rivale} {m_cpuPts} a {m_playerPts} (- € {m_briscolaStake})</b></color>");
                m_ginoQuip = won
                    ? Rivale + ": «Te si' imparatu bbuenu! Caffè pagatu!»"
                    : Rivale + ": «Ah! A Sampietru la briscula la cumandamu nui!»";
            }
            else if (!m_playerLeads)
            {
                // Gino gioca la prima carta della nuova mano
                int ci = PickCpuCard(false, default);
                m_cpuLedCard = m_cpuHand[ci];
                m_cpuHand.RemoveAt(ci);
                m_cpuLedCardReady = true;
            }
        }

        void DrawBriscolaUI(SalentoSave save)
        {
            GUILayout.Label("<b>TAVOLO DI BRISCOLA SALENTINA</b> — 40 carte napoletane, vince chi supera i 60 punti (su 120)!", m_label);
            GUILayout.Label($"Partite giocate: <b>{save.briscolaPlayed}</b>  ·  Vinte: <b>{save.briscolaWon}</b>", m_small);
            GUILayout.Space(6);

            if (!m_briscolaActive)
            {
                if (!string.IsNullOrEmpty(m_briscolaLog))
                {
                    GUILayout.Box(m_briscolaLog, m_center, GUILayout.Height(56));
                    GUILayout.Label(m_ginoQuip, m_small);
                    GUILayout.Space(6);
                }
                GUILayout.BeginHorizontal();
                GUILayout.Label("Puntata:", m_label, GUILayout.Width(72));
                for (int i = 0; i < s_briscolaStakes.Length; i++)
                {
                    int v = s_briscolaStakes[i];
                    string lbl = m_briscolaStake == v ? $"<color=#ffd24d>[€{v}]</color>" : $"€{v}";
                    if (PadMenu.Pulsante(lbl, m_button, GUILayout.Height(28))) m_briscolaStake = v;
                }
                GUILayout.EndHorizontal();
                GUILayout.Space(10);
                if (PadMenu.Pulsante($"Siediti e dai le carte (€ {m_briscolaStake} → vinci € {m_briscolaStake * 2})", m_button, GUILayout.Height(40)))
                    StartBriscola(save);
                return;
            }

            GUILayout.BeginHorizontal();
            GUILayout.Box($"Briscola: {CardLabel(m_trumpCard)}\nCarte nel mazzo: <b>{m_deck.Count}</b>", m_center, GUILayout.Height(52));
            GUILayout.Box($"TU: <b><color=#7CFC00>{m_playerPts} pt</color></b>   vs   GINO: <b><color=#ff9e66>{m_cpuPts} pt</color></b>", m_center, GUILayout.Height(52));
            GUILayout.EndHorizontal();
            GUILayout.Space(6);

            if (m_cpuLedCardReady)
                GUILayout.Box($"Sul tavolo — {Rivale} ha calato: {CardLabel(m_cpuLedCard)}  (rispondi con una carta!)", m_center, GUILayout.Height(36));
            else
                GUILayout.Box("Tocca a te calare la prima carta della mano!", m_center, GUILayout.Height(36));

            GUILayout.Space(6);
            GUILayout.Label("<b>Le tue carte:</b>", m_label);
            GUILayout.BeginHorizontal();
            for (int i = 0; i < m_playerHand.Count; i++)
            {
                if (PadMenu.Pulsante($"\n{CardLabel(m_playerHand[i])}\n", m_button, GUILayout.Height(64)))
                {
                    PlayBriscolaCard(save, i);
                    break;
                }
            }
            GUILayout.EndHorizontal();

            GUILayout.Space(6);
            if (!string.IsNullOrEmpty(m_briscolaLog)) GUILayout.Label(m_briscolaLog, m_label);
            if (!string.IsNullOrEmpty(m_ginoQuip)) GUILayout.Label($"<i>{m_ginoQuip}</i>", m_small);
        }

        void FoodRow(SalentoSave save, Ped ped, string name, string desc, int cost, float heal, bool caffeine, bool pasticciotto)
        {
            GUILayout.BeginHorizontal();
            GUILayout.Label($"<b>{name}</b> — <color=#cccccc>{desc}</color>", m_label);
            bool fullHp = ped != null && ped.Health >= ped.MaxHealth - 0.5f;
            bool blocked = fullHp && !caffeine && !pasticciotto;
            GUI.enabled = !blocked;
            if (PadMenu.Pulsante(blocked ? "Vita piena" : $"€ {cost}", m_button, GUILayout.Width(96), GUILayout.Height(30)))
            {
                if (!save.TrySpend(cost))
                {
                    SetStatus("Non hai abbastanza soldi!");
                }
                else
                {
                    if (ped != null)
                    {
                        ped.Health = Mathf.Min(ped.MaxHealth, ped.Health + heal);
                        if (caffeine)
                        {
                            var pc = ped.GetComponent<PlayerController>();
                            if (pc != null) pc.speedBoostUntil = Time.time + 30f;
                        }
                    }
                    if (pasticciotto) { save.pasticciottiEaten++; save.Store(); }
                    string hpTxt = ped != null ? $" Vita: {Mathf.CeilToInt(ped.Health)}" : "";
                    SetStatus(caffeine ? "Caffè in ghiaccio bevuto! Scatto veloce per 30 secondi!" : $"{name} gustato!{hpTxt}");
                }
            }
            GUI.enabled = true;
            GUILayout.EndHorizontal();
            GUILayout.Space(4);
        }

        // ---- UI Ferramenta / Armeria ----

        void DrawWeaponsUI(SalentoSave save)
        {
            GUILayout.Label(m_openSpot.title.ToUpperInvariant(), m_boxTitle);
            GUILayout.Label("Quello che compri resta tuo: puoi tornare qui a cambiarlo gratis quando vuoi.", m_small);
            GUILayout.Space(10);

            var ped = Ped.Instance;
            WeaponRow(save, ped, 0, "Pugni", "Sempre pronti (12 danni)", 0);
            WeaponRow(save, ped, 336, "Mazza", "Colpo secco da vicino (28 danni)", 50);
            WeaponRow(save, ped, 346, "Pistola", "Precisa, media distanza (22 danni)", 250);
            WeaponRow(save, ped, 350, "Doppietta", "Micidiale a corto raggio (5×16 = 80 danni)", 600);
            WeaponRow(save, ped, 352, "Mitraglietta", "Raffica rapidissima (10 danni/colpo)", 1200);
            WeaponRow(save, ped, 357, "Fucile da caccia", "Lunga distanza, altissimo danno (75 danni)", 1500);

            GUILayout.Space(8);
            GUILayout.BeginHorizontal();
            bool hasArmor = save.maxHealthBonus >= 50;
            bool fullArmor = hasArmor && ped != null && ped.Health >= 149.5f;
            GUILayout.Label("<b>Giubbotto rinforzato</b> — <color=#cccccc>Porta la Vita massima a 150 e ti cura al massimo</color>", m_label);
            GUI.enabled = !fullArmor;
            if (PadMenu.Pulsante(fullArmor ? "Integro (150)" : (hasArmor ? "Ricarica € 100" : "€ 300"), m_button, GUILayout.Width(145), GUILayout.Height(30)))
            {
                int price = hasArmor ? 100 : 300;
                if (!save.TrySpend(price))
                {
                    SetStatus("Non hai abbastanza soldi!");
                }
                else
                {
                    save.maxHealthBonus = 50;
                    save.Store();
                    if (ped != null) { ped.MaxHealth = 150f; ped.Health = 150f; }
                    SetStatus("Giubbotto indossato! Vita 150 / 150.");
                }
            }
            GUI.enabled = true;
            GUILayout.EndHorizontal();
        }

        void WeaponRow(SalentoSave save, Ped ped, int id, string name, string desc, int cost)
        {
            bool owned = save.HasWeapon(id);
            bool equipped = ped != null && ped.Weapon == id;
            GUILayout.BeginHorizontal();
            GUILayout.Label($"<b>{name}</b> — <color=#cccccc>{desc}</color>", m_label);
            string btn = equipped ? "<color=#7CFC00>Equipaggiata</color>" : owned ? "Equipaggia" : $"Compra € {cost}";
            if (PadMenu.Pulsante(btn, m_button, GUILayout.Width(145), GUILayout.Height(28)) && !equipped)
            {
                bool ok = true;
                if (!owned)
                {
                    if (!save.TrySpend(cost)) { SetStatus("Non hai abbastanza soldi!"); ok = false; }
                    else save.OwnWeapon(id);
                }
                if (ok)
                {
                    if (ped != null) ped.Weapon = id;
                    save.SetEquippedWeapon(id);
                    SetStatus($"Hai equipaggiato: {name}");
                }
            }
            GUILayout.EndHorizontal();
            GUILayout.Space(3);
        }

        // ---- UI Officina, Garage & Tuning Don Mimmo ----

        void DrawGarageUI(SalentoSave save)
        {
            GUILayout.Label(m_openSpot.title.ToUpperInvariant(), m_boxTitle);
            GUILayout.Space(4);

            var ped = Ped.Instance;
            Car nearest = (ped != null && ped.CurrentVehicle != null && !ped.CurrentVehicle.IsWrecked)
                ? ped.CurrentVehicle
                : FindNearestCar(ped != null ? ped.transform.position : m_openSpot.worldPos, 18f);

            m_garageScroll = GUILayout.BeginScrollView(m_garageScroll, GUILayout.ExpandHeight(true));
            GUILayout.Label("Ripara il mezzo qui davanti o noleggiane uno salentino (esce già con le tue elaborazioni).\n"
                + "<color=#ffd24d>Per verniciare, montare pezzi ed elaborare il motore: torna qui al volante e premi "
                + Salento.Core.Comandi.Nome(interactKey) + ".</color>", m_small);
            GUILayout.Space(6);

            GUILayout.BeginHorizontal();
            string carInfo = nearest != null
                ? $"<b>Ripara {VehicleCatalog.GetName(nearest.Model) ?? "veicolo vicino"}</b> (stato {Mathf.RoundToInt(nearest.Health / Mathf.Max(1f, nearest.MaxHealth) * 100f)}%)"
                : "<b>Ripara veicolo vicino</b> — <color=#aaaaaa>Porta un'auto qui davanti</color>";
            GUILayout.Label(carInfo, m_label);
            GUI.enabled = nearest != null && nearest.Health < nearest.MaxHealth - 5f;
            if (PadMenu.Pulsante("Ripara € 40", m_button, GUILayout.Width(135), GUILayout.Height(30)))
            {
                if (!save.TrySpend(40)) { SetStatus("Servono € 40!"); }
                else { nearest.Repair(); SetStatus("Come nuova! Don Mimmo ha fatto il miracolo."); }
            }
            GUI.enabled = true;
            GUILayout.EndHorizontal();

            GUILayout.Space(8);
            GUILayout.Label("<b>Noleggio mezzi salentini:</b>", m_header);
            GarageVehicleRow(save, 462, "Piaggo Vespetta 125", "Agile nei vicoli del centro", 25);
            GarageVehicleRow(save, 600, "Piaggo Apetta Car", "Tre ruote, mille storie", 35);
            GarageVehicleRow(save, 401, "Fiet Cinquino", "Piccola, entra in ogni vicolo", 40);
            GarageVehicleRow(save, 410, "Fiet Pandora", "La macchina di casa, va ovunque", 50);
            GarageVehicleRow(save, 407, "Fiet Pandora 4x4", "Per le strade bianche tra gli ulivi", 70);
            GarageVehicleRow(save, 466, "Lancetta Epsilon", "Sportiva anni '90, grinta da rally", 95);
            GarageVehicleRow(save, 516, "Alfa Remo 157", "Veloce sulle statali", 120);
            GarageVehicleRow(save, 411, "Alfa Remo Duettino", "Scoperta, per la litoranea al tramonto", 160);
            GarageVehicleRow(save, 418, "Fiet Ducatone", "Furgone robusto da carico", 140);
            GarageVehicleRow(save, 531, "Lamborghina Trattore R1", "Lento ma inarrestabile", 180);
            GarageVehicleRow(save, 521, "Ducatti Monstro", "Moto sportiva per la litoranea", 200);
            GarageVehicleRow(save, 580, "Maserotti Cinqueporte", "Lusso e 215+ km/h in Piazza San Pietro", 450);
            GarageVehicleRow(save, 413, "Ferruri Testadura", "Bassa, larga e cattiva", 600);
            GUILayout.EndScrollView();
        }

        // ---- UI & Logica Bacheca Taglie (Maresciallo Greco) ----

        void DrawBountyUI(SalentoSave save)
        {
            GUILayout.Label("BACHECA TAGLIE — MARESCIALLO GRECO", m_boxTitle);
            GUILayout.Label($"Incarichi rapidi contro Li Fiacchi sparsi nei paesi · Completate: <b>{save.bountiesCompleted}</b>", m_small);
            GUILayout.Space(8);

            if (m_activeBounty >= 0)
            {
                var cur = s_bounties[m_activeBounty];
                GUILayout.Box($"<b>TAGLIA IN CORSO:</b> {cur.title}\n{cur.desc}\nBersagli rimasti: <b>{CountAliveBountyTargets()}</b> · Ricompensa: <color=#7CFC00><b>€ {cur.reward}</b></color>", m_center, GUILayout.Height(84));
                GUILayout.Space(10);
                if (PadMenu.Pulsante("Abbandona taglia attiva", m_button, GUILayout.Height(34)))
                {
                    ClearBounty();
                    SetStatus("Taglia annullata.");
                }
                return;
            }

            for (int i = 0; i < s_bounties.Length; i++)
            {
                var b = s_bounties[i];
                GUILayout.BeginHorizontal();
                GUILayout.Label($"<b>{b.title}</b> ({b.count} bersagli)\n<color=#cccccc>{b.desc}</color>", m_label);
                if (PadMenu.Pulsante($"Accetta\n+ € {b.reward}", m_button, GUILayout.Width(120), GUILayout.Height(46)))
                {
                    StartBounty(i);
                    ClosePanel();
                }
                GUILayout.EndHorizontal();
                GUILayout.Space(6);
            }
        }

        void StartBounty(int idx)
        {
            ClearBounty();
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || ped == null) return;
            var b = s_bounties[idx];
            if (!world.TryGetPoi(b.poi, out var basePos, out _)) return;

            m_activeBounty = idx;
            m_bountyAlerted = false;
            Vector3 center = basePos + new Vector3(b.offset.x, 0f, b.offset.y);
            for (int i = 0; i < b.count; i++)
            {
                Vector3 p = center + Quaternion.Euler(0, i * 360f / b.count, 0) * Vector3.forward * 3.2f;
                p = world.FindFreeSpot(p, 0.7f) + Vector3.up * 0.2f;
                var ai = PedAI.Spawn(124 + (i % 4), p, Quaternion.identity);
                ai.gameObject.AddComponent<BountyTargetTag>();
                if (b.weapon > 0) ai.MyPed.Weapon = b.weapon;
                ai.StartIdling(); // restano al punto della taglia finche' il giocatore non si avvicina
                m_bountyTargets.Add(ai.MyPed);
                var mk = MissionMarker.Follow(ai.MyPed.transform, MissionMarker.Kind.Enemy);
                if (mk != null) m_bountyMarkers.Add(mk);
            }
            SalentoAudio.PlayUi("ui_ok");
            var mm = MissionManager.Instance;
            if (mm != null)
                mm.ShowBigMessage("TAGLIA ACCETTATA", $"{b.title} (+ € {b.reward})");
        }

        void UpdateBounty(Ped player, MissionManager mm)
        {
            if (player.IsDead || mm.ActiveMission != null)
            {
                if (mm.ActiveMission != null)
                    mm.ShowSubtitle(new DialogueLine { speaker = "Maresciallo Greco", text = "Taglia sospesa durante la missione principale.", duration = 3.5f });
                ClearBounty();
                return;
            }
            if (!m_bountyAlerted)
            {
                Vector3 pp = player.transform.position;
                bool trigger = false;
                for (int i = 0; i < m_bountyTargets.Count; i++)
                {
                    var t = m_bountyTargets[i];
                    if (t == null || t.IsDead) continue;
                    if (t.Health < t.MaxHealth || Vector3.Distance(pp, t.transform.position) < 55f)
                    {
                        trigger = true;
                        break;
                    }
                }
                if (trigger)
                {
                    m_bountyAlerted = true;
                    for (int i = 0; i < m_bountyTargets.Count; i++)
                    {
                        var t = m_bountyTargets[i];
                        var ai = t != null ? t.GetComponent<PedAI>() : null;
                        if (ai != null) ai.StartChasing(player);
                    }
                }
            }
            // rimuove subito il marker rosso dai bersagli eliminati
            for (int i = 0; i < m_bountyTargets.Count && i < m_bountyMarkers.Count; i++)
            {
                if ((m_bountyTargets[i] == null || m_bountyTargets[i].IsDead) && m_bountyMarkers[i] != null)
                {
                    Destroy(m_bountyMarkers[i].gameObject);
                    m_bountyMarkers[i] = null;
                }
            }
            if (CountAliveBountyTargets() == 0)
            {
                var b = s_bounties[m_activeBounty];
                mm.Save.bountiesCompleted++;
                mm.Save.AddMoney(b.reward);
                SalentoAudio.PlayUi("ui_ok");
                mm.ShowBigMessage("TAGLIA COMPLETATA!", $"+ € {b.reward} — {b.title}");
                ClearBounty();
            }
        }

        int CountAliveBountyTargets()
        {
            int n = 0;
            for (int i = 0; i < m_bountyTargets.Count; i++)
                if (m_bountyTargets[i] != null && !m_bountyTargets[i].IsDead) n++;
            return n;
        }

        void ClearBounty()
        {
            for (int i = 0; i < m_bountyMarkers.Count; i++)
                if (m_bountyMarkers[i] != null) Destroy(m_bountyMarkers[i].gameObject);
            m_bountyMarkers.Clear();
            for (int i = 0; i < m_bountyTargets.Count; i++)
                if (m_bountyTargets[i] != null) Destroy(m_bountyTargets[i].gameObject, 3f);
            m_bountyTargets.Clear();
            m_activeBounty = -1;
        }

        void GarageVehicleRow(SalentoSave save, int model, string name, string desc, int cost)
        {
            GUILayout.BeginHorizontal();
            GUILayout.Label($"<b>{name}</b> — <color=#cccccc>{desc}</color>", m_label);
            if (PadMenu.Pulsante($"€ {cost}", m_button, GUILayout.Width(110), GUILayout.Height(26)))
            {
                if (!save.TrySpend(cost))
                {
                    SetStatus("Non hai abbastanza soldi!");
                }
                else
                {
                    Vector3 sp = SalentoWorld.Instance.FindFreeSpot(m_openSpot.worldPos + new Vector3(0f, 0f, 5f), 2.5f);
                    var car = Car.Create(model, sp, TrafficManager.LungoLaVia(sp, Quaternion.identity));
                    if (save.carTurboLevel > 0 || save.carArmorLevel > 0 || save.carHandlingLevel > 0)
                        car.ApplyTuning(save.carTurboLevel, save.carArmorLevel, save.carHandlingLevel);
                    save.ApplySavedCarModules(car);
                    if (save.carPaintIdx >= 0 && save.carPaintIdx < s_paints.Length)
                        car.Paint(s_paints[save.carPaintIdx].color);
                    if (save.carWheelIdx >= 0 && save.carWheelIdx < s_wheelPaints.Length)
                        car.PaintWheels(s_wheelPaints[save.carWheelIdx].color);
                    if (MissionManager.Instance != null)
                        MissionManager.Instance.ShowBigMessage(name.ToUpperInvariant(), $"Pronta qui fuori! Premi {Salento.Core.Comandi.Nome(KeyCode.F)} per salire");
                    ClosePanel();
                }
            }
            GUILayout.EndHorizontal();
            GUILayout.Space(2);
        }

        static Car FindNearestCar(Vector3 pos, float maxDist)
        {
            Car best = null;
            float bestD = maxDist;
            for (int i = 0; i < Car.All.Count; i++)
            {
                var c = Car.All[i];
                // Solo veicoli parcheggiati e liberi (mai traffico in movimento o gazzelle con agenti a bordo!)
                if (c == null || c.IsWrecked || c.Driver != null) continue;
                float d = Vector3.Distance(c.transform.position, pos);
                if (d < bestD) { bestD = d; best = c; }
            }
            return best;
        }

        bool TabButton(string text, bool active) =>
            PadMenu.Pulsante(active ? $"<color=#ffd24d>[ {text} ]</color>" : text, m_button, GUILayout.Height(30));

        static void DrawShadow(Rect r, string text, GUIStyle style)
        {
            var c = style.normal.textColor;
            style.normal.textColor = new Color(0, 0, 0, 0.85f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), text, style);
            style.normal.textColor = c;
            GUI.Label(r, text, style);
        }
    }
}
