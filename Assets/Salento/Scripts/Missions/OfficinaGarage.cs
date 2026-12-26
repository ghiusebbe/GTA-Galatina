using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Officina in cui si entra con l'auto, come i garage di GTA: quando ti avvicini al volante la serranda si alza,
    /// passi sotto, lo schermo si fa nero un attimo e sei dentro (stanzone "officina_interno", Tools/modelli/officina.py),
    /// dove si apre il menu delle modifiche (OfficinaModShop). Uscendo dal menu l'auto torna in strada col muso in fuori.
    /// La crea LandmarkBuilder per i luoghi "negozio" con "garage": true in world.json.
    /// L'interno non è dietro la facciata (lì c'è la casa di OpenStreetMap): sta 45 m sotto il luogo, chiuso e illuminato.
    /// </summary>
    public class OfficinaGarage : MonoBehaviour
    {
        public const float LargaPorta = 3.6f, AltaPorta = 2.45f;
        const float Sotto = 45f;

        enum Stato { Fuori, Entra, Dentro, Esce }
        Stato m_stato;
        float m_aperta, m_t;
        bool m_riarmo;          // appena usciti: per rientrare bisogna prima allontanarsi
        Transform m_avvolgi, m_interno;
        Car m_auto;
        string m_titolo, m_id;
        static float s_nero;
        /// <summary>Lo schermo è nero, o quasi: si sta entrando o uscendo.</summary>
        public static bool Buio => s_nero > 0f;
        static Texture2D s_px;

        /// <summary>p è in piano sulla facciata; fuori = direzione della strada.</summary>
        public static void Crea(SalentoWorld world, PoiData poi, Vector3 p, Vector3 fuori, SalentoMaterials mats)
        {
            var go = new GameObject("Garage " + poi.name);
            go.transform.SetParent(world.BuildParent, false);
            go.transform.SetPositionAndRotation(Rilievo.A(p), Quaternion.LookRotation(fuori));
            var g = go.AddComponent<OfficinaGarage>();
            g.m_id = poi.id;
            g.m_titolo = string.IsNullOrEmpty(poi.signTitolo) ? poi.name : "Officina " + poi.signTitolo;
            var lib = OsmTownBuilder.Lib(mats);

            // il vano buio dietro la serranda
            var buio = GameObject.CreatePrimitive(PrimitiveType.Quad);
            SalentoWorld.SafeDestroy(buio.GetComponent<Collider>());
            buio.name = "Vano";
            buio.transform.SetParent(go.transform, false);
            buio.transform.localPosition = new Vector3(0f, AltaPorta / 2f, 0.05f);
            buio.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            buio.transform.localScale = new Vector3(LargaPorta, AltaPorta, 1f);
            buio.GetComponent<MeshRenderer>().sharedMaterial = new Material(Shader.Find("Unlit/Color")) { color = new Color(0.03f, 0.03f, 0.035f) };

            // la serranda: appesa in alto, si "avvolge" schiacciandosi verso l'architrave
            g.m_avvolgi = new GameObject("Serranda").transform;
            g.m_avvolgi.SetParent(go.transform, false);
            g.m_avvolgi.localPosition = new Vector3(0f, AltaPorta, 0.1f);
            var tela = lib.CreaOggetto("serranda_1", g.m_avvolgi);
            if (tela != null)
            {
                var b = tela.Value.bounds;
                var t = tela.Value.oggetto;
                t.localScale = new Vector3(LargaPorta / b.size.x, AltaPorta / b.size.y, 1f);
                t.localPosition = new Vector3(-b.center.x * LargaPorta / b.size.x, -AltaPorta - b.min.y * AltaPorta / b.size.y, -b.min.z);
            }

            // l'interno, in fondo sotto terra: stanza chiusa con pavimento e muri solidi e due luci
            g.m_interno = new GameObject("Interno").transform;
            g.m_interno.SetParent(go.transform, false);
            g.m_interno.localPosition = new Vector3(0f, -Sotto, 0f);
            lib.CreaOggetto("officina_interno", g.m_interno);
            Muro(g.m_interno, new Vector3(0f, -0.15f, 0f), new Vector3(11.6f, 0.3f, 13.6f));
            Muro(g.m_interno, new Vector3(0f, 4.55f, 0f), new Vector3(11.6f, 0.3f, 13.6f));
            Muro(g.m_interno, new Vector3(-5.65f, 2.2f, 0f), new Vector3(0.3f, 4.4f, 13.6f));
            Muro(g.m_interno, new Vector3(5.65f, 2.2f, 0f), new Vector3(0.3f, 4.4f, 13.6f));
            Muro(g.m_interno, new Vector3(0f, 2.2f, -6.65f), new Vector3(11.6f, 4.4f, 0.3f));
            Muro(g.m_interno, new Vector3(0f, 2.2f, 6.65f), new Vector3(11.6f, 4.4f, 0.3f));
            Insegna(g.m_interno, poi, mats);
            foreach (float z in new[] { -3.2f, 3.2f })
            {
                var l = new GameObject("Luce").AddComponent<Light>();
                l.transform.SetParent(g.m_interno, false);
                l.transform.localPosition = new Vector3(0f, 3.7f, z);
                l.type = LightType.Point;
                l.range = 13f;
                l.intensity = 1.5f;
                l.color = new Color(1f, 0.97f, 0.9f);
                l.shadows = LightShadows.None;
            }
            SalentoAtmosphere.Interni.Add((g.m_interno, new Bounds(new Vector3(0f, 2.2f, 0f), new Vector3(11.4f, 4.6f, 13.4f))));
        }

        /// <summary>L'insegna dell'officina anche dentro, in alto sulla parete di fondo (si vede entrando con l'auto):
        /// la stessa di fuori, con testi, colori e icona del luogo (signNome, signTitolo, signMotto in world.json).
        /// L'interno è uno per tutte le officine, l'insegna no.</summary>
        static void Insegna(Transform interno, PoiData poi, SalentoMaterials mats)
        {
            if (string.IsNullOrEmpty(poi.signTitolo)) return;
            Color bg = !string.IsNullOrEmpty(poi.color) && ColorUtility.TryParseHtmlString(poi.color, out var c1) ? c1 : new Color(0.15f, 0.25f, 0.4f);
            Color fg = !string.IsNullOrEmpty(poi.signTesto) && ColorUtility.TryParseHtmlString(poi.signTesto, out var c2) ? c2 : Color.white;
            var centro = new Vector3(-2.2f, 3.2f, 6.46f);   // sopra il banco vecchio, accanto allo scaffale
            Pannello(interno, "Insegna bordo", centro, new Vector3(3.34f, 1.14f, 0.06f), mats.Get("insegna_bordo_" + poi.signTesto, fg));
            Pannello(interno, "Insegna fondo", centro + new Vector3(0f, 0f, -0.05f), new Vector3(3.2f, 1.0f, 0.08f), mats.Get("insegna_fondo_" + poi.color, bg));

            var root = new GameObject("Insegna " + poi.name).transform;
            root.SetParent(interno, false);
            root.localPosition = centro + new Vector3(0f, 0f, -0.1f);
            string titolo = poi.signTitolo;
            float fit = Mathf.Min(1f, 12f / Mathf.Max(1, titolo.Length));
            LandmarkBuilder.Text(root, poi.signNome, new Vector3(0.38f, 0.31f, 0f), 0.024f, fg);
            LandmarkBuilder.Text(root, titolo, new Vector3(0.38f, 0f, 0f), 0.05f * fit, fg);
            float fitMotto = Mathf.Min(1f, 30f / Mathf.Max(1, (poi.signMotto ?? "").Length));
            LandmarkBuilder.Text(root, poi.signMotto, new Vector3(0.38f, -0.32f, 0f), 0.018f * fitMotto, fg);
            LandmarkBuilder.Icon(root, poi.icon, new Vector3(-1.18f, -0.03f, 0f), 0.72f, fg);
        }

        static void Pannello(Transform dove, string nome, Vector3 centro, Vector3 misure, Material mat)
        {
            var b = GameObject.CreatePrimitive(PrimitiveType.Cube);
            SalentoWorld.SafeDestroy(b.GetComponent<Collider>());
            b.name = nome;
            b.transform.SetParent(dove, false);
            b.transform.localPosition = centro;
            b.transform.localScale = misure;
            var r = b.GetComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        static void Muro(Transform dove, Vector3 centro, Vector3 misure)
        {
            var c = dove.gameObject.AddComponent<BoxCollider>();
            c.center = centro;
            c.size = misure;
        }

        void Update()
        {
            if (Time.timeScale == 0f) return;       // in pausa non si entra da nessuna parte
            var ped = Ped.Instance;
            var car = ped != null ? ped.CurrentVehicle : null;
            float dt = Time.unscaledDeltaTime;
            switch (m_stato)
            {
                case Stato.Fuori:
                {
                    s_nero = Mathf.MoveTowards(s_nero, 0f, dt * 3f);
                    bool vicino = false;
                    if (car != null && !car.IsWrecked && MissionManager.Instance != null && MissionManager.Instance.ActiveMission == null)
                    {
                        // l'auto vista dalla porta: x di lato, z in fuori
                        Vector3 q = transform.InverseTransformPoint(car.transform.position);
                        vicino = q.z > 0f && q.z < 15f && Mathf.Abs(q.x) < 7f && Mathf.Abs(q.y) < 4f;
                        if (!vicino) m_riarmo = false;
                        // sotto la serranda alzata, puntando dentro: si entra
                        bool versoDentro = Vector3.Dot(car.transform.forward, -transform.forward) > 0.6f;
                        if (vicino && !m_riarmo && m_aperta > 0.9f && q.z < 4.2f && Mathf.Abs(q.x) < 1.6f && versoDentro)
                        {
                            m_auto = car;
                            m_stato = Stato.Entra;
                        }
                    }
                    else m_riarmo = false;
                    Serranda(vicino ? 1f : 0f, dt);
                    break;
                }
                case Stato.Entra:
                    s_nero = Mathf.MoveTowards(s_nero, 1f, dt * 3.5f);
                    if (s_nero < 1f) break;
                    if (m_auto == null || ped == null || ped.CurrentVehicle != m_auto) { m_stato = Stato.Fuori; break; }
                    Sposta(m_auto, m_interno.position + Vector3.up * 0.35f, m_interno.rotation);
                    m_aperta = 0f;
                    Serranda(0f, 0f);
                    var lista = AutoSuCommissione.Instance;
                    if (lista != null && m_id == AutoSuCommissione.Officina && lista.LaPrende(m_auto))
                    {
                        // è una di quelle che cerca Don Mimmo: l'auto resta dentro, chi guidava si ritrova in strada coi soldi
                        ped.ExitVehicle();
                        InStrada(ped, Rilievo.A(transform.position + transform.forward * 4.5f));
                        ped.transform.rotation = transform.rotation;
                        lista.Consegna(m_auto);
                        m_auto = null;
                        m_stato = Stato.Fuori;
                        break;
                    }
                    if (SalentoActivities.Instance != null) SalentoActivities.Instance.ApriOfficina(m_titolo, m_auto);
                    m_t = Time.unscaledTime;
                    m_stato = Stato.Dentro;
                    break;
                case Stato.Dentro:
                    s_nero = Mathf.MoveTowards(s_nero, 0f, dt * 3f);
                    if (Time.unscaledTime - m_t > 0.6f && (SalentoActivities.Instance == null || !SalentoActivities.Instance.OfficinaAperta))
                        m_stato = Stato.Esce;
                    break;
                case Stato.Esce:
                    s_nero = Mathf.MoveTowards(s_nero, 1f, dt * 3.5f);
                    if (s_nero < 1f) break;
                    // di nuovo in strada, col muso in fuori; chi è sceso dall'auto là sotto torna su anche lui
                    Vector3 strada = Rilievo.A(transform.position + transform.forward * 6.5f);
                    if (m_auto != null) Sposta(m_auto, strada + Vector3.up * 0.35f, transform.rotation);
                    if (ped != null && !ped.IsInVehicle) InStrada(ped, Rilievo.A(strada + transform.right * 2.2f));
                    m_auto = null;
                    m_aperta = 1f;
                    m_riarmo = true;
                    m_stato = Stato.Fuori;
                    break;
            }
        }

        static void InStrada(Ped ped, Vector3 dove)
        {
            var cc = ped.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            ped.transform.position = dove + Vector3.up * 0.1f;
            if (cc != null) cc.enabled = true;
        }

        internal static void Sposta(Car car, Vector3 dove, Quaternion verso)
        {
            car.transform.SetPositionAndRotation(dove, verso);
            if (car.RigidBody != null)
            {
                car.RigidBody.position = dove;
                car.RigidBody.rotation = verso;
                car.RigidBody.linearVelocity = Vector3.zero;
                car.RigidBody.angularVelocity = Vector3.zero;
            }
            Physics.SyncTransforms();
        }

        void Serranda(float verso, float dt)
        {
            m_aperta = Mathf.MoveTowards(m_aperta, verso, dt / 1.1f);
            if (m_avvolgi != null) m_avvolgi.localScale = new Vector3(1f, 1f - 0.94f * m_aperta, 1f);
        }

        void OnDisable() { if (m_stato != Stato.Fuori) s_nero = 0f; }

        void OnGUI()
        {
            if (m_stato == Stato.Fuori && s_nero <= 0f) return;
            if (s_px == null) { s_px = new Texture2D(1, 1); s_px.SetPixel(0, 0, Color.white); s_px.Apply(); }
            GUI.depth = -1000;
            GUI.color = new Color(0f, 0f, 0f, s_nero);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), s_px);
            GUI.color = Color.white;
        }
    }
}
