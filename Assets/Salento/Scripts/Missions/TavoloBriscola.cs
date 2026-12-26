using System;
using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La briscola al tavolo del bar, senza pannelli: ci si siede davvero, si vede coi propri occhi, le carte si tengono in mano e si
    /// calano sul panno, i soldi stanno sul tavolo e i punti su un quaderno. Sullo schermo restano le battute di chi hai di fronte e le
    /// righe dei tasti (GiocoSeduto). Tavoli, avversari e battute sono in briscola.json; le regole in Briscola.cs;
    /// carte, movimenti e inquadrature in TavoloBriscola.Scena.cs; la gente seduta in Core/PosaCarte.cs.
    /// </summary>
    [DefaultExecutionOrder(80)]
    public partial class TavoloBriscola : TavoloCarte
    {
        public static TavoloBriscola Instance { get; private set; }

        [Serializable] class Tavolo { public string bar, rivale, riserva; public float x, z, gira; [NonSerialized] public Transform radice; }
        [Serializable] class Rivale { public string id, nome; public int modello; public float bravura = 0.7f, manica; }
        [Serializable] class Frase { public string chi, quando, text, it; }
        [Serializable] class Dati { public List<Tavolo> tavoli = new List<Tavolo>(); public List<Rivale> rivali = new List<Rivale>(); public List<Frase> frasi = new List<Frase>(); public List<Umore> umori = new List<Umore>(); }

        const float Arriva = 70f, Lascia = 90f, Raggio = 1.9f;

        Dati m_dati;
        Tavolo m_tavolo;                 // il più vicino: lì c'è l'avversario
        Rivale m_rivale;
        Ped m_lui;
        PosaCarte m_suo;                 // l'avversario da seduto (il giocatore è m_io)
        float m_vitaLui, m_guardaTra, m_fuggitoFino;

        Briscola m_partita;
        bool m_inGioco;                  // coi soldi puntati e la partita in corso
        int m_taglio = 1, m_scelta, m_apre, m_ultimaPunta;
        readonly float[] m_alza = new float[3];
        float m_escFino;

        /// <summary>Si può sedere adesso: il bar lì accanto lascia a lui il tasto.</summary>
        public static bool Vicino { get; private set; }

        void Awake() => Instance = this;
        void OnDestroy() { if (Instance == this) { Instance = null; Vicino = false; PlayerController.Seduto = false; } }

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
            if (m_lui == null || m_suo == null) return;
            if (m_lui.IsDead || m_lui.Health < m_vitaLui - 0.5f) { Scappa(ped); return; }

            Vector3 d = ped.transform.position - m_radice.position;
            bool vicino = d.x * d.x + d.z * d.z < Raggio * Raggio && Mathf.Abs(d.y) < 2f;
            m_suo.Guarda = d.sqrMagnitude < 36f ? ped.transform.position + Vector3.up * 1.55f : m_radice.TransformPoint(new Vector3(0.5f, 1.1f, -2f));
            Vicino = vicino && mm.ActiveMission == null && !PlayerController.UiOpen && !PlayerController.CutsceneActive && !PlayerController.TelefonoAperto && !ped.IsDead
                && !ped.IsInCraft && !ped.IsSwimming && !SalentoGame.InArresto && !Ricercato && mm.NearbyAvailableMission == null;
            if (Vicino && Comandi.Giu(SalentoActivities.Instance.interactKey)) Siediti(ped);
        }

        void Popola(Ped ped, MissionManager mm)
        {
            if (m_dati == null)
            {
                var t = Resources.Load<TextAsset>("Salento/briscola");
                m_dati = t != null ? JsonUtility.FromJson<Dati>(t.text) : new Dati();
            }
            Vector3 qui = ped.transform.position;
            Tavolo meglio = null;
            float vicino = Arriva * Arriva;
            foreach (var t in m_dati.tavoli)
            {
                if (!Dove(t, out var p)) continue;
                float d = (p - qui).sqrMagnitude;
                if (d < vicino) { vicino = d; meglio = t; }
            }
            if (m_tavolo != null && meglio != m_tavolo && (meglio != null || (m_tavolo.radice.position - qui).sqrMagnitude > Lascia * Lascia)) Sparecchia();
            if (meglio != null && m_tavolo == null && Prepara())
            {
                if (meglio.radice == null) Costruisci(meglio);
                m_tavolo = meglio;
                m_radice = meglio.radice;
                Apparecchia();
            }
            if (m_tavolo == null) return;

            // chi sta seduto: il suo solito avversario, o la riserva se quello è il giocatore stesso o recita nella missione
            var chi = Libero(m_tavolo.rivale, mm) ?? Libero(m_tavolo.riserva, mm);
            if (chi != m_rivale || (m_lui == null && Time.time > m_fuggitoFino))
            {
                Togli();
                m_rivale = chi;
                if (chi != null && Time.time > m_fuggitoFino) Chiama(chi);
            }
        }

        static bool Dove(Tavolo t, out Vector3 p)
        {
            p = default;
            if (t.radice != null) { p = t.radice.position; return true; }
            var spots = SalentoActivities.Instance.Spots;
            for (int i = 0; i < spots.Count; i++)
                if (spots[i].id == t.bar) { p = spots[i].worldPos + new Vector3(t.x, 0f, t.z); return true; }
            return false;
        }

        void Costruisci(Tavolo t)
        {
            Dove(t, out var p);
            p = SalentoWorld.Instance.FindFreeSpot(p, 1.15f, 14f);
            t.radice = new GameObject("tavolo_briscola").transform;
            t.radice.SetPositionAndRotation(p, Quaternion.Euler(0f, t.gira, 0f));
            OsmTownBuilder.Lib(SalentoWorld.Instance.Materials)?.CreaOggetto("tavolo_briscola", t.radice);
            Ingombro(t.radice, new Vector3(0f, 0.38f, 0f), new Vector3(0.8f, 0.76f, 0.8f));
            Ingombro(t.radice, new Vector3(0f, 0.45f, Sedile + 0.05f), new Vector3(0.44f, 0.9f, 0.4f));
            Ingombro(t.radice, new Vector3(0f, 0.45f, -Sedile - 0.05f), new Vector3(0.44f, 0.9f, 0.4f));
        }

        Rivale Libero(string id, MissionManager mm)
        {
            foreach (var r in m_dati.rivali)
                if (r.id == id) return r.modello == Looks.PlayerModel || mm.NelCast(r.nome, out _) ? null : r;
            return null;
        }

        void Chiama(Rivale chi)
        {
            Vector3 sedile = m_radice.TransformPoint(new Vector3(0f, 0f, Sedile));
            Quaternion giro = m_radice.rotation * Quaternion.Euler(0f, 180f, 0f);
            m_lui = Ped.Spawn(chi.modello, sedile, giro, chi.modello);
            if (m_lui == null) return;
            m_vitaLui = m_lui.Health;
            m_suo = PosaCarte.Siedi(m_lui, sedile, giro);
            if (m_suo == null) Togli();
            else { m_suo.Manica = chi.manica; m_volto[1] = Faccia.Of(m_lui); Mani(m_suo); }
        }

        void Togli()
        {
            if (m_lui != null) Destroy(m_lui.gameObject);
            m_lui = null;
            m_suo = null;
        }

        /// <summary>Chi viene colpito al tavolo si alza e scappa come un passante; il posto resta vuoto per un po'.</summary>
        void Scappa(Ped da)
        {
            m_fuggitoFino = Time.time + 180f;
            m_suo.Alzati(false);
            if (!m_lui.IsDead)
            {
                var w = m_lui.gameObject.AddComponent<SalentoWalker>();
                w.Init(m_lui, m_rivale.modello);
                w.PanicFrom(da.transform.position, 8f);
                PedestrianManager.Adopt(w);
            }
            else Destroy(m_lui.gameObject, 60f);
            m_lui = null;
            m_suo = null;
        }

        void Sparecchia()
        {
            Togli();
            m_rivale = null;
            FermaVoli();
            for (int i = 0; i < 40; i++) if (m_carte[i] != null) Destroy(m_carte[i].gameObject);
            if (m_tavolo != null && m_tavolo.radice != null) Destroy(m_tavolo.radice.gameObject);      // si rifà quando ci si torna vicino
            m_tavolo = null;
            m_radice = null;
        }

        // ------------------------------------------------------------------ sedersi e alzarsi

        void Siediti(Ped ped)
        {
            m_inGioco = false;
            Comincia(ped, Serata(ped));
        }

        /// <summary>Fine: tutto com'era prima di sedersi. rendi = la partita non è finita per colpa di altri, la puntata torna in tasca.</summary>
        void InPiedi(Ped ped, bool rendi)
        {
            if (rendi && m_inGioco && MissionManager.Instance != null) MissionManager.Instance.Save.AddMoney(s_tagli[m_taglio]);
            m_inGioco = false;
            StopAllCoroutines();      // anche le mani e le carte rimaste a metà
            m_partita = null;
            FermaVoli();
            for (int i = 0; i < 40; i++) m_carte[i].gameObject.SetActive(false);
            for (int s = 0; s < 2; s++) { m_prese[s].gameObject.SetActive(false); m_soldi[s].gameObject.SetActive(false); }
            m_mazzo.gameObject.SetActive(false);
            Pila(m_mezzo, 0);
            m_fretta = 1f;
            m_siDanno = false;
            m_nomi.text = m_punteggio.text = "";
            if (m_suo != null) { Mani(m_suo); Tace(1); }
            m_volto[0] = null;
            TornaInPiedi(ped);
        }

        void Mani(PosaCarte p)
        {
            p.Piano = m_radice.position.y + Piano;
            p.Tende = 0f;
            p.Libera();
        }

        /// <summary>Ogni fotogramma da seduti: chi disturba la partita, le carte che si muovono, le mani.</summary>
        void AlTavolo(Ped ped, MissionManager mm)
        {
            bool disturbo = Disturbato(ped) || mm.ActiveMission != null;
            bool lui = m_lui == null || m_lui.IsDead || m_lui.Health < m_vitaLui - 0.5f;
            if (disturbo || lui)
            {
                InPiedi(ped, true);
                if (lui && m_lui != null) Scappa(ped);
                return;
            }
            Sfuma();
            if (m_siDanno && (ConfermaTasto || ToccoOvunque)) m_fretta = 3f;      // chi ha fretta manda avanti il mazziere
            MuoviVoli(Time.deltaTime);
        }

        void LateUpdate()
        {
            if (!m_seduto || m_cam == null || m_io == null) return;
            TieniMouse();
            MuoviCamera(Time.deltaTime);
        }

        // ------------------------------------------------------------------ la serata

        protected override PosaCarte Mano(int chi) => chi == 0 ? m_io : m_suo;
        protected override Quaternion Lato(int chi) => Quaternion.Euler(0f, 180f * chi, 0f);

        IEnumerator Serata(Ped ped)
        {
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            if (!AlPosto(ped, Mondo(new Vector3(0f, 0f, -Sedile)), m_radice.rotation)) { InPiedi(ped, true); yield break; }
            Mani(m_io);
            m_volto[0] = Faccia.Of(ped);
            for (int s = 0; s < 2; s++) Mano(s).Guarda = Occhi(1 - s);
            ScegliLato();
            Inquadra(Vista.Fianco, true);
            m_neroMeta = 0f;
            yield return Aspetta(0.35f);
            Di(MissionManager.Instance.Save.briscolaPlayed > 0 ? "torna" : "saluta", 1f);
            yield return Aspetta(1.6f);
            m_apre = UnityEngine.Random.value < 0.5f ? 0 : 1;

            while (true)
            {
                Inquadra(Vista.Avversario);
                yield return Punta(ped);
                yield return Partita(ped);
                m_apre = 1 - m_apre;
            }
        }

        Vector3 Occhi(int chi) => Mondo(new Vector3(0f, 1.26f, chi == 0 ? -0.46f : 0.46f));

        /// <summary>I soldi sul tavolo: si sceglie la banconota e si comincia, o ci si alza.</summary>
        IEnumerator Punta(Ped ped)
        {
            var save = MissionManager.Instance.Save;
            m_suo.Guarda = Occhi(0);
            Quaderno(0, 0);
            Inquadra(Vista.Tavolo);
            m_taglio = Mathf.Clamp(m_ultimaPunta == 0 ? 1 : m_taglio, 0, s_tagli.Length - 1);
            while (m_taglio > 0 && s_tagli[m_taglio] > save.money) m_taglio--;
            bool cambiato = true;
            while (true)
            {
                bool basta = save.money >= s_tagli[m_taglio];
                if (cambiato)
                {
                    MostraSoldi(m_taglio);
                    Invito(basta ? $"Punta {s_tagli[m_taglio]} euro" : "Non hai neanche 5 euro", basta ? TastoConferma : KeyCode.None,
                        basta ? "Cambia puntata" : null, true);
                    cambiato = false;
                }
                yield return null;
                if (Comandi.Giu(KeyCode.Escape)) { yield return Esci(ped); yield break; }
                int passo = Comandi.PassoMenu().x + Rotella();
                if (Comandi.Giu(KeyCode.A)) passo = -1; else if (Comandi.Giu(KeyCode.D)) passo = 1;
                int nuovo = Mathf.Clamp(m_taglio + Math.Sign(passo), 0, s_tagli.Length - 1);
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

        IEnumerator Esci(Ped ped)
        {
            Zitto();
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            InPiedi(ped, false);
            m_nero = 0.999f;       // si riapre da in piedi, vedi Disegna
        }

        IEnumerator Partita(Ped ped)
        {
            var g = m_partita = new Briscola(m_apre, new System.Random(Environment.TickCount));
            m_quante[0] = m_quante[1] = 0;
            yield return DaiLeCarte(g);

            int carichi = 0;
            while (!g.Finita)
            {
                int ordine = 0;
                while (g.Turno >= 0)
                {
                    int chi = g.Turno, quale = 0;
                    if (chi == 0)
                    {
                        yield return Scegli(ped, g);
                        if (!m_inGioco) yield break;
                        quale = m_scelta;
                    }
                    else yield return Pensa(g, q => quale = q);
                    yield return CalaCarta(g, chi, quale, ordine++);
                }

                // un momento per vedere la mano, poi chi ha preso la tira a sé
                m_io.Guarda = m_suo.Guarda = Mondo(new Vector3(0f, Piano, 0f));
                Inquadra(Vista.Tavolo);
                yield return Aspetta(0.75f);
                int a = g.terra[0], b = g.terra[1];
                int prende = g.Raccogli(out int valgono);
                if (valgono >= 10 && carichi < 3 && UnityEngine.Random.value < 0.6f) { carichi++; Di(prende == 1 ? "prende" : "perde_carico"); }
                yield return TiraASe(prende, a, b);
                Quaderno(g.punti[0], g.punti[1]);
                if (g.Pesca()) yield return PescaCarte(g);
            }
            yield return Finale(g);
        }

        bool m_siDanno;
        protected override float Calma => m_siDanno ? 1.35f : 1f;      // mescolare e dare le carte vuole il suo tempo
        int m_attese;                    // quanti devono ancora aprirsi le carte in mano

        /// <summary>Dà le carte chi non comincia: mescola, tre a testa una per volta, poi scopre la briscola e ci posa sopra il mazzo.</summary>
        IEnumerator DaiLeCarte(Briscola g)
        {
            int d = 1 - g.Primo;
            m_siDanno = true;
            Inquadra(Vista.Fianco);
            Quaderno(0, 0);
            Mazzo(40);
            Metti(m_mazzo, Mucchio(d, 0.02f, -0.2f));
            m_io.Guarda = m_suo.Guarda = Mondo(Di(d, Piatta(0f, -0.2f, 0f)).p);
            yield return Pausa(0.35f);
            yield return PrendeEMescola(d);
            Inquadra(Vista.Tavolo);
            for (int giro = 0; giro < 3; giro++)
                for (int k = 0; k < 2; k++)
                {
                    int chi = (g.Primo + k) % 2;
                    Posto arrivo = Di(chi, Piatta(-0.035f + giro * 0.035f + Caso(0.008f), -0.2f + Caso(0.01f), 180f + (giro - 1) * 10f + Caso(7f), 0.001f + giro * 0.0006f, true));
                    Vector3 qui = Quaternion.Inverse(Lato(d)) * arrivo.p;
                    Mano(d).Guarda = Mondo(arrivo.p);
                    yield return Dai(d, g.mano[chi], giro, 1, chi == d ? qui : new Vector3(qui.x * 0.4f + 0.02f, 0f, -0.07f), arrivo);
                }
            // la briscola: sfilata da sopra, girata e messa di traverso
            Mazzo(m_nelMazzo - 1);
            var briscola = m_carte[g.ScopertaBriscola];
            Posto cima = Coperta(m_mazzo), qua = d == 0 ? BriscolaScoperta : Capovolta(BriscolaScoperta);
            Metti(briscola, cima);
            briscola.gameObject.SetActive(true);
            Pinza(d, briscola, 0f, 0.34f);
            float bordo = Bordo(d, cima.q);
            yield return Attende(d);
            SalentoAudio.PlayUi("sfiora");
            m_io.Guarda = m_suo.Guarda = Mondo(BriscolaScoperta.p);
            Posto esce = new Posto(cima.p + Lato(d) * new Vector3(0.035f, 0.035f, 0.02f), cima.q);
            yield return Cade(d, new[] { briscola }, 0, 0f, 0.75f, qua, bordo, true, esce, InAria(d, esce, Sollevata(qua, bordo), 0.03f, 0.6f));
            Posto posato = new Posto(NelMazzo(0).p, Piatta(0f, 0f, 3f).q);
            yield return PosaIlMazzo(d, d == 0 ? posato : Capovolta(posato));
            m_attese = 2;
            for (int s = 0; s < 2; s++) StartCoroutine(Raccoglie(s, g));
            yield return Pausa(0.2f);
            Inquadra(Vista.Mano);
            while (m_attese > 0) yield return null;
            m_siDanno = false;
            m_fretta = 1f;
        }

        static float Caso(float quanto) => UnityEngine.Random.Range(-quanto, quanto);

        IEnumerator Raccoglie(int chi, Briscola g)
        {
            yield return Pausa(UnityEngine.Random.value * 0.25f);
            yield return Apre(chi, g.mano[chi]);
            m_attese--;
        }

        /// <summary>La carta in cima al mazzo si stacca, già dal verso di chi la pesca.</summary>
        void Esce(int carta, int mazzo, int chi)
        {
            var c = m_carte[carta];
            Metti(c, chi == 0 ? NelMazzo(mazzo) : Capovolta(NelMazzo(mazzo)));
            c.gameObject.SetActive(true);
        }

        /// <summary>Le carte in mano si stringono o si aprono al loro posto.</summary>
        void Ventagli(Briscola g, int chi, float dura = 0.22f)
        {
            var m = g.mano[chi];
            for (int i = 0; i < m.Count; i++) Vola(m_carte[m[i]], InMano(chi, i, m.Count, chi == 0 ? m_alza[i] : 0f), dura, 0f);
        }

        IEnumerator Scegli(Ped ped, Briscola g)
        {
            var mano = g.mano[0];
            Inquadra(Vista.Mano);
            m_suo.Guarda = Occhi(0);
            m_scelta = Mathf.Clamp(m_scelta, 0, mano.Count - 1);
            m_puntatore = true;
            Vector3 puntatore = Input.mousePosition;
            m_escFino = 0f;
            float da = Time.time;
            bool detto = false;
            int mostrata = -1;
            while (true)
            {
                // tasti, rotella, croce del pad; i numeri vanno dritti alla carta; col mouse basta passarci sopra
                // (un dito sulle righe dei tasti non tocca la carta che c'è dietro)
                int passo = Comandi.PassoMenu().x - Rotella(), sotto = Comandi.UsaPad || SulleRighe ? -1 : SottoIlPuntatore(mano);
                if (Comandi.Giu(KeyCode.A)) passo = -1; else if (Comandi.Giu(KeyCode.D)) passo = 1;
                if (passo != 0) m_scelta = Mathf.Clamp(m_scelta + Math.Sign(passo), 0, mano.Count - 1);
                for (int i = 0; i < mano.Count; i++) if (Input.GetKeyDown(KeyCode.Alpha1 + i) || Input.GetKeyDown(KeyCode.Keypad1 + i)) m_scelta = i;
                bool clic = sotto >= 0 && Input.GetMouseButtonDown(0);
                // col dito non c'è una freccia da passarci sopra: il primo tocco alza la carta e ne dice il nome, il secondo la cala
                if (clic && Tocco.Attivo && sotto != m_scelta) { clic = false; m_scelta = sotto; puntatore = Input.mousePosition; }
                if (sotto >= 0 && (clic || (Input.mousePosition - puntatore).sqrMagnitude > 4f)) { m_scelta = sotto; puntatore = Input.mousePosition; }
                if (m_scelta != mostrata)
                {
                    if (mostrata >= 0) SalentoAudio.PlayUi("sfiora");
                    mostrata = m_scelta;
                    m_escFino = 0f;
                    // col tocco Esc non c'è: la riga per alzarsi si vede da subito
                    Invito("Cala " + Nome(mano[m_scelta]), TastoConferma,
                        mano.Count < 2 ? null : Comandi.UsaPad ? "Scegli la carta" : Tocco.Mostra ? "Scegli la carta, anche toccandola" : "Scegli la carta, anche col mouse", Tocco.Mostra);
                }
                for (int i = 0; i < mano.Count; i++)
                {
                    m_alza[i] = Mathf.MoveTowards(m_alza[i], i == m_scelta ? 1f : 0f, Time.deltaTime * 7f);
                    if (!InVolo) Metti(m_carte[mano[i]], InMano(0, i, mano.Count, Dolce(m_alza[i])));
                }
                if ((ConfermaTasto || clic) && !InVolo) break;
                if (Comandi.Giu(KeyCode.Escape))
                {
                    if (Time.time < m_escFino)
                    {
                        Di("lascia");
                        MissionManager.Instance.Save.RecordBriscola(m_ultimaPunta, 0, false);
                        m_inGioco = false;
                        yield return Aspetta(1.2f);
                        yield return Esci(ped);
                        yield break;
                    }
                    m_escFino = Time.time + 4f;
                    Invito($"Ti alzi e lasci {m_ultimaPunta} euro", KeyCode.Escape);
                }
                else if (m_escFino > 0f && Time.time > m_escFino) { m_escFino = 0f; mostrata = -1; }
                if (!detto && Time.time - da > 14f) { detto = true; Di("aspetta"); }
                yield return null;
            }
            Zitto();
        }

        IEnumerator Pensa(Briscola g, Action<int> fatto)
        {
            Inquadra(Vista.Avversario);
            m_io.Guarda = Occhi(1);
            m_suo.Guarda = Mondo(Di(1, new Posto(s_ventaglio[1] + Vector3.up * 0.05f, Quaternion.identity)).p);
            int quale = g.Scegli(1, m_rivale.bravura);
            // le decisioni che contano gli prendono più tempo
            bool conta = Briscola.Punti(g.mano[1][quale]) >= 10 || (g.terra[0] >= 0 && Briscola.Punti(g.terra[0]) >= 10);
            float t = (g.mano[1].Count == 1 ? 0.25f : 0.55f) + UnityEngine.Random.value * 0.5f + (conta ? 0.7f : 0f);
            yield return Aspetta(t * 0.6f);
            if (g.terra[0] >= 0) m_suo.Guarda = Mondo(InTerra(0, 0).p);
            yield return Aspetta(t * 0.4f);
            fatto(quale);
        }

        /// <summary>La carta scelta esce dal ventaglio e va in mezzo al tavolo.</summary>
        IEnumerator CalaCarta(Briscola g, int chi, int quale, int ordine)
        {
            var carta = m_carte[g.Cala(chi, quale)];
            Posto a = InTerra(chi, ordine);
            a.q = Quaternion.Euler(0f, Caso(6f), 0f) * a.q;
            yield return Cala(chi, carta, a, () =>
            {
                if (chi == 0) Array.Clear(m_alza, 0, 3);
                Inquadra(Vista.Tavolo);      // anche quando cala l'altro: la carta si segue fino al tavolo
                Ventagli(g, chi);
            });
            Ritira(chi);
            yield return Pausa(0.12f);
        }

        IEnumerator TiraASe(int chi, int a, int b)
        {
            // quella dell'altro si porta sopra alla sua, e poi si girano tutte e due
            Transform prima = m_carte[a], seconda = m_carte[b], sua = chi == 0 ? prima : seconda, altra = chi == 0 ? seconda : prima;
            Posto presa = Presa(chi, m_quante[chi]), qui = Qui(altra), li = Qui(sua);
            Pinza(chi, altra, 0f, Riposa);
            float bordo = Bordo(chi, qui.q);
            yield return Solleva(chi, new[] { altra }, 0, 0f, bordo);
            SalentoAudio.PlayUi("carta");
            if (Vector3.Dot(li.q * Vector3.right, qui.q * Vector3.right) < 0f) li = Capovolta(li);
            li.p += li.q * Vector3.forward * 0.0012f;
            if (Vector3.Dot(li.q * Vector3.right, presa.q * Vector3.right) < 0f) presa = Capovolta(presa);
            yield return Fino(Sposta(new[] { altra }, 0, 0f, 0.3f, 0f, Sollevata(li, bordo)), 0.8f);
            Posto alta = Sollevata(new Posto(li.p + Lato(chi) * new Vector3(-0.05f, 0.02f, -0.04f), li.q), bordo);
            yield return Cade(chi, new[] { sua, altra }, 1, Spesso, 0.62f, presa, bordo, false, alta, InAria(chi, alta, Sollevata(presa, bordo), 0.03f));
            yield return FineVoli();
            prima.gameObject.SetActive(false);
            seconda.gameObject.SetActive(false);
            m_quante[chi] += 2;
            MostraPrese(chi);
        }

        /// <summary>Una carta a testa: prima chi ha preso. Con le ultime due finisce il mazzo e se ne va la briscola scoperta.</summary>
        IEnumerator PescaCarte(Briscola g)
        {
            StartCoroutine(PescaUna(g, 0));
            yield return Aspetta(Riposa + 0.2f);        // il secondo allunga la mano mentre il primo la ritira
            yield return PescaUna(g, 1);
            yield return FineVoli();
        }

        IEnumerator PescaUna(Briscola g, int k)
        {
            int chi = (g.Primo + k) % 2, n = g.mano[chi].Count, c = g.mano[chi][n - 1];
            var carta = m_carte[c];
            if (c != g.ScopertaBriscola) Esce(c, g.mazzo.Count + 1 - k, chi);
            Pinza(chi, carta, 0.012f, Riposa);
            float bordo = Bordo(chi, carta.localRotation);
            yield return Attende(chi);
            MostraMazzo(g.mazzo.Count - k);
            SalentoAudio.PlayUi("carta");
            for (int i = 0; i < n - 1; i++) Vola(m_carte[g.mano[chi][i]], InMano(chi, i, n, 0f), 0.35f, 0f);
            Posto qui = Qui(carta), alta = Sollevata(new Posto(qui.p + Lato(chi) * new Vector3(0f, 0.012f, -0.03f), qui.q), bordo), posto = InMano(chi, n - 1, n, 0f);
            Posto sopra = new Posto(posto.p + posto.q * new Vector3(0f, 0.045f, 0.014f), posto.q);
            yield return Fino(Sposta(new[] { carta }, 0, 0f, 0.72f, 0f, alta, InAria(chi, alta, sopra, 0.01f), sopra, posto));
            Ritira(chi);
        }

        IEnumerator Finale(Briscola g)
        {
            bool vinto = g.punti[0] > g.punti[1], pari = g.punti[0] == g.punti[1];
            int posta = m_ultimaPunta;
            MissionManager.Instance.Save.RecordBriscola(posta, pari ? posta : vinto ? posta * 2 : 0, vinto);
            m_inGioco = false;
            for (int s = 0; s < 2; s++) Mano(s).LasciaSinistra(Durata(0.5f));
            Inquadra(Vista.Avversario);
            m_io.Guarda = Occhi(1);
            m_suo.Guarda = Occhi(0);
            yield return Aspetta(0.4f);
            Di(pari ? "pari" : vinto ? "perde" : "vince", 1f);
            yield return Aspetta(0.5f);
            // chi vince si prende le banconote; alla pari ognuno la sua
            for (int s = 0; s < 2; s++)
            {
                int aChi = pari ? s : vinto ? 0 : 1;
                var soldi = m_soldi[s];
                Vola(soldi, Di(aChi, Piatta(0.05f, -0.36f, 12f * s, 0.002f + s * 0.001f)), 0.7f, 0.03f, () => soldi.gameObject.SetActive(false));
            }
            if (vinto || pari) SalentoAudio.PlayUi("ui_ok");
            Invito(pari ? $"{g.punti[0]} pari: la puntata torna a te" : vinto ? $"Hai vinto {g.punti[0]} a {g.punti[1]}: +{posta} euro" : $"Hai perso {g.punti[0]} a {g.punti[1]}: -{posta} euro", KeyCode.None, null);
            yield return Aspetta(3.2f);
            for (int s = 0; s < 2; s++) { m_quante[s] = 0; MostraPrese(s); }
            for (int i = 0; i < 40; i++) m_carte[i].gameObject.SetActive(false);
            SalentoAudio.PlayUi("mazzo");
            m_partita = null;
        }

        void Quaderno(int mio, int suo)
        {
            m_nomi.text = Looks.PlayerName + "\n" + m_rivale.nome;
            m_punteggio.text = mio + "\n" + suo;
        }

        static readonly string[] s_nomi = { "l'asso", "il due", "il tre", "il quattro", "il cinque", "il sei", "il sette", "il fante", "il cavallo", "il re" };
        static readonly string[] s_semi = { "denari", "coppe", "spade", "bastoni" };
        static string Nome(int carta) => s_nomi[carta % 10] + " di " + s_semi[carta / 10];

        // ------------------------------------------------------------------ parole

        readonly List<Frase> m_adatte = new List<Frase>();
        Frase m_ultima;

        /// <summary>Una battuta dell'avversario adatta al momento, mai due volte di fila la stessa.</summary>
        void Di(string quando, float quanto = 0.9f)
        {
            if (UnityEngine.Random.value > quanto) return;
            m_adatte.Clear();
            foreach (var f in m_dati.frasi) if (f.chi == m_rivale.id && f.quando == quando && f != m_ultima) m_adatte.Add(f);
            if (m_adatte.Count == 0) return;
            m_ultima = m_adatte[UnityEngine.Random.Range(0, m_adatte.Count)];
            var riga = new DialogueLine { speaker = m_rivale.nome, text = m_ultima.text, it = m_ultima.it };
            MissionManager.Instance.ShowSubtitle(riga);
            Parla(1, riga, m_dati.umori, quando);
        }

        void OnGUI()
        {
            if (!Hud.Adesso) return;
            if (!m_seduto)
            {
                if (m_nero > 0f && Event.current.type == EventType.Repaint) { m_nero = Mathf.Max(0f, m_nero - Time.deltaTime * 4f); Buio(); }
                if (Vicino && m_rivale != null)
                    Hud.InvitoLuogo("Tavolo di briscola", Hud.Tufo, $"C'è {m_rivale.nome}. Si gioca da {s_tagli[0]} a {s_tagli[s_tagli.Length - 1]} euro", SalentoActivities.Instance.interactKey, "Siediti");
                return;
            }
            Suggerimenti();
            if (m_nero > 0f) Buio();
        }
    }
}
