using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Fa vivere le spiagge: accende la gente di GenteMare attorno al giocatore secondo l'ora e il tempo. Da lontano sono figure
    /// leggere, unite in una mesh sola ogni venti metri di spiaggia (chi cammina o nuota sta a parte); i più vicini diventano
    /// persone vere (Bagnante) nella stessa posa e con lo stesso costume. Se si spara scappano tutti, anche quelli leggeri.
    /// Le figure usano lo shader delle auto lontane: colori nei vertici e un materiale solo.
    /// </summary>
    public class Bagnanti : MonoBehaviour
    {
        const float Lato = 20f;                     // m: lato delle zone (piccole: si rifanno in fretta)
        const float Accende = 175f, Spegne = 215f;  // m dalla zona
        const float Radi = 62f;                     // m: da qui in poi le figure hanno un terzo dei triangoli
        const int Vere = 18;                        // quante persone vere al massimo
        const float Vicino = 26f, Lontano = 33f;
        const float Passo = 2.13f;                  // m: un giro di Walk_Loop
        const float Corsa = 5f, Nuoto = 0.9f;       // m/s

        class Zona
        {
            public Vector3 centro;
            public readonly List<GenteMare.Posto> fermi = new List<GenteMare.Posto>(), mobili = new List<GenteMare.Posto>();
            public GameObject go;
            public Mesh mesh;
            public bool accesa, sporca, lontana;
            public float prossimo;                  // quando ricontrollare chi c'è
            public Figura[] figure;                 // una per ogni mobile
        }

        class Figura { public GameObject go; public MeshFilter mf; }

        class Fuga { public Figura f; public GenteMare.Posto o; public Vector3 p, verso; public float fino, metri; }

        static Bagnanti s_io;
        readonly List<Zona> m_zone = new List<Zona>();
        readonly List<GenteMare.Posto> m_vere = new List<GenteMare.Posto>(), m_vicini = new List<GenteMare.Posto>();
        readonly List<Fuga> m_fughe = new List<Fuga>();
        readonly GenteMare.Gruppo m_gruppo = new GenteMare.Gruppo();
        System.Comparison<GenteMare.Posto> m_confronta;
        SalentoWorld m_world;
        Material m_mat;
        Vector3 m_qui;
        float m_prossimo;

        public static void Avvia(SalentoWorld world)
        {
            var b = world.GetComponent<Bagnanti>();
            if (b == null) b = world.gameObject.AddComponent<Bagnanti>();
            b.Init(world);
        }

        void Init(SalentoWorld world)
        {
            s_io = this;
            m_world = world;
            m_confronta = (a, b) => Distanza(a).CompareTo(Distanza(b));
            foreach (var z in m_zone) if (z.accesa) Spegni(z);
            m_zone.Clear();
            var shader = Resources.Load<Shader>("Salento/VeicoloLontano");
            enabled = shader != null && GenteMare.Carica();
            if (!enabled) return;
            m_mat = new Material(shader) { name = "gente_lontana" };
            var dove = new Dictionary<Vector2Int, Zona>();
            foreach (var o in GenteMare.Posti)
            {
                var k = new Vector2Int(Mathf.FloorToInt(o.p.x / Lato), Mathf.FloorToInt(o.p.z / Lato));
                if (!dove.TryGetValue(k, out var z))
                {
                    dove[k] = z = new Zona { centro = new Vector3((k.x + 0.5f) * Lato, o.p.y, (k.y + 0.5f) * Lato) };
                    m_zone.Add(z);
                }
                (o.SiMuove ? z.mobili : z.fermi).Add(o);
            }
        }

        void OnDestroy() { if (s_io == this) s_io = null; }

        Vector3 Qui(GenteMare.Posto o) => o.vera != null ? o.vera.transform.position : o.via != null ? o.Lungo(o.s, out _) : o.p;
        float Distanza(GenteMare.Posto o) => (Qui(o) - m_qui).sqrMagnitude;

        void Update()
        {
            if (m_world == null || !m_world.IsBuilt || Ped.Instance == null) return;
            m_qui = Ped.Instance.transform.position;
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.12f;
                Accendi();
                Avvicina(Ped.Instance.CurrentVehicle);
            }
            Muovi();
            // le zone da rifare aspettano il turno: una per fotogramma
            foreach (var z in m_zone) if (z.accesa && z.sporca) { Rifai(z); break; }
        }

        // ------------------------------------------------------------------ da lontano

        void Accendi()
        {
            foreach (var z in m_zone)
            {
                Vector3 d = z.centro - m_qui;
                float q = d.x * d.x + d.z * d.z;
                bool lontana = q > Radi * Radi * (z.lontana ? 0.8f : 1.2f);
                if (z.accesa && lontana != z.lontana) z.sporca = true;
                z.lontana = lontana;
                if (!z.accesa)
                {
                    if (q > Accende * Accende) continue;
                    z.accesa = z.sporca = true;
                    z.figure = new Figura[z.mobili.Count];
                    foreach (var o in z.fermi) { o.andato = false; o.presente = CiSta(o); }
                    foreach (var o in z.mobili) { o.andato = false; o.presente = CiSta(o); o.s = o.soglia * o.Lunga; }
                }
                else if (q > Spegne * Spegne) Spegni(z);
                else if (Time.time >= z.prossimo)
                {
                    z.prossimo = Time.time + 3f;
                    foreach (var o in z.fermi) z.sporca |= Aggiorna(o);
                    foreach (var o in z.mobili) Aggiorna(o);
                }
            }
        }

        static bool CiSta(GenteMare.Posto o)
        {
            var a = SalentoAtmosphere.Instance;
            if (a == null) return o.soglia < 0.8f;
            return o.soglia < GenteMare.Quanti(a.Hours, Tempo(a.CurrentWeather), o.bar);
        }

        /// <summary>Quanta voglia di mare fa il tempo: 1 sereno, 0 temporale.</summary>
        internal static float Tempo(SalentoAtmosphere.Weather tempo) => tempo switch
        {
            SalentoAtmosphere.Weather.TemporaleEstivo => 0f,
            SalentoAtmosphere.Weather.Nuvoloso => 0.55f,
            SalentoAtmosphere.Weather.Scirocco => 0.8f,
            _ => 1f,
        };

        /// <summary>Chi deve arrivare o andarsene lo fa quando non lo si guarda.</summary>
        bool Aggiorna(GenteMare.Posto o)
        {
            bool c = CiSta(o);
            if (c == o.presente || o.vera != null) return false;
            if (Distanza(o) < 120f * 120f && SiVede(Qui(o))) return false;
            o.presente = c;
            return true;
        }

        static bool SiVede(Vector3 p)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            Vector3 v = cam.WorldToViewportPoint(p + Vector3.up * 0.8f);
            return v.z > 0f && v.x > -0.1f && v.x < 1.1f && v.y > -0.1f && v.y < 1.1f;
        }

        static bool Leggera(GenteMare.Posto o) => o.presente && !o.andato && o.vera == null;

        void Rifai(Zona z)
        {
            z.sporca = false;
            m_gruppo.Svuota();
            foreach (var o in z.fermi) if (Leggera(o)) m_gruppo.Aggiungi(o, z.centro, z.lontana);
            if (z.go == null)
            {
                if (m_gruppo.t.Count == 0) return;
                z.mesh = new Mesh { name = "bagnanti" };
                z.go = Nuova("Bagnanti", out var mf);
                z.go.transform.position = z.centro;
                mf.sharedMesh = z.mesh;
            }
            m_gruppo.Scrivi(z.mesh);
            z.go.SetActive(m_gruppo.t.Count > 0);
        }

        GameObject Nuova(string nome, out MeshFilter mf)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(transform, false);
            mf = go.AddComponent<MeshFilter>();
            go.AddComponent<MeshRenderer>().sharedMaterial = m_mat;
            return go;
        }

        void Spegni(Zona z)
        {
            z.accesa = false;
            if (z.go != null) { Destroy(z.go); Destroy(z.mesh); z.go = null; z.mesh = null; }
            foreach (var f in z.figure) if (f != null) Destroy(f.go);
            z.figure = null;
        }

        /// <summary>Le figure leggere che passeggiano, nuotano o scappano.</summary>
        void Muovi()
        {
            foreach (var z in m_zone)
            {
                if (!z.accesa) continue;
                for (int i = 0; i < z.mobili.Count; i++)
                {
                    var o = z.mobili[i];
                    var f = z.figure[i];
                    if (!Leggera(o)) { if (f != null && f.go.activeSelf) f.go.SetActive(false); continue; }
                    if (f == null) { f = z.figure[i] = new Figura(); f.go = Nuova("Bagnante lontano", out f.mf); }
                    if (!f.go.activeSelf) f.go.SetActive(true);
                    int posa = (int)o.posa;
                    Vector3 verso = o.giro * Vector3.forward, p = o.p;
                    if (o.via != null)
                    {
                        o.Avanza((o.InAcqua ? Nuoto : 1.5f) * Time.deltaTime);
                        p = o.Lungo(o.s, out verso);
                        verso *= o.senso;
                        posa += o.InAcqua ? (int)(Time.time * 1.5f + o.soglia * 9f) % 2 : (int)(o.s * o.senso / Passo * 4f + 4000f) % 4;
                    }
                    if (o.InAcqua) p.y += Mathf.Sin(Time.time * 2.2f + o.soglia * 20f) * 0.04f;
                    f.mf.sharedMesh = GenteMare.Una(o.corpo, o.costume, posa);
                    f.go.transform.SetPositionAndRotation(p, Quaternion.LookRotation(verso));
                }
            }
            for (int i = m_fughe.Count - 1; i >= 0; i--)
            {
                var x = m_fughe[i];
                float passo = Corsa * Time.deltaTime;
                Vector3 q = x.p + x.verso * passo;
                if (Terra(ref q)) { x.p = q; x.metri += passo; }
                else x.verso = Quaternion.Euler(0f, 360f * Time.deltaTime, 0f) * x.verso;      // verso il largo no: gira
                x.f.mf.sharedMesh = GenteMare.Una(x.o.corpo, x.o.costume, (int)GenteMare.Posa.Corre + (int)(x.metri / 3.2f * 4f) % 4);
                x.f.go.transform.SetPositionAndRotation(x.p, Quaternion.LookRotation(x.verso));
                if (Time.time < x.fino || ((x.p - m_qui).sqrMagnitude < 100f * 100f && SiVede(x.p) && Time.time < x.fino + 12f)) continue;
                Destroy(x.f.go);
                m_fughe.RemoveAt(i);
            }
        }

        /// <summary>Si può correre qui (all'asciutto o con l'acqua bassa)? Mette la quota giusta.</summary>
        bool Terra(ref Vector3 p)
        {
            if (Spiagge.Leggi(p.x, p.z, out var s))
            {
                p.y = s.acqua < 1f ? s.y : Mathf.Max(s.y, Rilievo.Quota(p.x, p.z));
                return s.y > -1.5f;
            }
            if (!m_world.IsOnLand(p)) return false;
            p.y = Rilievo.Quota(p.x, p.z);
            return true;
        }

        // ------------------------------------------------------------------ da vicino

        void Avvicina(Car auto)
        {
            // in macchina sulla sabbia: si scansano anche le figure leggere
            float corre = auto != null ? Mathf.Abs(auto.Speed) : 0f;
            if (corre > 4f && Spiagge.Leggi(m_qui.x, m_qui.z, out var sabbia) && sabbia.acqua > -8f) Scappa(m_qui, 9f + corre * 0.5f, false);

            m_vicini.Clear();
            foreach (var z in m_zone)
            {
                if (!z.accesa) continue;
                Vector3 d = z.centro - m_qui;
                if (Mathf.Abs(d.x) < Lato * 0.5f + Lontano && Mathf.Abs(d.z) < Lato * 0.5f + Lontano)
                    foreach (var o in z.fermi) if (o.presente && !o.andato) m_vicini.Add(o);
                foreach (var o in z.mobili) if (o.presente && !o.andato && Distanza(o) < Lontano * Lontano) m_vicini.Add(o);
            }
            m_vicini.Sort(m_confronta);
            for (int i = m_vere.Count - 1; i >= 0; i--)
            {
                var o = m_vere[i];
                if (o.vera == null) { m_vere.RemoveAt(i); Sporca(o); continue; }     // si è alzato
                int posto = m_vicini.IndexOf(o);
                if (posto >= 0 && posto < Vere + 5 && Distanza(o) < Lontano * Lontano) continue;
                Destroy(o.vera.gameObject);
                o.vera = null;
                m_vere.RemoveAt(i);
                Sporca(o);
            }
            if (corre > 14f) return;                    // si passa e basta: non vale la pena
            for (int i = 0; i < m_vicini.Count && i < Vere && m_vere.Count < Vere + 5; i++)
            {
                var o = m_vicini[i];
                if (o.vera != null || Distanza(o) > Vicino * Vicino) continue;
                o.vera = Bagnante.Crea(o);
                if (o.vera == null) return;             // modelli mancanti: restano le figure leggere
                m_vere.Add(o);
                Sporca(o);
                return;                                 // una alla volta
            }
        }

        /// <summary>La figura leggera compare o sparisce nello stesso fotogramma in cui la persona vera se ne va o arriva.</summary>
        void Sporca(GenteMare.Posto o)
        {
            if (o.SiMuove) return;
            foreach (var z in m_zone) if (z.accesa && z.fermi.Contains(o)) { Rifai(z); return; }
        }

        // ------------------------------------------------------------------ la paura

        /// <summary>Uno sparo o uno scoppio: chi è una figura leggera corre via (alle persone vere ci pensa SalentoChatter).</summary>
        public static void Spari(Vector3 da)
        {
            if (s_io != null && s_io.enabled) s_io.Scappa(da, 42f, true);
        }

        void Scappa(Vector3 da, float raggio, bool vere)
        {
            foreach (var z in m_zone)
            {
                if (!z.accesa || Mathf.Abs(z.centro.x - da.x) > raggio + Lato || Mathf.Abs(z.centro.z - da.z) > raggio + Lato) continue;
                foreach (var l in new[] { z.fermi, z.mobili })
                    foreach (var o in l)
                    {
                        if (!o.presente || o.andato || o.fisso || o.InAcqua) continue;
                        Vector3 p = Qui(o), via = p - da;
                        via.y = 0f;
                        if (via.sqrMagnitude > raggio * raggio) continue;
                        if (o.vera != null) { if (vere) o.vera.GetComponent<SalentoWalker>().PanicFrom(da, 12f); continue; }
                        if (m_fughe.Count >= 50 || !Terra(ref p)) continue;
                        o.andato = true;
                        z.sporca |= !o.SiMuove;
                        var f = new Figura();
                        f.go = Nuova("Bagnante in fuga", out f.mf);
                        m_fughe.Add(new Fuga { f = f, o = o, p = p, fino = Time.time + 7f + o.soglia * 5f, metri = o.soglia * 3f,
                            verso = Quaternion.Euler(0f, (o.soglia - 0.5f) * 50f, 0f) * (via.sqrMagnitude < 0.1f ? Vector3.forward : via.normalized) });
                    }
            }
        }
    }
}
