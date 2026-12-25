using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La Sala Slot SalentoBet vista da dentro, come gli interni di GTA: alla porta della sala (marcatore viola "€")
    /// premi E, lo schermo si fa nero un attimo e sei dentro (stanza "sala_slot_interno", Tools/modelli/sala_slot.py),
    /// arredata come un centro scommesse: parete di schermi, banconi delle schedine, cassa, totem, angolo slot.
    /// Dentro ci sono clienti e la cassiera. Ai banconi, ai totem e alla cassa premi E per il terminale SalentoBet
    /// (SalaBet: palinsesto dei virtualini, schedina, scontrino; alla cassa e al totem si riscuote), sotto il
    /// televisore della partita per la diretta a tutto schermo; alle slot ci si siede e si tira la leva (SlotTaranta);
    /// sotto le Apette si apre il pannello di SalentoActivities; alla porta si esce.
    /// Tre schermi della parete fanno vedere i virtualini: la partita in diretta, il palinsesto con le quote (o i
    /// risultati) e la corsa delle Apette. Se stai puntando sulle Apette, sul televisore va la tua corsa.
    /// Una sola stanza per tutte le sale: si mette 45 m sotto la sala in cui entri (come l'officina, OfficinaGarage).
    /// </summary>
    public class SalaSlotInterno : MonoBehaviour
    {
        const float Sotto = 45f;
        const string Modello = "sala_slot_interno";

        // ---- posizioni nella stanza (Unity: x di lato, z verso il fondo; sono quelle di Tools/modelli/sala_slot.py)
        static readonly Vector3 Arrivo = new Vector3(0f, 0.05f, -4.7f);   // appena entrati, davanti alla porta
        static readonly Vector3 Porta = new Vector3(0f, 0f, -5.4f);
        static readonly float[] TotemZ = { -4.7f, -3.9f, -3.1f };            // parete sinistra, vicino all'ingresso
        static readonly float[] SlotZ = { -1.6f, -0.78f, 0.04f, 0.86f, 1.68f, 2.5f };   // angolo slot, parete sinistra
        static readonly float[] BanconiZ = { -0.9f, 1.5f };                  // banconi delle schedine, al centro
        static readonly float[] TvX = { -2.43f, -0.81f, 0.81f };             // riga bassa della parete di schermi
        const float TvY = 1.78f, TvL = 1.56f, TvH = 0.88f, TvZ = 5.868f;
        static readonly int[] Persone = { 7, 9, 10, 11, 12, 13, 14, 31, 32, 33, 34, 35, 38, 39 };

        enum Stato { Fuori, Entra, Dentro, Esce }
        enum Punto { Niente, Porta, Slot, Cassa, Totem, Bancone, Tv, Apette }

        static SalaSlotInterno s_sala;
        static Texture2D s_px;

        Stato m_stato;
        float m_nero;
        SalentoActivities.ActivitySpot m_spot;   // la sala da cui si è entrati (si esce lì)
        Transform m_stanza;
        Punto m_vicino;
        readonly List<Ped> m_gente = new List<Ped>();
        Tv m_tvCalcio, m_tvApette, m_tvQuote;
        SalaBet m_bet;
        SlotTaranta m_slot;                      // null se manca il modello: allora si gioca dal pannello

        /// <summary>Dove guardare i risultati (il televisore del palinsesto) e dove ritirare (la cassa), con il giocatore
        /// nella sala; da fuori, la porta della sala da cui si è entrati. Per la freccia di SalaBet.</summary>
        public static Vector3? TvRisultati => s_sala != null && s_sala.m_stato == Stato.Dentro ? s_sala.m_stanza.TransformPoint(new Vector3(TvX[1], TvY - TvH * 0.5f - 0.06f, TvZ)) : (Vector3?)null;   // sotto lo schermo
        public static Vector3? Cassa => s_sala != null && s_sala.m_stato == Stato.Dentro ? s_sala.m_stanza.TransformPoint(new Vector3(2.55f, 1.4f, -3.5f)) : (Vector3?)null;
        public static Vector3? Ingresso => s_sala != null && s_sala.m_spot != null ? s_sala.m_spot.worldPos + Vector3.up * 1.6f : (Vector3?)null;

        /// <summary>Il paese della sala: l'id, come in world.json.</summary>
        public static string Paese => s_sala != null && s_sala.m_spot != null ? s_sala.m_spot.town : null;

        /// <summary>L'immagine del televisore della partita (per la diretta a tutto schermo di SalaBet).</summary>
        public static Texture TvCalcio => s_sala != null && s_sala.m_tvCalcio != null ? s_sala.m_tvCalcio.Immagine : null;
        /// <summary>Vero se il filmato in onda sul televisore della partita va visto specchiato (vedi RegiaCalcio).</summary>
        public static bool TvSpecchio => s_sala != null && s_sala.m_tvCalcio != null && s_sala.m_tvCalcio.Specchio;

        /// <summary>Il giocatore è nella sala (o ci sta entrando/uscendo): niente missioni né marcatori di fuori.</summary>
        public static bool Dentro => s_sala != null && s_sala.m_stato != Stato.Fuori;
        /// <summary>Lo schermo è nero, o quasi: si sta entrando o uscendo.</summary>
        public static bool Buio => s_sala != null && s_sala.m_nero > 0f;

        /// <summary>Entra nella sala di questo marcatore. Falso se il modello della stanza non c'è (resta il vecchio pannello).</summary>
        public static bool Entra(SalentoActivities.ActivitySpot spot)
        {
            var world = SalentoWorld.Instance;
            if (world == null || spot == null) return false;
            if (s_sala == null)
            {
                var lib = OsmTownBuilder.Lib(world.Materials);
                if (!lib.Has(Modello)) return false;
                s_sala = new GameObject("Sala Slot (interno)").AddComponent<SalaSlotInterno>();
                s_sala.Costruisci(lib);
            }
            if (s_sala.m_stato != Stato.Fuori) return true;
            s_sala.m_spot = spot;
            s_sala.m_stato = Stato.Entra;
            SalentoAudio.PlayUi("hit");
            return true;
        }

        // ------------------------------------------------------------------ costruzione (una volta)

        void Costruisci(PropLibrary lib)
        {
            m_stanza = transform;
            var ogg = lib.CreaOggetto(Modello, m_stanza);
            if (ogg != null) Accendi(ogg.Value.oggetto);

            // muri, pavimento e soffitto solidi, e i mobili grossi (gli sgabelli no: ci si passa in mezzo)
            Muro(new Vector3(0f, -0.15f, 0f), new Vector3(9.6f, 0.3f, 12.6f));
            Muro(new Vector3(0f, 3.55f, 0f), new Vector3(9.6f, 0.3f, 12.6f));
            Muro(new Vector3(-4.65f, 1.7f, 0f), new Vector3(0.3f, 3.4f, 12.6f));
            Muro(new Vector3(4.65f, 1.7f, 0f), new Vector3(0.3f, 3.4f, 12.6f));
            Muro(new Vector3(0f, 1.7f, -6.15f), new Vector3(9f, 3.4f, 0.3f));
            Muro(new Vector3(0f, 1.7f, 6.15f), new Vector3(9f, 3.4f, 0.3f));
            Muro(new Vector3(-4.25f, 0.88f, -3.9f), new Vector3(0.5f, 1.75f, 2.2f));   // totem
            Muro(new Vector3(-3.75f, 1.0f, -2.35f), new Vector3(1.5f, 2.0f, 0.08f));   // divisorio dell'angolo slot
            Muro(new Vector3(-4.13f, 0.93f, 0.45f), new Vector3(0.72f, 1.85f, 4.75f));  // slot
            Muro(new Vector3(2.96f, 0.55f, -3.5f), new Vector3(0.62f, 1.1f, 2.88f));   // bancone della cassa
            Muro(new Vector3(3.75f, 0.55f, -2.3f), new Vector3(1.5f, 1.1f, 0.48f));
            foreach (float z in BanconiZ) Muro(new Vector3(0f, 0.55f, z), new Vector3(2.8f, 1.1f, 0.9f));   // banconi curvi
            Muro(new Vector3(2.75f, 0.45f, 0.6f), new Vector3(0.8f, 0.9f, 3.0f));      // poltroncine
            Muro(new Vector3(3.5f, 0.21f, 0.6f), new Vector3(0.5f, 0.42f, 1.7f));      // tavolini bassi
            foreach (float x in new[] { -1.45f, 1.45f }) Muro(new Vector3(x, 0.6f, -5.55f), new Vector3(0.6f, 1.2f, 0.6f));   // piante

            // luce bianca e piena da centro scommesse, dai pannelli del soffitto (niente ombre: costano e qui non servono)
            foreach (float z in new[] { -4.2f, -1.4f, 1.4f, 4.2f })
            {
                Luce(new Vector3(-2.4f, 3.0f, z), new Color(1f, 0.97f, 0.92f), 1.0f, 6f);
                Luce(new Vector3(2.4f, 3.0f, z), new Color(1f, 0.97f, 0.92f), 1.0f, 6f);
            }

            m_tvCalcio = new Tv(m_stanza, new Vector3(TvX[0], TvY, TvZ), Tv.Tipo.Calcio);
            m_tvQuote = new Tv(m_stanza, new Vector3(TvX[1], TvY, TvZ), Tv.Tipo.Quote);
            m_tvApette = new Tv(m_stanza, new Vector3(TvX[2], TvY, TvZ), Tv.Tipo.Apette);
            m_bet = gameObject.AddComponent<SalaBet>();

            // le slot con le spalle alla parete sinistra: il filo del ripiano a 64 cm dal muro
            var posti = new Vector3[SlotZ.Length];
            for (int i = 0; i < posti.Length; i++) posti[i] = new Vector3(-3.86f, 0f, SlotZ[i]);
            m_slot = gameObject.AddComponent<SlotTaranta>();
            if (!m_slot.Costruisci(lib, m_stanza, posti, Quaternion.LookRotation(Vector3.left))) { Destroy(m_slot); m_slot = null; }

            SalentoAtmosphere.Interni.Add((m_stanza, new Bounds(new Vector3(0f, 1.7f, 0f), new Vector3(9f, 3.6f, 12f))));
            gameObject.SetActive(true);
        }

        /// <summary>Neon e schermi del modello: accesi (colore pieno, senza luce né ombra), come in una sala vera.</summary>
        internal static void Accendi(Transform modello)
        {
            Shader colore = Shader.Find("Unlit/Color"), texture = Shader.Find("Unlit/Texture");
            var fatti = new Dictionary<Material, Material>();
            foreach (var r in modello.GetComponentsInChildren<MeshRenderer>())
            {
                var m = r.sharedMaterial;
                if (m == null || !(m.name.StartsWith("prop_neon") || m.name.StartsWith("prop_schermo"))) continue;
                if (!fatti.TryGetValue(m, out var acceso))
                {
                    var tex = m.HasProperty("_MainTex") ? m.mainTexture : null;
                    acceso = tex != null && texture != null ? new Material(texture) { mainTexture = tex }
                           : new Material(colore != null ? colore : m.shader) { color = m.color };
                    acceso.name = m.name + "_acceso";
                    fatti[m] = acceso;
                }
                r.sharedMaterial = acceso;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }

        void Muro(Vector3 centro, Vector3 misure)
        {
            var c = gameObject.AddComponent<BoxCollider>();
            c.center = centro;
            c.size = misure;
        }

        void Luce(Vector3 dove, Color colore, float forza, float raggio)
        {
            var l = new GameObject("Luce").AddComponent<Light>();
            l.transform.SetParent(m_stanza, false);
            l.transform.localPosition = dove;
            l.type = LightType.Point;
            l.color = colore;
            l.intensity = forza;
            l.range = raggio;
            l.shadows = LightShadows.None;
        }

        // ------------------------------------------------------------------ entrare, stare, uscire

        void Update()
        {
            var ped = Ped.Instance;
            var acts = SalentoActivities.Instance;
            float dt = Time.unscaledDeltaTime;
            switch (m_stato)
            {
                case Stato.Fuori:
                    m_nero = Mathf.MoveTowards(m_nero, 0f, dt * 3f);
                    return;

                case Stato.Entra:
                    m_nero = Mathf.MoveTowards(m_nero, 1f, dt * 3.5f);
                    if (m_nero < 1f) return;
                    if (ped == null || ped.IsDead || ped.IsInVehicle) { m_stato = Stato.Fuori; return; }
                    // la stanza va sotto la sala in cui si entra
                    m_stanza.SetPositionAndRotation(m_spot.worldPos + Vector3.down * Sotto, Quaternion.identity);
                    Physics.SyncTransforms();
                    Metti(ped, m_stanza.TransformPoint(Arrivo), m_stanza.forward);
                    Popola();
                    m_stato = Stato.Dentro;
                    break;

                case Stato.Dentro:
                    m_nero = Mathf.MoveTowards(m_nero, 0f, dt * 3f);
                    // morto, arrestato o portato via da altro (ospedale, caricamento): la sala si svuota
                    if (ped == null || ped.IsDead || !DentroLaStanza(ped.transform.position)) { Svuota(); m_stato = Stato.Fuori; return; }
                    m_vicino = Punto.Niente;
                    if (acts == null || acts.IsOpen || SalaBet.Aperto || PlayerController.UiOpen || ped.IsInVehicle) break;
                    m_vicino = PuntoVicino(m_stanza.InverseTransformPoint(ped.transform.position));
                    if (m_vicino == Punto.Slot && m_slot != null && !m_slot.CiSiSiede(ped.transform.position)) m_vicino = Punto.Niente;
                    if (m_vicino == Punto.Niente || !Comandi.Giu(KeyCode.E)) break;
                    if (m_vicino == Punto.Slot && m_slot != null) { m_slot.Siediti(ped); break; }
                    ped.TriggerInteract();
                    switch (m_vicino)
                    {
                        case Punto.Porta: m_stato = Stato.Esce; SalentoAudio.PlayUi("hit"); break;
                        case Punto.Slot: acts.ApriSala(m_spot, 1); break;
                        case Punto.Apette: acts.ApriSala(m_spot, 2); break;
                        case Punto.Cassa: m_bet.Apri(SalaBet.Banco.Cassa); break;
                        case Punto.Totem: m_bet.Apri(SalaBet.Banco.Totem); break;
                        case Punto.Tv: m_bet.Apri(SalaBet.Banco.Tv); break;
                        default: m_bet.Apri(SalaBet.Banco.Bancone); break;
                    }
                    break;

                case Stato.Esce:
                    m_nero = Mathf.MoveTowards(m_nero, 1f, dt * 3.5f);
                    if (m_nero < 1f) break;
                    Svuota();
                    if (ped != null)
                    {
                        // fuori dalla porta, con le spalle alla sala
                        Vector3 fuori = Vector3.back;
                        var world = SalentoWorld.Instance;
                        if (world != null && world.TryGetPoi(m_spot.poi, out var p, out _))
                        {
                            Vector3 d = m_spot.worldPos - p; d.y = 0f;
                            if (d.sqrMagnitude > 0.01f) fuori = d.normalized;
                        }
                        Metti(ped, Rilievo.A(m_spot.worldPos + fuori * 0.6f) + Vector3.up * 0.05f, fuori);
                    }
                    m_stato = Stato.Fuori;
                    break;
            }
            if (m_stato == Stato.Dentro) AggiornaTv(acts);
        }

        bool DentroLaStanza(Vector3 p)
        {
            Vector3 q = m_stanza.InverseTransformPoint(p);
            return Mathf.Abs(q.x) < 5f && Mathf.Abs(q.z) < 6.5f && q.y > -2f && q.y < 4f;
        }

        static Punto PuntoVicino(Vector3 q)
        {
            if (new Vector2(q.x - Porta.x, q.z - Porta.z).sqrMagnitude < 1.3f * 1.3f) return Punto.Porta;
            if (q.x < -3.0f && q.z > -5.1f && q.z < -2.45f) return Punto.Totem;
            if (q.x < -2.9f && q.z > -2.2f && q.z < 2.9f) return Punto.Slot;
            if (q.x > 1.8f && q.x < 2.75f && q.z > -4.9f && q.z < -2.1f) return Punto.Cassa;
            foreach (float z in BanconiZ)
                if (Mathf.Abs(q.x) < 1.7f && Mathf.Abs(q.z - z) < 1.0f) return Punto.Bancone;
            if (q.z > 3.8f) return q.x > 0f && q.x < 1.7f ? Punto.Apette : Punto.Tv;
            return Punto.Niente;
        }

        static void Metti(Ped ped, Vector3 dove, Vector3 verso)
        {
            var cc = ped.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            ped.transform.SetPositionAndRotation(dove, Quaternion.LookRotation(verso));
            if (cc != null) cc.enabled = true;
            Physics.SyncTransforms();
            FollowCamera.Gira(Quaternion.LookRotation(verso).eulerAngles.y);
        }

        /// <summary>Qualche cliente alle slot, ai totem, ai banconi e sotto gli schermi, e la cassiera dietro al bancone.</summary>
        void Popola()
        {
            Svuota();
            var rng = new System.Random(Time.frameCount);
            Persona(new Vector3(3.85f, 0.05f, -3.5f), Vector3.left, rng);   // cassiera
            // uno o due alle slot, seduti a giocare
            int a = rng.Next(SlotZ.Length), b = (a + 2 + rng.Next(3)) % SlotZ.Length;
            AllaSlot(a, rng);
            if (rng.Next(3) > 0) AllaSlot(b, rng);
            if (rng.Next(2) == 0) Persona(new Vector3(-3.5f, 0.05f, TotemZ[rng.Next(TotemZ.Length)]), Vector3.left, rng);
            // chi compila la schedina al bancone e chi guarda gli schermi
            Persona(new Vector3(rng.Next(2) == 0 ? -0.45f : 0.45f, 0.05f, BanconiZ[1] - 0.62f), Vector3.forward, rng);
            Persona(new Vector3(-1.9f + (float)rng.NextDouble() * 0.8f, 0.05f, 4.5f), Vector3.forward, rng);
            if (rng.Next(2) == 0) Persona(new Vector3(0.6f + (float)rng.NextDouble() * 0.8f, 0.05f, 3.4f), Vector3.forward, rng);
        }

        void AllaSlot(int quale, System.Random rng)
        {
            Persona(new Vector3(-3.35f, 0.05f, SlotZ[quale]), Vector3.left, rng);
            if (m_slot != null) m_slot.Cliente(m_gente[m_gente.Count - 1], quale);
        }

        void Persona(Vector3 locale, Vector3 verso, System.Random rng)
        {
            var ai = PedAI.Spawn(Persone[rng.Next(Persone.Length)], m_stanza.TransformPoint(locale), Quaternion.LookRotation(m_stanza.TransformDirection(verso)));
            ai.StartIdling();
            m_gente.Add(ai.MyPed);
        }

        void Svuota()
        {
            if (m_slot != null) m_slot.Svuota();
            foreach (var p in m_gente) if (p != null) Destroy(p.gameObject);
            m_gente.Clear();
            m_vicino = Punto.Niente;
            if (m_bet != null) m_bet.Chiudi();
            m_tvCalcio?.Ferma();
        }

        // ------------------------------------------------------------------ televisori

        float m_tvProssimo;

        void AggiornaTv(SalentoActivities acts)
        {
            if (Time.time < m_tvProssimo) return;
            m_tvProssimo = Time.time + 0.1f;   // 10 immagini al secondo: da sala giochi, e costa niente
            m_tvCalcio.Disegna(acts);
            m_tvApette.Disegna(acts);
            m_tvQuote.Disegna(acts);
        }

        /// <summary>Un televisore: immagine piccola disegnata a pixel (stile PS2) e due righe di testo sopra.</summary>
        class Tv
        {
            public enum Tipo { Calcio, Apette, Quote }
            const int W = 128, H = 72;
            readonly Tipo m_tipo;
            readonly Texture2D m_tex;
            readonly Color32[] m_px = new Color32[W * H];
            readonly TextMesh m_su, m_giu;
            static Font s_font;
            static Material s_scritte;

            // la corsa "per conto suo", quando il giocatore non sta puntando; i gol visti, per la scritta GOOOL
            float m_inizio = -999f;
            int m_golVisti;
            float m_golFino;
            readonly float[] m_vel = new float[4];
            readonly float[] m_pos = new float[4];
            int m_vince = -1;
            string m_testoSu, m_testoGiu;

            // i filmati veri (solo il televisore della partita, se ce ne sono): un quadro sopra l'immagine a pixel
            // e due fasce scure sotto le scritte, come la grafica di una diretta
            readonly RegiaCalcio m_regia;
            readonly MeshRenderer m_video;
            readonly GameObject[] m_fasce;
            bool m_inVideo;

            public Texture Immagine => m_inVideo ? m_regia.Immagine : m_tex;
            public bool Specchio => m_inVideo && m_regia.Specchio;

            public void Ferma() { m_regia?.Ferma(); InVideo(false); }

            public Tv(Transform stanza, Vector3 centro, Tipo tipo)
            {
                m_tipo = tipo;
                m_tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = "tv_" + tipo };
                var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
                SalentoWorld.SafeDestroy(q.GetComponent<Collider>());
                q.name = "Televisore " + tipo;
                q.transform.SetParent(stanza, false);
                q.transform.localPosition = centro;
                q.transform.localScale = new Vector3(TvL, TvH, 1f);
                var sh = Shader.Find("Unlit/Texture");
                var r = q.GetComponent<MeshRenderer>();
                r.sharedMaterial = new Material(sh != null ? sh : Shader.Find("Standard")) { mainTexture = m_tex, name = "tv_" + tipo };
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                m_su = Testo(stanza, centro + new Vector3(0f, TvH * 0.5f - 0.08f, -0.008f), tipo == Tipo.Quote ? 0.0105f : 0.012f);
                m_giu = Testo(stanza, centro + new Vector3(0f, -TvH * 0.5f + 0.08f, -0.008f), 0.011f);
                if (tipo == Tipo.Quote)
                {
                    m_su.anchor = TextAnchor.UpperCenter;
                    m_su.transform.localPosition = centro + new Vector3(0f, TvH * 0.5f - 0.04f, -0.008f);
                }
                if (tipo == Tipo.Calcio)
                {
                    var regia = new RegiaCalcio(stanza);
                    if (regia.HaVideo)
                    {
                        m_regia = regia;
                        m_video = Quadro(stanza, "Filmato", centro + new Vector3(0f, 0f, -0.003f), new Vector2(TvL, TvH), new Material(r.sharedMaterial) { name = "tv_filmato" });
                        var scuro = Shader.Find("Unlit/Color");
                        var fascia = new Material(scuro != null ? scuro : Shader.Find("Standard")) { color = new Color32(14, 34, 92, 255), name = "tv_fascia" };
                        float hf = TvH * 12f / 72f;
                        m_fasce = new[]
                        {
                            Quadro(stanza, "Fascia su", centro + new Vector3(0f, (TvH - hf) * 0.5f, -0.005f), new Vector2(TvL, hf), fascia).gameObject,
                            Quadro(stanza, "Fascia giu", centro + new Vector3(0f, -(TvH - hf) * 0.5f, -0.005f), new Vector2(TvL, hf), fascia).gameObject,
                        };
                        InVideo(false);
                    }
                }
            }

            static MeshRenderer Quadro(Transform padre, string nome, Vector3 dove, Vector2 misure, Material mat)
            {
                var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
                SalentoWorld.SafeDestroy(q.GetComponent<Collider>());
                q.name = nome;
                q.transform.SetParent(padre, false);
                q.transform.localPosition = dove;
                q.transform.localScale = new Vector3(misure.x, misure.y, 1f);
                var r = q.GetComponent<MeshRenderer>();
                r.sharedMaterial = mat;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                return r;
            }

            void InVideo(bool si)
            {
                m_inVideo = si && m_regia != null;
                if (m_video == null) return;
                m_video.gameObject.SetActive(m_inVideo);
                foreach (var f in m_fasce) f.SetActive(m_inVideo);
                if (!m_inVideo) return;
                var mat = m_video.sharedMaterial;
                mat.mainTexture = m_regia.Immagine;
                mat.mainTextureScale = new Vector2(m_regia.Specchio ? -1f : 1f, 1f);
                mat.mainTextureOffset = new Vector2(m_regia.Specchio ? 1f : 0f, 0f);
            }

            static TextMesh Testo(Transform padre, Vector3 dove, float misura)
            {
                if (s_font == null) s_font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                var go = new GameObject("Scritta");
                go.transform.SetParent(padre, false);
                go.transform.localPosition = dove;
                var tm = go.AddComponent<TextMesh>();
                tm.anchor = TextAnchor.MiddleCenter;
                tm.alignment = TextAlignment.Center;
                tm.fontSize = 64;
                tm.characterSize = misura;
                tm.color = Color.white;
                if (s_font != null)
                {
                    tm.font = s_font;
                    var sh = Resources.Load<Shader>("Salento/Scritta");
                    if (s_scritte == null && sh != null) s_scritte = new Material(sh) { mainTexture = s_font.material.mainTexture, name = "scritte_tv" };
                    if (s_scritte != null) go.GetComponent<MeshRenderer>().sharedMaterial = s_scritte;
                }
                return tm;
            }

            void Scrivi(string su, string giu)
            {
                if (su != m_testoSu) { m_testoSu = su; m_su.text = su; }
                if (giu != m_testoGiu) { m_testoGiu = giu; m_giu.text = giu; }
            }

            public void Disegna(SalentoActivities acts)
            {
                if (m_tipo == Tipo.Calcio) Calcio();
                else if (m_tipo == Tipo.Apette) Apette(acts);
                else Quote();
                if (m_inVideo) return;   // in onda c'è il filmato: l'immagine a pixel non si vede
                m_tex.SetPixels32(m_px);
                m_tex.Apply(false);
            }

            // ---- pixel
            void Riempi(Color32 c) { for (int i = 0; i < m_px.Length; i++) m_px[i] = c; }
            void Rett(int x0, int y0, int w, int h, Color32 c)
            {
                for (int y = Mathf.Max(0, y0); y < Mathf.Min(H, y0 + h); y++)
                    for (int x = Mathf.Max(0, x0); x < Mathf.Min(W, x0 + w); x++)
                        m_px[y * W + x] = c;
            }
            void Cerchio(int cx, int cy, int r, Color32 c)
            {
                for (int a = 0; a < 48; a++)
                {
                    float t = a * Mathf.PI * 2f / 48f;
                    Rett(cx + Mathf.RoundToInt(Mathf.Cos(t) * r), cy + Mathf.RoundToInt(Mathf.Sin(t) * r), 1, 1, c);
                }
            }

            /// <summary>Le fasce blu in alto e in basso, sotto le scritte, come la grafica di una diretta.</summary>
            void Fasce()
            {
                Rett(0, H - 12, W, 12, new Color32(26, 27, 32, 255));
                Rett(0, H - 13, W, 1, new Color32(215, 38, 46, 255));
                Rett(0, 0, W, 11, new Color32(26, 27, 32, 255));
                Rett(0, 11, W, 1, new Color32(215, 38, 46, 255));
            }

            // ---- la partita: campo, dieci omini che inseguono la palla, punteggio sopra e minuto sotto.
            // È la partita in evidenza del palinsesto di SalaBet; prima del fischio d'inizio i giocatori aspettano.
            void Calcio()
            {
                float t = Time.time;
                SalaBet.InTv(out string casa, out string ospite, out int gc, out int go, out float prog, out var fase, out float mancano);
                bool gioca = fase == SalaBet.Fase.Diretta;
                InVideo(m_regia != null && m_regia.Aggiorna());
                if (!m_inVideo) Campo(t, gioca);
                if (gc + go != m_golVisti)
                {
                    if (gc + go > m_golVisti && gioca) m_golFino = t + 2.5f;
                    m_golVisti = gc + go;
                }
                string giu;
                if (fase == SalaBet.Fase.Scommesse)
                {
                    int s = Mathf.Max(0, Mathf.CeilToInt(mancano));
                    giu = $"SI GIOCA TRA {s / 60}:{s % 60:00}";
                }
                else if (fase == SalaBet.Fase.Risultati) giu = "FINALE";
                else giu = t < m_golFino ? "GOOOL!" : $"{Mathf.Clamp(Mathf.FloorToInt(prog * 90f), 1, 90)}'";
                Scrivi(fase == SalaBet.Fase.Scommesse ? $"{casa}  -  {ospite}" : $"{casa}  {gc} - {go}  {ospite}", giu);
            }

            /// <summary>Il campo disegnato a pixel: dieci omini che inseguono la palla (quando non ci sono filmati).</summary>
            void Campo(float t, bool gioca)
            {
                Riempi(new Color32(40, 120, 52, 255));
                for (int x = 0; x < W; x += 32) Rett(x, 0, 16, H, new Color32(48, 136, 60, 255));
                Color32 riga = new Color32(230, 236, 226, 255);
                Rett(4, 4, W - 8, 1, riga); Rett(4, H - 5, W - 8, 1, riga);
                Rett(4, 4, 1, H - 8, riga); Rett(W - 5, 4, 1, H - 8, riga);
                Rett(W / 2, 4, 1, H - 8, riga);
                Cerchio(W / 2, H / 2, 9, riga);
                Rett(4, H / 2 - 10, 12, 1, riga); Rett(4, H / 2 + 10, 12, 1, riga); Rett(16, H / 2 - 10, 1, 21, riga);
                Rett(W - 16, H / 2 - 10, 12, 1, riga); Rett(W - 16, H / 2 + 10, 12, 1, riga); Rett(W - 17, H / 2 - 10, 1, 21, riga);
                Rett(1, H / 2 - 5, 3, 11, new Color32(250, 250, 250, 255)); Rett(W - 4, H / 2 - 5, 3, 11, new Color32(250, 250, 250, 255));
                float bx = W / 2f, by = H / 2f, segui = 0f;
                if (gioca)
                {
                    bx += 46f * Mathf.Sin(t * 0.7f) * Mathf.Cos(t * 0.23f);
                    by += 22f * Mathf.Sin(t * 1.1f + 0.4f);
                    segui = 0.35f;
                }
                for (int i = 0; i < 10; i++)
                {
                    bool rossi = i < 5;
                    int k = i % 5;
                    float baseX = rossi ? 18f + k * 20f : W - 18f - k * 20f;
                    float baseY = 14f + (k * 23 % 44);
                    float px = Mathf.Lerp(baseX, bx, segui) + (gioca ? 4f * Mathf.Sin(t * 1.3f + i) : 0f);
                    float py = Mathf.Lerp(baseY, by, segui) + (gioca ? 4f * Mathf.Cos(t * 1.1f + i * 2f) : 0f);
                    Rett(Mathf.RoundToInt(px) - 1, Mathf.RoundToInt(py) - 1, 3, 3, rossi ? new Color32(220, 40, 40, 255) : new Color32(40, 80, 220, 255));
                }
                Rett(Mathf.RoundToInt(bx) - 1, Mathf.RoundToInt(by) - 1, 2, 2, new Color32(255, 255, 255, 255));
                Fasce();
            }

            // ---- la corsa delle Apette: strada a quattro corsie, traguardo a scacchi
            void Apette(SalentoActivities acts)
            {
                float t = Time.time;
                var piloti = SalentoActivities.PilotiApette;
                bool mia = acts != null && acts.ApetteInTv(m_pos);
                if (!mia)
                {
                    if (m_vince < 0 || t - m_inizio > 22f)
                    {
                        m_inizio = t;
                        m_vince = Random.Range(0, 4);
                        for (int i = 0; i < 4; i++) { m_vel[i] = i == m_vince ? 0.075f : Random.Range(0.05f, 0.068f); m_pos[i] = 0f; }
                    }
                    float corsa = Mathf.Max(0f, t - m_inizio - 2f);   // due secondi al semaforo
                    for (int i = 0; i < 4; i++)
                        m_pos[i] = Mathf.Min(i == m_vince ? 1f : 0.97f, corsa * m_vel[i] + 0.01f * Mathf.Sin(corsa * (3f + i)));
                }
                Riempi(new Color32(120, 170, 220, 255));                       // cielo
                Rett(0, 0, W, 10, new Color32(196, 178, 120, 255));           // terra battuta
                Rett(0, 58, W, 14, new Color32(150, 190, 230, 255));
                for (int x = 0; x < W; x += 10) Rett(x, 52, 6, 6, new Color32(70, 110, 60, 255));   // ulivi in fila
                Rett(0, 10, W, 42, new Color32(84, 84, 90, 255));             // strada
                for (int c = 1; c < 4; c++) for (int x = 0; x < W; x += 8) Rett(x, 10 + c * 10 + 1, 4, 1, new Color32(220, 220, 220, 255));
                for (int y = 10; y < 52; y += 2) Rett(114 + (y / 2 % 2), y, 1, 2, new Color32(255, 255, 255, 255));
                Rett(115, 10, 1, 42, new Color32(20, 20, 20, 255));
                Color32[] colori = { new Color32(240, 200, 40, 255), new Color32(240, 240, 240, 255), new Color32(220, 50, 40, 255), new Color32(60, 170, 70, 255) };
                int primo = 0;
                for (int i = 0; i < 4; i++)
                {
                    if (m_pos[i] > m_pos[primo]) primo = i;
                    int x = 4 + Mathf.RoundToInt(m_pos[i] * 102f), y = 12 + (3 - i) * 10;
                    Rett(x, y + 2, 9, 5, colori[i]);
                    Rett(x + 6, y + 4, 4, 4, colori[i]);
                    Rett(x + 7, y + 5, 2, 2, new Color32(150, 200, 230, 255));   // vetro della cabina
                    Rett(x + 1, y + 1, 2, 2, new Color32(20, 20, 20, 255));
                    Rett(x + 7, y + 1, 2, 2, new Color32(20, 20, 20, 255));
                }
                Fasce();
                string giu = m_pos[primo] >= 1f ? $"Vince {piloti[primo]}!" : (t - m_inizio < 2f && !mia ? "Motori accesi..." : $"In testa: {piloti[primo]}");
                Scrivi(mia ? "VIRTUALINI APETTE  ·  la tua puntata" : "VIRTUALINI APETTE", giu);
            }

            // ---- il palinsesto: le partite in programma con le quote (le stesse del pannello)
            void Quote()
            {
                Riempi(new Color32(16, 26, 70, 255));
                Rett(0, H - 12, W, 12, new Color32(120, 40, 150, 255));
                Rett(0, 0, W, 6, new Color32(200, 160, 50, 255));
                for (int r = 0; r < 3; r++) Rett(3, 40 - r * 17, W - 6, 1, new Color32(60, 80, 150, 255));
                // la striscia che scorre in basso
                int s = Mathf.FloorToInt(Time.time * 20f) % W;
                Rett(s, 1, 10, 4, new Color32(255, 230, 120, 255));
                Scrivi(SalaBet.TestoPalinsesto(), "");
            }
        }

        // ------------------------------------------------------------------ scritte a schermo

        void OnGUI()
        {
            if (m_nero > 0f)
            {
                if (s_px == null) { s_px = new Texture2D(1, 1); s_px.SetPixel(0, 0, Color.white); s_px.Apply(); }
                GUI.depth = -1000;
                GUI.color = new Color(0f, 0f, 0f, m_nero);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), s_px);
                GUI.color = Color.white;
            }
            if (m_stato != Stato.Dentro || m_vicino == Punto.Niente || PlayerController.UiOpen || PlayerController.CutsceneActive) return;
            string cosa = m_vicino switch
            {
                Punto.Porta => "Esci",
                Punto.Slot => "Siediti alla slot «La Taranta d'Oro»",
                Punto.Cassa => "Gioca o riscuoti una schedina alla cassa",
                Punto.Totem => "Gioca o riscuoti una schedina al totem",
                Punto.Bancone => "Compila una schedina dei virtualini",
                Punto.Apette => "Punta sulle Apette",
                _ => "Guarda la diretta dei virtualini"
            };
            Hud.Invito(KeyCode.E, cosa);
        }
    }
}
