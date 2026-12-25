using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Barca guidabile sul mare del Salento (Gozzo Salentino in legno o Motoscafo veloce):
    /// - Galleggiamento elastico con rollio/beccheggio e scia di spuma bianca a poppa;
    /// - Comandi identici all'auto (W/S gas/retro, A/D timone, F sali/scendi);
    /// - Supporta modelli custom CC0 in Resources/Salento/Barche/&lt;tipo&gt; (es. gozzo, motoscafo),
    ///   altrimenti le barche dei porti (Resources/Salento/Props/barca_*), e in mancanza una forma semplice.
    /// </summary>
    public class Boat : MonoBehaviour
    {
        public static readonly List<Boat> All = new List<Boat>();

        public const float WaterY = -0.6f;

        public string Kind { get; private set; } // "gozzo" | "motoscafo"
        public string DisplayName { get; private set; }
        public Ped Driver;
        public Vector3 Seat { get; private set; }
        public float Speed { get; private set; }
        /// <summary>In fondo alla mappa: la barca sta virando da sola verso casa.</summary>
        public bool Rientra { get; private set; }

        [Range(-1f, 1f)] public float throttle;
        [Range(-1f, 1f)] public float steering;

        float m_maxSpeed = 14f;
        float m_accel = 6f;
        float m_turnRate = 58f;
        float m_waveSeed;
        Transform m_visual;
        BoxCollider m_col;
        Rigidbody m_rb;
        static readonly RaycastHit[] s_hits = new RaycastHit[8];
        readonly Transform[] m_wake = new Transform[4];
        readonly float[] m_wakePhase = { 0f, 0.25f, 0.5f, 0.75f };

        public static Boat Create(string kind, Vector3 pos, Quaternion rot)
        {
            bool fast = kind == "motoscafo";
            var go = new GameObject(fast ? "Motoscafo Salentino" : "Gozzo Salentino");
            go.transform.SetPositionAndRotation(new Vector3(pos.x, WaterY, pos.z), rot);
            var boat = go.AddComponent<Boat>();
            boat.Setup(fast ? "motoscafo" : "gozzo");
            return boat;
        }

        void Awake() => All.Add(this);
        void OnDestroy() => All.Remove(this);

        void Setup(string kind)
        {
            Kind = kind;
            bool fast = kind == "motoscafo";
            DisplayName = fast ? "Motoscafo Adriatico" : "Gozzo Salentino";
            m_maxSpeed = fast ? 24f : 13.5f;
            m_accel = fast ? 11f : 5.5f;
            m_turnRate = fast ? 66f : 52f;
            Seat = fast ? new Vector3(0f, 0.42f, -0.55f) : new Vector3(0f, 0.36f, -0.85f);
            m_waveSeed = Random.Range(0f, 10f);

            var col = m_col = gameObject.AddComponent<BoxCollider>();
            col.size = fast ? new Vector3(2.0f, 0.9f, 5.2f) : new Vector3(1.85f, 0.85f, 4.6f);
            col.center = new Vector3(0f, 0.35f, 0f);
            // corpo cinematico: lo sposta FixedUpdate a 50 passi al secondo, e l'interpolazione riempie i fotogrammi in mezzo
            // (spostando il Transform a mano la barca, chi la guida e la camera andavano a scatti)
            m_rb = gameObject.AddComponent<Rigidbody>();
            m_rb.isKinematic = true;
            m_rb.useGravity = false;
            m_rb.interpolation = RigidbodyInterpolation.Interpolate;

            var custom = Resources.Load<GameObject>("Salento/Barche/" + kind);
            var world = SalentoWorld.Instance;
            var modello = custom == null && world != null && world.Materials != null
                ? OsmTownBuilder.Lib(world.Materials).CreaOggetto(fast ? "barca_motoscafo_1" : "barca_gozzo_1", transform) : null;
            if (custom != null)
            {
                m_visual = Instantiate(custom, transform, false).transform;
                m_visual.name = "Scafo";
                foreach (var c in m_visual.GetComponentsInChildren<Collider>()) SalentoWorld.SafeDestroy(c);
            }
            else if (modello != null)
            {
                m_visual = modello.Value.oggetto;   // le stesse barche ormeggiate nei porti (Tools/modelli/barche.py)
                m_visual.name = "Scafo";
            }
            else
            {
                m_visual = BuildProceduralHull(fast);
            }

            BuildWake(fast ? -2.7f : -2.35f);
        }

        Transform BuildProceduralHull(bool fast)
        {
            var root = new GameObject("Scafo").transform;
            root.SetParent(transform, false);

            var hullMat = Looks.Material(fast ? "scafo_motoscafo" : "scafo_gozzo",
                fast ? new Color(0.92f, 0.93f, 0.95f) : new Color(0.94f, 0.92f, 0.86f));
            var trimMat = Looks.Material(fast ? "fascia_rossa" : "fascia_blu",
                fast ? new Color(0.75f, 0.14f, 0.12f) : new Color(0.12f, 0.34f, 0.62f));
            var woodMat = Looks.Material("legno_barca", new Color(0.55f, 0.36f, 0.18f));
            var glassMat = Looks.Material("vetro_barca", new Color(0.22f, 0.38f, 0.48f));
            var motorMat = Looks.Material("motore_barca", new Color(0.14f, 0.15f, 0.18f));

            if (fast)
            {
                Prim(root, new Vector3(0f, 0.22f, 0f), new Vector3(1.95f, 0.52f, 4.4f), hullMat);
                Prim(root, new Vector3(0f, 0.26f, 2.35f), new Vector3(1.25f, 0.44f, 1.0f), hullMat); // prua
                Prim(root, new Vector3(0f, 0.44f, 0.1f), new Vector3(2.02f, 0.12f, 4.2f), trimMat);  // fascia sportiva
                Prim(root, new Vector3(0f, 0.56f, 0.7f), new Vector3(1.5f, 0.35f, 0.55f), glassMat); // parabrezza
                Prim(root, new Vector3(0f, 0.48f, -0.7f), new Vector3(1.45f, 0.28f, 0.9f), woodMat); // panca guida
                Prim(root, new Vector3(0f, 0.45f, -2.45f), new Vector3(0.42f, 0.65f, 0.55f), motorMat); // fuoribordo
            }
            else
            {
                // Gozzo salentino tradizionale (bianco, fascia blu mare, panche in legno)
                Prim(root, new Vector3(0f, 0.20f, 0f), new Vector3(1.80f, 0.54f, 3.8f), hullMat);
                Prim(root, new Vector3(0f, 0.24f, 2.1f), new Vector3(1.15f, 0.48f, 0.85f), hullMat);
                Prim(root, new Vector3(0f, 0.42f, 0.1f), new Vector3(1.88f, 0.14f, 3.7f), trimMat);
                Prim(root, new Vector3(0f, 0.42f, 0.6f), new Vector3(1.55f, 0.10f, 0.45f), woodMat);
                Prim(root, new Vector3(0f, 0.42f, -0.75f), new Vector3(1.55f, 0.10f, 0.50f), woodMat);
                Prim(root, new Vector3(0f, 0.36f, -2.05f), new Vector3(0.32f, 0.55f, 0.42f), motorMat);
            }
            return root;
        }

        void BuildWake(float sternZ)
        {
            var foamMat = Looks.Material("spuma_mare", new Color(0.92f, 0.96f, 1.0f));
            for (int i = 0; i < m_wake.Length; i++)
            {
                var p = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                SalentoWorld.SafeDestroy(p.GetComponent<Collider>());
                p.name = "Scia" + i;
                p.transform.SetParent(transform, false);
                p.transform.localPosition = new Vector3(0f, 0.02f, sternZ);
                p.transform.localScale = Vector3.zero;
                p.GetComponent<MeshRenderer>().sharedMaterial = foamMat;
                m_wake[i] = p.transform;
            }
        }

        static void Prim(Transform parent, Vector3 pos, Vector3 scale, Material mat)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            SalentoWorld.SafeDestroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localScale = scale;
            go.GetComponent<MeshRenderer>().sharedMaterial = mat;
        }

        void FixedUpdate()
        {
            var world = SalentoWorld.Instance;
            float dt = Time.fixedDeltaTime;

            bool driven = Driver != null && !Driver.IsDead;
            float accIn = driven ? throttle : 0f;
            float steerIn = driven ? steering : 0f;
            float casa = 0f;
            Rientra = driven && world != null && VersoFuori(world, out casa);
            if (Rientra) { steerIn = Mathf.Sign(casa); accIn = Mathf.Max(accIn, 0.6f); }

            // Accelerazione e resistenza idrodinamica
            if (Mathf.Abs(accIn) > 0.05f)
            {
                float target = accIn > 0f ? m_maxSpeed * accIn : -m_maxSpeed * 0.35f * (-accIn);
                Speed = Mathf.MoveTowards(Speed, target, m_accel * dt);
            }
            else
            {
                Speed = Mathf.MoveTowards(Speed, 0f, 3.2f * dt);
            }

            // Virata: il timone lavora solo se la barca si muove (da ferma non gira sul posto)
            float steerFactor = Mathf.Clamp01(Mathf.Abs(Speed) / 6f);
            float yawDelta = steerIn * m_turnRate * steerFactor * (Speed < -0.5f ? -1f : 1f) * dt;
            // dal corpo, non dal Transform: quello è interpolato fra un passo e l'altro
            Quaternion rot = Quaternion.Euler(0f, yawDelta, 0f) * m_rb.rotation;
            m_rb.MoveRotation(rot);

            Vector3 fwd = rot * Vector3.forward; fwd.y = 0f; fwd.Normalize();
            Vector3 nextPos = m_rb.position + fwd * (Speed * dt);
            nextPos.y = WaterY + Mathf.Sin(Time.time * 1.9f + m_waveSeed) * 0.08f;

            // Impedisce di salire sulla terraferma (frena dolcemente a riva)
            Vector3 bowCheck = nextPos + fwd * (Speed >= 0f ? 2.6f : -2.6f);
            if (world != null && (world.IsOnLand(bowCheck) || !world.PlayableBounds.Contains(new Vector3(bowCheck.x, 0f, bowCheck.z)) || (driven && Confine.Oltre(bowCheck) > 0f)))
            {
                Speed *= 0.25f;
            }
            else if (Blocked(fwd * Mathf.Sign(Speed), Mathf.Abs(Speed) * dt + 0.2f))
            {
                Speed *= -0.2f;   // urto contro molo o altra barca: piccolo rimbalzo
            }
            else
            {
                m_rb.MovePosition(nextPos);
            }

            // Rollio in virata e beccheggio in accelerazione sullo scafo
            if (m_visual != null)
            {
                float pitch = -Mathf.Clamp(Speed / m_maxSpeed, -0.3f, 1f) * 5.5f + Mathf.Cos(Time.time * 1.7f + m_waveSeed) * 1.5f;
                float roll = -steerIn * Mathf.Clamp01(Mathf.Abs(Speed) / 10f) * 9.5f + Mathf.Sin(Time.time * 1.4f + m_waveSeed) * 2.0f;
                m_visual.localRotation = Quaternion.Lerp(m_visual.localRotation, Quaternion.Euler(pitch, 0f, roll), dt * 5f);
            }

            AnimateWake(dt);
        }

        /// <summary>A meno di 70 m dal limite della mappa con la prua verso fuori? 'casa' = gradi da girare per rientrare.</summary>
        bool VersoFuori(SalentoWorld world, out float casa)
        {
            const float Margine = 70f;
            Vector3 p = m_rb.position, dentro = Vector3.zero, prua = m_rb.rotation * Vector3.forward;
            var b = world.PlayableBounds;
            float dx = p.x - b.center.x, dz = p.z - b.center.z;
            if (Mathf.Abs(dx) > b.extents.x - Margine) dentro.x = -Mathf.Sign(dx);
            if (Mathf.Abs(dz) > b.extents.z - Margine) dentro.z = -Mathf.Sign(dz);
            if (Confine.Oltre(p) > -Margine) dentro += Confine.VersoDentro(p);
            casa = dentro == Vector3.zero ? 0f : Vector3.SignedAngle(new Vector3(prua.x, 0f, prua.z), dentro, Vector3.up);
            return Mathf.Abs(casa) > (Rientra ? 30f : 75f);      // una volta cominciata, la virata si finisce
        }

        /// <summary>Molo, scogli o un'altra barca lungo dir entro dist (la parte sotto il pelo dell'acqua è esclusa).</summary>
        bool Blocked(Vector3 dir, float dist)
        {
            if (m_col == null || Mathf.Abs(Speed) < 0.05f) return false;
            Vector3 half = new Vector3(m_col.size.x * 0.5f, 0.3f, m_col.size.z * 0.5f);
            Vector3 c = m_rb.position + m_rb.rotation * new Vector3(0f, 0.45f, 0f);
            int n = Physics.BoxCastNonAlloc(c, half, dir, s_hits, m_rb.rotation, dist, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var h = s_hits[i];
                if (h.collider == m_col || h.distance <= 0f) continue;   // se stessa o già a contatto all'inizio
                if (Driver != null && h.collider.transform.IsChildOf(Driver.transform)) continue;
                return true;
            }
            return false;
        }

        void AnimateWake(float dt)
        {
            float absS = Mathf.Abs(Speed);
            bool moving = absS > 1.5f;
            float sternZ = Kind == "motoscafo" ? -2.7f : -2.35f;
            for (int i = 0; i < m_wake.Length; i++)
            {
                var w = m_wake[i];
                if (w == null) continue;
                if (!moving) { w.localScale = Vector3.zero; continue; }
                m_wakePhase[i] = (m_wakePhase[i] + dt * (0.8f + absS * 0.08f)) % 1f;
                float u = m_wakePhase[i];
                float side = ((i & 1) == 0 ? -1f : 1f) * (0.25f + u * 0.9f);
                // in retromarcia la spuma esce dalla prua
                float z = sternZ - u * (2.5f + absS * 0.25f);
                w.localPosition = new Vector3(side, 0.04f, Speed >= 0f ? z : -z);
                float sc = Mathf.Lerp(0.35f, 0.95f, u) * (1f - u);
                w.localScale = new Vector3(sc * 1.4f, sc * 0.25f, sc * 1.8f);
            }
        }
    }

    /// <summary>
    /// Ormeggia barche salentine pronte all'uso nei porti reali del Salento (Gallipoli, Otranto,
    /// Castro Marina, Grotta Zinzulusa, Santa Maria di Leuca, Porto Cesareo).
    /// </summary>
    public class BoatManager : MonoBehaviour
    {
        static readonly (string poi, string[] kinds)[] Ports =
        {
            ("gallipoli_porto",       new[] { "gozzo", "motoscafo" }),
            ("otranto_porto",         new[] { "gozzo", "motoscafo" }),
            ("castro_porto",          new[] { "gozzo", "motoscafo" }),
            ("castro_grotta",         new[] { "gozzo" }),
            ("leuca_porto",           new[] { "gozzo", "motoscafo" }),
            ("portocesareo_spiaggia", new[] { "gozzo" }),
        };

        bool m_spawned;

        void Update()
        {
            if (m_spawned) return;
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
            m_spawned = true;

            int count = 0;
            // nei paesi coi porti veri il posto barca è scritto nei dati (Tools/porti.py): libero e con l'uscita in mare aperto
            var fatti = new HashSet<string>();
            foreach (var t in world.Data.towns)
            {
                if (!world.TryGetOsmTown(t.id, out var osm) || osm.guidabili == null || osm.guidabili.Count == 0) continue;
                fatti.Add(t.id);
                Vector3 c = world.GetTownCenter(t.id);
                foreach (var g in osm.guidabili)
                {
                    Boat.Create(g.kind, new Vector3(c.x + g.x, Boat.WaterY, c.z + g.y), Quaternion.Euler(0f, g.heading, 0f));
                    count++;
                }
            }
            for (int i = 0; i < Ports.Length; i++)
            {
                if (!world.TryGetPoi(Ports[i].poi, out Vector3 poiPos, out Quaternion poiRot)) continue;
                var poi = world.Data.pois.Find(x => x.id == Ports[i].poi);
                if (poi != null && !string.IsNullOrEmpty(poi.town) && fatti.Contains(poi.town)) continue;
                Vector3 seaDir = FindSeaDirection(world, poiPos, poiRot * Vector3.forward);
                Vector3 right = Vector3.Cross(Vector3.up, seaDir);

                var kinds = Ports[i].kinds;
                for (int k = 0; k < kinds.Length; k++)
                {
                    Vector3 waterSpot = FindWaterSpot(world, poiPos + right * ((k - (kinds.Length - 1) * 0.5f) * 6f), seaDir);
                    Boat.Create(kinds[k], waterSpot, Quaternion.LookRotation(seaDir));
                    count++;
                }
            }
            Debug.Log($"[Salento] Ormeggiate {count} barche nei porti del Salento");
        }

        static Vector3 FindSeaDirection(SalentoWorld world, Vector3 origin, Vector3 hint)
        {
            hint.y = 0f;
            if (hint.sqrMagnitude > 0.01f && !world.IsOnLand(origin + hint.normalized * 25f))
                return hint.normalized;
            for (int a = 0; a < 16; a++)
            {
                Vector3 d = Quaternion.Euler(0f, a * 22.5f, 0f) * Vector3.forward;
                if (!world.IsOnLand(origin + d * 25f)) return d;
            }
            return Vector3.forward;
        }

        static Vector3 FindWaterSpot(SalentoWorld world, Vector3 origin, Vector3 seaDir)
        {
            for (float dist = 8f; dist <= 60f; dist += 3f)    // il porto è 4 m dentro la riva
            {
                Vector3 p = origin + seaDir * dist;
                if (!world.IsOnLand(p) && !world.IsOnLand(p + seaDir * 3f) && !World.Spiagge.Secca(p.x, p.z))
                    return new Vector3(p.x, Boat.WaterY, p.z);
            }
            return new Vector3(origin.x + seaDir.x * 16f, Boat.WaterY, origin.z + seaDir.z * 16f);
        }
    }
}
