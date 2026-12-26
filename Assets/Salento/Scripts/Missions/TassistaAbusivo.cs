using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il tassista abusivo: a Lecce, su un'auto qualsiasi, si tiene premuto il tasto dei lavori (SalentoJobs) e comincia il turno. Qualcuno
    /// alza la mano, sale, dice dove va; paga secondo il tempo e come si è guidato, e poi ne arriva un altro. Ogni tipo di cliente ha una
    /// barra che si riempie per cose diverse: l'ubriaco con le curve, la sposa se si va piano, l'emigrante con le botte. Chi sono, che cosa
    /// dicono e tutti i conti: Clienti.cs. Il tassista con la licenza: TassistaAbusivo.Vero.cs.
    /// </summary>
    public partial class TassistaAbusivo : MonoBehaviour
    {
        public static TassistaAbusivo Instance { get; private set; }

        const float DaTerra = 8f, Arrivo = 10f;                 // metri fra l'auto e chi aspetta, e fra l'auto e la meta
        const float Attorno = 60f, Lontano = 700f;              // oltre il bordo della città: per cominciare, e per continuare
        const float Compare = 170f;
        const int NomeLungo = 26;                               // lettere del nome di una via che stanno in una battuta

        enum Fase { Spento, Cerca, Sale, Corsa, Scende, Vero }
        Fase m_fase;

        Clienti.Cliente m_c;
        Clienti.Posto m_dove;
        Ped m_ped;                                              // il cliente: a terra, o dentro m_auto
        ManoAlzata m_mano;
        Car m_auto;
        MissionMarker m_marker;
        Vector3 m_qui, m_ciglio, m_guarda, m_meta;              // la via dove aspetta, dove sta in piedi, da che parte guarda, dove va
        float m_metri, m_aria, m_scadenza, m_barra, m_salute;
        bool m_basta, m_chiamato;
        int m_corse, m_persi, m_guadagno, m_stelleViste;
        float m_fuoriDal = -1f, m_prossimo, m_chiama;
        string m_testo;
        Coroutine m_scena, m_parla;
        Ped m_giu;                                              // rimasto a bordo a turno finito: scende appena ci si ferma

        // come si guida: lo misura FixedUpdate
        float m_laterale, m_frenata, m_prima, m_piano;
        bool m_contromano;

        List<int> m_vie;                                        // marciapiedi di Lecce lungo le vie dove passa un'auto (indici di RoadNetwork.sidewalks)
        readonly List<string> m_ultimi = new List<string>();
        readonly HashSet<string> m_dette = new HashSet<string>();
        readonly System.Random m_caso = new System.Random();

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        static SalentoSave Save => MissionManager.Instance.Save;
        static void Avvisa(string s) => SalentoJobs.Instance.Avvisa(s);
        static int Stelle => WantedSystem.Instance != null ? WantedSystem.Instance.Stars : 0;
        static Vector3 Piano(Vector3 v) { v.y = 0f; return v; }

        public bool InTurno => m_fase != Fase.Spento;
        /// <summary>Dove portano le mappe: il cliente che aspetta, o dove vuole andare.</summary>
        public Vector3? Target => m_fase == Fase.Cerca || m_fase == Fase.Sale ? m_qui : m_fase == Fase.Corsa && !m_basta ? m_meta : (Vector3?)null;

        /// <summary>Un'auto dove un cliente può salire: né l'Apetta, né una moto o un trattore.</summary>
        static bool Adatta(Car car) => car != null && !car.IsWrecked && !car.ShowsDriver && car.Model != SalentoJobs.ApeModel;

        static bool InCitta(Vector3 p, float oltre)
        {
            var w = SalentoWorld.Instance;
            foreach (var t in w.Data.towns)
                if (t.id == Clienti.R.citta) return Piano(p - w.GetTownCenter(t.id)).magnitude < t.radius + oltre;
            return false;
        }

        /// <summary>Qui e su quest'auto si può cominciare il turno.</summary>
        public bool SiPuo(Ped me) => m_fase == Fase.Spento && me != null && Adatta(me.CurrentVehicle) && TrafficManager.Network != null && InCitta(me.transform.position, Attorno);

        // ------------------------------------------------------------------ il turno

        public void Inizia(Ped me)
        {
            if (!SiPuo(me)) return;
            if (m_vie == null) ElencaVie();
            m_corse = m_persi = m_guadagno = 0;
            m_veroVisto = false;
            m_auto = me.CurrentVehicle;
            m_fuoriDal = -1f;
            if (NuovoCliente()) SalentoAudio.PlayUi("ui_ok");
        }

        public void Smetti() => Finisci("Turno finito");

        void ElencaVie()
        {
            var net = TrafficManager.Network;
            var w = SalentoWorld.Instance;
            m_vie = new List<int>();
            for (int i = 0; i < net.sidewalks.Count; i++)
            {
                var s = net.sidewalks[i];
                if (RoadNetwork.Carrabile(s.via.kind) && s.via.width - s.via.stalli >= 3.5f && InCitta(s.pos, 0f) && w.IsOnLand(s.pos)) m_vie.Add(i);
            }
        }

        static bool ColNome(OsmWay via) => !string.IsNullOrEmpty(via.name) && via.name.Length <= NomeLungo
            && (via.name.StartsWith("Via") || via.name.StartsWith("Piazza") || via.name.StartsWith("Corso"));

        /// <summary>Una via a caso fra min e max metri da p; col nome, se serve da dire. -1 se non ce n'è.</summary>
        int ViaACaso(Vector3 p, float min, float max, bool colNome)
        {
            var net = TrafficManager.Network;
            int scelta = -1, viste = 0;
            foreach (int i in m_vie)
            {
                var s = net.sidewalks[i];
                float d = Piano(s.pos - p).sqrMagnitude;
                if (d < min * min || d > max * max || (colNome && !ColNome(s.via))) continue;
                if (m_caso.Next(++viste) == 0) scelta = i;
            }
            return scelta;
        }

        /// <summary>La via più vicina a un luogo (davanti a certe chiese l'auto non ci arriva), ad almeno tanti metri da p.</summary>
        int ViaDi(string poi, Vector3 daP = default, float almeno = 0f)
        {
            if (!SalentoWorld.Instance.TryGetPoi(poi, out var p, out _)) return -1;
            var net = TrafficManager.Network;
            int meglio = -1; float md = 250f * 250f;
            foreach (int i in m_vie)
            {
                float d = Piano(net.sidewalks[i].pos - p).sqrMagnitude;
                if (d < md && (almeno <= 0f || Piano(net.sidewalks[i].pos - daP).sqrMagnitude > almeno * almeno)) { md = d; meglio = i; }
            }
            return meglio;
        }

        /// <summary>Chi alza la mano adesso, dove, e dove vuole andare. Falso (e il turno finisce) se non si trova nessuno.</summary>
        bool NuovoCliente()
        {
            var net = TrafficManager.Network;
            Vector3 io = Ped.Instance.transform.position;
            for (int prova = 0; prova < 16; prova++)
            {
                var c = Clienti.Scegli(SalentoAtmosphere.Instance != null ? SalentoAtmosphere.Instance.Hours : 12f, m_ultimi, m_caso);
                if (c == null) break;
                bool daCerti = c.da.Count > 0;
                int qui = daCerti ? ViaDi(c.da[m_caso.Next(c.da.Count)], io, 60f) : ViaACaso(io, 70f, 260f, false);
                if (qui < 0 && !daCerti) qui = ViaACaso(io, 70f, 900f, false);
                if (qui < 0) continue;
                float lontano = Piano(net.sidewalks[qui].pos - io).magnitude;
                if (prova < 10 && lontano > 900f) continue;          // prima quelli vicini

                Clienti.Posto dove;
                int la;
                if (c.mete.Count > 0)
                {
                    dove = Clienti.Luogo(c.mete[m_caso.Next(c.mete.Count)]);
                    la = dove != null ? ViaDi(dove.poi) : -1;
                }
                else
                {
                    la = ViaACaso(net.sidewalks[qui].pos, 450f, 1500f, true);
                    string via = la >= 0 ? net.sidewalks[la].via.name : null;
                    dove = la >= 0 ? new Clienti.Posto { nome = via, a = "in " + via } : null;
                }
                if (la < 0) continue;
                float metri = net.Lunghezza(net.sidewalks[qui].pos, net.sidewalks[la].pos, 4000f);
                if (metri < 500f || (prova < 12 && metri > 2800f)) continue;            // così vicino ci va a piedi

                Aspetta(c, dove, qui, la, metri);
                return true;
            }
            Finisci("A quest'ora non c'è nessuno");
            return false;
        }

        void Aspetta(Clienti.Cliente c, Clienti.Posto dove, int qui, int la, float metri)
        {
            var net = TrafficManager.Network;
            var s = net.sidewalks[qui];
            var t = net.sidewalks[la];
            // dal lato destro, dove ci si accosta
            Vector3 lato = Vector3.Cross(Vector3.up, s.dir) * (s.via.senso < 0 ? -1f : 1f);
            m_c = c;
            m_dove = dove;
            m_ciglio = s.pos + lato * (s.halfWidth + 1.1f);
            m_guarda = -lato;
            m_qui = Rilievo.A(s.pos + lato * Mathf.Max(0f, s.halfWidth - 1.6f));
            m_meta = t.pos;
            m_metri = metri;
            m_aria = Piano(m_meta - m_qui).magnitude;
            m_ultimi.Add(c.id);
            if (m_ultimi.Count > 2) m_ultimi.RemoveAt(0);
            m_dette.Clear();
            m_basta = m_chiamato = false;
            m_ped = null;
            Segna(m_qui, 3.5f, Maiuscola(c.nome));
            Passa(Fase.Cerca);
        }

        void Passa(Fase fase) { m_fase = fase; m_testo = null; }

        void Segna(Vector3 p, float raggio, string nome)
        {
            if (m_marker != null) Destroy(m_marker.gameObject);
            m_marker = nome == null ? null : MissionMarker.Create(p, raggio, MissionMarker.Kind.Destination, nome);
        }

        static string Maiuscola(string s) => char.ToUpperInvariant(s[0]) + s.Substring(1);

        void Update()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (mm == null || SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (m_giu != null || m_partito != null) Avanzi(me);
            if (m_fase == Fase.Spento) return;

            if (me == null || me.IsDead) { Finisci("Turno finito"); return; }
            if (mm.ActiveMission != null || SalentoGame.InArresto) { Finisci(null); return; }
            bool alVolante = Adatta(me.CurrentVehicle), occupata = m_fase == Fase.Corsa || m_fase == Fase.Scende;
            if (!occupata && alVolante) m_auto = me.CurrentVehicle;     // da vuoti l'auto si può anche cambiare
            if (m_auto == null || (occupata && m_auto.IsWrecked)) { Finisci("L'auto è da buttare"); return; }
            if (m_fase != Fase.Vero && (!alVolante || me.CurrentVehicle != m_auto))
            {
                if (m_fuoriDal < 0f) m_fuoriDal = Time.time;
                if (Time.time - m_fuoriDal > Fuori) { Finisci("Hai lasciato l'auto"); return; }
            }
            else m_fuoriDal = -1f;

            switch (m_fase)
            {
                case Fase.Cerca: Cerca(me); break;
                case Fase.Corsa: Corsa(me); break;
                case Fase.Vero: GuardaVero(me); break;
            }
        }

        float Fuori => m_fase == Fase.Corsa ? 10f : 25f;

        // ------------------------------------------------------------------ chi aspetta

        void Cerca(Ped me)
        {
            Vector3 io = me.transform.position;
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.25f;
                if (!InCitta(io, Lontano)) { Finisci("Fuori Lecce non ti conosce nessuno"); return; }
                float d = Piano(io - m_qui).magnitude;
                if (m_ped == null)
                {
                    if (d < Compare && (d > 50f || !TrafficManager.InVista(m_ciglio))) Prepara();
                }
                else if (d > Compare * 1.8f) { Destroy(m_ped.gameObject); m_ped = null; }
            }
            if (m_ped == null) return;
            if (m_ped.IsDead || m_ped.Health < m_ped.MaxHealth) { Persa(m_ped.IsDead ? "Un cliente in meno" : Maiuscola(m_c.nome) + " ha cambiato idea"); return; }

            Vector3 verso = Piano(m_auto.transform.position - m_ped.transform.position);
            float vicino = verso.magnitude;
            m_ped.Heading = vicino < 45f && vicino > 0.3f ? verso / vicino : m_guarda;
            m_mano.Su = vicino < 110f;
            if (vicino < 50f && !m_chiamato && Clienti.R.chiamate.Count > 0)
            {
                m_chiamato = true;
                SalentoChatter.Dice(m_ped, Clienti.R.chiamate[m_caso.Next(Clienti.R.chiamate.Count)]);
            }
            if (me.CurrentVehicle == m_auto && Stelle == 0 && vicino < DaTerra && Mathf.Abs(m_auto.Speed) < 1f) m_scena = StartCoroutine(Monta(me));
        }

        void Prepara()
        {
            m_ped = Ped.Spawn(m_c.model, SalentoWorld.Instance.FindFreeSpot(m_ciglio, 0.5f, 8f) + Vector3.up * 0.1f, Quaternion.LookRotation(m_guarda));
            m_mano = m_ped.gameObject.AddComponent<ManoAlzata>();
        }

        /// <summary>Lo sportello di chi non guida.</summary>
        static Vector3 Sportello(Car car) => car.transform.position + car.transform.right * ((car.Seat.x > 0f ? -1f : 1f) * (car.HalfWidth + 0.55f)) + car.transform.forward * car.Seat.z;

        IEnumerator Monta(Ped me)
        {
            Passa(Fase.Sale);
            var car = m_auto;
            var lui = m_ped;
            Vector3 ferma = car.transform.position;
            m_mano.Su = false;
            lui.Heading = Vector3.zero;
            bool Regge() => lui != null && !lui.IsDead && lui.Health >= lui.MaxHealth && car != null && !car.IsWrecked && me.CurrentVehicle == car
                && Piano(car.transform.position - ferma).sqrMagnitude < 2.5f * 2.5f;
            for (float fino = Time.time + 9f; Regge() && Time.time < fino;)
            {
                Vector3 d = Sportello(car) - lui.transform.position;
                if (Piano(d).sqrMagnitude < 0.8f) break;
                lui.Movement = lui.PathDirection(Sportello(car)) * 0.9f;
                yield return null;
            }
            if (lui != null) lui.Movement = Vector3.zero;
            if (Regge())
            {
                lui.transform.rotation = Quaternion.Euler(0f, car.transform.eulerAngles.y, 0f);
                SalentoAudio.PlayDoor(car.transform.position);
                car.SwingDoor(false, 1.05f);
                lui.Gesto("Entra", 0.9f);
                yield return new WaitForSeconds(0.8f);
            }
            m_scena = null;
            if (!Regge()) { Passa(Fase.Cerca); yield break; }        // è ripartito: il cliente resta lì
            Passeggero.Sale(lui, car);
            Parti(car);
        }

        // ------------------------------------------------------------------ la corsa

        void Parti(Car car)
        {
            Passa(Fase.Corsa);
            m_barra = 0f;
            m_salute = car.Health;
            m_laterale = m_frenata = 0f;
            m_prima = car.Speed;
            m_piano = -8f;                                              // i primi secondi si parte e si parla
            m_contromano = false;
            m_scadenza = Time.time + Clienti.Secondi(m_c, m_metri);
            Segna(m_meta, 5f, Maiuscola(m_dove.nome));
            Di("sale", m_c.sale);
        }

        void FixedUpdate()
        {
            if (m_fase != Fase.Corsa || m_auto == null || m_auto.RigidBody == null) return;
            float v = m_auto.Speed;
            m_laterale = Mathf.Lerp(m_laterale, v * m_auto.RigidBody.angularVelocity.y, 0.15f);
            m_frenata = Mathf.Lerp(m_frenata, (Mathf.Abs(m_prima) - Mathf.Abs(v)) / Time.fixedDeltaTime, 0.15f);
            m_prima = v;
        }

        void Corsa(Ped me)
        {
            float kmh = Mathf.Abs(m_auto.Speed) * 3.6f;
            if (m_basta)
            {
                if (kmh < 4f) Scende(null);
                return;
            }

            // come sta
            m_piano = Clienti.VaPiano(kmh) ? m_piano + Time.deltaTime : Mathf.Min(m_piano, 0f);
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.5f;
                m_contromano = m_c.soffre.contromano > 0f && kmh > 10f && TrafficManager.Network.Contromano(m_auto.transform.position, m_auto.transform.forward * Mathf.Sign(m_auto.Speed));
            }
            float danno = m_salute - m_auto.Health;
            m_salute = m_auto.Health;
            if (danno > 0.5f) { m_barra += Clienti.Botta(m_c.soffre, danno); Di("botta", m_c.botta); }
            m_barra = Mathf.Clamp01(m_barra + Time.deltaTime * Clienti.AlSecondo(m_c.soffre, new Clienti.Guida
            {
                laterale = m_laterale, frenata = m_frenata, kmh = kmh, pianoDa = m_piano, derapa = m_auto.IsDrifting, contromano = m_contromano, stelle = Stelle
            }));
            if (m_barra >= 1f) { Basta(); return; }

            Vector3 d = Piano(m_auto.transform.position - m_meta);
            if (m_contromano) Di("contromano", m_c.contromano);
            else if (m_piano > 4f && m_c.soffre.lento > 0f) Di("lento", m_c.lento);
            else if (d.magnitude < m_aria * 0.5f) Di("meta", m_c.meta);
            if (d.magnitude < Arrivo && kmh < 4f) Arrivato();
        }

        void Basta()
        {
            m_basta = true;
            m_testo = null;
            Segna(Vector3.zero, 0f, null);
            if (m_c.sporca > 0)
            {
                Save.AddMoney(-m_c.sporca);
                m_guadagno -= m_c.sporca;
                Avvisa($"Sedili da pulire: -{m_c.sporca} €");
            }
            Zitto();
            Di("basta", m_c.basta);
        }

        void Arrivato()
        {
            float avanza = Mathf.Max(0f, m_scadenza - Time.time);
            int paga = Clienti.Paga(m_c, m_metri, avanza, m_barra, out int mancia);
            m_corse++;
            m_guadagno += paga;
            var s = Save;
            s.taxiClienti++;
            s.taxiGuadagno += paga;
            bool premio = m_corse >= Clienti.R.traguardo && s.jobBestTaxi < Clienti.R.traguardo;
            s.jobBestTaxi = Mathf.Max(s.jobBestTaxi, m_corse);
            s.AddMoney(paga + (premio ? Clienti.R.premio : 0));
            if (premio) MissionManager.Instance.ShowBigMessage("Tassista abusivo", "+" + Hud.Euro(Clienti.R.premio), Clienti.R.traguardo + " clienti in un turno");
            Avvisa($"+{paga} €" + (avanza <= 0f ? ", in ritardo" : mancia > 0 ? $", {mancia} di mancia" : ", niente mancia"));
            SalentoAudio.PlayUi("ui_ok");
            Zitto();
            Scende(avanza > 0f ? m_c.bene : m_c.male);
        }

        /// <summary>Il cliente scende e dice la sua; intanto si pensa al prossimo. Senza battute = se ne va a metà strada, ed è uno perso.</summary>
        void Scende(List<DialogueLine> righe)
        {
            Passa(Fase.Scende);
            Segna(Vector3.zero, 0f, null);
            if (righe == null) m_persi++;
            m_scena = StartCoroutine(FaiScendere(m_ped, m_auto, righe != null ? Clienti.Righe(righe, m_c.dialetto, m_dove) : null));
            m_ped = null;
        }

        IEnumerator FaiScendere(Ped lui, Car car, List<DialogueLine> righe)
        {
            m_giu = lui;                                                // se il turno finisce qui in mezzo, lo fa scendere Avanzi
            SalentoAudio.PlayDoor(car.transform.position);
            car.SwingDoor(false, 1.05f);
            yield return new WaitForSeconds(0.45f);
            m_giu = null;
            if (lui != null)
            {
                if (lui.transform.parent != null) Passeggero.Scende(lui);
                StartCoroutine(Saluta(lui, righe));
            }
            yield return new WaitForSeconds(2.2f);
            m_scena = null;
            if (m_persi >= Clienti.R.persi) { Finisci("Si è sparsa la voce: non sale più nessuno"); yield break; }
            Avanti();
        }

        /// <summary>L'ultima battuta dal marciapiede, e se ne va per i fatti suoi.</summary>
        static IEnumerator Saluta(Ped lui, List<DialogueLine> righe)
        {
            var me = Ped.Instance;
            if (me != null)
            {
                Vector3 v = Piano(me.transform.position - lui.transform.position);
                if (v.sqrMagnitude > 0.05f) lui.Heading = v.normalized;
            }
            if (righe != null)
                foreach (var l in righe)
                {
                    MissionManager.Instance.ShowSubtitle(l);
                    lui.IsTalking = true;
                    var faccia = Faccia.Of(lui);
                    if (faccia != null) faccia.Parla(l.text, l.Durata);
                    lui.Gesto(Gesti.Scegli("parla", "", lui.Donna) ?? "A piedi", 0f, 0.3f);
                    for (float fino = Time.time + l.Durata; Time.time < fino && lui != null && !lui.IsDead;) yield return null;
                    if (lui == null || lui.IsDead) yield break;
                }
            lui.Gesto("A piedi", 0f, 0.3f);
            CavalloDiRitorno.Libera(lui, false);
        }

        /// <summary>Il prossimo: un cliente, o quello con la licenza che si è stufato.</summary>
        void Avanti()
        {
            if (!m_veroVisto && m_corse >= Clienti.R.tassista.dopo) ArrivaVero();
            else NuovoCliente();
        }

        void Persa(string perche)
        {
            CavalloDiRitorno.Libera(m_ped, true);
            m_ped = null;
            m_persi++;
            if (m_persi >= Clienti.R.persi) { Finisci("Si è sparsa la voce: non sale più nessuno"); return; }
            Avvisa(perche);
            Avanti();
        }

        // ------------------------------------------------------------------ parlare

        /// <summary>Una battuta del cliente che si dice una volta sola a corsa; se sta già parlando si aspetta.</summary>
        void Di(string quando, List<DialogueLine> righe)
        {
            if (m_parla != null || righe.Count == 0 || !m_dette.Add(quando)) return;
            m_parla = StartCoroutine(Parlano(Clienti.Righe(righe, m_c.dialetto, m_dove)));
        }

        IEnumerator Parlano(List<DialogueLine> righe)
        {
            foreach (var l in righe)
            {
                MissionManager.Instance.ShowSubtitle(l);
                yield return new WaitForSeconds(l.Durata + 0.15f);
            }
            yield return new WaitForSeconds(3f);                        // non a raffica
            m_parla = null;
        }

        void Zitto()
        {
            if (m_parla != null) StopCoroutine(m_parla);
            m_parla = null;
        }

        // ------------------------------------------------------------------ fine

        void Finisci(string perche)
        {
            Zitto();
            if (m_scena != null) StopCoroutine(m_scena);
            m_scena = null;
            if (m_ped != null)
            {
                if (m_ped.transform.parent != null) m_giu = m_ped;      // è a bordo: scende quando ci si ferma
                else
                {
                    if (m_mano != null) m_mano.Su = false;
                    m_ped.Movement = Vector3.zero;
                    CavalloDiRitorno.Libera(m_ped, false);
                }
            }
            m_ped = null;
            Segna(Vector3.zero, 0f, null);
            MandaVero();
            Passa(Fase.Spento);
            m_auto = null;
            if (perche != null) Avvisa($"{perche}. Clienti: {m_corse}, guadagno: {m_guadagno} €");
        }

        /// <summary>Quello che resta in giro a turno finito: il cliente ancora a bordo e il tassista che se ne va.</summary>
        void Avanzi(Ped me)
        {
            if (m_giu != null && m_fase != Fase.Scende)
            {
                var car = m_giu.transform.parent != null ? m_giu.transform.parent.GetComponent<Car>() : null;
                if (car == null || car.IsWrecked || Mathf.Abs(car.Speed) < 1f)
                {
                    if (m_giu.transform.parent != null) Passeggero.Scende(m_giu);
                    CavalloDiRitorno.Libera(m_giu, car == null || car.IsWrecked);
                    m_giu = null;
                }
            }
            if (m_partito == null || me == null) return;
            Vector3 p = m_partito.transform.position;
            float d = (p - me.transform.position).magnitude;
            if (m_partito.Driver == null || m_partito.Driver == me) { ParkedVehicles.Abbandonata(m_partito); if (m_partitoGuida != null) m_partitoGuida.Release(); }
            else if (d < 200f || (d < 420f && TrafficManager.InVista(p))) return;
            else m_partitoGuida.DestroyCar();
            m_partito = null;
            m_partitoGuida = null;
        }

        // ------------------------------------------------------------------ interfaccia

        void OnGUI()
        {
            if (m_fase == Fase.Spento) return;
            var me = Ped.Instance;
            if (me == null || !Hud.Adesso || PlayerController.UiOpen || PlayerController.CutsceneActive) return;
            if (m_testo == null || m_stelleViste != Stelle) m_testo = Testo();
            if (m_testo.Length > 0)
            {
                var meta = Target;
                if (meta.HasValue)
                {
                    var (metri, gradi) = MissionHUD.Rotta(me.transform.position, meta.Value);
                    Hud.Obiettivo(m_testo, metri, gradi, m_fase == Fase.Corsa ? Mathf.Max(0f, m_scadenza - Time.time) : -1f);
                }
                else Hud.Obiettivo(m_testo, null, 0f, -1f);
            }
            if (m_fase == Fase.Corsa) Hud.Umore(m_c.umore, m_barra);
            if (m_fuoriDal > 0f && Time.time - m_fuoriDal > 0.6f)
                Hud.Avviso(Hud.Posto.Allarme, $"Torna in auto! {Mathf.CeilToInt(Fuori - (Time.time - m_fuoriDal))}", Hud.Rosso, 38f);
            // col tocco il tasto dei lavori non c'è: a macchina ferma e senza nessuno a bordo il turno si chiude toccando qui
            else if (Tocco.Mostra && (m_fase == Fase.Cerca || m_fase == Fase.Vero) && m_auto != null && me.CurrentVehicle == m_auto && Mathf.Abs(m_auto.Speed) < 2f)
                Hud.Invito(SalentoJobs.Instance.jobKey, "Smetti il turno");
        }

        string Testo()
        {
            m_stelleViste = Stelle;
            switch (m_fase)
            {
                case Fase.Cerca:
                    return Stelle > 0 ? "Semina i carabinieri: così non sale nessuno" : $"Cliente {m_corse + 1}: accosta e fai salire <color=#ffdb92>{m_c.nome}</color>";
                case Fase.Corsa:
                    return m_basta ? $"Fermati: <color=#ffdb92>{m_c.nome}</color> vuole scendere" : $"Porta <color=#ffdb92>{m_c.nome}</color> {m_dove.a}";
                case Fase.Vero: return TestoVero();
                default: return m_fase == Fase.Sale ? $"Fermo lì: sale <color=#ffdb92>{m_c.nome}</color>" : "";
            }
        }
    }
}
