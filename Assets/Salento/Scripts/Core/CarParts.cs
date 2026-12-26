using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Parti mobili e rompibili dei veicoli esportati da Modelli/veicoli.py:
    ///   - Porta0..3: sportelli con il perno sulla cerniera (0 guidatore, 1 passeggero, 2 e 3 dietro);
    ///   - Vetro_Parabrezza, Vetro_Lunotto, Vetro_Lato0/1, Vetro_Porta0..3: lastre che si crepano e si rompono;
    ///   - Faro0/1: fari a scomparsa con il perno sul bordo dietro, si alzano quando si accendono le luci;
    ///   - ParaurtiAnt/Post e FariAnt/Post: si storcono e si spengono con le botte.
    /// Uno sportello con dentro un punto vuoto "Verso_Su*" si apre ruotando in alto e in avanti invece che di lato;
    /// con "Verso_Dietro*" si apre controvento (cerniere dietro, come i camion degli anni '50).
    /// I mezzi senza questi pezzi (furgoni, camion, moto) non creano nulla: Car tiene il riferimento a null.
    /// </summary>
    public sealed class CarParts
    {
        const float OpenAngle = 64f;
        const float LampAngle = 38f;   // la cassetta dei fari è modellata per questi gradi (FARO_ALZATO negli script Blender)

        sealed class Door
        {
            public Transform t;
            public Quaternion rest;
            public Vector3 axis;      // asse della cerniera (verticale, o trasversale se si apre in su) visto dallo sportello
            public float sign;        // +1 sportelli di sinistra, -1 di destra
            public float angle, target, ajar, closeAt = -1f;
            public bool front, left, gone;
        }

        sealed class Lamp
        {
            public Transform t;
            public Quaternion rest;
            public Vector3 axis;      // asse trasversale dell'auto visto dal faro
            public float angle, target;
        }

        sealed class Pane
        {
            public MeshRenderer r;
            public Material[] whole, serie;   // com'è da intero, e com'era prima di scurirlo
            public bool big;          // parabrezza e lunotto: prima si crepano
            public int state;         // 0 intero, 1 crepato, 2 rotto
        }

        sealed class Bumper
        {
            public Transform t;
            public Vector3 restPos, center;   // center: centro del pezzo nello spazio dell'auto
            public Quaternion restRot;
            public MeshRenderer lights;
            public Material[] lightsWhole;
            public int state;                 // 0 a posto, 1 storto, 2 penzolante
            public float side;
        }

        readonly Car m_car;
        readonly List<Door> m_doors = new List<Door>(4);
        readonly List<Lamp> m_lamps = new List<Lamp>(2);
        readonly List<Pane> m_panes = new List<Pane>(8);
        readonly List<(MeshRenderer r, Material[] serie)> m_fari = new List<(MeshRenderer, Material[])>(3);   // davanti: si possono colorare
        Bumper m_front, m_rear;
        int m_moving;
        bool m_lightsOn;

        static Material s_cracked, s_deadLight, s_shard;

        /// <summary>C'è uno sportello che si sta muovendo o che aspetta di richiudersi.</summary>
        public bool Busy => m_moving > 0;
        public bool HasDoors => m_doors.Count > 0;
        public bool FrontLightsBroken => m_front != null && m_front.state > 0;

        CarParts(Car car) { m_car = car; }

        public static CarParts For(Car car, Transform visual)
        {
            if (car == null || visual == null) return null;
            var p = new CarParts(car);
            MeshRenderer lightsFront = null, lightsRear = null;
            foreach (var t in visual.GetComponentsInChildren<Transform>(true))
            {
                string n = t.name;
                if (n.Length == 6 && n.StartsWith("Porta") && char.IsDigit(n[5])) p.AddDoor(t);
                else if (n == "Faro0" || n == "Faro1") p.AddLamp(t);
                else if (n.StartsWith("Vetro_"))
                {
                    var r = t.GetComponent<MeshRenderer>();
                    if (r != null)
                        p.m_panes.Add(new Pane { r = r, whole = r.sharedMaterials, serie = r.sharedMaterials, big = n == "Vetro_Parabrezza" || n == "Vetro_Lunotto" });
                }
                else if (n == "ParaurtiAnt") p.m_front = p.MakeBumper(t);
                else if (n == "ParaurtiPost") p.m_rear = p.MakeBumper(t);
                else if (n == "FariAnt") lightsFront = t.GetComponent<MeshRenderer>();
                else if (n == "FariPost") lightsRear = t.GetComponent<MeshRenderer>();
            }
            if (p.m_doors.Count == 0 && p.m_panes.Count == 0) return null;   // modello senza parti mobili
            if (lightsFront != null) p.m_fari.Add((lightsFront, lightsFront.sharedMaterials));
            foreach (var l in p.m_lamps)
                foreach (var r in l.t.GetComponentsInChildren<MeshRenderer>(true))
                    if (r != lightsFront) p.m_fari.Add((r, r.sharedMaterials));
            if (p.m_front != null && lightsFront != null) { p.m_front.lights = lightsFront; p.m_front.lightsWhole = lightsFront.sharedMaterials; }
            if (p.m_rear != null && lightsRear != null) { p.m_rear.lights = lightsRear; p.m_rear.lightsWhole = lightsRear.sharedMaterials; }
            return p;
        }

        void AddLamp(Transform t)
        {
            m_lamps.Add(new Lamp
            {
                t = t,
                rest = t.localRotation,
                axis = Quaternion.Inverse(t.rotation) * m_car.transform.right,
            });
        }

        void AddDoor(Transform t)
        {
            Vector3 local = m_car.transform.InverseTransformPoint(t.position);
            bool up = false, dietro = false;
            foreach (Transform c in t)
            {
                up |= c.name.StartsWith("Verso_Su");
                dietro |= c.name.StartsWith("Verso_Dietro");   // controvento: perno sul bordo posteriore, gira al contrario
            }
            // verso l'alto: attorno all'asse trasversale, appena girato perché salendo si scosti dal tetto
            Vector3 hinge = up ? m_car.transform.right + m_car.transform.forward * (local.x < 0f ? 0.176f : -0.176f) : m_car.transform.up;
            m_doors.Add(new Door
            {
                t = t,
                rest = t.localRotation,
                axis = Quaternion.Inverse(t.rotation) * hinge.normalized,
                left = local.x < 0f,
                sign = up || (local.x < 0f) != dietro ? 1f : -1f,
                front = t.name[5] < '2',
            });
        }

        Bumper MakeBumper(Transform t)
        {
            var r = t.GetComponent<MeshRenderer>();
            Vector3 c = r != null ? r.bounds.center : t.position;
            return new Bumper { t = t, restPos = t.localPosition, restRot = t.localRotation, center = m_car.transform.InverseTransformPoint(c) };
        }

        // ------------------------------------------------------------------ sportelli

        /// <summary>Lo sportello e la sua posizione da chiuso, per attaccarci qualcosa. Falso se non c'è o è volato via.</summary>
        public bool Sportello(string nome, out Transform t, out Quaternion chiuso)
        {
            foreach (var d in m_doors)
                if (!d.gone && d.t != null && d.t.name == nome)
                {
                    t = d.t;
                    chiuso = d.rest;
                    return true;
                }
            t = null;
            chiuso = Quaternion.identity;
            return false;
        }

        Door FindDoor(bool left, bool front)
        {
            Door fallback = null;
            for (int i = 0; i < m_doors.Count; i++)
            {
                var d = m_doors[i];
                if (d.gone) continue;
                if (d.left == left && d.front == front) return d;
                if (d.left == left && fallback == null) fallback = d;
            }
            return fallback;
        }

        /// <summary>Apre lo sportello del guidatore (o del passeggero) e lo richiude da solo dopo "hold" secondi.</summary>
        public void Swing(bool driverSide, float hold)
        {
            bool driverLeft = m_car.Seat.x <= 0.01f;
            var d = FindDoor(driverSide ? driverLeft : !driverLeft, true);
            if (d == null) return;
            m_moving = Mathf.Max(1, m_moving);
            d.target = OpenAngle;
            d.closeAt = Time.time + Mathf.Max(0.15f, hold);
        }

        /// <summary>Luci accese o spente: i fari a scomparsa si alzano o rientrano.</summary>
        public void SetLights(bool on)
        {
            m_lightsOn = on;
            RaiseLamps(on);
        }

        void RaiseLamps(bool up)
        {
            if (m_lamps.Count == 0) return;
            for (int i = 0; i < m_lamps.Count; i++) m_lamps[i].target = up ? LampAngle : 0f;
            m_moving = Mathf.Max(1, m_moving);
        }

        /// <summary>Apre o chiude tutti gli sportelli, e con loro i fari a scomparsa (vetrina dell'officina).</summary>
        public void SetAllDoors(bool open)
        {
            for (int i = 0; i < m_doors.Count; i++)
            {
                var d = m_doors[i];
                if (d.gone) continue;
                d.closeAt = -1f;
                d.target = open ? OpenAngle : d.ajar;
            }
            RaiseLamps(open || m_lightsOn);
            m_moving = Mathf.Max(1, m_moving);   // Tick rifà il conto giusto
        }

        /// <summary>Da chiamare ogni frame solo quando Busy è vero.</summary>
        public void Tick(float dt)
        {
            int moving = 0;
            for (int i = 0; i < m_doors.Count; i++)
            {
                var d = m_doors[i];
                if (d.gone || d.t == null) continue;
                if (d.closeAt >= 0f && Time.time >= d.closeAt)
                {
                    d.closeAt = -1f;
                    d.target = d.ajar;
                }
                if (!Mathf.Approximately(d.angle, d.target))
                {
                    bool closing = d.target < d.angle;
                    d.angle = Mathf.MoveTowards(d.angle, d.target, dt * (closing ? 300f : 240f));
                    d.t.localRotation = d.rest * Quaternion.AngleAxis(d.angle * d.sign, d.axis);
                    if (closing && Mathf.Approximately(d.angle, d.target) && d.ajar < 1f)
                        SalentoAudio.PlayDoor(d.t.position);
                }
                if (d.closeAt >= 0f || !Mathf.Approximately(d.angle, d.target)) moving++;
            }
            for (int i = 0; i < m_lamps.Count; i++)
            {
                var l = m_lamps[i];
                if (l.t == null || Mathf.Approximately(l.angle, l.target)) continue;
                l.angle = Mathf.MoveTowards(l.angle, l.target, dt * 55f);          // circa 0,7 secondi, come il motorino vero
                l.t.localRotation = l.rest * Quaternion.AngleAxis(-l.angle, l.axis);
                if (!Mathf.Approximately(l.angle, l.target)) moving++;
            }
            m_moving = moving;
        }

        void SetAjar(Door d, float angle)
        {
            if (d == null || d.gone) return;
            d.ajar = Mathf.Max(d.ajar, angle);
            if (d.closeAt < 0f && d.target < d.ajar) d.target = d.ajar;
            m_moving = Mathf.Max(1, m_moving);
        }

        // ------------------------------------------------------------------ vetri

        /// <summary>Rompe (o crepa) il vetro più vicino al punto colpito, se sta entro "radius" metri. True se ha colpito un vetro.</summary>
        public bool BreakGlassAt(Vector3 worldPoint, float radius, bool shatter = false)
        {
            Pane best = null;
            float bestD = radius * radius;
            for (int i = 0; i < m_panes.Count; i++)
            {
                var p = m_panes[i];
                if (p.state >= 2 || p.r == null || !p.r.gameObject.activeInHierarchy) continue;
                float d = p.r.bounds.SqrDistance(worldPoint);
                if (d < bestD) { bestD = d; best = p; }
            }
            if (best == null) return false;
            Hit(best, shatter, true);
            return true;
        }

        public bool HaVetri => m_panes.Count > 0;

        /// <summary>Pellicola sui vetri: r, g, b, metallo, lucido. Null = di serie. Quelli già crepati o rotti la prendono con la riparazione.</summary>
        public void TingiVetri(float[] v)
        {
            foreach (var p in m_panes)
            {
                p.whole = v == null ? p.serie : Tinti(p.serie, v, false);
                if (p.state == 0 && p.r != null) p.r.sharedMaterials = p.whole;
            }
        }

        /// <summary>Lampade davanti di un altro colore: r, g, b, forza. Null = di serie.</summary>
        public void TingiFari(float[] c)
        {
            foreach (var (r, serie) in m_fari)
            {
                if (r == null) continue;
                var nuovi = c == null ? serie : Tinti(serie, c, true);
                bool paraurti = m_front != null && m_front.lights == r;
                if (paraurti) m_front.lightsWhole = nuovi;
                if (!paraurti || m_front.state == 0) r.sharedMaterials = nuovi;
            }
        }

        static readonly Dictionary<(Material, float[]), Material> s_tinti = new Dictionary<(Material, float[]), Material>();

        /// <summary>Gli stessi materiali col colore cambiato: uno solo per colore, condiviso fra tutte le auto che ce l'hanno.</summary>
        static Material[] Tinti(Material[] serie, float[] c, bool fari)
        {
            var mats = (Material[])serie.Clone();
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m == null || (fari && (!m.name.StartsWith("fanale") || m.name.StartsWith("fanale_rosso")))) continue;
                if (!s_tinti.TryGetValue((m, c), out var t) || t == null)
                {
                    t = new Material(m);
                    var col = new Color(c[0], c[1], c[2]);
                    if (fari)
                    {
                        if (t.HasProperty("_Color")) t.color = m.color * col;      // il disegno del faro resta
                        t.EnableKeyword("_EMISSION");
                        if (t.HasProperty("_EmissionColor")) t.SetColor("_EmissionColor", col * 0.42f);
                    }
                    else
                    {
                        col.a = t.HasProperty("_Color") ? m.color.a : 1f;
                        if (t.HasProperty("_Color")) t.color = col;
                        if (t.HasProperty("_Metallic")) t.SetFloat("_Metallic", c[3]);
                        if (t.HasProperty("_Glossiness")) t.SetFloat("_Glossiness", c[4]);
                    }
                    s_tinti[(m, c)] = t;
                }
                mats[i] = t;
            }
            return mats;
        }

        void Hit(Pane p, bool shatter, bool effects)
        {
            if (p.state >= 2 || p.r == null) return;
            Vector3 c = p.r.bounds.center;
            if (p.big && p.state == 0 && !shatter)
            {
                p.state = 1;
                if (s_cracked == null) s_cracked = Looks.Material("vetro_crepato", new Color(0.62f, 0.70f, 0.74f));
                var mats = new Material[p.whole.Length];
                for (int i = 0; i < mats.Length; i++) mats[i] = s_cracked;
                p.r.sharedMaterials = mats;
                if (effects) SalentoAudio.PlayGlass(c, 0.45f);
                return;
            }
            p.state = 2;
            p.r.enabled = false;
            if (!effects) return;
            SalentoAudio.PlayGlass(c, 0.8f);
            Vector3 outward = c - m_car.transform.position;
            outward.y = 0f;
            Vector3 vel = (m_car.RigidBody != null ? m_car.RigidBody.linearVelocity : Vector3.zero) + outward.normalized * 1.6f;
            GlassShards.Spawn(c, p.r.bounds.extents, vel);
        }

        // ------------------------------------------------------------------ urti

        /// <summary>Urto in un punto (spazio mondo) con una certa violenza (m/s): vetri, fari, paraurti e sportelli ne risentono.</summary>
        public void Crash(Vector3 worldPoint, float hit)
        {
            if (hit < 8.5f) return;
            BreakGlassAt(worldPoint, 1.25f);
            if (hit > 14f) BreakGlassAt(worldPoint, 2.0f);

            Vector3 lp = m_car.transform.InverseTransformPoint(worldPoint);
            Vector3 size = m_car.BodySize;
            if (lp.z > size.z * 0.30f) Bend(m_front, lp.x, hit);
            else if (lp.z < -size.z * 0.30f) Bend(m_rear, lp.x, hit);
            else if (hit > 10.5f && Mathf.Abs(lp.x) > size.x * 0.30f)
            {
                var d = FindDoor(lp.x < 0f, lp.z > -0.2f);
                SetAjar(d, Random.Range(5f, 11f));     // sportello ammaccato: non chiude più bene
            }
        }

        void Bend(Bumper b, float sideX, float hit)
        {
            if (b == null || b.t == null || hit < 10f) return;
            int next = Mathf.Min(2, b.state + (hit > 16f ? 2 : 1));
            if (next == b.state) return;
            if (b.state == 0) b.side = sideX >= 0f ? 1f : -1f;
            b.state = next;
            Pose(b);
            if (b.lights != null && b.lightsWhole != null)
            {
                if (s_deadLight == null) s_deadLight = Looks.Material("fanale_rotto", new Color(0.16f, 0.15f, 0.14f));
                var mats = b.lights.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    if (mats[i] == null || !mats[i].name.StartsWith("fanal")) continue;
                    mats[i] = s_deadLight;
                    b.lights.SetPropertyBlock(null, i);
                }
                b.lights.sharedMaterials = mats;
            }
        }

        void Pose(Bumper b)
        {
            b.t.localPosition = b.restPos;
            b.t.localRotation = b.restRot;
            if (b.state == 0) return;
            var car = m_car.transform;
            float roll = (b.state == 1 ? 5f : 13f) * b.side;
            float drop = b.state == 1 ? 0.025f : 0.07f;
            b.t.RotateAround(car.TransformPoint(b.center), car.forward, roll);
            b.t.position -= car.up * drop;
        }

        /// <summary>Relitto: via tutti i vetri, sportelli sgangherati.</summary>
        public void WreckAll()
        {
            for (int i = 0; i < m_panes.Count; i++) Hit(m_panes[i], true, i < 2);
            for (int i = 0; i < m_doors.Count; i++) SetAjar(m_doors[i], Random.Range(8f, 48f));
            if (m_front != null && m_front.state < 2) { m_front.state = 2; m_front.side = Random.value < 0.5f ? -1f : 1f; Pose(m_front); }
        }

        /// <summary>Esplosione: uno o due sportelli volano via.</summary>
        public void BlowOff()
        {
            int flown = 0;
            for (int i = 0; i < m_doors.Count && flown < 2; i++)
            {
                var d = m_doors[i];
                if (d.gone || d.t == null || Random.value < 0.35f) continue;
                d.gone = true;
                flown++;
                var t = d.t;
                t.SetParent(null, true);
                var mf = t.GetComponent<MeshFilter>();
                var box = t.gameObject.AddComponent<BoxCollider>();
                if (mf != null && mf.sharedMesh != null) { box.center = mf.sharedMesh.bounds.center; box.size = mf.sharedMesh.bounds.size; }
                var rb = t.gameObject.AddComponent<Rigidbody>();
                rb.mass = 22f;
                Vector3 push = (t.position - m_car.transform.position).normalized * 5f + Vector3.up * 6.5f;
                rb.linearVelocity = (m_car.RigidBody != null ? m_car.RigidBody.linearVelocity : Vector3.zero) + push;
                rb.angularVelocity = Random.insideUnitSphere * 7f;
                Object.Destroy(t.gameObject, 25f);
            }
        }

        /// <summary>Officina: vetri nuovi, fari e paraurti a posto, sportelli che richiudono.</summary>
        public void Restore()
        {
            for (int i = 0; i < m_panes.Count; i++)
            {
                var p = m_panes[i];
                if (p.r == null) continue;
                p.state = 0;
                p.r.enabled = true;
                p.r.sharedMaterials = p.whole;
            }
            for (int i = 0; i < m_doors.Count; i++) m_doors[i].ajar = 0f;
            SetAllDoors(false);
            Fix(m_front);
            Fix(m_rear);
        }

        void Fix(Bumper b)
        {
            if (b == null || b.t == null) return;
            b.state = 0;
            Pose(b);
            if (b.lights != null && b.lightsWhole != null) b.lights.sharedMaterials = b.lightsWhole;
        }
    }

    /// <summary>Schegge di vetro: una manciata di lastrine che cadono e spariscono in un secondo.</summary>
    public sealed class GlassShards : MonoBehaviour
    {
        const int Count = 9;
        readonly Transform[] m_bits = new Transform[Count];
        readonly Vector3[] m_vel = new Vector3[Count];
        readonly Vector3[] m_spin = new Vector3[Count];
        float m_age;
        static Material s_mat;

        public static void Spawn(Vector3 center, Vector3 extents, Vector3 velocity)
        {
            if (!Application.isPlaying) return;
            if (s_mat == null) s_mat = Looks.Material("vetro_scheggia", new Color(0.72f, 0.82f, 0.86f));
            var go = new GameObject("Schegge");
            go.transform.position = center;
            var s = go.AddComponent<GlassShards>();
            for (int i = 0; i < Count; i++)
            {
                var bit = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(bit.GetComponent<Collider>());
                bit.transform.SetParent(go.transform, false);
                bit.transform.localPosition = new Vector3(Random.Range(-extents.x, extents.x), Random.Range(-extents.y, extents.y), Random.Range(-extents.z, extents.z));
                bit.transform.localScale = new Vector3(Random.Range(0.04f, 0.10f), Random.Range(0.04f, 0.10f), 0.006f);
                bit.transform.localRotation = Random.rotation;
                bit.GetComponent<MeshRenderer>().sharedMaterial = s_mat;
                s.m_bits[i] = bit.transform;
                s.m_vel[i] = velocity + Random.insideUnitSphere * 1.8f;
                s.m_spin[i] = Random.insideUnitSphere * 540f;
            }
            Destroy(go, 1.1f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            m_age += dt;
            for (int i = 0; i < Count; i++)
            {
                var b = m_bits[i];
                if (b == null) continue;
                m_vel[i] += Vector3.down * (9.81f * dt);
                b.position += m_vel[i] * dt;
                b.Rotate(m_spin[i] * dt, Space.Self);
                if (m_age > 0.75f) b.localScale *= Mathf.Max(0f, 1f - dt * 4f);
            }
        }
    }
}
