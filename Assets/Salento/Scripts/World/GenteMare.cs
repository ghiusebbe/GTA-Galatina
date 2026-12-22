using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La gente delle spiagge: chi c'è e dove. I posti li sceglie Lidi.cs mentre arreda (un lettino, un telo, uno sgabello del
    /// chiosco, un tratto di mare); chi ci sta lo decide il caso, sempre lo stesso a ogni partita. Qui ci sono anche le figure
    /// leggere per chi si vede da lontano (gente_mare.bytes, Tools/bagnanti.py): gli stessi corpi dei personaggi veri, già in posa,
    /// con i colori nei vertici. Chi le mostra e chi le fa diventare persone vere è Bagnanti.cs.
    /// </summary>
    public static class GenteMare
    {
        /// <summary>Nello stesso ordine di gente_mare.bytes. Cammina e Corre sono quattro fotogrammi, Nuota due.</summary>
        public enum Posa
        {
            Supino, Lettino, Prono, Seduto, Sdraio, Torretta, Sgabello,     // le pose di pose_mare.json
            InPiedi, Parla, Braccia, Cammina, Corre = 14, Galleggia = 18, Nuota
        }

        public class Posto
        {
            public Posa posa;
            public Vector3 p;
            public Quaternion giro;
            public int corpo, costume;
            public float soglia;            // 0-1: più è bassa, prima arriva e più tardi va via
            public bool bar;                // sta al chiosco: ha gli orari del chiosco
            public bool fisso;              // non si alza mai (chi sta dietro al banco)
            public List<Vector3> via;       // chi passeggia o nuota: avanti e indietro lungo questi punti

            // com'è adesso (Bagnanti)
            public bool presente, andato;   // andato: è scappato, il posto resta vuoto finché non ci si allontana
            public float s, senso = 1f;     // metri lungo la via, e da che parte sta andando
            public Bagnante vera;           // la persona vera, quando si è vicini

            /// <summary>Sta steso o seduto: la posa viene da pose_mare.json e non dalle animazioni.</summary>
            public bool InPosa => posa <= Posa.Sgabello;
            public bool InAcqua => posa >= Posa.Galleggia;
            public bool SiMuove => via != null || posa == Posa.Galleggia;

            /// <summary>Il punto a s metri dall'inizio della via, e da che parte si va.</summary>
            public Vector3 Lungo(float metri, out Vector3 verso)
            {
                verso = giro * Vector3.forward;
                if (via == null) return p;
                for (int i = 0; i + 1 < via.Count; i++)
                {
                    Vector3 d = via[i + 1] - via[i];
                    float l = d.magnitude;
                    if (metri > l && i + 2 < via.Count) { metri -= l; continue; }
                    verso = d.normalized;
                    return via[i] + d * Mathf.Clamp01(metri / Mathf.Max(l, 0.01f));
                }
                return via[0];
            }

            float m_lunga = -1f;
            public float Lunga
            {
                get
                {
                    if (m_lunga >= 0f || via == null) return Mathf.Max(0f, m_lunga);
                    m_lunga = 0f;
                    for (int i = 0; i + 1 < via.Count; i++) m_lunga += (via[i + 1] - via[i]).magnitude;
                    return m_lunga;
                }
            }

            /// <summary>Avanza lungo la via; in fondo si torna indietro.</summary>
            public void Avanza(float metri)
            {
                s += metri * senso;
                if (s > Lunga) { s = Lunga; senso = -1f; }
                else if (s < 0f) { s = 0f; senso = 1f; }
            }
        }

        public static readonly List<Posto> Posti = new List<Posto>();

        // ------------------------------------------------------------------ chi

        // i corpi, nell'ordine di Tools/bagnanti.py: quattro uomini e quattro donne; il primo è il bagnino, col primo costume
        const int Uomini = 4;
        const int PrimoModello = 1000;
        static readonly int[] s_costumi = { 3, 3, 3, 3, 3, 3, 3, 2 };

        public static bool Donna(int corpo) => corpo >= Uomini;
        /// <summary>Il numero in personaggi.json: tre per corpo, uno per costume.</summary>
        public static int Modello(int corpo, int costume) => PrimoModello + corpo * 3 + costume;

        static System.Random s_rng = new System.Random(1);
        static readonly int[] s_ultimi = new int[5];
        static int s_ultimo;

        public static float Caso() => (float)s_rng.NextDouble();
        public static float Fra(float a, float b) => a + Caso() * (b - a);

        public static void Svuota() => Posti.Clear();
        /// <summary>Il caso della gente è a parte da quello degli arredi: chi c'è non sposta gli ombrelloni.</summary>
        public static void Semina(int seme) => s_rng = new System.Random(seme);

        /// <summary>Uno a caso, diverso da quelli messi appena prima.</summary>
        static void Scegli(Posto o)
        {
            for (int giro = 0; giro < 12; giro++)
            {
                o.corpo = s_rng.Next(s_costumi.Length);
                o.costume = s_rng.Next(s_costumi[o.corpo]);
                if (o.corpo == 0 && (o.costume == 0 || Caso() < 0.5f)) continue;    // la maglia rossa è del bagnino, e di canottiere ne bastano poche
                int m = Modello(o.corpo, o.costume);
                bool gia = false;
                for (int k = 0; k < s_ultimi.Length; k++) gia |= s_ultimi[k] == m || (k < 2 && s_ultimi[(s_ultimo + s_ultimi.Length - 1 - k) % s_ultimi.Length] / 3 == m / 3);
                if (gia) continue;
                s_ultimi[s_ultimo++ % s_ultimi.Length] = m;
                if (s_ultimo >= s_ultimi.Length) s_ultimo = 0;
                return;
            }
            if (o.corpo == 0 && o.costume == 0) o.costume = 1;
        }

        public static Posto Metti(Posa posa, Vector3 p, Quaternion giro)
        {
            var o = new Posto { posa = posa, p = p, giro = giro, soglia = 0.02f + 0.98f * Caso() };
            Scegli(o);
            Posti.Add(o);
            return o;
        }

        public static Posto Metti(Posa posa, Vector3 p, float gradi) => Metti(posa, p, Quaternion.Euler(0f, gradi, 0f));

        /// <summary>Uno preciso: il bagnino, chi sta al banco.</summary>
        public static Posto Metti(Posa posa, Vector3 p, float gradi, int corpo, int costume)
        {
            var o = new Posto { posa = posa, p = p, giro = Quaternion.Euler(0f, gradi, 0f), corpo = corpo, costume = costume, soglia = 0.02f };
            Posti.Add(o);
            return o;
        }

        // ------------------------------------------------------------------ quanti

        // ora, quanta gente c'è: la spiaggia si riempie a metà mattina, cala a pranzo e si svuota al tramonto
        static readonly float[] s_oreMare = { 6.5f, 8f, 10f, 11.5f, 13f, 14.5f, 16.5f, 18.5f, 19.5f, 20.5f, 21.2f };
        static readonly float[] s_genteMare = { 0f, 0.15f, 0.68f, 1f, 0.8f, 0.7f, 1f, 0.6f, 0.28f, 0.06f, 0f };
        static readonly float[] s_oreBar = { 7f, 8.5f, 11f, 13f, 15f, 18f, 21f, 23f, 23.9f };
        static readonly float[] s_genteBar = { 0f, 0.5f, 0.75f, 1f, 0.6f, 0.9f, 0.9f, 0.6f, 0f };

        /// <summary>Quanti dei posti sono occupati a quell'ora (0-1).</summary>
        /// <param name="tempo">1 = sereno, 0 = temporale</param>
        public static float Quanti(float ora, float tempo, bool bar)
        {
            var o = bar ? s_oreBar : s_oreMare;
            var g = bar ? s_genteBar : s_genteMare;
            if (ora <= o[0] || ora >= o[o.Length - 1]) return 0f;
            int k = 1;
            while (o[k] < ora) k++;
            return Mathf.Lerp(g[k - 1], g[k], Mathf.InverseLerp(o[k - 1], o[k], ora)) * (bar ? Mathf.Max(tempo, 0.35f) : tempo);
        }

        // ------------------------------------------------------------------ le figure leggere

        class Figura
        {
            public int[] triangoli, radi;   // da vicino, e oltre i sessanta metri
            public Color32[][] colori;      // per costume
            public Vector3[][] v, n;        // per posa
        }
        static Figura[] s_figure;
        static readonly Dictionary<int, Mesh> s_mesh = new Dictionary<int, Mesh>();

        /// <summary>Legge le figure la prima volta; falso se il file non c'è.</summary>
        public static bool Carica()
        {
            if (s_figure != null) return s_figure.Length > 0;
            s_figure = new Figura[0];
            var ta = Resources.Load<TextAsset>("Salento/gente_mare");
            if (ta == null) return false;
            using var r = new BinaryReader(new MemoryStream(ta.bytes));
            int corpi = r.ReadUInt16();
            r.ReadUInt16();
            int pose = r.ReadUInt16();
            var figure = new Figura[corpi];
            for (int i = 0; i < corpi; i++)
            {
                int nv = r.ReadUInt16(), nt = r.ReadUInt16(), nr = r.ReadUInt16(), nc = r.ReadUInt16();
                var f = figure[i] = new Figura { triangoli = new int[nt * 3], radi = new int[nr * 3], colori = new Color32[nc][], v = new Vector3[pose][], n = new Vector3[pose][] };
                for (int k = 0; k < f.triangoli.Length; k++) f.triangoli[k] = r.ReadUInt16();
                for (int k = 0; k < f.radi.Length; k++) f.radi[k] = r.ReadUInt16();
                for (int c = 0; c < nc; c++)
                {
                    f.colori[c] = new Color32[nv];
                    // opacità 0 = né vernice né vetro né fanali: vedi VeicoloLontano.shader, che è lo stesso delle auto lontane
                    for (int k = 0; k < nv; k++) f.colori[c][k] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), 0);
                }
                for (int p = 0; p < pose; p++)
                {
                    f.v[p] = new Vector3[nv];
                    f.n[p] = new Vector3[nv];
                    for (int k = 0; k < nv; k++) f.v[p][k] = new Vector3(r.ReadInt16() * 0.001f, r.ReadInt16() * 0.001f, r.ReadInt16() * 0.001f);
                    for (int k = 0; k < nv; k++) f.n[p][k] = new Vector3(r.ReadSByte() / 127f, r.ReadSByte() / 127f, r.ReadSByte() / 127f);
                }
            }
            s_figure = figure;
            return true;
        }

        /// <summary>Una mesh con tanta gente dentro: si riempie, poi si svuota e si riusa.</summary>
        public class Gruppo
        {
            public readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>();
            public readonly List<Color32> c = new List<Color32>();
            public readonly List<int> t = new List<int>();

            public void Svuota() { v.Clear(); n.Clear(); c.Clear(); t.Clear(); }

            public void Aggiungi(Posto o, Vector3 origine, bool lontano)
            {
                var f = s_figure[o.corpo];
                int da = v.Count;
                Vector3 p = o.p - origine;
                foreach (var a in f.v[(int)o.posa]) v.Add(o.giro * a + p);
                foreach (var a in f.n[(int)o.posa]) n.Add(o.giro * a);
                c.AddRange(f.colori[o.costume]);
                foreach (int k in lontano ? f.radi : f.triangoli) t.Add(da + k);
            }

            public void Scrivi(Mesh m)
            {
                m.Clear();
                m.indexFormat = v.Count > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16;
                m.SetVertices(v);
                m.SetNormals(n);
                m.SetColors(c);
                m.SetTriangles(t, 0);
                m.RecalculateBounds();
            }
        }

        /// <summary>La figura di una persona sola in un fotogramma (chi cammina, nuota, scappa).</summary>
        public static Mesh Una(int corpo, int costume, int posa)
        {
            int chiave = (corpo * 8 + costume) * 64 + posa;
            if (s_mesh.TryGetValue(chiave, out var m) && m != null) return m;
            var f = s_figure[corpo];
            m = new Mesh { name = "bagnante lontano" };
            m.vertices = f.v[posa];
            m.normals = f.n[posa];
            m.colors32 = f.colori[costume];
            m.triangles = f.triangoli;
            m.RecalculateBounds();
            s_mesh[chiave] = m;
            return m;
        }

        // ------------------------------------------------------------------ le pose

        [System.Serializable] class Pose { public List<string> ossa = new List<string>(), ferme = new List<string>(); public List<UnaPosa> pose = new List<UnaPosa>(); }
        [System.Serializable] public class UnaPosa { public string nome, sesso; public List<float> pos = new List<float>(), rot = new List<float>(); }
        static Pose s_pose;

        /// <summary>Le ossa in posa: rotazioni locali (quattro numeri per osso) e posizioni locali delle prime ossa (tre per osso).</summary>
        public static UnaPosa PosaDi(Posto o, out List<string> ossa, out List<string> ferme)
        {
            if (s_pose == null)
            {
                var ta = Resources.Load<TextAsset>("Salento/pose_mare");
                s_pose = (ta != null ? JsonUtility.FromJson<Pose>(ta.text) : null) ?? new Pose();
            }
            ossa = s_pose.ossa; ferme = s_pose.ferme;
            string nome = "Mare_" + o.posa, sesso = Donna(o.corpo) ? "donna" : "uomo";
            foreach (var p in s_pose.pose) if (p.nome == nome && p.sesso == sesso) return p;
            return null;
        }
    }
}
