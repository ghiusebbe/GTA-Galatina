using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Il jet della base (Maccarruni M-33), da rubare e pilotare. Volo "da gioco": si guida come un'auto con in più la cloche,
    /// si raddrizza da solo quando si lasciano i comandi, il carrello esce ed entra da sé.
    /// Il modello è aer_jet (Tools/modelli/aeroporto.py), col carrello a parte; le collisioni sono le sue scatole.
    /// </summary>
    public class Aereo : MonoBehaviour
    {
        public static readonly List<Aereo> All = new List<Aereo>();

        public string DisplayName => "Maccarruni M-33";
        public Ped Driver;
        public Cannone Cannone { get; private set; }
        /// <summary>Il pilota sta seduto come sulle moto: la seduta è 49 cm sopra i piedi e 33 cm dietro (vedi veicoli.json).</summary>
        public static readonly Vector3 Seat = new Vector3(0f, 1.46f, 2.0f);
        /// <summary>Metri al secondo lungo il muso (negativa quando arretra a terra).</summary>
        public float Speed { get; private set; }
        public Vector3 Velocita { get; private set; }
        public bool ATerra { get; private set; } = true;
        /// <summary>Metri fra le ruote e quello che c'è sotto.</summary>
        public float Altezza { get; private set; }
        public float Health { get; private set; } = 100f;
        public bool IsWrecked { get; private set; }
        /// <summary>Potenza del motore, da 0 a 1 (per il suono).</summary>
        public float Motore { get; private set; }
        /// <summary>Oltre il bordo della mappa: l'aereo torna indietro da solo.</summary>
        public bool Rientra { get; private set; }

        // comandi, da -1 a 1
        [System.NonSerialized] public float gas;      // + spinta, - freno (a terra) e aerofreno
        [System.NonSerialized] public float cabra;    // + muso in su
        [System.NonSerialized] public float vira;     // + destra: a terra gira il ruotino, in volo inclina e torna dritto da solo
        [System.NonSerialized] public float rolla;    // + destra: rollio libero, per le acrobazie

        public const float VDecollo = 60f;            // m/s: 216 km/h
        const float VStallo = 48f, VMax = 125f, Spinta = 11f, Attrito = Spinta / (VMax * VMax);
        const float Crociera = 0.5f;                  // senza toccare il gas in volo tiene circa 88 m/s
        const float Soffitto = 420f;                  // sopra il terreno: più su la foschia nasconde la mappa
        const float Botto = 14f;                      // m/s contro un ostacolo: oltre, esplode

        Rigidbody m_rb;
        Transform m_modello, m_carrello;
        readonly List<BoxCollider> m_scatole = new List<BoxCollider>();
        Vector3 m_pos;
        Quaternion m_rot;
        float m_caduta;                               // velocità verso il basso quando le ali non reggono
        float m_cabra, m_vira, m_rolla;               // comandi ammorbiditi
        float m_fuori = 1f, m_fumo, m_fiamme, m_ultimoUrto = -10f, m_scoppiaA = -1f;
        Ped m_colpevole;
        static readonly RaycastHit[] s_hits = new RaycastHit[24];

        public static Aereo Create(Vector3 pos, Quaternion rot)
        {
            var world = SalentoWorld.Instance;
            if (world == null) return null;
            var lib = OsmTownBuilder.Lib(world.Materials);
            var go = new GameObject("Jet M-33");
            go.transform.SetPositionAndRotation(pos, rot);
            var modello = lib.CreaOggetto("aer_jet", go.transform);
            if (modello == null) { SalentoWorld.SafeDestroy(go); return null; }
            var a = go.AddComponent<Aereo>();
            a.m_modello = modello.Value.oggetto;
            a.m_carrello = lib.CreaOggetto("aer_jet_carrello", go.transform)?.oggetto;
            var b = lib.Scatole("aer_jet");
            for (int i = 0; b != null && i + 5 < b.Count; i += 6)
            {
                var c = go.AddComponent<BoxCollider>();
                c.center = new Vector3(b[i], b[i + 1], b[i + 2]);
                c.size = new Vector3(b[i + 3], b[i + 4], b[i + 5]);
                a.m_scatole.Add(c);
            }
            var rb = a.m_rb = go.AddComponent<Rigidbody>();
            rb.mass = 5000f;
            rb.isKinematic = true;                    // lo muove FixedUpdate; torna un corpo vero solo da relitto
            rb.interpolation = RigidbodyInterpolation.Interpolate;
            a.m_pos = pos;
            a.m_rot = rot;
            a.Cannone = go.AddComponent<Cannone>();
            return a;
        }

        void Awake() => All.Add(this);
        void OnDestroy() => All.Remove(this);

        void Update()
        {
            if (IsWrecked) return;
            if (m_scoppiaA > 0f && Time.time >= m_scoppiaA) { Esplodi(); return; }
            // carrello: esce ed entra in mezzo secondo
            if (m_carrello != null)
            {
                float v = Speed, k = CarrelloGiu(v) ? 1f : 0f;
                if (k != m_fuori)
                {
                    m_fuori = Mathf.MoveTowards(m_fuori, k, Time.deltaTime * 2f);
                    m_carrello.gameObject.SetActive(m_fuori > 0.01f);
                    // rientra verso la pancia (1,3 m da terra), non verso le ruote
                    m_carrello.localScale = new Vector3(1f, Mathf.Max(0.01f, m_fuori), 1f);
                    m_carrello.localPosition = new Vector3(0f, 1.3f * (1f - m_fuori), 0f);
                }
            }
            if (Health < 55f)
            {
                Vector3 coda = transform.TransformPoint(0f, 1.8f, -3.5f);
                if (Health < 25f) Effetti.Fiamme(coda, Velocita * 0.5f, 0.7f, 0.5f, ref m_fiamme);
                Effetti.FumoNero(coda, Velocita * 0.5f, 1f - Health / 55f, ref m_fumo);
            }
        }

        bool CarrelloGiu(float v) => ATerra || (Altezza < 60f && (v < 88f || (v < 112f && Velocita.y < -2f && Altezza < 30f)));

        void FixedUpdate()
        {
            if (IsWrecked) return;
            bool guidato = Driver != null && !Driver.IsDead;
            if (!guidato && ATerra && Mathf.Abs(Speed) < 0.05f) { Speed = 0f; Velocita = Vector3.zero; Motore = 0f; return; }   // parcheggiato
            float dt = Time.fixedDeltaTime;
            var world = SalentoWorld.Instance;

            float su = guidato ? gas : 0f, sterzo = guidato ? vira : 0f, rol = guidato ? rolla : 0f;
            Rientra = !ATerra && world != null && FuoriRotta(world, out float verso) && Forza(verso, ref sterzo, ref rol);
            m_cabra = Mathf.MoveTowards(m_cabra, guidato ? cabra : 0f, 3.5f * dt);
            m_vira = Mathf.MoveTowards(m_vira, sterzo, 3.5f * dt);
            m_rolla = Mathf.MoveTowards(m_rolla, rol, 5f * dt);

            // ---- velocità lungo il muso
            Motore = Mathf.MoveTowards(Motore, su > 0.05f ? su : ATerra || su < -0.05f || !guidato ? 0f : Crociera, 0.7f * dt);
            float v = Speed;
            Vector3 fwd = m_rot * Vector3.forward;
            v += (Spinta * Motore - Attrito * v * Mathf.Abs(v) - Physics.gravity.magnitude * (ATerra ? 0f : fwd.y)) * dt;
            if (su < -0.05f)
            {
                if (!ATerra) v = Mathf.Max(v + 8f * su * dt, 0f);
                else if (v > 0.3f) v = Mathf.MoveTowards(v, 0f, 13f * -su * dt);
                else v = Mathf.MoveTowards(v, -2.5f, 1.5f * dt);       // a marcia indietro, per togliersi da davanti a un muro
            }
            else if (ATerra && Motore < 0.05f) v = Mathf.MoveTowards(v, 0f, (guidato ? 1.2f : 5f) * dt);

            Vector3 vel = ATerra ? Rulla(ref v, dt) : Vola(ref v, dt, world);
            Speed = v;

            // ---- ostacoli lungo il passo, poi il terreno
            Vector3 passo = vel * dt;
            if (Urta(vel, passo, out bool fermo)) return;
            if (fermo) vel = Vector3.zero; else m_pos += passo;
            if (!Terreno(ref vel)) return;
            Velocita = vel;
            m_rb.MovePosition(m_pos);
            m_rb.MoveRotation(m_rot);
        }

        /// <summary>A terra: gira col ruotino, e oltre la velocità di decollo il muso si alza tirando la cloche.</summary>
        Vector3 Rulla(ref float v, float dt)
        {
            Vector3 e = m_rot.eulerAngles;
            float muso = -Mathf.DeltaAngle(0f, e.x);
            float giro = m_vira * Mathf.Lerp(46f, 6f, Mathf.Abs(v) / VDecollo) * Mathf.Clamp(v / 3f, -1f, 1f);
            bool tira = m_cabra > 0.1f && v > VDecollo * 0.85f;
            muso = Mathf.MoveTowards(muso, tira ? 11f : 0f, 13f * dt);
            m_rot = Quaternion.Euler(-muso, e.y + giro * dt, Mathf.MoveTowardsAngle(e.z, 0f, 40f * dt));
            if (v > VDecollo && muso > 5f) { ATerra = false; m_caduta = 0f; return m_rot * Vector3.forward * v; }
            Vector3 piano = m_rot * Vector3.forward; piano.y = 0f;
            return piano.normalized * v;
        }

        Vector3 Vola(ref float v, float dt, SalentoWorld world)
        {
            float presa = Mathf.Clamp01(v / VDecollo);                  // piano, i comandi rispondono poco
            Vector3 fwd = m_rot * Vector3.forward, destra = m_rot * Vector3.right, alto = m_rot * Vector3.up;

            // rollio: libero con le frecce; con A/D si inclina fino a 60° e poi si raddrizza
            float inclinato = Mathf.Atan2(-destra.y, alto.y) * Mathf.Rad2Deg;     // + = ala destra giù
            float dr = Mathf.Abs(m_rolla) > 0.05f ? m_rolla * 150f
                : Mathf.Clamp(Mathf.DeltaAngle(inclinato, m_vira * 60f) * 3f, -110f, 110f)
                  * Mathf.Clamp01((1f - fwd.y * fwd.y) * 4f);             // muso in verticale: "ali dritte" non vuol dire niente
            // cloche tirata oltre la verticale: si finisce il giro della morte, a raddrizzarsi si pensa dopo
            if (Mathf.Abs(m_rolla) <= 0.05f && Mathf.Abs(m_cabra) > 0.3f && Mathf.Abs(m_vira) < 0.05f && Mathf.Abs(inclinato) > 80f) dr = 0f;
            m_rot = Quaternion.AngleAxis(-dr * presa * dt, fwd) * m_rot;
            // beccheggio; sotto i 180 m il muso si ferma a 40° in su: chi tiene tirato dopo il decollo sale, non si ribalta sulla pista
            float tiro = m_cabra * 44f * presa;
            if (tiro > 0f && alto.y > 0f && Altezza < 180f) tiro *= Mathf.Clamp01((40f - Mathf.Asin(Mathf.Clamp(fwd.y, -1f, 1f)) * Mathf.Rad2Deg) / 10f);
            m_rot = Quaternion.AngleAxis(-tiro * dt, destra) * m_rot;
            // l'ala bassa tira la virata
            m_rot = Quaternion.AngleAxis(-destra.y * (Rientra ? 46f : 34f) * presa * dt, Vector3.up) * m_rot;

            fwd = m_rot * Vector3.forward;
            Vector3 asse = Vector3.Cross(Vector3.up, fwd);
            float regge = Mathf.Clamp01(v / VStallo); regge *= regge;   // 1 = le ali tengono, 0 = cade come un sasso
            if (asse.sqrMagnitude > 0.01f)
            {
                asse.Normalize();
                float muso = Mathf.Asin(Mathf.Clamp(fwd.y, -1f, 1f)) * Mathf.Rad2Deg, giu = 0f;
                // lasciata la cloche torna in linea di volo, piano piano
                if (Mathf.Abs(m_cabra) < 0.05f && Mathf.Abs(m_rolla) < 0.05f && (m_rot * Vector3.up).y > 0.2f) giu = Mathf.Clamp(muso * 0.5f, -9f, 9f) * regge;
                if (muso > -50f) giu += (1f - regge) * 30f;             // stallo: il muso va giù e si riprende velocità
                m_rot = Quaternion.AngleAxis(giu * dt, asse) * m_rot;
            }
            m_caduta = Mathf.Max(0f, m_caduta + (Physics.gravity.magnitude * (1f - regge) - m_caduta * 1.8f * regge) * dt);

            Vector3 vel = m_rot * Vector3.forward * v + Vector3.down * m_caduta;
            float resta = Rilievo.Quota(m_pos) + Soffitto - m_pos.y;    // il tetto si sente negli ultimi 50 m
            if (vel.y > 0f && resta < 50f) vel.y *= Mathf.Clamp01(resta / 50f);
            return vel;
        }

        /// <summary>Oltre 500 m dal bordo della mappa si torna verso il centro (i confini sono muri).</summary>
        bool FuoriRotta(SalentoWorld world, out float verso)
        {
            verso = 0f;
            var b = world.PlayableBounds;
            float dx = Mathf.Abs(m_pos.x - b.center.x) - (b.extents.x - 500f), dz = Mathf.Abs(m_pos.z - b.center.z) - (b.extents.z - 500f);
            if (dx < 0f && dz < 0f) return false;
            Vector3 f = m_rot * Vector3.forward, c = b.center - m_pos;
            verso = Vector3.SignedAngle(new Vector3(f.x, 0f, f.z), new Vector3(c.x, 0f, c.z), Vector3.up);
            return Mathf.Abs(verso) > 30f;
        }

        static bool Forza(float verso, ref float sterzo, ref float rol)
        {
            sterzo = Mathf.Sign(verso);
            rol = 0f;
            return true;
        }

        /// <summary>Quello che c'è sotto le ruote (terreno, tetti, piazzali), senza contare l'aereo e le persone.</summary>
        float Sotto(Vector3 p, out Vector3 normale)
        {
            normale = Vector3.up;
            float quota = Rilievo.Quota(p);
            int n = Physics.RaycastNonAlloc(p + Vector3.up * 2.5f, Vector3.down, s_hits, 600f, ~0, QueryTriggerInteraction.Ignore);
            float vicino = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                if (s_hits[i].distance >= vicino || Mio(s_hits[i].collider) || s_hits[i].collider.GetComponentInParent<Ped>() != null) continue;
                vicino = s_hits[i].distance;
                quota = s_hits[i].point.y;
                normale = s_hits[i].normal;
            }
            return quota;
        }

        bool Mio(Collider c) => c.transform == transform || c.transform.IsChildOf(transform);

        /// <summary>Appoggio, atterraggio o schianto. False se l'aereo non c'è più.</summary>
        bool Terreno(ref Vector3 vel)
        {
            float quota = Sotto(m_pos, out Vector3 normale);
            if (ATerra)
            {
                float salto = quota - m_pos.y;
                if (salto > 0.5f && Mathf.Abs(Speed) > 3f)              // un gradino: muretto, jersey, un'auto bassa
                {
                    if (Mathf.Abs(Speed) > Botto) { Esplodi(); return false; }
                    m_pos -= vel * Time.fixedDeltaTime;
                    Speed = 0f; vel = Vector3.zero;
                    Danni(6f, null);
                    return !IsWrecked;
                }
                if (salto < -0.8f) { ATerra = false; m_caduta = 0f; }   // il terreno finisce: vola, o cade
                else m_pos.y = Mathf.Lerp(m_pos.y, quota, salto > 0f ? 1f : 0.5f);
                Altezza = Mathf.Max(0f, m_pos.y - quota);
                return true;
            }

            Altezza = m_pos.y - quota;
            var world = SalentoWorld.Instance;
            if (m_pos.y < Boat.WaterY + 0.3f && world != null && !world.IsOnLand(m_pos)) { Esplodi(); return false; }   // in mare
            if (Altezza > 0.02f) return true;

            Vector3 e = m_rot.eulerAngles;
            float muso = -Mathf.DeltaAngle(0f, e.x), ali = Mathf.Abs(Mathf.DeltaAngle(0f, e.z)), botta = -Vector3.Dot(vel, normale);
            if (m_fuori < 0.5f || ali > 25f || muso < -9f || muso > 25f || botta > 11f || normale.y < 0.9f) { Esplodi(); return false; }
            // atterrato: una botta forte ammacca
            ATerra = true;
            m_caduta = 0f;
            m_pos.y = quota;
            Altezza = 0f;
            Speed = new Vector2(vel.x, vel.z).magnitude;
            vel.y = 0f;
            SalentoAudio.PlayCrash(m_pos, Mathf.Clamp01(botta / 16f));
            if (botta > 6.5f) Danni((botta - 6.5f) * 9f, null);
            return !IsWrecked;
        }

        /// <summary>Le scatole dell'aereo avanti di un passo: persone investite, urti lievi (fermo), schianti. True se è esploso.</summary>
        bool Urta(Vector3 vel, Vector3 passo, out bool fermo)
        {
            float d = passo.magnitude;
            fermo = false;
            Velocita = vel;
            if (d < 0.002f) return false;
            Vector3 dir = passo / d;
            for (int s = 0; s < m_scatole.Count; s++)
            {
                var sc = m_scatole[s];
                int n = Physics.BoxCastNonAlloc(m_pos + m_rot * sc.center, sc.size * 0.5f, dir, s_hits, m_rot, d + 0.05f, ~0, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < n; i++)
                {
                    var h = s_hits[i];
                    if (h.distance <= 0f || Mio(h.collider)) continue;
                    var ped = h.collider.GetComponentInParent<Ped>();
                    if (ped != null)
                    {
                        if (ped != Driver && !ped.IsDead && vel.sqrMagnitude > 16f) ped.Damage(vel.magnitude * 5f, Driver, m_pos);
                        continue;
                    }
                    if (h.collider.GetComponent<Sbarra>() != null) continue;             // si sfonda
                    if (h.normal.y > 0.7f && Altezza < 3f) continue;                     // la pista: ci pensa Terreno
                    float botta = -Vector3.Dot(vel, h.normal);
                    if (botta <= 0f) continue;
                    var car = h.collider.GetComponentInParent<Car>();
                    if (car != null) car.Damage(botta * 25f, Driver);
                    if (botta > Botto) { Esplodi(); return true; }
                    Speed *= -0.2f;
                    fermo = true;
                    if (Time.time - m_ultimoUrto > 0.4f)
                    {
                        m_ultimoUrto = Time.time;
                        SalentoAudio.PlayCrash(h.point, Mathf.Clamp01(botta / Botto));
                        Danni(botta * 2f, null);
                    }
                    return IsWrecked;
                }
            }
            return false;
        }

        public void Danni(float quanto, Ped da)
        {
            if (IsWrecked) return;
            if (da != null)
            {
                m_colpevole = da;
                Ped.MezzoColpito(this, quanto, da.transform.position);
            }
            // un colpo vale un quarto di quello che fa a una persona: ci vogliono una quarantina di colpi di mitraglietta
            Health -= da != null ? quanto * 0.25f : quanto;
            if (Health <= 0f) Esplodi();
        }

        /// <summary>Preso da uno scoppio vicino: se non regge salta in aria anche lui, un attimo dopo.</summary>
        public void Innesca(float quanto, Ped da)
        {
            if (IsWrecked || m_scoppiaA > 0f) return;
            if (da != null) m_colpevole = da;
            Health -= quanto;
            if (Health > 0f) return;
            Health = 1f;
            m_scoppiaA = Time.time + Random.Range(0.3f, 0.9f);
        }

        void Esplodi()
        {
            if (IsWrecked) return;
            IsWrecked = true;
            Health = 0f;
            Motore = 0f;
            var pilota = Driver;
            if (m_carrello != null && m_fuori < 0.5f) m_carrello.gameObject.SetActive(false);
            var nero = Looks.Material("bruciato", new Color(0.08f, 0.08f, 0.08f));
            foreach (var r in m_modello.GetComponentsInChildren<MeshRenderer>()) r.sharedMaterial = nero;
            if (pilota != null) pilota.Damage(1000f, m_colpevole);
            Car.Scoppio(m_pos + Vector3.up, 11f, m_colpevole != null ? m_colpevole : pilota, this);
            // il relitto cade e rotola come un corpo qualsiasi
            m_rb.isKinematic = false;
            m_rb.linearVelocity = new Vector3(Velocita.x, Mathf.Max(Velocita.y, 0f), Velocita.z) * 0.35f + Vector3.up * 3f;
            m_rb.angularVelocity = Random.insideUnitSphere * 1.5f;
            Velocita = Vector3.zero;
            Destroy(gameObject, 45f);
        }
    }

    /// <summary>I jet parcheggiati alla base: ci sono sempre, e quelli rubati o distrutti tornano al loro posto quando il giocatore è lontano.</summary>
    public class HangarAerei : MonoBehaviour
    {
        const float Lontano = 700f;
        Aereo[] m_posti;

        void Start() => InvokeRepeating(nameof(Tick), 1f, 3f);

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || ped == null || Aeroporto.Dati == null) return;
            var dati = Aeroporto.Dati.aerei;
            bool primo = m_posti == null;
            if (primo) m_posti = new Aereo[dati.Count];
            Vector3 io = ped.transform.position;

            for (int i = 0; i < dati.Count; i++)
            {
                Vector3 p = Aeroporto.InGioco(dati[i].x, dati[i].y);
                var a = m_posti[i];
                bool via = a == null || a.IsWrecked || (a.transform.position - p).sqrMagnitude > 15f * 15f;
                if (!via || (!primo && (p - io).sqrMagnitude < Lontano * Lontano)) continue;
                if (a != null)
                {
                    // abbandonato chissà dove: si toglie solo quando non lo può più vedere nessuno
                    if (a.Driver != null || (a.transform.position - io).sqrMagnitude < Lontano * Lontano) continue;
                    Destroy(a.gameObject);
                }
                m_posti[i] = Aereo.Create(p, Quaternion.Euler(0f, dati[i].r, 0f));
            }
        }
    }
}
