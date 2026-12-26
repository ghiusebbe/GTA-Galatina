using System;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che succede nelle stanze della Gym (World/Gym.cs): si passa da una all'altra dal pannello, un tasto le rimette a posto, i bottoni
    /// chiamano nemici e pannelli. Le misure e le lampade sono in GymStanze.Prove.cs (quelle in mare in GymStanze.Porto.cs), i menu in
    /// GymStanze.Menu.cs, il paesino e gli sportelli dell'autorimessa in GymStanze.Paese.cs, i personaggi in GymStanze.Camerino.cs, la missione
    /// finta in GymStanze.Missione.cs.
    /// Esiste solo nella Gym: lo aggiunge SalentoBootstrap.
    /// </summary>
    public partial class GymStanze : MonoBehaviour
    {
        public static GymStanze Instance { get; private set; }

        public KeyCode tastoStanze = KeyCode.G, tastoRimetti = KeyCode.N, tastoUsa = KeyCode.E;

        /// <summary>Un posto dove premere E.</summary>
        class Bottone { public Vector3 p; public float raggio; public string testo; public Action premi; }
        class Mezzo { public Gym.Mezzo dati; public Gym.Stanza stanza; public Car car; public bool messo; }
        /// <summary>Una sagoma o un cono: cade, e quando si rimette a posto torna dov'era.</summary>
        class Birillo { public string id, stanza; public Transform t; public Rigidbody rb; public Vector3 p; public bool giu; }

        [Serializable] class Scene { public List<MissionData> scene = new List<MissionData>(); }

        readonly List<Bottone> m_bottoni = new List<Bottone>();
        readonly List<Mezzo> m_mezzi = new List<Mezzo>();
        readonly List<Birillo> m_birilli = new List<Birillo>();
        readonly List<Ped> m_nemici = new List<Ped>();
        List<MissionData> m_scene;
        Gym.Stanza m_qui;               // l'ultima stanza in cui si è entrati: resta anche fuori, sull'anello
        Bottone m_vicino;
        float m_mortoDa = -1f, m_arenaDa;
        int m_inPiedi;
        bool m_pronta;

        void Awake() => Instance = this;
        void OnDestroy() { if (Instance == this) Instance = null; }

        void Prepara()
        {
            m_pronta = true;
            var gym = Gym.Leggi();
            var ta = Resources.Load<TextAsset>("Salento/gym_scene");
            m_scene = ta != null ? JsonUtility.FromJson<Scene>(ta.text).scene : new List<MissionData>();
            m_qui = gym.stanze[0];

            foreach (var m in gym.mezzi) m_mezzi.Add(new Mezzo { dati = m, stanza = Gym.Trova(m.s) });
            foreach (var b in gym.barche) m_barche.Add(new Barca { dati = b });
            foreach (var p in gym.persone) m_persone.Add(new Persona { dati = p });
            foreach (var e in gym.pezzi)
            {
                if (string.IsNullOrEmpty(e.g)) continue;
                if (Gym.Spostabile(e.g) && Gym.Oggetti.TryGetValue(e.g, out var go) && !m_birilli.Exists(b => b.id == e.g))
                    m_birilli.Add(new Birillo { id = e.g, stanza = e.s, t = go.transform, rb = go.GetComponent<Rigidbody>(), p = go.transform.position });
                var p = Gym.V(e.p);
                if (e.g.StartsWith("ascensore_"))
                {
                    var salto = gym.prove.Find(x => x.id == "caduta_" + e.g.Substring(10));
                    if (salto != null) Metti(p, 1.1f, "Sali a " + salto.valore.ToString("0") + " metri", () => Porta(Gym.V(salto.da), Verso(salto)));
                }
                else if (e.g.StartsWith("nemici_"))
                {
                    int quanti = int.Parse(e.g.Substring(7));
                    Metti(p, 1.4f, quanti == 1 ? "Un nemico" : quanti + " nemici", () => { m_quanti = quanti; Apri(Pagina.Nemici); });
                }
                else if (e.g.StartsWith("totem_") && e.f == "cilindro") Totem(e.g.Substring(6), p);
                else if (e.g.StartsWith("bottone_"))
                {
                    if (e.s == "camerino") BottoneCamerino(e.g.Substring(8), p);
                    else BottonePaese(e.g.Substring(8), p);
                }
            }
            Metti(new Vector3(0f, 0f, -5f), 2f, "Scegli la stanza", () => Apri(Pagina.Stanze));
            PreparaProve(gym);
            Di(Tocco.Mostra ? "Tocca il radar: scegli la stanza, o rimettila a posto"       // il radar preme il tasto della mappa, che qui è l'elenco
                : Comandi.UsaPad ? Comandi.Nome(KeyCode.Tab) + ": scegli la stanza, o rimettila a posto"
                : Comandi.Nome(tastoStanze) + ": scegli la stanza    " + Comandi.Nome(tastoRimetti) + ": rimetti a posto", Hud.Tufo, 10f);
        }

        void Metti(Vector3 p, float raggio, string testo, Action premi) => m_bottoni.Add(new Bottone { p = p, raggio = raggio, testo = testo, premi = premi });

        /// <summary>I totem che non sono un'attività: quelli delle attività li mette SalentoActivities, come nel Salento.</summary>
        void Totem(string quale, Vector3 p)
        {
            switch (quale)
            {
                case "slot":
                    Metti(p, 2f, "Gioca alle slot", () =>
                    {
                        var acts = SalentoActivities.Instance;
                        if (acts == null) return;
                        foreach (var s in acts.Spots) if (s.type == SalentoActivities.ActivityType.Betting) { acts.ApriSala(s, 1); return; }
                    });
                    break;
                case "stelle":
                    Metti(p, 2f, "Una stella in più", () =>
                    {
                        if (WantedSystem.Instance != null) WantedSystem.ReportCrime(WantedSystem.Instance.Stars + 1);
                    });
                    break;
                default:
                    var scena = m_scene.Find(m => m.id == "gym_" + quale);
                    if (scena != null) Metti(p, 2f, scena.summary, () => Comincia(scena));
                    break;
            }
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || MissionManager.Instance == null) return;
            if (!m_pronta) Prepara();
            m_vicino = null;
            if (ped == null) return;

            Vector3 io = ped.transform.position;
            foreach (var s in Gym.Leggi().stanze)
                if (s != m_qui && s.Dentro(io) && io.y > -5f) { m_qui = s; Annuncia(s); break; }
            MettiMezzi(io);
            MettiBarche(io);
            MettiPersone(io);
            GuardaMissione();
            GuardaPaesino(ped);
            GuardaArena(ped);
            GuardaBirilli(ped);
            Misura(ped);
            if (MortoInGym(ped)) return;

            if (m_pagina != Pagina.Niente)
            {
                if (Comandi.Giu(KeyCode.Escape) || TastoStanze) m_pagina = Pagina.Niente;
                return;
            }
            if (!SiPuo) return;
            if (TastoStanze) { Apri(Pagina.Stanze); return; }
            if (Comandi.Giu(tastoRimetti)) { Rimetti(m_qui); return; }

            var acts = SalentoActivities.Instance;
            if (ped.IsInCraft || MissionManager.Instance.ActiveMission != null || (acts != null && acts.NearbySpot != null)) return;
            foreach (var b in m_bottoni)
                if (Mathf.Abs(io.y - b.p.y) < 2.5f && (io.x - b.p.x) * (io.x - b.p.x) + (io.z - b.p.z) * (io.z - b.p.z) < b.raggio * b.raggio) { m_vicino = b; break; }
            if (m_vicino != null && Comandi.Giu(tastoUsa))
            {
                ped.TriggerInteract();
                m_vicino.premi();
            }
        }

        /// <summary>G, oppure il tasto della mappa grande: qui la mappa è l'elenco, e sul pad quel tasto c'è già.</summary>
        bool TastoStanze => Comandi.Giu(tastoStanze) || Comandi.Giu(KeyCode.Tab);

        /// <summary>Niente altro tiene lo schermo o i comandi.</summary>
        static bool SiPuo => !PlayerController.UiOpen && !PlayerController.CutsceneActive && !PlayerController.Seduto && !PlayerController.RuotaAperta
            && !PlayerController.TelefonoAperto && !SalentoGame.InArresto && !SalaSlotInterno.Buio;

        // ------------------------------------------------------------------ spostarsi

        static float Verso(Gym.Prova p) => Mathf.Atan2(p.a[0] - p.da[0], p.a[2] - p.da[2]) * Mathf.Rad2Deg;

        void Vai(Gym.Stanza s)
        {
            m_pagina = Pagina.Niente;
            if (MissionManager.Instance.ActiveMission != null) MissionManager.Instance.AbortMission();
            m_qui = s;
            Porta(s.Arrivo, s.arrivo[2]);
            Annuncia(s);
        }

        void Annuncia(Gym.Stanza s) => Di(s.nome + ": " + s.cosa, Hud.Tufo, 5f);

        /// <summary>Mette il giocatore in quel punto, a piedi e in piedi, con la visuale alle spalle.</summary>
        void Porta(Vector3 p, float angolo)
        {
            var ped = Ped.Instance;
            var verso = Quaternion.Euler(0f, angolo, 0f);
            FollowCamera.Gira(angolo);
            Disarma();
            m_ricercatoDa = -1f;
            if (ped == null || ped.IsDead) { SalentoGame.Riparti(p, verso, ped != null ? ped.Weapon : 0); return; }
            Scendi(ped);
            var cc = ped.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            ped.transform.SetPositionAndRotation(p + Vector3.up * 0.1f, verso);
            if (cc != null) cc.enabled = true;
            Physics.SyncTransforms();
        }

        /// <summary>Giù dal mezzo, che si ferma: scendere in corsa farebbe male.</summary>
        static void Scendi(Ped ped)
        {
            if (ped.IsInBoat) { ped.ExitBoat(); return; }
            var car = ped.CurrentVehicle;
            if (car == null) return;
            if (car.RigidBody != null) { car.RigidBody.linearVelocity = Vector3.zero; car.RigidBody.angularVelocity = Vector3.zero; }
            ped.ExitVehicle();
        }

        /// <summary>Nella Gym niente ospedale: si ricomincia dall'ingresso della stanza.</summary>
        bool MortoInGym(Ped ped)
        {
            if (!ped.IsDead) { m_mortoDa = -1f; return false; }
            m_pagina = Pagina.Niente;
            if (MissionManager.Instance.ActiveMission != null || MissionHUD.Instance != null && MissionHUD.Instance.FermoAFineMissione) return true;    // ci pensa "Riprova"
            if (m_mortoDa < 0f) m_mortoDa = Time.time;
            if (Time.time - m_mortoDa < 2.5f) return true;
            m_mortoDa = -1f;
            TogliNemici();
            WantedSystem.ClearWanted();
            Porta(m_qui.Arrivo, m_qui.arrivo[2]);
            return true;
        }

        // ------------------------------------------------------------------ rimettere a posto

        /// <summary>La stanza torna come all'inizio: mezzi, barche, personaggi, sagome, coni, nemici, lampade, stelle e vita.</summary>
        void Rimetti(Gym.Stanza s)
        {
            m_pagina = Pagina.Niente;
            var ped = Ped.Instance;
            if (MissionManager.Instance.ActiveMission != null) MissionManager.Instance.AbortMission();
            WantedSystem.ClearWanted();
            TogliNemici();
            SpegniLampade(s.id);
            foreach (var b in m_birilli) if (b.stanza == s.id) Raddrizza(b);
            m_ricercatoDa = -1f;
            bool mezzi = m_mezzi.Exists(m => m.stanza == s);
            if (mezzi && ped != null && ped.IsInVehicle) Porta(s.Arrivo, s.arrivo[2]);
            // via anche i mezzi arrivati dopo: quelli noleggiati al totem dell'officina, le Gazzelle rimaste
            // (nel paesino no: le auto ferme sono quelle del paese, le tiene ParkedVehicles)
            for (int i = Car.All.Count - 1; i >= 0 && s != m_paesino; i--)
            {
                var c = Car.All[i];
                if (c != null && c.Driver == null && s.Dentro(c.transform.position, 4f) && !m_mezzi.Exists(m => m.car == c)) Destroy(c.gameObject);
            }
            foreach (var m in m_mezzi)
            {
                if (m.stanza != s) continue;
                if (m.car != null) { m.car.gameObject.SetActive(false); Destroy(m.car.gameObject); }     // spento subito: quello nuovo nasce nello stesso posto
                m.messo = false;
            }
            m_sportelli = false;
            if (s.id == "porto") RimettiBarche(ped);
            else if (s.id == "camerino") RimettiCamerino();
            else if (s.id == "missione") SpegniPassi();
            if (ped != null && !ped.IsDead) ped.Health = ped.MaxHealth;
            SalentoAudio.PlayUi("ui_ok");
            Di(s.nome + ": tutto a posto", Hud.Verde, 3f);
        }

        /// <summary>I mezzi di una stanza nascono quando ci si avvicina, due per fotogramma: i 75 dell'autorimessa tutti insieme sarebbero uno scatto.</summary>
        void MettiMezzi(Vector3 io)
        {
            int fatti = 0;
            foreach (var m in m_mezzi)
            {
                if (m.messo || !m.stanza.Dentro(io, 60f)) continue;
                m.messo = true;
                m.car = Car.Create(m.dati.model, Gym.V(m.dati.p) + Vector3.up * Gym.Pavimento, Quaternion.Euler(0f, m.dati.r, 0f));
                if (++fatti == 2) break;
            }
        }

        static void Raddrizza(Birillo b)
        {
            b.giu = false;
            b.rb.linearVelocity = Vector3.zero;
            b.rb.angularVelocity = Vector3.zero;
            b.t.SetPositionAndRotation(b.p, Quaternion.identity);
            b.rb.position = b.p;
            b.rb.rotation = Quaternion.identity;
            b.rb.Sleep();
        }

        // ------------------------------------------------------------------ arena

        void ChiamaNemici(int quanti, int arma)
        {
            m_pagina = Pagina.Niente;
            TogliNemici();
            var ped = Ped.Instance;
            if (ped == null) return;
            foreach (var n in Gym.Leggi().nemici)
            {
                if (n.n > quanti) continue;
                var ai = PedAI.Spawn(124 + m_nemici.Count % 4, Gym.V(n.p) + Vector3.up * 0.1f, Quaternion.Euler(0f, n.r, 0f));
                ai.MyPed.Weapon = arma;
                ai.StartChasing(ped);
                m_nemici.Add(ai.MyPed);
            }
            m_inPiedi = m_nemici.Count;
            m_arenaDa = Time.time;
            m_obiettivo = "Nemici in piedi: " + m_inPiedi;
        }

        void TogliNemici()
        {
            foreach (var n in m_nemici) if (n != null) Destroy(n.gameObject);
            m_nemici.Clear();
            m_inPiedi = 0;
        }

        void GuardaArena(Ped ped)
        {
            if (m_inPiedi == 0) return;
            int vivi = 0;
            foreach (var n in m_nemici) if (n != null && !n.IsDead) vivi++;
            if (ped.IsDead) { Di("Ti hanno steso dopo " + Uno(Time.time - m_arenaDa) + " secondi", Hud.Rosso, 6f); m_inPiedi = 0; return; }
            if (vivi == m_inPiedi) return;
            m_inPiedi = vivi;
            m_obiettivo = "Nemici in piedi: " + vivi;
            if (vivi == 0) Di($"Arena vuota in {Uno(Time.time - m_arenaDa)} secondi, vita rimasta {Mathf.CeilToInt(ped.Health)}", Hud.Verde, 7f);
        }
    }
}
