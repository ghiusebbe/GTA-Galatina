using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La guerra dei parcheggi: a Gallipoli ogni parcheggio ha il suo abusivo con la pettorina. Lo si paga, lo si compra o lo si caccia;
    /// poi ci si mette uno dei propri, che incassa da solo secondo quanta gente c'è, e i soldi si vanno a ritirare. Ogni tanto il vecchio
    /// padrone torna con gli amici, o passa il vigile. Qui: chi c'è, i soldi e i tasti. L'auto e la sosta: GuerraParcheggi.Sosta.cs.
    /// Le botte, le telefonate e il vigile: GuerraParcheggi.Guai.cs. I conti e i testi: Parcheggi.cs.
    /// </summary>
    public partial class GuerraParcheggi : MonoBehaviour
    {
        public static GuerraParcheggi Instance { get; private set; }

        const float Compare = 170f, Sparisce = 240f;     // il parcheggiatore, da quando si è vicini
        const float Accanto = 3.2f;                      // metri per parlargli
        const float Tieni = 0.6f;                        // secondi di tasto premuto per comprarlo: non si spendono mille euro per sbaglio

        class Lotto
        {
            public Parcheggi.Parcheggio p;
            public Vector3 posto, guarda;
            public List<Vector2> bordo;
            public string tuo, suo, tornato;             // per le mappe, che lo chiedono a ogni fotogramma
            public Parcheggi.Stato S => Parcheggi.Di(Save, p.id);
            public string Mio => p.mio.nome;
        }
        readonly List<Lotto> m_lotti = new List<Lotto>();

        enum Fase { Normale, Parlano, Botte, Difesa }
        Fase m_fase;

        Lotto m_qui;                                     // il parcheggio dove si è adesso
        Ped m_lui; int m_luiModel;                       // chi ci sta, e con che vestiti
        ManoAlzata m_mano;
        Vector3 m_posa;                                  // dove sta in piedi
        bool m_vuoto;                                    // è scappato o è a terra: fino alla prossima volta non c'è nessuno
        Transform m_ufficio;
        Coroutine m_scena;

        float m_ora = -1f, m_prossimo;
        int m_oraScritta = -1;
        readonly System.Random m_caso = new System.Random();

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        static SalentoSave Save => MissionManager.Instance.Save;
        static void Avvisa(string s, float secondi = 5f) => AutoSuCommissione.Instance.Avvisa(s, secondi);
        static Vector3 Piano(Vector3 v) { v.y = 0f; return v; }
        static float Metri(Vector3 a, Vector3 b) => Piano(a - b).magnitude;

        bool Elenca(SalentoWorld w)
        {
            if (m_lotti.Count > 0) return true;
            var r = Parcheggi.R;
            var paese = w.Data.towns.Find(t => t.id == r.citta);
            if (paese == null || r.parcheggi.Count == 0 || !w.TryGetOsmTown(r.citta, out var dati)) { enabled = false; return false; }
            Vector3 c = w.GetTownCenter(r.citta);
            Vector2 sposta = w.Projection.RealMetersBetween(paese.lat, paese.lon, dati.centerLat, dati.centerLon);
            foreach (var p in r.parcheggi)
            {
                var dentro = new Vector2(p.dentro[0], p.dentro[1]);
                foreach (var a in dati.areas)
                {
                    if (a.kind != "parcheggio") continue;
                    var bordo = new List<Vector2>();
                    for (int i = 0; i + 1 < a.points.Count; i += 2) bordo.Add(new Vector2(a.points[i], a.points[i + 1]));
                    if (!PolygonUtil.Contains(bordo, dentro)) continue;
                    var qui = new Vector2(c.x, c.z) + sposta;
                    for (int i = 0; i < bordo.Count; i++) bordo[i] += qui;
                    m_lotti.Add(new Lotto { p = p, bordo = bordo, tuo = "Tuo: lo tiene " + p.mio.nome, suo = "Lo tiene " + p.padrone.nome, tornato = "È tornato " + p.padrone.nome, guarda = Quaternion.Euler(0f, p.guarda, 0f) * Vector3.forward,
                        posto = Rilievo.A(new Vector3(qui.x + p.posto[0], 0f, qui.y + p.posto[1])) });
                    break;
                }
            }
            enabled = m_lotti.Count > 0;
            return enabled;
        }

        static bool Dentro(Lotto l, Vector3 p) => PolygonUtil.Contains(l.bordo, new Vector2(p.x, p.z));

        // ------------------------------------------------------------------ per la mappa

        /// <summary>Quanti sono, e poi l'uno dopo l'altro: dove, come si chiama, di chi è, e se in questo momento c'è un guaio.</summary>
        public int Quanti => m_lotti.Count;
        public (Vector3 dove, string nome, string sotto, bool mio, bool guaio) Segno(int i)
        {
            var l = m_lotti[i];
            var s = l.S;
            bool guaio = m_guaio != Guaio.Niente && m_dove == l;
            return (l.posto, l.p.nome, guaio ? (m_guaio == Guaio.Vigili ? "Arriva il vigile" : l.tornato) : s.mio ? l.tuo : l.suo, s.mio, guaio);
        }

        // ------------------------------------------------------------------ ogni fotogramma

        void Update()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            var w = SalentoWorld.Instance;
            if (me == null || mm == null || w == null || !w.IsBuilt || AutoSuCommissione.Instance == null || !Elenca(w)) return;

            bool libero = mm.ActiveMission == null && !me.IsDead && !SalentoGame.InArresto;
            if (!libero && (m_fase != Fase.Normale || m_guaio != Guaio.Niente)) Interrompi(mm.ActiveMission != null);
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.25f;
                Ore(mm);
                Presenza(me, w, libero);
                Guai(me, libero);
                GuardaGraffio(me);
                ScriviInvito(me, mm, libero);
            }
            MuoviAltri();
            if (m_lui == null || m_lui.IsDead) { m_vicino = false; return; }
            if (m_fase == Fase.Normale && libero)
            {
                if (m_lui.Health < m_lui.MaxHealth) { Colpito(me); return; }
                Accoglie(me);
                Tasti(me);
            }
            Muovi(me);
        }

        /// <summary>Le ore passano anche dormendo o in taxi, e intanto si incassa; l'orologio messo indietro da una missione non conta.</summary>
        void Ore(MissionManager mm)
        {
            var cielo = SalentoAtmosphere.Instance;
            if (cielo == null) return;
            float da = m_ora, passate = m_ora < 0f ? 0f : Mathf.Repeat(cielo.Hours - m_ora, 24f);
            m_ora = cielo.Hours;
            if (passate <= 0f || passate >= 12f) return;
            m_respiro -= passate;
            float tempo = Bagnanti.Tempo(cielo.CurrentWeather);
            foreach (var l in m_lotti)
            {
                var s = l.S;
                s.pagato = Mathf.Max(0f, s.pagato - passate);
                if (!s.mio) continue;
                bool guaio = m_guaio != Guaio.Niente && m_dove == l;
                if (!guaio) s.sacca = Mathf.Min(Parcheggi.R.marsupio, s.sacca + Parcheggi.Incasso(l.p, da, passate, tempo));
                if (!guaio && mm.ActiveMission == null) s.prossimo -= passate;
            }
            if (cielo.CurrentHour == m_oraScritta) return;
            m_oraScritta = cielo.CurrentHour;
            mm.Save.Store();
        }

        // ------------------------------------------------------------------ chi c'è

        void Presenza(Ped me, SalentoWorld w, bool libero)
        {
            Vector3 io = me.transform.position;
            if (m_qui != null && m_fase == Fase.Normale && Metri(io, m_qui.posto) > Sparisce) Via();
            if (m_qui == null)
            {
                foreach (var l in m_lotti) if (Metri(io, l.posto) < Compare && (m_qui == null || Metri(io, l.posto) < Metri(io, m_qui.posto))) m_qui = l;
                // il paese è ancora in costruzione: senza terra sotto i piedi si cade
                if (m_qui != null && !Physics.Raycast(m_qui.posto + Vector3.up * 40f, Vector3.down, 80f, ~0, QueryTriggerInteraction.Ignore)) m_qui = null;
                if (m_qui == null) return;
                m_posa = w.FindFreeSpot(m_qui.posto, 0.5f, 8f);
                Ufficio();
            }
            if (m_fase != Fase.Normale) return;
            if (m_lui != null && m_lui.IsDead) { Congeda(m_lui, false); m_lui = null; m_vuoto = true; }

            bool mio = m_qui.S.mio, guaio = m_guaio != Guaio.Niente && m_dove == m_qui;
            int model = !mio ? m_qui.p.padrone.model : guaio && m_guaio == Guaio.Vigili ? m_qui.p.mio.borghese : m_qui.p.mio.model;
            bool deve = guaio || (libero && (SalentoAtmosphere.Instance == null || Parcheggi.Aperto(SalentoAtmosphere.Instance.Hours)));
            if (m_lui != null)
            {
                if (deve && m_luiModel == model) return;
                // si cambia (la pettorina, il turno finito) quando non lo si guarda
                if (Metri(io, m_lui.transform.position) < 60f && TrafficManager.InVista(m_lui.transform.position)) return;
                Destroy(m_lui.gameObject);
                m_lui = null;
            }
            if (!deve || m_vuoto) return;
            bool visto = Metri(io, m_posa) < 60f && TrafficManager.InVista(m_posa);
            Vector3 dove = visto ? Spunta(m_posa, 18f, 50f) : m_posa + Vector3.up * 0.1f;
            m_lui = Ped.Spawn(model, dove, Quaternion.LookRotation(m_qui.guarda));
            m_luiModel = model;
            m_mano = m_lui.gameObject.AddComponent<ManoAlzata>();
        }

        /// <summary>Qui ha finito: se ne va per la sua strada, o resta a terra finché lo si guarda.</summary>
        static void Congeda(Ped chi, bool fretta)
        {
            if (chi == null) return;
            if (chi.IsDead) CavalloDiRitorno.PoiVia(chi.gameObject);
            else CavalloDiRitorno.Libera(chi, fretta);
        }

        /// <summary>Si è andati lontano: qui non serve più niente.</summary>
        void Via()
        {
            Molla();
            if (m_lui != null) Destroy(m_lui.gameObject);
            if (m_ufficio != null) Destroy(m_ufficio.gameObject);
            m_lui = null;
            m_ufficio = null;
            m_qui = null;
            m_vuoto = false;
        }

        /// <summary>L'ufficio: l'ombrellone, la sdraio e la borsa frigo. È dell'uno come dell'altro.</summary>
        void Ufficio()
        {
            var lib = OsmTownBuilder.Lib(SalentoWorld.Instance.Materials);
            m_ufficio = new GameObject("ufficio del parcheggio").transform;
            Vector3 dietro = -m_qui.guarda, lato = Vector3.Cross(Vector3.up, m_qui.guarda);
            void Metti(string cosa, float d, float l, float giro)
            {
                var o = lib?.CreaOggetto(cosa, m_ufficio);
                if (o.HasValue) o.Value.oggetto.SetPositionAndRotation(Rilievo.A(m_qui.posto + dietro * d + lato * l), Quaternion.Euler(0f, m_qui.p.guarda + giro, 0f));
            }
            Metti("spiaggia_ombrellone_1", 1.9f, 0.7f, 0f);
            Metti("spiaggia_sdraio_1", 1.7f, 0f, 12f);
            Metti("spiaggia_borsa_frigo", 1.5f, -0.65f, 80f);
        }

        /// <summary>Un punto fra min e max metri da lì dove chi arriva non si vede spuntare: dietro una casa, o alle spalle di chi gioca.</summary>
        Vector3 Spunta(Vector3 attorno, float min, float max)
        {
            var w = SalentoWorld.Instance;
            float quota = Rilievo.Quota(attorno), voto = float.MinValue;
            Vector3 meglio = attorno;
            for (int i = 0; i < 40; i++)
            {
                float r = min + (max - min) * (float)m_caso.NextDouble();
                Vector3 p = Rilievo.A(attorno + Quaternion.Euler(0f, m_caso.Next(360), 0f) * Vector3.forward * r);
                if (!w.IsOnLand(p) || Mathf.Abs(p.y - quota) > 2.5f) continue;             // non sotto le mura, né in mare
                float v = (TrafficManager.InVista(p) ? -1000f : 0f) - r;
                if (v <= voto) continue;
                voto = v;
                meglio = p;
            }
            return w.FindFreeSpot(meglio, 0.5f, 10f) + Vector3.up * 0.1f;
        }

        /// <summary>Lui: al suo posto a guardare chi arriva, incontro a chi deve pagare, o un passo indietro mentre volano le botte.</summary>
        void Muovi(Ped me)
        {
            if (m_lui == null || m_luiAi != null) return;               // si sta battendo: lo muove PedAI
            Vector3 io = me.transform.position, qui = m_lui.transform.position;
            float d = Metri(io, qui);
            if (m_fase == Fase.Botte)
            {
                m_lui.Movement = d < 5f ? Piano(qui - io).normalized * 0.7f : Vector3.zero;
                m_lui.Heading = Piano(io - qui).normalized;
                return;
            }
            bool viene = m_fase == Fase.Normale && m_viene;
            bool aspetta = m_fase != Fase.Normale || (!viene && (m_deve || d < Accanto));      // sta ad ascoltare: non torna al posto mentre gli si parla
            Vector3 meta = viene ? io : m_posa;
            float manca = Metri(meta, qui);
            if (!aspetta && manca > (viene ? 2.3f : 1.3f))
            {
                m_lui.Heading = Vector3.zero;
                m_lui.Movement = m_lui.PathDirection(meta) * (viene ? 1f : 0.8f);
                m_lui.IsRunOn = manca > 14f;
                return;
            }
            m_lui.Movement = Vector3.zero;
            m_lui.IsRunOn = false;
            var altro = m_vigile != null && m_fase == Fase.Parlano ? m_vigile : null;
            if (altro != null) m_lui.Heading = Piano(altro.transform.position - qui).normalized;
            else m_lui.Heading = d < 40f && d > 0.3f ? Piano(io - qui) / d : m_qui.guarda;
        }

        // ------------------------------------------------------------------ i tasti

        /// <summary>Gli si può parlare: il tasto delle attività serve a questo (SalentoActivities).</summary>
        public static bool Vicino => Instance != null && Instance.m_vicino;
        bool m_vicino, m_giaPremuto;
        float m_premutoDa = -1f;
        readonly KeyCode[] m_tasti = new KeyCode[3];
        readonly string[] m_azioni = new string[3];
        int m_righe, m_scritto = -1;
        string m_sotto;

        static KeyCode Usa => SalentoActivities.Instance != null ? SalentoActivities.Instance.interactKey : KeyCode.E;
        const KeyCode Caccia = KeyCode.H;

        /// <summary>I testi dell'invito, riscritti solo quando cambia qualcosa.</summary>
        void ScriviInvito(Ped me, MissionManager mm, bool libero)
        {
            m_vicino = libero && m_fase == Fase.Normale && m_lui != null && !m_lui.IsDead && !me.IsInCraft && !me.IsSwimming && !PlayerController.UiOpen && !PlayerController.CutsceneActive
                && mm.NearbyAvailableMission == null && Metri(me.transform.position, m_lui.transform.position) < Accanto;
            if (!m_vicino) { m_premutoDa = -1f; return; }
            var s = m_qui.S;
            var p = m_qui.p;
            int sacca = Mathf.FloorToInt(s.sacca), alOra = 0;
            var cielo = SalentoAtmosphere.Instance;
            if (s.mio && cielo != null) alOra = Mathf.RoundToInt(p.alOra * Parcheggi.Pieno(p, cielo.Hours, Bagnanti.Tempo(cielo.CurrentWeather)));
            int stato = m_lotti.IndexOf(m_qui) + (s.mio ? 10 : 0) + (m_deve ? 100 : 0) + sacca * 1000 + alOra * 1000000;
            if (stato == m_scritto) return;
            m_scritto = stato;
            m_righe = 0;
            if (s.mio)
            {
                m_sotto = $"{p.mio.nome} ha {Hud.Euro(sacca)} nel marsupio" + (sacca >= Parcheggi.R.marsupio ? ": è pieno" : alOra > 0 ? $", adesso ne fa {Hud.Numero(alOra)} all'ora" : "");
                Riga(Usa, sacca > 0 ? "Prendi i soldi" : "Chiedi com'è andata");
                return;
            }
            m_sotto = s.pagato > 0f ? $"{p.padrone.nome}: la sosta è pagata" : $"{p.padrone.nome}: {Hud.Euro(Parcheggi.R.prezzo)} a macchina";
            if (m_deve) Riga(Usa, "Paga " + Hud.Euro(Parcheggi.R.prezzo));
            Riga(Usa, $"Tieni premuto: compralo a {Hud.Euro(p.compra)}");
            Riga(Caccia, "Caccialo");
        }

        void Riga(KeyCode tasto, string azione) { m_tasti[m_righe] = tasto; m_azioni[m_righe++] = azione; }

        void Tasti(Ped me)
        {
            if (!m_vicino || PlayerController.UiOpen || PlayerController.TelefonoAperto) { m_premutoDa = -1f; return; }
            bool mio = m_qui.S.mio;
            if (Comandi.Giu(Usa))
            {
                if (mio) { Ritira(me); return; }
                m_premutoDa = Time.unscaledTime;
            }
            else if (m_premutoDa >= 0f && !Comandi.Tenuto(Usa))
            {
                m_premutoDa = -1f;
                if (m_deve) Paga(me);
            }
            else if (m_premutoDa >= 0f && Time.unscaledTime - m_premutoDa > Tieni)
            {
                m_premutoDa = -1f;
                m_scena = StartCoroutine(Compra(me));
            }
            else if (!mio && Comandi.Giu(Caccia)) m_scena = StartCoroutine(Lite(me));
        }

        // ------------------------------------------------------------------ i soldi

        /// <summary>Parlano fermi, uno davanti all'altro, finché nessuno se ne va o alza le mani.</summary>
        IEnumerator Parlano(List<DialogueLine> righe, Ped me, int soldi = 0)
        {
            m_fase = Fase.Parlano;
            m_vicino = false;
            var lui = m_lui;
            string nome = m_qui.S.mio ? m_qui.Mio : m_qui.p.padrone.nome;
            yield return CavalloDiRitorno.Dicono(Parcheggi.Righe(righe, nome, soldi), nome, lui, me, () => m_fase == Fase.Parlano && CavalloDiRitorno.Regge(me, lui));
        }

        /// <summary>Hanno finito di parlare e si può andare avanti: nessuno si è fatto male, e lui è ancora qui.</summary>
        bool Dunque(Ped me, Ped lui)
        {
            m_fase = Fase.Normale;
            m_scena = null;
            return lui != null && lui == m_lui && CavalloDiRitorno.Regge(me, lui);
        }

        IEnumerator Dice(List<DialogueLine> righe, Ped me, int soldi = 0)
        {
            var lui = m_lui;
            yield return Parlano(righe, me, soldi);
            Dunque(me, lui);
        }

        IEnumerator Compra(Ped me)
        {
            var lui = m_lui;
            var l = m_qui;
            bool puo = Save.money >= l.p.compra;
            yield return Parlano(puo ? l.p.padrone.vendi : l.p.padrone.nosordi, me, l.p.compra);
            if (Dunque(me, lui) && puo && Save.TrySpend(l.p.compra)) Preso(l, true);
        }

        /// <summary>Il parcheggio passa a chi gioca: quello di prima se ne va, il suo arriva.</summary>
        void Preso(Lotto l, bool comprato)
        {
            var r = Parcheggi.R;
            var s = l.S;
            s.mio = true;
            s.comprato = comprato;
            s.sacca = s.pagato = 0f;
            s.vinte = 0;
            s.prossimo = Parcheggi.ACaso(r.primo, m_caso);
            Molla();
            m_graffio = m_graffiata = null;
            Congeda(m_lui, !comprato);
            m_lui = null;
            m_vuoto = false;
            SalentoAudio.PlayUi("jackpot");
            var mm = MissionManager.Instance;
            bool tutti = Parcheggi.Miei(Save) >= m_lotti.Count && !Save.parcheggiTutti;
            if (tutti)
            {
                Save.parcheggiTutti = true;
                Save.AddMoney(r.premio);
                mm.ShowBigMessage("I parcheggi sono tutti tuoi", "+" + Hud.Euro(r.premio));
            }
            else mm.ShowBigMessage(l.p.nome, "È tuo");
            Avvisa($"{l.Mio} incassa {Hud.Euro(r.prezzo)} a macchina: passa ogni tanto a ritirare", 7f);
            Save.Store();
        }

        int m_ecco = -1;
        float m_eccoDa = -100f;

        void Ritira(Ped me)
        {
            var s = m_qui.S;
            int soldi = Mathf.FloorToInt(s.sacca);
            var mio = m_qui.p.mio;
            if (soldi <= 0) { m_scena = StartCoroutine(Dice(mio.vuoto, me)); return; }
            s.sacca = 0f;
            Save.parcheggiIncasso += soldi;
            Save.AddMoney(soldi);
            SalentoAudio.PlayUi("monete");
            Avvisa($"+{Hud.Euro(soldi)}", 3f);
            if (m_guaio != Guaio.Niente || Time.time - m_eccoDa < 60f || mio.ecco.Count == 0) return;
            m_eccoDa = Time.time;
            m_ecco++;
            m_scena = StartCoroutine(Dice(mio.ecco.GetRange(m_ecco % mio.ecco.Count, 1), me));
        }

        // ------------------------------------------------------------------ schermo

        void OnGUI()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (me == null || mm == null || !Hud.Adesso || PlayerController.UiOpen || PlayerController.CutsceneActive || mm.ActiveMission != null) return;
            if (m_vicino && m_righe > 0) Hud.InvitoLuogo(m_qui.p.nome, Hud.Tufo, m_sotto, m_tasti, m_azioni, m_righe);
            DisegnaGuaio(me);
        }
    }
}
