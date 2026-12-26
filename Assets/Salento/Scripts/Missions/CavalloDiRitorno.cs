using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il cavallo di ritorno: un'auto della lista di Don Mimmo si può ridare al padrone, che paga di più. Lo si chiama dal telefono
    /// (MissionHUD.Telefono.cs), ci si vede in campagna, e lì c'è chi paga, chi si è portato i carabinieri e chi i cugini. Se l'auto ha il
    /// localizzatore i carabinieri ci sono comunque: per saperlo prima la si nasconde per qualche ora. Chi sono i padroni: Padroni.cs.
    /// </summary>
    public class CavalloDiRitorno : MonoBehaviour
    {
        public static CavalloDiRitorno Instance { get; private set; }

        const float Vicina = 40f;                        // l'auto è "qui" anche se si è scesi
        const float Compare = 170f, Sparisce = 300f;     // quelli dell'appuntamento
        const float FuoriMano = 120f;                    // metri dall'ultima casa per nascondere un'auto o darsi appuntamento
        const float Occhio = 150f;                       // finché si resta a guardarla non viene a prenderla nessuno
        const int NomeLungo = 28;                       // lettere del nome della strada che stanno sul telefono

        enum Fase { Niente, Appuntamento, Scambio, Botte }
        Fase m_fase;

        Car m_auto; AutoCercata m_voce;                  // l'ultima auto della lista rubata, e la sua voce
        Padroni.Padrone m_chi;                           // con chi è l'appuntamento
        Vector3 m_posto, m_verso, m_provaPosto, m_provaVerso;
        string m_dove, m_provaDove;

        MissionMarker m_cerchio;
        Ped m_lui;
        readonly List<PedAI> m_amici = new List<PedAI>();
        readonly List<MissionMarker> m_frecce = new List<MissionMarker>();
        Car m_gazzella;
        Coroutine m_scena;
        Car m_andata; VehicleAI m_guida;                 // l'auto resa, col padrone al volante
        readonly List<GameObject> m_via = new List<GameObject>();      // chi non serve più: sparisce quando nessuno guarda

        Car m_nascosta;
        float m_ora = -1f, m_prossimo, m_dillo;
        int m_oreScritte = -1;
        string m_testo; int m_testoN = -1;
        readonly System.Random m_caso = new System.Random();

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        static SalentoSave Save => MissionManager.Instance.Save;
        static void Avvisa(string s, float secondi = 5f) => AutoSuCommissione.Instance.Avvisa(s, secondi);
        static bool Stelle => WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0;

        // ------------------------------------------------------------------ che cosa si può fare (per il telefono e per AutoSuCommissione)

        /// <summary>L'auto rubata di cui si può chiamare il padrone: è qui, intera, e lui aspetta la telefonata. Null se non c'è.</summary>
        public AutoCercata Voce
        {
            get
            {
                var me = Ped.Instance;
                if (me == null || m_voce == null || m_voce.fatta || m_auto == null || m_auto.IsWrecked || Padroni.Di(m_voce.padrone) == null || !AutoSuCommissione.Aperta) return null;
                if (MissionManager.Instance.ActiveMission != null || m_fase == Fase.Scambio || m_fase == Fase.Botte || Nasconde(m_voce)) return null;
                return me.CurrentVehicle == m_auto || (m_auto.transform.position - me.transform.position).sqrMagnitude < Vicina * Vicina ? m_voce : null;
            }
        }

        public bool Fissato => m_fase != Fase.Niente;
        public string Dove => m_dove;
        public Vector3 Posto => m_posto;
        public string Al => m_chi != null ? m_chi.Al : "al padrone";

        public int Prezzo(bool nascondendola) =>
            Padroni.Riscatto(m_voce.model, m_auto != null ? m_auto.Health / m_auto.MaxHealth : 1f, nascondendola || m_voce.pulita);

        /// <summary>Quell'auto della lista è l'appuntamento di adesso?</summary>
        public bool Porta(Car car) => m_fase != Fase.Niente && car != null && car == m_auto;

        /// <summary>Quella voce della lista è l'auto nascosta in campagna.</summary>
        public static bool Nasconde(AutoCercata a) => Nascosta != null && Nascosta.model == a.model && !a.fatta;
        public static AutoNascosta Nascosta
        {
            get { var n = MissionManager.Instance != null ? Save.nascosta : null; return n != null && n.model > 0 ? n : null; }
        }
        public bool Quella(Car car) => car != null && car == m_nascosta;

        // ------------------------------------------------------------------ rubata, ripresa, venduta

        /// <summary>Appena rubata un'auto della lista: nel cassetto c'è il numero del padrone.</summary>
        public void Presa(Car car, AutoCercata voce)
        {
            if (m_fase != Fase.Niente) Smonta();
            m_auto = car;
            m_voce = voce;
            Padroni.Assegna(voce, Save.ultimoPadrone, m_caso);
            Save.ultimoPadrone = voce.padrone;
            if (Padroni.Di(voce.padrone) != null) m_dillo = Time.time + 4.6f;       // dopo l'avviso dell'antifurto
        }

        /// <summary>Risalito su un'auto rubata prima di un'altra: si può richiamare il suo padrone, se non c'è già un appuntamento con l'altro.</summary>
        public void Torna(Car car, AutoCercata voce)
        {
            if (m_fase != Fase.Niente) return;
            m_auto = car;
            m_voce = voce;
        }

        /// <summary>Risalito sull'auto nascosta: da adesso è di nuovo un'auto rubata come le altre.</summary>
        public bool Ripresa(Car car, AutoCercata voce)
        {
            if (!Quella(car)) return false;
            m_nascosta = null;
            ParkedVehicles.Abbandonata(car);
            Save.nascosta = new AutoNascosta();
            Save.Store();
            m_auto = car;
            m_voce = voce;
            if (voce != null) Avvisa(voce.pulita ? "Non la cerca nessuno: il padrone paga di più" : "Ripresa troppo presto: non si sa se la cercano");
            return true;
        }

        /// <summary>L'ha comprata Don Mimmo: il padrone aspetta per niente.</summary>
        public void Dimentica(AutoCercata voce)
        {
            if (m_voce != voce) return;
            Smonta();
            m_voce = null;
            m_auto = null;
        }

        // ------------------------------------------------------------------ la telefonata

        /// <summary>Chi risponde a chi lo chiama per l'auto, col posto già scelto. Null se qui attorno non c'è un posto fuori mano.</summary>
        public Telefono.Contatto Contatto()
        {
            var p = Padroni.Di(m_voce.padrone);
            if (!CercaPosto()) return null;
            var c = new Telefono.Contatto { id = "padrone", nome = p.Nome, fa = "padrone" };
            c.risposte.Add(new Telefono.Risposta { quando = "normale", righe = Padroni.Righe(p.telefono, p, Prezzo(false), m_provaDove, true) });
            return c;
        }

        /// <summary>Riagganciato: ci si vede lì. Falso se durante la telefonata l'auto è andata persa.</summary>
        public bool Fissa()
        {
            if (m_voce == null || m_voce.fatta || m_auto == null || m_auto.IsWrecked) return false;
            Smonta();
            m_chi = Padroni.Di(m_voce.padrone);
            m_posto = m_provaPosto;
            m_verso = m_provaVerso;
            m_dove = m_provaDove;
            m_cerchio = MissionMarker.Create(Rilievo.A(m_posto), 5f, MissionMarker.Kind.Destination, "Appuntamento");
            m_fase = Fase.Appuntamento;
            SalentoMinimap.Instance?.Segna(m_posto);
            return true;
        }

        /// <summary>Il ciglio di una strada di campagna, da mezzo chilometro a tre: meglio le sterrate, meglio se vicino.</summary>
        bool CercaPosto()
        {
            var w = SalentoWorld.Instance;
            var net = TrafficManager.Network;
            Vector3 io = Ped.Instance.transform.position;
            var nodi = new List<int>();
            for (float raggio = 1500f; nodi.Count < 12 && raggio < 6500f; raggio *= 2f)
            {
                nodi.Clear();
                foreach (int id in net.Near(io, raggio))
                {
                    var n = net.nodes[id];
                    if (n.inTown || n.ponte || n.IsIntersection || n.edges.Count == 0 || (n.pos - io).sqrMagnitude < 500f * 500f) continue;
                    if (w.IsInsideAnyTown(new Vector2(n.pos.x, n.pos.z), FuoriMano) || Aeroporto.Dentro(n.pos)) continue;
                    nodi.Add(id);
                }
            }
            float meglio = float.MaxValue;
            for (int prova = 0; prova < 60 && nodi.Count > 0; prova++)
            {
                var n = net.nodes[nodi[m_caso.Next(nodi.Count)]];
                if (w.DistanceToNearestRoad(new Vector2(n.pos.x, n.pos.z), out var strada, out var lungo) > 3f || strada == null || lungo.sqrMagnitude < 0.01f) continue;
                if (string.IsNullOrEmpty(strada.name) || strada.kind == "superstrada" || strada.kind == "statale" || strada.kind == "ferrovia") continue;
                float voto = (n.pos - io).magnitude * (strada.kind == "sterrata" ? 0.4f : 1f) + m_caso.Next(600) + (strada.name.Length > NomeLungo ? 4000f : 0f);
                if (voto >= meglio) continue;
                Vector3 verso = new Vector3(lungo.x, 0f, lungo.y).normalized;
                Vector3 p = n.pos + Vector3.Cross(Vector3.up, verso) * (strada.width * 0.5f + 1.4f);
                if (!w.IsOnLand(p)) continue;
                if (Physics.CheckSphere(Rilievo.A(p) + Vector3.up * 1.1f, 0.9f, ~0, QueryTriggerInteraction.Ignore)) voto += 4000f;     // muretto, guard rail o albero: meglio dove il ciglio è libero
                if (voto >= meglio) continue;
                meglio = voto;
                m_provaPosto = p;
                m_provaVerso = verso;
                m_provaDove = strada.name;
            }
            return meglio < float.MaxValue;
        }

        // ------------------------------------------------------------------ l'appuntamento

        void Update()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            var w = SalentoWorld.Instance;
            if (me == null || mm == null || w == null || !w.IsBuilt || TrafficManager.Network == null || AutoSuCommissione.Instance == null) return;

            // chi aspetta guarda chi arriva
            if (m_lui != null && !m_lui.IsInVehicle && !m_lui.IsDead && m_lui.Movement == Vector3.zero) Verso(m_lui, me.transform.position);
            if (Time.time < m_prossimo) return;
            m_prossimo = Time.time + 0.25f;

            if (m_dillo > 0f && Time.time > m_dillo)
            {
                m_dillo = 0f;
                if (Voce != null) Avvisa($"Nel cassetto c'è il numero {(Padroni.Di(m_voce.padrone).donna ? "della padrona" : "del padrone")}: è in rubrica", 6f);
            }
            GuardaNascosta(me, mm, w);
            Pulisci(me);
            if (m_fase == Fase.Niente) return;

            if (mm.ActiveMission != null || me.IsDead || SalentoGame.InArresto) { Smonta(); return; }
            Vector3 io = me.transform.position;
            float d = Piano(io - m_posto).magnitude;
            if (m_fase == Fase.Botte) { GuardaBotte(me, d); return; }
            if (m_auto == null || m_auto.IsWrecked) { Salta("Senza l'auto non c'è più niente da vendere"); return; }
            if (m_fase == Fase.Scambio) return;

            if (m_lui == null)
            {
                if (d < Compare && (d > 80f || !TrafficManager.InVista(m_posto))) Prepara(w);
                return;
            }
            if (m_lui.IsDead || m_lui.Health < m_lui.MaxHealth) { Salta("Lo scambio è saltato"); return; }
            if (d > Sparisce) { Manda(); return; }           // se ne riparla quando si torna
            foreach (var a in m_amici)
                if (a == null || a.MyPed.Health < a.MyPed.MaxHealth) { Attaccano(me); return; }        // cominciato lui, prima di parlare
            if (me.IsInCraft || Stelle || Mathf.Abs(m_auto.Speed) > 1f) return;
            if ((m_auto.transform.position - m_lui.transform.position).sqrMagnitude < 25f * 25f && (io - m_lui.transform.position).sqrMagnitude < 4.5f * 4.5f)
                m_scena = StartCoroutine(Scambio(me));
        }

        static Vector3 Piano(Vector3 v) { v.y = 0f; return v; }

        static void Verso(Ped chi, Vector3 dove)
        {
            Vector3 v = Piano(dove - chi.transform.position);
            if (v.sqrMagnitude > 0.05f && v.sqrMagnitude < 60f * 60f) chi.Heading = v.normalized;
        }

        /// <summary>Il padrone e chi si è portato: da lontano si vede già se è venuto da solo.</summary>
        void Prepara(SalentoWorld w)
        {
            Vector3 dove = w.FindFreeSpot(m_posto, 0.5f, 15f), fianco = Vector3.Cross(Vector3.up, m_verso);
            m_lui = Ped.Spawn(m_chi.model, dove + Vector3.up * 0.1f, Quaternion.LookRotation(-fianco));
            if (m_cerchio != null) m_cerchio.transform.position = Rilievo.A(m_posto);
            if (Carabinieri)
            {
                // la Gazzella sul ciglio, più avanti: chi la vede può ancora tirare dritto
                for (int i = 0; i < 6 && m_gazzella == null; i++)
                {
                    Vector3 g = Rilievo.A(m_posto + m_verso * ((i % 2 == 0 ? 1f : -1f) * (50f + i * 6f)));
                    var giro = Quaternion.LookRotation(m_verso);
                    if (w.IsOnLand(g) && TrafficManager.FitsAt(WantedSystem.PatrolCarModel, g, giro)) m_gazzella = Car.Create(WantedSystem.PatrolCarModel, g, giro);
                }
                return;
            }
            if (m_chi.fa != "amici") return;
            for (int i = 0; i < m_chi.amici.Count; i++)
            {
                Vector3 p = w.FindFreeSpot(dove + m_verso * (i % 2 == 0 ? 1.7f : -1.7f) + fianco * 0.8f, 0.6f, 12f);
                var ai = PedAI.Spawn(m_chi.amici[i].model, p + Vector3.up * 0.1f, Quaternion.LookRotation(-fianco));
                ai.gameObject.AddComponent<BountyTargetTag>();          // difendersi non è un reato
                ai.MyPed.Weapon = m_chi.amici[i].arma;
                ai.StartIdling();
                m_amici.Add(ai);
            }
        }

        bool Localizzata => m_voce.localizzatore && !m_voce.pulita;
        bool Carabinieri => m_chi.fa == "carabinieri" || Localizzata;

        IEnumerator Scambio(Ped me)
        {
            m_fase = Fase.Scambio;
            var lui = m_lui;
            var auto = m_auto;
            int prezzo = Prezzo(false);
            yield return Parlano(Padroni.Righe(Localizzata ? Padroni.Localizzata(m_chi) : m_chi.incontro, m_chi, prezzo, m_dove), me, lui);
            if (!Regge(me, lui) || auto == null) { Salta("Lo scambio è saltato"); yield break; }
            if (Carabinieri)
            {
                m_voce.padrone = "";                     // con quest'auto non si richiama nessuno: resta Don Mimmo
                Save.Store();
                WantedSystem.ReportCrime(2);
                Avvisa(Localizzata ? "L'auto aveva il localizzatore: scappa" : "C'erano i carabinieri: scappa", 6f);
                Smonta();
                yield break;
            }
            if (m_chi.fa == "amici")
            {
                Attaccano(me);
                yield break;
            }
            yield return Paga(me, lui, auto, prezzo);
        }

        IEnumerator Parlano(List<DialogueLine> righe, Ped me, Ped lui) => Dicono(righe, m_chi.Nome, lui, me, () => m_fase == Fase.Scambio && Regge(me, lui));

        /// <summary>Le battute una alla volta, con la bocca e le mani di chi parla: quelle a nome suo le dice lui, le altre l'altro. Chi gioca le mani
        /// le tiene ferme. 'regge' si chiede a ogni fotogramma: quando risponde falso si smette a metà.</summary>
        internal static IEnumerator Dicono(List<DialogueLine> righe, string nome, Ped lui, Ped altro, System.Func<bool> regge)
        {
            foreach (var l in righe)
            {
                if (!regge()) break;
                Ped chi = l.speaker == nome ? lui : altro;
                MissionManager.Instance.ShowSubtitle(l);
                lui.IsTalking = chi == lui;
                altro.IsTalking = chi == altro;
                var faccia = Faccia.Of(chi);
                if (faccia != null) faccia.Parla(l.text, l.Durata);
                if (chi != Ped.Instance) chi.Gesto(Gesti.Scegli("parla", "", chi.Donna) ?? "A piedi", 0f, 0.3f);
                for (float fino = Time.time + l.Durata; Time.time < fino && regge();) yield return null;
            }
            Zitto(lui);
            Zitto(altro);
        }

        static void Zitto(Ped p)
        {
            if (p == null) return;
            p.IsTalking = false;
            if (p != Ped.Instance && !p.IsDead) p.Gesto("A piedi", 0f, 0.3f);
        }

        /// <summary>Si può continuare a parlare: tutti vivi, vicini e senza botte.</summary>
        internal static bool Regge(Ped me, Ped lui) => me != null && lui != null && !me.IsDead && !lui.IsDead && lui.Health >= lui.MaxHealth && !me.IsInCraft
            && (me.transform.position - lui.transform.position).sqrMagnitude < 14f * 14f;

        void Attaccano(Ped me)
        {
            m_fase = Fase.Botte;
            m_scena = null;
            foreach (var a in m_amici)
            {
                if (a == null || a.MyPed.IsDead) continue;
                a.StartChasing(me);
                m_frecce.Add(MissionMarker.Follow(a.transform, MissionMarker.Kind.Enemy));
            }
        }

        void GuardaBotte(Ped me, float d)
        {
            int n = InPiedi();
            if (m_lui == null || m_lui.IsDead || m_auto == null || m_auto.IsWrecked) { Salta("Lo scambio è saltato"); return; }
            if (d > 120f) { Salta("Te ne sei andato: lo scambio è saltato"); return; }
            if (n == 0 && m_scena == null && !me.IsInCraft && (me.transform.position - m_lui.transform.position).sqrMagnitude < 12f * 12f) m_scena = StartCoroutine(Resa(me));
        }

        int InPiedi()
        {
            int n = 0;
            foreach (var a in m_amici) if (a != null && !a.MyPed.IsDead) n++;
            return n;
        }

        IEnumerator Resa(Ped me)
        {
            m_fase = Fase.Scambio;
            var lui = m_lui;
            var auto = m_auto;
            int prezzo = Prezzo(false);
            yield return Parlano(Padroni.Righe(m_chi.dopo, m_chi, prezzo, m_dove), me, lui);
            if (lui == null || lui.IsDead || auto == null || me.IsInCraft) { Salta("Lo scambio è saltato"); yield break; }
            yield return Paga(me, lui, auto, prezzo);
        }

        /// <summary>I soldi, e il padrone va a riprendersi l'auto e se ne torna a casa.</summary>
        IEnumerator Paga(Ped me, Ped lui, Car auto, int prezzo)
        {
            auto.chiusaAChiave = true;                   // le chiavi ce le ha lui
            m_lui = null;                                // Smonta non lo tocca più
            AutoSuCommissione.Instance.Ridata(m_voce, auto, prezzo + m_chi.mancia);
            m_voce = null;
            m_auto = null;
            m_scena = null;
            Smonta();
            for (float fino = Time.time + 14f; Time.time < fino && lui != null && !lui.IsDead && auto != null && Piano(auto.transform.position - lui.transform.position).sqrMagnitude > 2.6f * 2.6f;)
            {
                lui.Heading = Vector3.zero;
                lui.Movement = lui.PathDirection(auto.transform.position) * 0.7f;
                yield return null;
            }
            if (lui == null) { Rinuncia(null, auto); yield break; }
            lui.Movement = Vector3.zero;
            if (lui.IsDead || auto == null || auto.IsWrecked || auto.Driver != null) { Rinuncia(lui, auto); yield break; }
            lui.EnterVehicleAnimated(auto);
            yield return new WaitForSeconds(1.6f);
            if (lui == null || auto == null || lui.CurrentVehicle != auto) { Rinuncia(lui, auto); yield break; }
            var guida = auto.gameObject.AddComponent<VehicleAI>();
            guida.InitTraffic(TrafficManager.Network, 0, 0, lui, VehicleAI.DriverProfile.Default, m_caso.Next(1, 99999));
            guida.ResumeTraffic();
            auto.chiusaAChiave = false;                  // per strada è un'auto come le altre: si può rubare un'altra volta
            if (m_andata != null) m_guida.DestroyCar();
            m_andata = auto;
            m_guida = guida;
        }

        /// <summary>Non è riuscito a risalirci: l'auto resta lì, aperta, e non è più di nessuno.</summary>
        static void Rinuncia(Ped lui, Car auto)
        {
            Libera(lui, true);
            if (auto == null) return;
            auto.chiusaAChiave = false;
            ParkedVehicles.Abbandonata(auto);
        }

        // ------------------------------------------------------------------ mandare via la gente

        void Salta(string perche)
        {
            m_voce.padrone = "";
            Save.Store();
            Avvisa(perche + (m_auto != null && !m_auto.IsWrecked ? ": resta Don Mimmo" : ""), 6f);
            Smonta();
        }

        /// <summary>Fine dell'appuntamento, com'è andata è andata.</summary>
        void Smonta()
        {
            if (m_scena != null) { StopCoroutine(m_scena); m_scena = null; }
            if (Ped.Instance != null) Ped.Instance.IsTalking = false;
            Manda();
            if (m_cerchio != null) Destroy(m_cerchio.gameObject);
            m_cerchio = null;
            m_fase = Fase.Niente;
            m_testoN = -1;
        }

        void Manda()
        {
            if (m_lui != null) Libera(m_lui, true);
            m_lui = null;
            foreach (var f in m_frecce) if (f != null) Destroy(f.gameObject);
            m_frecce.Clear();
            foreach (var a in m_amici)
            {
                if (a == null) continue;
                if (!a.MyPed.IsDead) a.StartIdling();
                m_via.Add(a.gameObject);
            }
            m_amici.Clear();
            if (m_gazzella != null) ParkedVehicles.Abbandonata(m_gazzella);
            m_gazzella = null;
        }

        /// <summary>Una persona che non serve più torna a essere uno qualunque per strada; di fretta, se vuole andarsene da qui.</summary>
        internal static void Libera(Ped lui, bool fretta)
        {
            if (lui == null) return;
            lui.IsTalking = false;
            lui.Heading = Vector3.zero;
            var w = lui.GetComponent<SalentoWalker>();
            if (w == null)
            {
                w = lui.gameObject.AddComponent<SalentoWalker>();
                w.Init(lui, Random.Range(1, int.MaxValue));
            }
            if (fretta && Ped.Instance != null && !lui.IsDead) w.PanicFrom(Ped.Instance.transform.position, 12f);
            PedestrianManager.Adopt(w);
        }

        /// <summary>Uno che ha finito il suo: resta lì finché lo si guarda.</summary>
        internal static void PoiVia(GameObject g) { if (Instance != null) Instance.m_via.Add(g); }

        void Pulisci(Ped me)
        {
            Vector3 io = me.transform.position;
            for (int i = m_via.Count - 1; i >= 0; i--)
            {
                var g = m_via[i];
                if (g != null && ((g.transform.position - io).sqrMagnitude < 60f * 60f || TrafficManager.InVista(g.transform.position))) continue;
                if (g != null) Destroy(g);
                m_via.RemoveAt(i);
            }
            if (m_andata == null) return;
            if (me.CurrentVehicle == m_andata)           // rubata due volte
            {
                m_guida.Release();
                ParkedVehicles.Abbandonata(m_andata);
            }
            else
            {
                float d = (m_andata.transform.position - io).magnitude;
                if (d < 200f || (d < 420f && TrafficManager.InVista(m_andata.transform.position))) return;
                m_guida.DestroyCar();
            }
            m_andata = null;
            m_guida = null;
        }

        // ------------------------------------------------------------------ nasconderla

        /// <summary>Lascia l'auto dov'è: se ha il localizzatore verranno a prenderla. Falso, e dice perché, se qui non si può.</summary>
        public bool Nascondi()
        {
            var me = Ped.Instance;
            var w = SalentoWorld.Instance;
            if (Voce == null) return false;
            Vector3 p = m_auto.transform.position;
            string no = Stelle ? "Prima semina i carabinieri"
                : Nascosta != null ? "Ne hai già una nascosta"
                : Mathf.Abs(m_auto.Speed) > 1f ? "Prima fermati"
                : w.IsInsideAnyTown(new Vector2(p.x, p.z), FuoriMano) ? "Qui la vedono tutti: portala in campagna"
                : Aeroporto.Dentro(p) || !w.IsOnLand(p) ? "Qui no" : null;
            if (no != null) { Avvisa(no, 4f); return false; }
            Smonta();
            Color c = m_auto.CurrentPaint;
            Save.nascosta = new AutoNascosta { model = m_auto.Model, x = p.x, y = p.y, z = p.z, giro = m_auto.transform.eulerAngles.y, salute = m_auto.Health / m_auto.MaxHealth,
                r = c.r, g = c.g, b = c.b, ore = Padroni.Quarantena };
            Save.Store();
            m_nascosta = m_auto;
            m_ora = -1f;
            if (me.CurrentVehicle == m_auto) me.ExitVehicle();
            SalentoAudio.PlayUi("ui_ok");
            Avvisa($"Nascosta. Vai via: fra {Mathf.RoundToInt(Padroni.Quarantena)} ore si sa se la cercano", 7f);
            return true;
        }

        void GuardaNascosta(Ped me, MissionManager mm, SalentoWorld w)
        {
            var n = Nascosta;
            if (n == null) return;
            var voce = mm.Save.listaAuto.Find(a => a.model == n.model && !a.fatta);
            var p = new Vector3(n.x, n.y, n.z);
            float d = (p - me.transform.position).magnitude;
            if (voce == null || (m_nascosta != null && m_nascosta.IsWrecked))
            {
                if (voce != null) Avvisa("L'auto nascosta è distrutta", 6f);
                Sparita(mm.Save);
                return;
            }

            // le ore passano anche dormendo o in taxi; l'orologio messo indietro da una missione no
            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null)
            {
                float passate = m_ora < 0f ? 0f : Mathf.Repeat(cielo.Hours - m_ora, 24f);
                m_ora = cielo.Hours;
                if (passate < 12f && n.ore > 0f) n.ore = Mathf.Max(0f, n.ore - passate);
                if (Mathf.CeilToInt(n.ore) != m_oreScritte) { m_oreScritte = Mathf.CeilToInt(n.ore); mm.Save.Store(); }
            }
            if (n.ore <= 0f && !voce.pulita && d > Occhio)
            {
                string nome = VehicleCatalog.GetName(n.model);
                if (voce.localizzatore)
                {
                    if (m_nascosta != null) Destroy(m_nascosta.gameObject);
                    voce.padrone = "";
                    voce.localizzatore = false;
                    Sparita(mm.Save);
                    Avvisa($"{nome}: aveva il localizzatore, se la sono ripresa i carabinieri", 8f);
                    return;
                }
                voce.pulita = true;
                mm.Save.Store();
                SalentoAudio.PlayUi("ui_ok");
                Avvisa($"{nome}: non la cerca nessuno, puoi riprenderla", 8f);
            }

            if (m_nascosta == null)
            {
                if (d > 130f || (d > 45f && TrafficManager.InVista(p))) return;
                m_nascosta = Car.Create(n.model, p, Quaternion.Euler(0f, n.giro, 0f));
                m_nascosta.Paint(new Color(n.r, n.g, n.b));
                m_nascosta.Health = m_nascosta.MaxHealth * n.salute;
            }
            else if (d > Sparisce && m_nascosta.Driver == null) { Destroy(m_nascosta.gameObject); m_nascosta = null; }
        }

        void Sparita(SalentoSave save)
        {
            m_nascosta = null;
            save.nascosta = new AutoNascosta();
            save.Store();
        }

        // ------------------------------------------------------------------ schermo

        void OnGUI()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (m_fase == Fase.Niente || m_lui == null || me == null || me.IsInCraft || mm == null || !Hud.Adesso || PlayerController.UiOpen || PlayerController.CutsceneActive || !string.IsNullOrEmpty(mm.CurrentObjective) || GuerraParcheggi.Urge) return;
            if (m_fase == Fase.Botte)
            {
                int n = InPiedi();
                if (n == 0) return;
                if (n != m_testoN) { m_testoN = n; m_testo = $"<color=#ff9e66>Stendi</color> chi si è portato: ne restano {Hud.Numero(n)}"; }
                Hud.Obiettivo(m_testo, null, 0f, -1f);
            }
            else if (m_fase == Fase.Appuntamento && m_auto != null && (m_auto.transform.position - m_lui.transform.position).sqrMagnitude < 25f * 25f)
            {
                var (metri, gradi) = MissionHUD.Rotta(me.transform.position, m_lui.transform.position);
                Hud.Obiettivo(Stelle ? "Prima semina i carabinieri" : m_chi.donna ? "Parla con la <color=#ffdb92>padrona</color>" : "Parla col <color=#ffdb92>padrone</color>", metri, gradi, -1f);
            }
        }
    }
}
