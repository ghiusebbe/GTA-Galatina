using System.Collections.Generic;
using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Auto su commissione: Don Mimmo vuole tre auto, il telefono dice quali, in che paese e in che via (MissionHUD.Telefono.cs). Quelle
    /// ferme le mette qui, nella via giusta; quella che gira la chiede al traffico. Va bene qualsiasi auto rubata di quel modello. Si porta
    /// sotto la sua serranda (OfficinaGarage) e paga secondo com'è ridotta. Che cosa chiede e quanto paga: ListaAuto.cs. Oppure la si ridà al
    /// padrone: CavalloDiRitorno.cs.
    /// </summary>
    public class AutoSuCommissione : MonoBehaviour
    {
        public static AutoSuCommissione Instance { get; private set; }

        /// <summary>L'officina che compra: quella di Gallipoli no.</summary>
        public const string Officina = "galatina_officina";

        const float Compare = 220f, Sparisce = 320f;     // l'auto ferma c'è già quando ci si avvicina, e prima che nascano le altre parcheggiate
        const float SiVede = 60f;                        // da qui la freccia dice "è questa"
        const float Testimoni = 22f, Antifurto = 7f;
        const int NomeLungo = 30;                        // oltre, il nome della via sul telefono non si legge

        /// <summary>Una voce della lista nel mondo: i posti della sua via, l'auto messa lì e la freccia sopra quella vista.</summary>
        class Cerca
        {
            public AutoCercata voce;
            public TownData paese;
            public readonly List<(Vector3 p, Quaternion r)> posti = new List<(Vector3, Quaternion)>();
            public Car messa;
            public MissionMarker freccia;
            public float dopo;                           // prima di quest'ora non ne arriva un'altra
            public int pieni;                            // quante volte non ha trovato posto
        }

        readonly List<Cerca> m_cerca = new List<Cerca>();
        List<AutoCercata> m_lista;                       // quella del salvataggio per cui è fatta m_cerca: se cambia si rifà
        float m_prossimo;
        Vector3 m_consegna;
        bool m_haConsegna;

        Car m_mia;                                       // il mezzo che sto guidando
        AutoCercata m_voce;                              // la voce a cui corrisponde, se c'è
        Car m_suona; float m_suonaFino, m_colpo;
        string m_avviso; float m_avvisoFino;
        string m_testo, m_testoChi; int m_testoPaga = -1; bool m_testoStelle;

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        static SalentoSave Save => MissionManager.Instance != null ? MissionManager.Instance.Save : null;

        /// <summary>Don Mimmo compra: è in rubrica e la missione che apre la lista è fatta.</summary>
        static bool Compra
        {
            get
            {
                var save = Save;
                if (save == null) return false;
                foreach (var c in Telefono.Contatti)
                    if (!string.IsNullOrEmpty(c.lista)) return save.IsCompleted(c.lista) && Telefono.InRubrica(c, save, Telefono.SonoGino);
                return false;
            }
        }

        /// <summary>C'è una lista da guardare sul telefono.</summary>
        public static bool Aperta => Instance != null && Compra && Save.listaAuto.Count > 0;

        /// <summary>Sto guidando un'auto della lista e non ho altro da fare.</summary>
        bool Porto => m_voce != null && !m_voce.fatta && m_mia != null && !m_mia.IsWrecked && m_haConsegna && MissionManager.Instance.ActiveMission == null
            && (SalentoJobs.Instance == null || !SalentoJobs.Instance.Active);

        /// <summary>Dove si porta l'auto che sto guidando (per le mappe), null se non è della lista.</summary>
        public Vector3? Target => Porto ? (DalPadrone ? CavalloDiRitorno.Instance.Posto : m_consegna) : (Vector3?)null;

        /// <summary>L'auto che sto guidando va all'appuntamento col padrone invece che in officina.</summary>
        bool DalPadrone => CavalloDiRitorno.Instance != null && CavalloDiRitorno.Instance.Porta(m_mia);

        void Update()
        {
            var w = SalentoWorld.Instance;
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (w == null || !w.IsBuilt || mm == null || me == null || TrafficManager.Network == null) return;

            if (me.CurrentVehicle != m_mia)
            {
                m_mia = me.CurrentVehicle;
                m_voce = Voce(m_mia);
                m_testoPaga = -1;
                if (CavalloDiRitorno.Instance != null && CavalloDiRitorno.Instance.Ripresa(m_mia, m_voce))
                {
                    if (m_voce != null) m_voce.presa = m_mia;
                    foreach (var c in m_cerca) if (c.voce == m_voce) c.messa = m_mia;       // finché ce l'ho io, nella sua via non ne arriva un'altra
                }
                else if (m_voce != null && m_mia != m_voce.presa) Rubata(m_mia, me);
                else if (m_voce != null && CavalloDiRitorno.Instance != null) CavalloDiRitorno.Instance.Torna(m_mia, m_voce);
            }
            if (m_suona != null)
            {
                if (Time.time > m_suonaFino || m_suona.IsWrecked) m_suona = null;
                else if (Time.time > m_colpo) { m_colpo = Time.time + 0.75f; SalentoAudio.PlayHorn(m_suona.transform.position); }
            }

            if (Time.time < m_prossimo) return;
            m_prossimo = Time.time + 0.5f;
            Giro(w, me, mm);
        }

        /// <summary>La voce della lista a cui corrisponde un'auto: conta il modello, ma dev'essere rubata.</summary>
        AutoCercata Voce(Car car)
        {
            if (car == null || car.nonRubata || car.IsWrecked || !Compra) return null;
            foreach (var a in Save.listaAuto)
                if (!a.fatta && a.model == car.Model) return CavalloDiRitorno.Nasconde(a) && !CavalloDiRitorno.Instance.Quella(car) ? null : a;     // una uguale è già nascosta
            return null;
        }

        // ------------------------------------------------------------------ le auto in strada

        void Giro(SalentoWorld w, Ped me, MissionManager mm)
        {
            TrafficManager.Chiesto = 0;
            if (!Compra || mm.ActiveMission != null) { Frecce(null); return; }
            if (!m_haConsegna && w.TryGetPoi(Officina, out var o, out var verso)) { m_consegna = Rilievo.A(o + verso * Vector3.forward * 6.5f); m_haConsegna = true; }

            var save = mm.Save;
            if (save.listaAuto.Count == 0)
            {
                save.listaAuto = ListaAuto.Nuova(Random.Range(1, int.MaxValue), save.listeAuto, Paesi(w), Modelli(m_lista));
                if (save.listaAuto.Count == 0) { m_prossimo = Time.time + 60f; return; }
                save.Store();
                Avvisa(save.listeAuto == 0 ? "Don Mimmo cerca tre auto: la lista è sul telefono" : "Don Mimmo ti ha mandato un'altra lista", 7f);
                SalentoAudio.PlayUi("ui_ok");
            }
            if (m_lista != save.listaAuto) Prepara(w, save.listaAuto);

            Vector3 io = me.transform.position;
            foreach (var c in m_cerca)
            {
                if (c.voce.fatta) { Togli(c.freccia); c.freccia = null; continue; }
                if (CavalloDiRitorno.Nasconde(c.voce)) { Togli(c.freccia); c.freccia = null; c.messa = null; c.dopo = Time.time + 60f; continue; }
                if (c.voce.gira) FaiPassare(w, c, io);
                else Parcheggia(c, io);
                Indica(c, me, io);
            }
        }

        static List<int> Modelli(List<AutoCercata> lista)
        {
            var m = new List<int>();
            if (lista != null) foreach (var a in lista) m.Add(a.model);
            return m;
        }

        /// <summary>I paesi dal più vicino all'officina, con le vie dove si può lasciare un'auto: quelle col nome e lunghe almeno una sessantina di metri.</summary>
        List<(string, List<string>)> Paesi(SalentoWorld w)
        {
            var paesi = new List<TownData>(w.Data.towns);
            paesi.Sort((a, b) => (w.GetTownCenter(a.id) - m_consegna).sqrMagnitude.CompareTo((w.GetTownCenter(b.id) - m_consegna).sqrMagnitude));
            var diChi = new Dictionary<OsmWay, TownData>();
            foreach (var t in paesi) if (w.TryGetOsmTown(t.id, out var osm)) foreach (var via in osm.ways) diChi[via] = t;
            var vie = new Dictionary<TownData, Dictionary<string, int>>();
            foreach (var sw in TrafficManager.Network.sidewalks)
            {
                if (string.IsNullOrEmpty(sw.via.name) || sw.via.name.Length > NomeLungo || !ParkedVehicles.SiParcheggia(sw.halfWidth, sw.via) || !diChi.TryGetValue(sw.via, out var t) || w.FuoriPaese(t, sw.pos) > 0f) continue;
                if (!vie.TryGetValue(t, out var sue)) vie[t] = sue = new Dictionary<string, int>();
                sue.TryGetValue(sw.via.name, out int n);
                sue[sw.via.name] = n + 1;
            }
            var buoni = new List<(string, List<string>)>();
            foreach (var t in paesi)
            {
                if (!vie.TryGetValue(t, out var sue)) continue;
                var lunghe = new List<string>();
                foreach (var v in sue) if (v.Value >= 5) lunghe.Add(v.Key);
                if (lunghe.Count > 0) buoni.Add((t.id, lunghe));
            }
            return buoni;
        }

        void Prepara(SalentoWorld w, List<AutoCercata> lista)
        {
            Frecce(null);
            foreach (var c in m_cerca) if (c.messa != null) ParkedVehicles.Abbandonata(c.messa);
            m_cerca.Clear();
            m_lista = lista;
            foreach (var a in lista)
            {
                var c = new Cerca { voce = a, paese = w.Data.towns.Find(t => t.id == a.paese) };
                if (c.paese == null) { a.paese = "galatina"; a.gira = true; c.paese = w.Data.towns.Find(t => t.id == a.paese); }    // la mappa è cambiata da quando si è salvato
                if (!a.gira)
                {
                    foreach (var sw in TrafficManager.Network.sidewalks)
                    {
                        if (sw.via.name != a.via || !ParkedVehicles.SiParcheggia(sw.halfWidth, sw.via) || w.FuoriPaese(c.paese, sw.pos) > 0f) continue;
                        for (int lato = -1; lato <= 1; lato += 2)
                            if (ParkedVehicles.Accostata(w, sw, lato, 0.55f, out var p, out var r)) c.posti.Add((p, r));
                    }
                    if (c.posti.Count == 0) a.gira = true;       // in quella via non ci si può più fermare: la guida qualcuno
                    else
                    {
                        // prima i posti a metà della via, dove porta la mappa: chi arriva lì la vede
                        Vector3 mezzo = c.posti[c.posti.Count / 2].p;
                        c.posti.Sort((x, y) => (x.p - mezzo).sqrMagnitude.CompareTo((y.p - mezzo).sqrMagnitude));
                    }
                }
                m_cerca.Add(c);
            }
            m_voce = Voce(m_mia);
        }

        /// <summary>L'auto ferma: compare in un posto libero della sua via prima che si arrivi, mai sotto gli occhi, e sparisce quando si va via.</summary>
        void Parcheggia(Cerca c, Vector3 io)
        {
            if (c.messa != null)
            {
                bool mossa = c.messa.IsWrecked || c.messa == c.voce.presa;
                float d = (c.messa.transform.position - io).sqrMagnitude;
                if (mossa)
                {
                    // rubata o distrutta: se la perde ne arriva un'altra, ma non subito
                    if (c.messa.Driver != null || (d < Sparisce * Sparisce && !c.messa.IsWrecked)) return;
                    ParkedVehicles.Abbandonata(c.messa);
                    c.dopo = Time.time + 60f;
                }
                else if (d < Sparisce * Sparisce || TrafficManager.InVista(c.messa.transform.position)) return;
                else Destroy(c.messa.gameObject);
                c.messa = null;
                return;
            }
            if (Time.time < c.dopo) return;
            int da = Random.Range(0, Mathf.Min(8, c.posti.Count));
            bool pieno = false;
            for (int i = 0, prove = 0; i < c.posti.Count && prove < 20; i++)
            {
                var (p, r) = c.posti[(da + i) % c.posti.Count];
                float d = (p - io).sqrMagnitude;
                if (d > Compare * Compare || (d < 90f * 90f && TrafficManager.InVista(p))) continue;
                prove++;
                if (!ParkedVehicles.IsFreeSpot(p, r, out bool suolo)) { pieno |= suolo; continue; }
                c.messa = Car.Create(c.voce.model, p, r);
                return;
            }
            if (pieno && ++c.pieni > 20) c.voce.gira = true;     // una via senza un posto libero: la guida qualcuno
        }

        /// <summary>Quella che gira: finché si sta in paese e non ce n'è una in strada, la prossima auto del traffico è lei.</summary>
        void FaiPassare(SalentoWorld w, Cerca c, Vector3 io)
        {
            if (Time.time < c.dopo || w.FuoriPaese(c.paese, io) > 60f) return;
            foreach (var car in Car.All)
                if (car != null && car.Model == c.voce.model && !car.IsWrecked && !car.nonRubata && (car.transform.position - io).sqrMagnitude < 260f * 260f)
                {
                    c.dopo = Time.time + 25f;        // persa di vista, ne passa un'altra dopo un po'
                    return;
                }
            TrafficManager.Chiesto = c.voce.model;
        }

        /// <summary>La freccia sopra la più vicina di quel modello, appena la si vede.</summary>
        void Indica(Cerca c, Ped me, Vector3 io)
        {
            if (m_voce == c.voce) { Togli(c.freccia); c.freccia = null; return; }
            if (c.freccia != null)
            {
                if (c.freccia.follow != null && (c.freccia.follow.position - io).sqrMagnitude < 110f * 110f) return;
                Togli(c.freccia);
                c.freccia = null;
            }
            Car vista = null;
            float meglio = SiVede * SiVede;
            foreach (var car in Car.All)
            {
                if (car == null || car.Model != c.voce.model || car.IsWrecked || car.nonRubata || car == me.CurrentVehicle) continue;
                float d = (car.transform.position - io).sqrMagnitude;
                if (d < meglio && Vede(car)) { meglio = d; vista = car; }
            }
            if (vista == null) return;
            c.freccia = MissionMarker.Follow(vista.transform, MissionMarker.Kind.Vehicle);
            Avvisa($"{VehicleCatalog.GetName(vista.Model)}: è quella di Don Mimmo", 4f);
            SalentoAudio.PlayUi("ui_ok");
        }

        static bool Vede(Car car)
        {
            Vector3 p = car.transform.position;
            if (!TrafficManager.IsVisible(p)) return false;
            return !Physics.Linecast(Camera.main.transform.position, p + Vector3.up, out var h, ~0, QueryTriggerInteraction.Ignore) || h.collider.GetComponentInParent<Car>() == car;
        }

        static void Togli(MissionMarker m) { if (m != null) Destroy(m.gameObject); }

        void Frecce(MissionMarker nessuna) { foreach (var c in m_cerca) { Togli(c.freccia); c.freccia = nessuna; } }

        // ------------------------------------------------------------------ rubarla e consegnarla

        /// <summary>Appena salito. Quella parcheggiata ha l'antifurto, e chi è lì vicino chiama i carabinieri; se c'era qualcuno al volante la denuncia la fa lui (WantedSystem).</summary>
        void Rubata(Car car, Ped me)
        {
            m_voce.presa = car;
            bool ferma = false;
            foreach (var c in m_cerca) ferma |= c.messa == car;
            if (CavalloDiRitorno.Instance != null) CavalloDiRitorno.Instance.Presa(car, m_voce);
            if (!ferma) return;
            ParkedVehicles.Abbandonata(car);
            m_suona = car;
            m_suonaFino = Time.time + Antifurto;
            m_colpo = 0f;
            foreach (var p in Ped.All)
            {
                if (p == null || p == me || p.IsDead || p.IsInVehicle || (p.transform.position - me.transform.position).sqrMagnitude > Testimoni * Testimoni) continue;
                WantedSystem.ReportCrime(1);
                Avvisa("Ti hanno visto, e suona l'antifurto", 4f);
                return;
            }
            Avvisa("Suona l'antifurto: vai via prima che esca qualcuno", 4f);
        }

        /// <summary>Sotto la serranda di Don Mimmo: vero se questa la compra. Coi carabinieri dietro no: allora si entra come sempre, e si può riverniciare.</summary>
        public bool LaPrende(Car car) => car != null && MissionManager.Instance.ActiveMission == null && Voce(car) != null
            && (WantedSystem.Instance == null || WantedSystem.Instance.Stars == 0);

        /// <summary>Paga e si tiene l'auto. Chi la guidava è già sceso.</summary>
        public void Consegna(Car car)
        {
            var voce = Voce(car);
            if (voce == null) return;
            var mm = MissionManager.Instance;
            float salute = car.Health / car.MaxHealth;
            Destroy(car.gameObject);
            if (CavalloDiRitorno.Instance != null) CavalloDiRitorno.Instance.Dimentica(voce);
            bool finita = Chiudi(voce, ListaAuto.Paga(car.Model, salute), out bool tutte);
            foreach (var c in Telefono.Contatti)
                if (!string.IsNullOrEmpty(c.lista))
                    foreach (var l in Telefono.Risponde(c, tutte ? "lista_finita" : finita ? "lista_mancante" : salute < 0.5f ? "rovinata" : "consegna", null, null)) mm.ShowSubtitle(l);
        }

        /// <summary>Il padrone se l'è ripresa e ha pagato lui (CavalloDiRitorno): in lista vale come fatta, ma Don Mimmo il premio non lo dà più.</summary>
        public void Ridata(AutoCercata voce, Car car, int paga)
        {
            voce.resa = true;
            foreach (var c in m_cerca) if (c.messa == car) c.messa = null;
            if (Chiudi(voce, paga, out _)) Avvisa("Lista finita, ma senza il premio di Don Mimmo", 6f);
        }

        /// <summary>Paga e segna la voce come fatta. Vero se era l'ultima; tutte = le ha avute tutte Don Mimmo, che ci mette il premio.</summary>
        bool Chiudi(AutoCercata voce, int paga, out bool tutte)
        {
            var save = Save;
            voce.fatta = true;
            if (voce.resa) save.autoRese++; else save.autoPortate++;
            bool finita = save.listaAuto.TrueForAll(a => a.fatta);
            tutte = finita && !save.listaAuto.Exists(a => a.resa);
            if (tutte) paga += ListaAuto.Premio(save.listeAuto);
            if (finita) { save.listeAuto++; save.listaAuto = new List<AutoCercata>(); }
            save.autoGuadagno += paga;
            save.AddMoney(paga);                 // salva anche il resto
            MissionManager.Instance.ShowBigMessage(voce.resa ? Padroni.Ridata(voce) : finita ? "Lista finita" : "Consegnata", "+" + Hud.Euro(paga), VehicleCatalog.GetName(voce.model));
            m_voce = null;
            m_suona = null;
            m_prossimo = Time.time + 8f;         // la lista nuova arriva quando ha finito di parlare
            return finita;
        }

        /// <summary>Il punto da segnare sulla mappa per una voce: l'auto, se c'è già, o il mezzo della sua via; per quella che gira, il paese.</summary>
        public Vector3 Dove(AutoCercata a)
        {
            if (CavalloDiRitorno.Nasconde(a)) return new Vector3(CavalloDiRitorno.Nascosta.x, CavalloDiRitorno.Nascosta.y, CavalloDiRitorno.Nascosta.z);
            foreach (var c in m_cerca)
                if (c.voce == a && !a.gira) return c.messa != null ? c.messa.transform.position : c.posti[0].p;
            return SalentoWorld.Instance.GetTownCenter(a.paese);
        }

        // ------------------------------------------------------------------ schermo

        public void Avvisa(string s, float secondi) { m_avviso = s; m_avvisoFino = Time.time + secondi; }

        void OnGUI()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (me == null || mm == null || !Hud.Adesso || PlayerController.UiOpen || PlayerController.CutsceneActive) return;
            if (Porto && string.IsNullOrEmpty(mm.CurrentObjective))
            {
                bool padrone = DalPadrone;
                int paga = padrone ? CavalloDiRitorno.Instance.Prezzo(false) : ListaAuto.Paga(m_mia.Model, m_mia.Health / m_mia.MaxHealth);
                bool stelle = WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0;
                string chi = padrone ? CavalloDiRitorno.Instance.Al : "a Don Mimmo";
                if (paga != m_testoPaga || stelle != m_testoStelle || chi != m_testoChi)
                {
                    m_testoPaga = paga;
                    m_testoStelle = stelle;
                    m_testoChi = chi;
                    string mezzo = VehicleCatalog.GetKind(m_mia.Model) switch { "moto" => "la moto", "ape" => "l'Apetta", "furgone" => "il furgone", _ => "l'auto" };
                    m_testo = $"{(stelle ? "Semina i carabinieri, poi porta" : "Porta")} {mezzo} <color=#ffdb92>{chi}</color>: {Hud.Euro(paga)}";
                }
                var (metri, gradi) = MissionHUD.Rotta(me.transform.position, padrone ? CavalloDiRitorno.Instance.Posto : m_consegna);
                Hud.Obiettivo(m_testo, metri, gradi, -1f);
            }
            if (Time.time < m_avvisoFino && !Hud.Avviso(Hud.Posto.Avviso, m_avviso, Color.white, 32f)) m_avvisoFino += Time.deltaTime;   // aspetta il suo posto
        }
    }
}
