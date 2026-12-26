using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Interfaccia della storia: nome del paese, obiettivo corrente, sottotitoli (dialetto + traduzione),
    /// feedback danno rosso, messaggi grandi, soldi, timer, mirino, diario delle missioni (tasto J) e pausa (Esc). Come si disegna: <see cref="Hud"/>.
    /// Coordina in modo centralizzato PlayerController.UiOpen (Pausa + Diario + Attività + Mappa Grande + missione finita).
    /// </summary>
    public partial class MissionHUD : MonoBehaviour
    {
        public static MissionHUD Instance { get; private set; }
        public static bool IsShowingDialogue { get; private set; }

        public KeyCode journalKey = KeyCode.J;
        public bool IsJournalOpen => m_journal;

        MissionManager m_hookedManager;
        DialogueLine m_line;
        float m_lineUntil;
        string m_bigTitle, m_bigSub, m_bigSopra;
        float m_bigDa = -10f;
        float m_bigUntil;
        string m_areaName, m_areaDialect;
        float m_areaUntil;
        string m_lastTownId;
        // logo del paese/luogo alla prima visita (Resources/Salento/Loghi/<id>.png)
        Texture2D m_logo;
        float m_logoStart = -100f;
        const float LogoDuration = 5f;
        System.Collections.Generic.List<(string id, string name, Vector3 pos, float radius)> m_logoPois;
        float m_nextPoiCheck;
        string m_lastPoiId;
        string m_vehicleName, m_vehicleExtra;
        float m_vehicleUntil;
        GameObject m_lastVehicle;
        float m_lastPlayerHp = -1f;
        bool m_pannello;                // diario, mappa o attività: qualcosa che non è la pausa tiene lo schermo
        bool m_apertura = true;         // c'è ancora la schermata col logo del gioco

        static bool MappaAperta => SalentoMinimap.Instance != null && SalentoMinimap.Instance.IsBigMapOpen;

        void Awake() => Instance = this;

        void Start()
        {
            m_radio = GetComponent<SalentoRadio>();
            Ped.Colpito += SegnaColpo;
            TryHook();
        }

        void OnDestroy()
        {
            MettiPausa(false);      // tempo e suoni non restano fermi per la prossima partita
            ChiudiEsito();
            ChiudiRuota();
            PlayerController.RuotaAperta = PlayerController.TelefonoAperto = false;
            Ped.Colpito -= SegnaColpo;
            Unhook();
            if (Instance == this) Instance = null;
            IsShowingDialogue = false;
        }

        void OnBigMessage(string t, string s, string sopra)
        {
            m_bigTitle = t;
            m_bigSub = s;
            m_bigSopra = sopra != t ? sopra : null;
            m_bigDa = Time.time;
            m_bigUntil = Time.time + 4.5f;
        }

        void OnDialogue(DialogueLine l)
        {
            if (l != null) GuardaChiParla(l);
            Battuta(l);
        }

        void Battuta(DialogueLine l)
        {
            m_line = l;
            float d = l != null ? l.Durata : 2.5f;
            m_lineUntil = Time.time + d;
        }

        void OnDialogueEnd()
        {
            m_lineUntil = Mathf.Min(m_lineUntil, Time.time + 0.35f);
            m_telMissione = false;
        }

        void TryHook()
        {
            var mm = MissionManager.Instance;
            if (mm == m_hookedManager) return;
            Unhook();
            if (mm == null) return;
            mm.onBigMessage += OnBigMessage;
            mm.onDialogue += OnDialogue;
            mm.onDialogueEnd += OnDialogueEnd;
            mm.onSquillo += OnSquillo;
            m_hookedManager = mm;
        }

        void Unhook()
        {
            if (m_hookedManager == null) return;
            m_hookedManager.onBigMessage -= OnBigMessage;
            m_hookedManager.onDialogue -= OnDialogue;
            m_hookedManager.onDialogueEnd -= OnDialogueEnd;
            m_hookedManager.onSquillo -= OnSquillo;
            m_hookedManager = null;
        }

        void Update()
        {
            TryHook();
            var ped = Ped.Instance;
            bool actOpen = (SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen) || SalaBet.Aperto || GymStanze.Aperto || PlayerController.Seduto;
            bool mapOpen = MappaAperta;

            // quello che era aperto prima dei tasti di adesso: il tasto che chiude un pannello non ne apre un altro e non arriva al gioco
            bool eraPannello = m_pannello, eraPausa = m_pausa || FermoAFineMissione, eraRuota = m_ruota, eraTelefono = m_tel;
            if (ped != null && ped.IsDead) m_journal = false;
            if (!actOpen && !mapOpen && !FermoAFineMissione && (ped == null || !ped.IsDead) && !PlayerController.CutsceneActive && Comandi.Giu(journalKey))
                m_journal = !m_journal;
            if (m_journal && Comandi.Giu(KeyCode.Escape))
                m_journal = false;

            // la pausa sta sotto a mappa e diario: chiusi quelli, si torna qui
            m_pannello = m_journal || actOpen || mapOpen;
            if (m_pausa && eraPannello && !m_pannello) GuardaDoveSiamo();       // dal diario si può aver lasciato la missione
            GuardaRuota(ped, !m_pannello && !eraPannello && !m_pausa && !eraPausa);
            GuardaTelefono(ped, !m_pannello && !eraPannello && !m_pausa && !eraPausa);
            if (!m_pannello && !eraPannello && !m_ruota && !eraRuota)       // con la ruota aperta Esc chiude solo quella
            {
                if (m_pausa) { if (Comandi.Pausa || Comandi.Giu(KeyCode.Escape)) MettiPausa(false); }
                else if (Comandi.Pausa && !(eraTelefono && Input.GetKeyDown(KeyCode.Escape)) && PausaPossibile(ped)) MettiPausa(true);     // Esc mette via il telefono
            }

            GuardaEsito(MissionManager.Instance, !m_pannello && !eraPannello && !m_pausa);

            PlayerController.RuotaAperta = m_ruota || eraRuota;
            PlayerController.UiOpen = m_pannello || m_pausa || FermoAFineMissione || eraPannello || eraPausa;
            IsShowingDialogue = m_line != null && Time.time < m_lineUntil;

            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt || ped == null) return;

            GuardaVita(ped);

            // Nome del veicolo o della barca quando ci sali
            var veh = ped.CurrentVehicle != null ? ped.CurrentVehicle.gameObject
                    : ped.CurrentBoat != null ? ped.CurrentBoat.gameObject : ped.CurrentPlane != null ? ped.CurrentPlane.gameObject : null;
            if (veh != m_lastVehicle)
            {
                m_lastVehicle = veh;
                if (veh != null)
                {
                    m_vehicleName = ped.CurrentVehicle != null
                        ? VehicleCatalog.GetName(ped.CurrentVehicle.Model)
                        : ped.CurrentBoat != null ? ped.CurrentBoat.DisplayName : ped.CurrentPlane.DisplayName;
                    var car = ped.CurrentVehicle;
                    m_vehicleExtra = car == null ? null : Unisci(car.TurboLevel > 0 ? "Motore " + car.TurboLevel : null,
                        car.HandlingLevel > 0 ? "Assetto sportivo" : null, car.ArmorLevel > 0 ? "Rinforzata" : null);
                    m_vehicleUntil = m_vehicleName != null ? Time.time + 4f : 0f;
                }
            }

            var town = world.GetNearestTown(ped.transform.position, out _);
            string id = town != null && world.FuoriPaese(town, ped.transform.position) < 40f ? town.id : null;
            Salento.Geo.FrazioneData frazione = null;
            if (id != null && town.frazioni != null && town.frazioni.Count > 0)
            {
                Vector3 dalCentro = ped.transform.position - world.GetTownCenter(id);
                frazione = town.Frazione(new Vector2(dalCentro.x, dalCentro.z));
                id = frazione.id;
            }
            if (id != m_lastTownId)
            {
                m_lastTownId = id;
                if (id == null) m_areaUntil = Mathf.Min(m_areaUntil, Time.time + 0.5f);     // usciti: se il nome aspettava il suo posto, non serve più
                if (town != null && id != null)
                {
                    m_areaName = frazione != null ? frazione.name : town.name;
                    m_areaDialect = frazione != null ? frazione.dialectName : town.dialectName;
                    if (m_areaDialect == m_areaName) m_areaDialect = null;
                    m_areaUntil = Time.time + 4f;
                    TryShowFirstVisitLogo(id);
                }
            }

            // luoghi fuori dai paesi con un logo proprio (es. Porto Selvaggio)
            if (Time.time >= m_nextPoiCheck)
            {
                m_nextPoiCheck = Time.time + 0.5f;
                if (m_logoPois == null) BuildLogoPois(world);
                string near = null;
                Vector3 pp = ped.transform.position;
                for (int i = 0; i < m_logoPois.Count; i++)
                {
                    var lp = m_logoPois[i];
                    float dx = pp.x - lp.pos.x, dz = pp.z - lp.pos.z;
                    if (dx * dx + dz * dz < lp.radius * lp.radius) { near = lp.id; break; }
                }
                if (near != m_lastPoiId)
                {
                    m_lastPoiId = near;
                    if (near != null) TryShowFirstVisitLogo(near);
                }
            }
        }

        static Texture2D LoadLogo(string id) => Resources.Load<Texture2D>("Salento/Loghi/" + id);

        void TryShowFirstVisitLogo(string id)
        {
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (save == null || save.visitedPlaces.Contains(id)) return;
            var tex = LoadLogo(id);
            save.MarkVisited(id);
            if (tex == null) return;            // senza logo resta il solo nome scritto
            m_logo = tex;
            m_logoStart = Time.time;
            m_areaUntil = 0f;                   // il logo prende il posto del nome
        }

        void BuildLogoPois(SalentoWorld world)
        {
            m_logoPois = new System.Collections.Generic.List<(string, string, Vector3, float)>();
            var pois = world.Data != null ? world.Data.pois : null;
            if (pois == null) return;
            foreach (var poi in pois)
            {
                if (string.IsNullOrEmpty(poi.id) || !string.IsNullOrEmpty(poi.town)) continue;
                if (Resources.Load<Texture2D>("Salento/Loghi/" + poi.id) == null) continue;
                if (!world.TryGetPoi(poi.id, out var pos, out _)) continue;
                m_logoPois.Add((poi.id, poi.name, pos, Mathf.Max(poi.clearRadius, 20f) + 150f));
            }
        }

        /// <summary>Le parti che ci sono, con un punto in mezzo.</summary>
        static string Unisci(params string[] parti) => string.Join(" · ", System.Array.FindAll(parti, x => !string.IsNullOrEmpty(x)));

        void OnGUI()
        {
            var mm = MissionManager.Instance;
            var world = SalentoWorld.Instance;
            if (mm == null || world == null || !world.IsBuilt) return;
            float W = Screen.width, H = Screen.height, u = Hud.U;

            bool apertura = LogoIniziale(W, H);
            GUI.depth = apertura ? -900 : 0;      // la schermata d'apertura sta sopra anche al radar, che non disegna questo script
            m_apertura = apertura;
            if (apertura) return;
            if (m_pausa && !m_journal && !MappaAperta) { Pausa(mm); return; }
            if (m_esito != null) { if (m_esito.compiuta) Compiuta(mm); else Riprova(mm); return; }

            var me = Ped.Instance;

            // bande nere da cinema durante le scene
            if (PlayerController.CutsceneActive)
            {
                EnsurePixel();
                GUI.color = Color.black;
                GUI.DrawTexture(new Rect(0, 0, W, H * 0.11f), s_px);
                GUI.DrawTexture(new Rect(0, H * 0.89f, W, H * 0.11f), s_px);
                GUI.color = Color.white;
                // come nei GTA: durante la scena solo bande e sottotitoli, niente soldi, vita, comandi
                if (m_line != null && Time.time < m_lineUntil) DrawSubtitle(W, H, 36f * u);
                if (mm.ScenaGiaVista) InvitoSalto(W, H);
                return;
            }

            if (PlayerController.Seduto)       // a un gioco da seduti niente HUD: solo quello che si dice
            {
                if (m_line != null && Time.time < m_lineUntil) DrawSubtitle(W, H, 0f);
                return;
            }

            DisegnaDolore(me, W, H);

            // Velo rosso nei secondi prima del ricovero (la scritta la mette SalentoBootstrap)
            if (me != null && me.IsDead)
            {
                EnsurePixel();
                GUI.color = new Color(0.18f, 0.02f, 0.02f, 0.42f);
                GUI.DrawTexture(new Rect(0, 0, W, H), s_px);
                GUI.color = Color.white;
            }

            // Ognuno prende il suo posto (Hud.Posa), dal più importante: se è occupato si sposta, o aspetta col tempo fermo.
            bool ui = PlayerController.UiOpen, parla = m_line != null && Time.time < m_lineUntil;
            bool gioco = !ui && FollowCamera.ShowroomTarget == null;      // con un pannello aperto, o in officina, restano soldi e vita
            bool ruota = m_ruota && gioco;                                // con la ruota aperta anche radar, strumenti e sottotitoli

            if (m_journal) Diario(mm);              // tiene tutto lo schermo: quello che viene dopo non trova posto, e aspetta
            DrawStato(mm, me, W, u, ui, !ui && !m_ruota);            // arma, ora, vita e soldi: il blocco in alto a destra alla GTA
            if (ruota) DisegnaRuota(me, W, H);
            if (gioco && me != null && m_telSu > 0f) DisegnaTelefono(W, H, u);       // in auto prende il posto del tachimetro
            else if (gioco && me != null && me.IsInCraft && (!Tocco.Mostra || me.IsInPlane)) DisegnaStrumenti(me, W, H, u);   // col tocco lì ci sono gas e freno: resta solo il jet, che senza quota non si pilota
            gioco &= !ruota;
            if (gioco)
            {
                if (!string.IsNullOrEmpty(mm.CurrentObjective) || mm.TimeLeft >= 0f)
                {
                    float? distanza = null;
                    float verso = 0f;
                    if (mm.CurrentTarget.HasValue && me != null) (distanza, verso) = Rotta(me.transform.position, mm.CurrentTarget.Value);
                    Hud.Obiettivo(Comandi.Testo(mm.CurrentObjective), distanza, verso, mm.TimeLeft);   // "premi {E}" col nome del tasto o del pulsante
                }
                DisegnaMirino(me, W, H, u);
            }
            if (parla) DrawSubtitle(W, H, 0f);
            if (Time.time < m_bigUntil && !string.IsNullOrEmpty(m_bigTitle)
                && !(gioco && Hud.Titolo(Hud.Posto.Titolo, m_bigTitle, m_bigSopra, m_bigSub, Hud.Tufo,
                    Mathf.Clamp01((Time.time - m_bigDa) / 0.25f) * Mathf.Clamp01((m_bigUntil - Time.time) / 0.5f))) && Hud.Adesso)
            {
                m_bigDa += Time.deltaTime;
                m_bigUntil += Time.deltaTime;
            }
            if (gioco)
            {
                if (me != null && !me.IsDead && !me.IsInCraft) InvitoSalire(me);
                if (mm.NearbyAvailableMission != null)
                {
                    var m = mm.NearbyAvailableMission;
                    Hud.InvitoLuogo(m.title, Hud.Rosso, m.giver, mm.startMissionKey, "Comincia la missione");
                }
                DisegnaLogo(W, H, u);
                // col tocco l'angolo in basso a destra è dei pulsanti: niente nome del mezzo e del paese
                if (!Tocco.Mostra) DisegnaNomi(me != null && me.IsInCraft ? H - (me.IsInPlane ? 225f : 335f) * u : H - 50f * u, me, W, H, u);
                if (!Tocco.Attivo && me != null && !me.IsDead && !me.IsInCraft && !me.IsSwimming && Cursor.lockState != CursorLockMode.Locked) SuggerisciMouse(W, H, u);
                else DisegnaComandi(me, W, H, u);
                DisegnaColpi(me, W, H, u);
            }
        }

        /// <summary>Il quadrante dell'auto o della barca, gli strumenti del jet.</summary>
        void DisegnaStrumenti(Ped me, float W, float H, float u)
        {
            if (me.CurrentVehicle != null)
            {
                var car = me.CurrentVehicle;
                int kmh = Mathf.RoundToInt(Mathf.Abs(car.Speed) * 3.6f);
                float salute = car.Health / Mathf.Max(1f, car.MaxHealth);
                Hud.Quadrante("quadrante", kmh / 240f, kmh, "km/h", salute >= 0.65f ? 0 : salute >= 0.35f ? 1 : 2);
            }
            else if (me.CurrentBoat != null)
            {
                float nodi = Mathf.Abs(me.CurrentBoat.Speed) * 1.94384f;
                Hud.Quadrante("quadrante_nodi", nodi / 60f, Mathf.RoundToInt(nodi), "nodi", 0);
                if (Hud.Adesso) Hud.Avviso(Hud.Posto.Allarme, me.CurrentBoat.Rientra ? "Mare aperto: si rientra" : null, Hud.Tufo, 34f);
            }
            else DisegnaVolo(me.CurrentPlane, W, H, u);
        }

        /// <summary>"[F] Sali su Fiet Pandora": lo stesso mezzo che prenderebbe il tasto.</summary>
        static void InvitoSalire(Ped me)
        {
            Car nearCar = null;
            float bestCarD = 5.0f;
            if (!me.IsSwimming)
            {
                for (int i = 0; i < Car.All.Count; i++)
                {
                    var c = Car.All[i];
                    if (c == null || c.IsWrecked) continue;
                    float d = Vector3.Distance(c.transform.position, me.transform.position);
                    if (d < bestCarD) { bestCarD = d; nearCar = c; }
                }
            }
            Boat nearBoat = null;
            float bestBoatD = 6.5f;
            for (int i = 0; i < Boat.All.Count; i++)
            {
                var b = Boat.All[i];
                if (b == null) continue;
                float d = Vector3.Distance(b.transform.position, me.transform.position);
                if (d < bestBoatD) { bestBoatD = d; nearBoat = b; }
            }

            var nearPlane = PlayerController.NearestPlane(me.transform.position, PlayerController.PortataAereo, out float bestPlaneD);
            string sali = null;
            if (nearPlane != null && !me.IsSwimming && (nearCar == null || bestPlaneD <= bestCarD)) sali = "Sali sul " + nearPlane.DisplayName;
            else if (nearCar != null && (nearBoat == null || bestCarD <= bestBoatD)) sali = "Sali su " + (VehicleCatalog.GetName(nearCar.Model) ?? "veicolo");
            else if (nearBoat != null) sali = "Sali su " + nearBoat.DisplayName;
            if (sali != null) Hud.Invito(KeyCode.F, sali);
        }

        /// <summary>Logo del paese alla prima visita: in alto al centro, sotto l'obiettivo; entra in dissolvenza, poi svanisce.</summary>
        void DisegnaLogo(float W, float H, float u)
        {
            if (m_logo == null || !Hud.Adesso) return;
            float lt = Time.time - m_logoStart;
            if (lt >= LogoDuration) { m_logo = null; return; }
            float lw = Mathf.Min(760f * u, Hud.LargoInMezzo), lh = lw * m_logo.height / m_logo.width, maxH = H * 0.2f;
            if (lh > maxH) { lw *= maxH / lh; lh = maxH; }
            var r = new Rect((W - lw) * 0.5f, H * 0.09f, lw, lh);
            if (!Hud.Posa(Hud.Posto.Logo, ref r, 1, 0f, H * 0.46f)) { m_logoStart += Time.deltaTime; return; }      // aspetta che finisca il titolo
            float grow = Mathf.Lerp(0.9f, 1f, 1f - Mathf.Pow(1f - Mathf.Clamp01(lt / 0.6f), 3f));
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(lt / 0.5f) * Mathf.Clamp01((LogoDuration - lt) / 0.9f));
            GUI.DrawTexture(new Rect(r.center.x - lw * grow * 0.5f, r.center.y - lh * grow * 0.5f, lw * grow, lh * grow), m_logo, ScaleMode.ScaleToFit, true);
            GUI.color = Color.white;
        }

        /// <summary>In basso a destra: il nome del mezzo appena si sale e, sopra, quello del paese. fondo: dove finiscono (sopra gli strumenti, se si guida).</summary>
        void DisegnaNomi(float fondo, Ped me, float W, float H, float u)
        {
            if (!Hud.Adesso) return;
            bool guida = me != null && me.IsInCraft;
            float x = W - 48f * u, posto = W - 460f * u;
            if (guida && m_vehicleName != null && Time.time < m_vehicleUntil)
            {
                float a = Mathf.Clamp01((m_vehicleUntil - Time.time) / 0.5f), sotto = string.IsNullOrEmpty(m_vehicleExtra) ? 0f : 34f * u;
                float larga = Mathf.Max(Hud.LargaRiga(m_vehicleName, 40f * u, Hud.Mano.Penna), Hud.LargaRiga(m_vehicleExtra, 24f * u));
                var r = new Rect(x - larga, fondo - 48f * u - sotto, larga, 58f * u + sotto);
                if (Hud.Posa(Hud.Posto.NomeMezzo, ref r, -1, H * 0.4f))
                {
                    Hud.Riga(m_vehicleName, x, r.y + 42f * u, 40f * u, Con(Hud.Rosso, a), 1f, Hud.Mano.Penna);
                    if (sotto > 0f) Hud.Riga(m_vehicleExtra, x, r.yMax - 10f * u, 24f * u, Con(Hud.Panna, a), 1f);
                }
                else m_vehicleUntil += Time.deltaTime;
            }
            if (m_areaName != null && Time.time < m_areaUntil)
            {
                float a = Mathf.Clamp01((m_areaUntil - Time.time) / 0.5f), sotto = m_areaDialect != null ? 52f * u : 0f, cap = 74f * u;
                float larga = Hud.LargaScritta(m_areaName, cap);
                if (larga > posto) { cap *= posto / larga; larga = posto; }
                larga = Mathf.Max(larga, Hud.LargaRiga(m_areaDialect, 42f * u, Hud.Mano.Penna) + 10f * u);
                var r = new Rect(x - larga, fondo - cap - 6f * u - sotto, larga, cap + 20f * u + sotto);
                if (Hud.Posa(Hud.Posto.NomePaese, ref r, -1, guida ? H * 0.4f : r.y - 1f))
                {
                    Hud.Scritta(m_areaName, x, r.y + 6f * u + cap, cap, Con(Hud.Tufo, a), 1f);
                    if (sotto > 0f) Hud.Riga(m_areaDialect, x - 10f * u, r.yMax - 8f * u, 42f * u, Con(Hud.Rosso, a), 1f, Hud.Mano.Penna);
                }
                else m_areaUntil += Time.deltaTime;
            }
        }

        static void SuggerisciMouse(float W, float H, float u)
        {
            const string testo = "Clicca nello schermo per bloccare il mouse";
            if (!Hud.Adesso) return;
            float larga = Hud.LargaRiga(testo, 22f * u);
            var r = new Rect((W - larga) * 0.5f, H - 48f * u, larga, 32f * u);
            if (Hud.Posa(Hud.Posto.Comandi, ref r, 0)) Hud.Riga(testo, W * 0.5f, r.y + 24f * u, 22f * u, Hud.Tufo, 0.5f);
        }

        /// <summary>Il mirino in mezzo allo schermo: a piedi con un'arma da fuoco, in auto quando si mira dal finestrino.</summary>
        static void DisegnaMirino(Ped me, float W, float H, float u)
        {
            if (me == null || me.IsDead || !Weapons.IsFirearm(me.Weapon)) return;
            bool finestrino = me.IsInVehicle && !me.CurrentVehicle.ShowsDriver && Comandi.MiraDalMezzo && !PlayerController.TelefonoAperto && Weapons.CanDriveBy(me.Weapon);      // tasto destro, o il pulsante dello sparo sullo schermo
            if (!finestrino && (me.IsInCraft || me.IsSwimming)) return;
            if (Hud.Adesso && Hud.Occupa(Hud.Posto.Mirino, new Rect(W * 0.5f - 32f * u, H * 0.5f - 32f * u, 64f * u, 64f * u)))
                DrawCrosshair(W * 0.5f, H * 0.5f, finestrino || (Comandi.Mira && !PlayerController.TelefonoAperto));
        }

        static Color Con(Color c, float alfa) { c.a *= alfa; return c; }

        /// <summary>Quanto è lontano un punto e da che parte sta rispetto alla visuale, in gradi.</summary>
        public static (float metri, float gradi) Rotta(Vector3 da, Vector3 a)
        {
            var v = new Vector3(a.x - da.x, 0f, a.z - da.z);
            var cam = Camera.main;
            if (cam == null) return (v.magnitude, 0f);
            Vector3 davanti = cam.transform.forward;
            davanti.y = 0f;
            return (v.magnitude, Vector3.SignedAngle(davanti, v, Vector3.up));
        }

        // ------------------------------------------------------------------ comandi in fondo allo schermo
        // Si vedono qualche secondo quando cambia che cosa si sta facendo (a piedi, in auto, in barca...): gli altri sono nel diario.
        readonly List<(string tasto, string testo, float x, int riga)> m_comandi = new List<(string, string, float, int)>();
        int m_comandiPer = -1, m_righeComandi;
        float m_comandiFino, m_largoComandi;

        void DisegnaComandi(Ped me, float W, float H, float u)
        {
            if (!Hud.Adesso || me == null || me.IsDead || Tocco.Mostra) return;      // col tocco i comandi sono i pulsanti che si vedono
            int per = me.IsInPlane ? 0 : me.IsInBoat ? 1 : me.IsSwimming ? 2 : me.IsInVehicle ? 3 : 4;
            if (Comandi.UsaPad) per += 8;
            if (me.IsInPlane && !me.CurrentPlane.ATerra) per += 16;
            if (per != m_comandiPer)
            {
                m_comandiPer = per;
                m_comandiFino = Time.time + (me.IsInPlane ? 12f : 8f);
                PreparaComandi(me, W, u);
            }
            if (Time.time >= m_comandiFino) return;
            float alto = 42f * m_righeComandi * u;
            var r = new Rect((W - m_largoComandi) * 0.5f, H - 9f * u - alto, m_largoComandi, alto);
            if (!Hud.Posa(Hud.Posto.Comandi, ref r, 0)) { m_comandiFino += Time.deltaTime; return; }      // prima chi parla, o il nome del paese
            float a = Mathf.Clamp01((m_comandiFino - Time.time) / 0.6f);
            foreach (var (tasto, testo, x, riga) in m_comandi)
            {
                float y = r.y + (21f + 42f * riga) * u;
                float w = Hud.Tasto(tasto, W * 0.5f + x, y, 26f * u, a);
                Hud.Riga(testo, W * 0.5f + x + w + 8f * u, y + 8f * u, 22f * u, Con(Color.white, a));
            }
        }

        void PreparaComandi(Ped me, float W, float u)
        {
            m_comandi.Clear();
            void Voce(string tasto, string testo) => m_comandi.Add((tasto, testo, 0f, 0));
            void Tasto(KeyCode k, string testo) => Voce(Comandi.Nome(k), testo);
            bool pad = Comandi.UsaPad;
            if (me.IsInPlane)
            {
                Tasto(pad ? KeyCode.Mouse0 : KeyCode.W, "Gas");
                Tasto(pad ? KeyCode.Mouse1 : KeyCode.S, "Freno");
                if (pad) Tasto(KeyCode.W, "Vira, tira a te per salire");
                else { Voce("A D", "Vira"); Voce("Freccia giù", "Sali"); Voce("Freccia su", "Scendi"); Voce("Frecce ai lati", "Rollio"); }
                Tasto(KeyCode.Space, "Cannone");
                Tasto(KeyCode.V, "Camera");
                Tasto(KeyCode.F, me.CurrentPlane.ATerra ? "Scendi" : "Paracadute");
                Tasto(KeyCode.R, "Radio (tieni: tutte)");
            }
            else if (me.IsInBoat) { Tasto(KeyCode.W, "Naviga"); Tasto(KeyCode.F, "Sbarca"); Tasto(KeyCode.R, "Radio (tieni: tutte)"); }
            else if (me.IsSwimming) { Tasto(KeyCode.W, "Nuota"); Tasto(KeyCode.LeftShift, "Veloce"); Tasto(KeyCode.F, "Sali in barca"); }
            else if (me.IsInVehicle)
            {
                if (pad) { Tasto(KeyCode.Mouse0, "Gas"); Tasto(KeyCode.Mouse1, "Freno"); }
                else Tasto(KeyCode.W, "Guida");
                Tasto(KeyCode.Space, "Derapa");
                Tasto(KeyCode.V, "Camera");
                Tasto(KeyCode.C, "Retro");
                Tasto(KeyCode.H, "Clacson");
                Tasto(KeyCode.F, "Scendi");
                Tasto(KeyCode.R, "Radio (tieni: tutte)");
            }
            else
            {
                Tasto(KeyCode.W, "Muovi");
                Tasto(KeyCode.LeftShift, "Corri");
                Tasto(KeyCode.Mouse0, "Colpisci");
                Tasto(KeyCode.Mouse1, "Mira");
                Tasto(KeyCode.C, "Accovaccia");
                Tasto(KeyCode.Q, "Arma (tieni: tutte)");
                Tasto(KeyCode.F, "Auto e barche");
                Tasto(KeyCode.Y, pad ? "Missioni e attività" : "Missioni");
                if (!pad) Tasto(KeyCode.E, "Attività");
            }
            if (!me.IsInPlane && !me.IsSwimming) Tasto(phoneKey, "Telefono");
            if (!pad) Tasto(journalKey, "Diario");      // col pad ci si arriva dalla pausa
            Tasto(KeyCode.Tab, Gym.Attiva ? "Stanze" : "Mappa");
            Tasto(KeyCode.Pause, "Pausa");

            // in righe centrate e lunghe più o meno uguali, fra il radar e il quadrante
            float stacco = 26f * u, tutto = 0f, posto = Mathf.Min(W - 790f * u, 1150f * u);
            float Largo(int i) => Hud.LargaTasto(m_comandi[i].tasto, 26f * u) + 8f * u + Hud.LargaRiga(m_comandi[i].testo, 22f * u) + stacco;
            for (int i = 0; i < m_comandi.Count; i++) tutto += Largo(i);
            int righe = Mathf.CeilToInt(tutto / posto);
            do InRighe(righe, tutto / righe, stacco, Largo); while (m_largoComandi > posto && ++righe <= m_comandi.Count);
        }

        void InRighe(int righe, float media, float stacco, System.Func<int, float> largo)
        {
            int prima = 0, riga = 0;
            float x = 0f;
            m_largoComandi = 0f;
            void Chiudi(int fino)
            {
                for (int i = prima; i < fino; i++) { var c = m_comandi[i]; c.x -= (x - stacco) * 0.5f; c.riga = riga; m_comandi[i] = c; }
                m_largoComandi = Mathf.Max(m_largoComandi, x - stacco);
                prima = fino; riga++; x = 0f;
            }
            for (int i = 0; i < m_comandi.Count; i++)
            {
                float w = largo(i);
                if (riga < righe - 1 && x > 0f && x + w * 0.5f > media) Chiudi(i);
                var c = m_comandi[i];
                c.x = x; m_comandi[i] = c;
                x += w;
            }
            Chiudi(m_comandi.Count);
            m_righeComandi = riga;
        }

        // ------------------------------------------------------------------ in alto a destra: arma, ora, vita, soldi (le stelle le mette WantedSystem)
        int m_armaVista = -1;
        float m_armaFino = -10f;
        float m_scia = 1f, m_sciaDa;                 // la vita appena persa, che cala piano
        int m_soldi, m_soldiPrima, m_soldiScritti = int.MinValue, m_guadagno;
        float m_soldiDa = -10f;                      // quando sono cambiati: il numero ci arriva girando
        bool m_soldiVisti;
        string m_soldiTesto, m_guadagnoTesto;

        void DrawStato(MissionManager mm, Ped me, float W, float u, bool ui, bool conArma)
        {
            if (!Hud.Adesso) return;
            float x1 = W - 40f * u, larga = 268f * u, x0 = x1 - larga, y = 34f * u, piede = y + 138f * u;
            WantedSystem.HudTop = piede;
            if (me != null && me.Weapon != m_armaVista) { if (m_armaVista >= 0) m_armaFino = Time.time + 2.5f; m_armaVista = me.Weapon; }
            int soldi = mm.Save.money;
            if (!m_soldiVisti) { m_soldiVisti = true; m_soldi = m_soldiPrima = soldi; }
            if (soldi != m_soldi)
            {
                // due incassi di fila si sommano
                m_guadagno = soldi - m_soldi + (Time.time - m_soldiDa < 3f ? m_guadagno : 0);
                m_guadagnoTesto = m_guadagno == 0 ? null : (m_guadagno > 0 ? "+" : "") + Hud.Euro(m_guadagno);
                m_soldiPrima = m_soldi; m_soldi = soldi; m_soldiDa = Time.time;
            }
            bool stelle = WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0 && !ui, nuovi = Time.time - m_soldiDa < 3f;
            // accanto a un pannello aperto resta senza l'arma; se non ci sta (mappa grande, terminale), i soldi li scrive già il pannello
            string arma = conArma && me != null && Time.time < m_armaFino ? Weapons.Get(me.Weapon).name : null;
            float fondo = Mathf.Max(piede + 8f * u, arma != null ? y + 184f * u : 0f, nuovi && !stelle ? piede + 52f * u : 0f);
            var posto = Rect.MinMaxRect(!conArma ? x0 : Mathf.Min(x0 - 184f * u, x0 - 104f * u - Hud.LargaRiga(arma, 24f * u) * 0.5f), y - 14f * u, x1, fondo);
            if (ui && !Hud.Posa(Hud.Posto.Stato, ref posto, 0)) return;
            bool intero = Hud.Occupa(Hud.Posto.Stato, posto);
            if (me != null && conArma)
            {
                var icona = Hud.Arma(me.Weapon);
                var ri = new Rect(x0 - 184f * u, y - 14f * u, 168f * u, 168f * u);
                if (icona != null) GUI.DrawTexture(ri, icona, ScaleMode.ScaleToFit, true);
                // col tocco il disegno dell'arma è il suo pulsante: un tocco passa a quella dopo, tenuto apre la ruota, come Q (in barca e sul jet non si cambia)
                if (Tocco.Mostra && !me.IsDead && !me.IsInBoat && !me.IsInPlane) Tocco.Zona(ri, weaponKey);
                if (arma != null && intero)
                    Hud.Riga(arma, ri.center.x, ri.yMax + 20f * u, 24f * u, Con(Hud.Panna, Mathf.Clamp01((m_armaFino - Time.time) / 0.4f)), 0.5f);
            }

            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null) Hud.Scritta(cielo.TimeFormatted, x1, y + 38f * u, 38f * u, Hud.Panna, 1f);
            if (me != null)
            {
                float vita = Mathf.Clamp01(me.Health / Mathf.Max(1f, me.MaxHealth));
                if (vita >= m_scia) { m_scia = vita; m_sciaDa = Time.time + 0.5f; }
                else if (Time.time > m_sciaDa) m_scia = Mathf.MoveTowards(m_scia, vita, Time.deltaTime * 0.6f);
                // sotto un quarto la barra lampeggia
                bool spenta = vita < 0.25f && !me.IsDead && Mathf.FloorToInt(Time.unscaledTime * 4f) % 2 == 0;
                Hud.Barra(new Rect(x0, y + 54f * u, larga, 24f * u), spenta ? 0f : vita, m_scia, new Color32(204, 46, 34, 255), u);
            }

            float da = Time.time - m_soldiDa;
            int scritti = Mathf.RoundToInt(Mathf.Lerp(m_soldiPrima, m_soldi, 1f - Mathf.Pow(1f - Mathf.Clamp01(da / 0.7f), 3f)));
            if (scritti != m_soldiScritti) { m_soldiScritti = scritti; m_soldiTesto = Hud.Euro(scritti); }
            float cifra = 46f * u * Mathf.Min(1f, larga / Mathf.Max(1f, Hud.LargaScritta(m_soldiTesto, 46f * u)));      // da milionari le cifre si stringono
            Hud.Scritta(m_soldiTesto, x1, piede, cifra, scritti < 0 ? Hud.Rosso : Hud.Tufo, 1f);
            if (nuovi && intero) Hud.Scritta(m_guadagnoTesto, x1, piede + (stelle ? 98f : 44f) * u, 30f * u, Con(m_guadagno > 0 ? Hud.Verde : Hud.Rosso, Mathf.Clamp01((3f - da) / 0.5f)), 1f);
        }

        DialogueLine m_rigaDi;
        float m_rigaU;
        string m_rigaTesto;

        /// <summary>Sottotitoli: chi parla e la battuta, sotto la traduzione. giu: di quanto scendono (nelle scene stanno nella banda nera).</summary>
        void DrawSubtitle(float W, float H, float giu)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, t = u;      // t: quanto sono grandi le lettere
            float cx = W * 0.5f, larga = giu > 0f ? W * 0.66f : Hud.Preso(Hud.Posto.Telefono) ? W - 800f * u : Mathf.Max(W * 0.5f, W - 780f * u);      // in gioco stanno fra il radar e il quadrante, o il telefono
            if (giu <= 0f && Tocco.Mostra && Tocco.LargoADestra > 0f)
            {
                // col tocco in basso ci sono i pollici: le battute stanno fra la leva e i pulsanti. Larghe come sempre girerebbero attorno
                // ai pulsanti uno dopo l'altro fino a metà schermo, e lì non c'è posto: una battuta lunga non si vedrebbe.
                // Dove lo spazio è poco (schermi 16:9) le lettere tornano grandi come sul PC, se no la battuta diventa una colonna
                float x1 = W - Tocco.LargoADestra - 14f * u, x0 = Mathf.Min(Screen.safeArea.xMin + 38f * Tocco.Mm, x1 - 300f * u);
                cx = (x0 + x1) * 0.5f;
                larga = Mathf.Min(larga, x1 - x0);
                t *= Mathf.Clamp(larga / (560f * u), 0.8f, 1f);
            }
            if (m_rigaDi != m_line || m_rigaU != t)
            {
                m_rigaDi = m_line; m_rigaU = t;
                string chi = m_line.speaker, dove = "";
                if (m_line.AlTelefono)     // voce che arriva dal telefono o dalla radio: nome azzurro
                {
                    dove = chi.Contains("(alla radio)") ? " alla radio" : " al telefono";
                    chi = chi.Replace(" (al telefono)", "").Replace(" (alla radio)", "");
                }
                m_rigaTesto = string.IsNullOrEmpty(chi) ? m_line.text
                    : $"<size={Mathf.RoundToInt(30f * t)}><color={(dove != "" ? "#96cdff" : "#ffdb92")}>{chi}{dove}</color></size>  {m_line.text}";
            }
            float it = string.IsNullOrEmpty(m_line.it) ? 0f : Hud.AltoParagrafo(m_line.it, larga, 28f * t, Hud.Mano.Corsivo) + 2f * u, alto = it + Hud.AltoParagrafo(m_rigaTesto, larga, 36f * t);
            float vera = Mathf.Min(larga, Mathf.Max(Hud.LargaRiga(m_rigaTesto, 36f * t), Hud.LargaRiga(m_line.it, 28f * t, Hud.Mano.Corsivo)));
            var r = new Rect(cx - vera * 0.5f, H - 60f * u + giu - alto, vera, alto);
            if (giu > 0f) Hud.Occupa(Hud.Posto.Sottotitoli, r);
            else if (!Hud.Posa(Hud.Posto.Sottotitoli, ref r, -1, H * 0.4f)) return;
            // col tocco, nelle scene, la battuta di una missione si salta toccandola, come con Invio. Non le altre scritte (radio, telefonate), e non
            // davanti a un menu: lì Invio sceglie. Mentre si gioca no: la battuta sta dove si posano i pollici, e un dito che voleva la leva o la
            // visuale la salterebbe senza averla letta (e resterebbe preso dalla battuta, senza sterzare né girare)
            var mm = MissionManager.Instance;
            if (Tocco.Mostra && PlayerController.CutsceneActive && mm != null && m_line == mm.BattutaInCorso && !PlayerController.UiOpen && !PlayerController.TelefonoAperto && !PlayerController.Seduto)
                Tocco.Zona(r, KeyCode.Return);
            Hud.Paragrafo(m_line.it, cx, r.yMax, larga, 28f * t, Hud.Panna, false, Hud.Mano.Corsivo);
            Hud.Paragrafo(m_rigaTesto, cx, r.yMax - it, larga, 36f * t, Color.white);
        }

        // ------------------------------------------------------------------ logo all'avvio
        // Schermata d'apertura alla GTA: una schermata di caricamento dipinta (o un fondo scuro) a tutto schermo, il logo "Salento Stories"
        // (Nano Banana, Tools/grafiche_ia) compare, resta e sfuma; poi il fondo si apre sul gioco.
        Texture2D m_logoAvvio, m_fondoLogo, m_dipinto;
        float m_logoDa = -1f;
        const float LogoEntra = 0.8f, LogoResta = 3.2f, LogoEsce = 0.8f, FondoEsce = 1.0f;

        /// <summary>Disegna la schermata d'apertura; vero finché è sullo schermo.</summary>
        bool LogoIniziale(float W, float H)
        {
            if (m_logoDa < 0f)
            {
                m_logoDa = Time.unscaledTime;
                m_logoAvvio = Resources.Load<Texture2D>("Salento/Hud/logo_salento_stories");
                // fondo: una delle schermate di caricamento dipinte (Hud/caricamento_1..3, prompt H22-H24), a caso;
                // se non ce n'è nessuna, il marrone scuro
                var dipinti = new System.Collections.Generic.List<Texture2D>();
                for (int i = 1; i <= 9; i++)
                {
                    var d = Resources.Load<Texture2D>("Salento/Hud/caricamento_" + i);
                    if (d != null) dipinti.Add(d);
                }
                m_dipinto = dipinti.Count > 0 ? dipinti[UnityEngine.Random.Range(0, dipinti.Count)] : null;
                m_fondoLogo = m_dipinto != null ? Velatura() : FondoScuro();
            }
            if (m_logoAvvio == null) return false;
            float t = Time.unscaledTime - m_logoDa;
            float fineLogo = LogoEntra + LogoResta + LogoEsce;
            if (t > fineLogo + FondoEsce) return false;

            // fondo: pieno finché c'è il logo, poi si apre sul gioco
            float af = t < fineLogo ? 1f : 1f - (t - fineLogo) / FondoEsce;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(af));
            if (m_dipinto != null)
            {
                // il dipinto riempie lo schermo (ritagliato, mai schiacciato) e si avvicina piano; sopra una
                // velatura scura ai bordi, così il logo al centro si stacca
                float zoom = 1.04f + 0.04f * Mathf.Clamp01(t / (fineLogo + FondoEsce));
                float k = Mathf.Max(W / m_dipinto.width, H / m_dipinto.height) * zoom;
                float dw = m_dipinto.width * k, dh = m_dipinto.height * k;
                GUI.DrawTexture(new Rect((W - dw) * 0.5f, (H - dh) * 0.5f, dw, dh), m_dipinto);
            }
            GUI.DrawTexture(new Rect(0, 0, W, H), m_fondoLogo);

            float al = t < LogoEntra ? t / LogoEntra : t < LogoEntra + LogoResta ? 1f : 1f - (t - LogoEntra - LogoResta) / LogoEsce;
            float sc = 0.96f + 0.04f * Mathf.Clamp01(t / fineLogo);               // si avvicina appena, piano
            float w = Mathf.Min(W * 0.5f, H * 0.95f, 900f) * sc, h = w * m_logoAvvio.height / m_logoAvvio.width;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(al));
            GUI.DrawTexture(new Rect((W - w) * 0.5f, (H - h) * 0.5f, w, h), m_logoAvvio);
            GUI.color = Color.white;
            return true;
        }

        /// <summary>Velatura sopra il dipinto: appena scura al centro (il logo si stacca), quasi nera ai bordi.</summary>
        static Texture2D Velatura()
        {
            const int N = 64;
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N - 0.5f, dy = (y + 0.5f) / N - 0.5f;
                    float d = Mathf.Clamp01(Mathf.Sqrt(dx * dx + dy * dy) * 1.6f);
                    tex.SetPixel(x, y, new Color(0.05f, 0.03f, 0.02f, 0.3f + 0.55f * d * d));
                }
            tex.Apply();
            return tex;
        }

        /// <summary>Fondo della schermata d'apertura: marrone notte al centro che scurisce verso i bordi.</summary>
        static Texture2D FondoScuro()
        {
            const int N = 64;
            var tex = new Texture2D(N, N, TextureFormat.RGB24, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var centro = new Color(0.19f, 0.11f, 0.07f);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N - 0.5f, dy = (y + 0.5f) / N - 0.5f;
                    float d = Mathf.Clamp01(Mathf.Sqrt(dx * dx + dy * dy) * 1.6f);
                    tex.SetPixel(x, y, Color.Lerp(centro, Color.black, d * d));
                }
            tex.Apply();
            return tex;
        }

        static Texture2D s_px;
        static void EnsurePixel()
        {
            if (s_px != null) return;
            s_px = new Texture2D(1, 1);
            s_px.SetPixel(0, 0, Color.white);
            s_px.Apply();
        }

        /// <summary>Velocità, quota e avvisi mentre si pilota un aereo.</summary>
        void DisegnaVolo(Aereo jet, float W, float H, float u)
        {
            if (Hud.Adesso)
            {
                float x = W - 40f * u - (Tocco.Mostra ? Tocco.LargoADestra : 0f), xu = x - 62f * u;      // col tocco a sinistra dei pulsanti
                Hud.Occupa(Hud.Posto.Strumenti, Rect.MinMaxRect(x - 300f * u, H - 198f * u, x, H - 38f * u));
                Hud.Riga("quota", x - 230f * u, H - 146f * u, 24f * u, Hud.Tufo, 1f);
                Hud.Scritta(Hud.Numero(Mathf.Max(0, Mathf.RoundToInt(jet.Altezza))), xu, H - 146f * u, 46f * u, Hud.Panna, 1f);
                Hud.Riga("m", xu + 10f * u, H - 146f * u, 24f * u, Hud.Tufo);
                Hud.Scritta(Hud.Numero(Mathf.RoundToInt(Mathf.Abs(jet.Speed) * 3.6f)), xu, H - 82f * u, 46f * u, Hud.Panna, 1f);
                Hud.Riga("km/h", xu + 10f * u, H - 82f * u, 24f * u, Hud.Tufo);
                float sano = jet.Health / 100f;
                Hud.Barra(new Rect(x - 268f * u, H - 62f * u, 268f * u, 20f * u), sano, 0f, sano >= 0.55f ? new Color32(150, 140, 124, 255) : sano >= 0.25f ? new Color32(214, 150, 50, 255) : new Color32(204, 46, 34, 255), u);

                string avviso = null;
                var colore = Hud.Tufo;
                if (jet.Rientra) avviso = "Fuori dalla zona di volo: si rientra";
                else if (jet.ATerra && jet.Speed > Aereo.VDecollo * 0.9f) avviso = Comandi.UsaPad ? "Tira su! Levetta sinistra verso di te" : Tocco.Attivo ? "Tira su! Leva verso di te" : "Tira su! Freccia giù";
                else if (!jet.ATerra && jet.Speed < 50f && jet.Altezza > 4f) { avviso = "Stallo: dai gas e abbassa il muso"; colore = Hud.Rosso; }
                Hud.Avviso(Hud.Posto.Allarme, avviso, colore, 34f);
            }

            // il mirino sta dove arrivano i colpi, non al centro: la telecamera guarda il jet da sopra
            var cam = Camera.main;
            if (cam == null) return;
            Vector3 m = cam.WorldToScreenPoint(jet.Cannone.Mira);
            float mezzo = 32f * u;
            if (Hud.Adesso) m_mirinoJet = m.z > 1f ? new Rect(m.x - mezzo, H - m.y - mezzo, 2f * mezzo, 2f * mezzo) : default;
            if (m.z > 1f && Hud.Libero(m_mirinoJet, Hud.Posto.Colpo)) DrawCrosshair(m.x, H - m.y, jet.Cannone.Agganciato, jet.Cannone.Agganciato);
        }

        static void DrawCrosshair(float cx, float cy, bool tight, bool nemico = false)
        {
            if (!Hud.Adesso) return;
            EnsurePixel();
            float p = Mathf.Max(1f, Mathf.Round(1.4f * Hud.U));        // un "pixel" del mirino
            float gap = (tight ? 4f : 8f) * p, len = (tight ? 9f : 11f) * p;
            bool hit = Time.time - Weapons.LastHitTime < 0.18f;
            Color col = hit ? (Weapons.LastHitKill ? new Color(1f, 0.22f, 0.22f) : new Color(1f, 0.85f, 0.2f)) : nemico ? new Color(1f, 0.5f, 0.3f) : Color.white;

            void Bar(float x, float y, float w, float h)
            {
                GUI.color = new Color(0f, 0f, 0f, 0.75f);
                GUI.DrawTexture(new Rect(x - p, y - p, w + 2f * p, h + 2f * p), s_px);
                GUI.color = col;
                GUI.DrawTexture(new Rect(x, y, w, h), s_px);
            }

            Bar(cx - gap - len, cy - p, len, 2f * p);
            Bar(cx + gap,       cy - p, len, 2f * p);
            Bar(cx - p, cy - gap - len, 2f * p, len);
            Bar(cx - p, cy + gap,       2f * p, len);
            if (tight || hit) Bar(cx - p, cy - p, 2f * p, 2f * p);
            GUI.color = Color.white;
        }
    }
}
