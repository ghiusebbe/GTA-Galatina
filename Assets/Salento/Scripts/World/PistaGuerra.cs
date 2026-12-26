using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>Lastre, erba e cespugli della pista (Resources/Salento/pista_guerra.json, scritta da Tools/pista_guerra.py): v lungo la
    /// pista, u di traverso a destra di chi la percorre, dal punto del luogo.</summary>
    [System.Serializable]
    public class PistaGuerraDati
    {
        public float rotta, lato, v0, u0;
        /// <summary>Una riga per ogni fila di lastre: 0 sana, 1 e 2 con l'erba, 3 sbriciolata, 4 asfalto, . niente.</summary>
        public List<string> righe = new List<string>();
        /// <summary>Ciuffi (v, u) e cespugli (v, u, scala), in decimetri e centesimi.</summary>
        public List<int> ciuffi = new List<int>(), cespugli = new List<int>();

        public char Lastra(int fila, int colonna) => fila < 0 || fila >= righe.Count || colonna < 0 || colonna >= righe[fila].Length ? '.' : righe[fila][colonna];
    }

    /// <summary>
    /// La pista abbandonata dei bombardieri a San Pancrazio Salentino, in grandezza naturale: cemento a lastre di 12 piedi con l'erba nelle
    /// fughe, dove cresce davvero. Il terreno sotto lo spiana Tools/genera_rilievo.py; niente collisioni sue, ci si cammina sul terreno.
    /// </summary>
    public static class PistaGuerra
    {
        const float YLastre = 0.05f;
        const float VistaCiuffi = 110f, VistaCespugli = 450f;

        public static PistaGuerraDati Dati { get; private set; }
        /// <summary>Il luogo da cui partono le misure (la y non conta).</summary>
        public static Vector3 Centro { get; private set; }
        static Vector3 s_lungo, s_lato;

        static Vector3 P(float v, float u) => new Vector3(Centro.x, 0f, Centro.z) + s_lungo * v + s_lato * u;

        /// <summary>Che lastra c'è in un punto della mappa: vedi PistaGuerraDati.righe.</summary>
        static char LastraIn(Vector2 p)
        {
            if (Dati == null) return '.';
            Vector3 q = new Vector3(p.x - Centro.x, 0f, p.y - Centro.z);
            return Dati.Lastra(Mathf.FloorToInt((Vector3.Dot(q, s_lungo) - Dati.v0) / Dati.lato), Mathf.FloorToInt((Vector3.Dot(q, s_lato) - Dati.u0) / Dati.lato));
        }

        /// <summary>Il punto è sulla pista o sui suoi raccordi?</summary>
        public static bool Sopra(Vector2 p) => LastraIn(p) != '.';

        /// <summary>Sotto le ruote c'è cemento o asfalto (dove è sbriciolato si alza la polvere).</summary>
        public static bool Dura(Vector2 p) { char c = LastraIn(p); return c != '.' && c != '3'; }

        /// <summary>I rettangoli della pista in coordinate di gioco, per la mappa: file di lastre attaccate, una colonna per volta.</summary>
        public static List<List<Vector2>> Sagome()
        {
            var esito = new List<List<Vector2>>();
            if (Dati == null) return esito;
            Vector2 In(int fila, int colonna) { Vector3 q = P(Dati.v0 + fila * Dati.lato, Dati.u0 + colonna * Dati.lato); return new Vector2(q.x, q.z); }
            int colonne = 0;
            foreach (string r in Dati.righe) colonne = Mathf.Max(colonne, r.Length);
            for (int c = 0; c < colonne; c++)
                for (int f = 0; f < Dati.righe.Count; f++)
                {
                    if (Dati.Lastra(f, c) == '.') continue;
                    int da = f;
                    while (Dati.Lastra(f, c) != '.') f++;
                    esito.Add(new List<Vector2> { In(da, c), In(f, c), In(f, c + 1), In(da, c + 1) });
                }
            return esito;
        }

        public static void Costruisci(SalentoWorld world, Vector3 luogo, SalentoMaterials m)
        {
            Dati = null;
            var ta = Resources.Load<TextAsset>("Salento/pista_guerra");
            if (ta == null) return;
            var d = JsonUtility.FromJson<PistaGuerraDati>(ta.text);
            if (d == null || d.lato <= 0f || d.righe.Count == 0) return;
            Centro = luogo;
            float a = d.rotta * Mathf.Deg2Rad;
            s_lungo = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
            s_lato = Vector3.Cross(Vector3.up, s_lungo);
            Dati = d;

            // uno strato suo, che si vede anche dall'aereo: quello dei dettagli sparisce a 320 m
            var suolo = new MeshBatcher(world.BuildParent, "Pista di guerra", false);
            var disegni = new Material[5];
            for (int i = 0; i < disegni.Length; i++)
                disegni[i] = m.Get("prop_pista_lastre_" + i, Color.white, 0.05f, Resources.Load<Texture2D>("Salento/Textures/props/pista_lastre_" + i));
            for (int f = 0; f < d.righe.Count; f++)
                for (int c = 0; c < d.righe[f].Length; c++)
                {
                    int tipo = d.righe[f][c] - '0';
                    if (tipo >= 0 && tipo < disegni.Length) Lastra(d, suolo.Get(disegni[tipo]), f, c);
                }
            suolo.Flush();

            var lib = OsmTownBuilder.Lib(m);
            for (int i = 0; i + 1 < d.ciuffi.Count; i += 2)
            {
                int k = Caso(i, 7);
                float s = 0.32f + k % 30 * 0.01f;
                lib.AddInstanced(k % 6 == 0 ? "erba_fiorita" : "erba_secca", P(d.ciuffi[i] * 0.1f, d.ciuffi[i + 1] * 0.1f), k % 360, Vector3.one * s, VistaCiuffi, false);
            }
            for (int i = 0; i + 2 < d.cespugli.Count; i += 3)
            {
                int k = Caso(i, 3);
                lib.AddInstanced(k % 2 == 0 ? "arbusto_lentisco_1" : "arbusto_lentisco_2", P(d.cespugli[i] * 0.1f, d.cespugli[i + 1] * 0.1f), k % 360,
                    Vector3.one * (d.cespugli[i + 2] * 0.01f), VistaCespugli);
            }
        }

        /// <summary>Un numero sempre uguale per la stessa coppia, da 0 a 9999.</summary>
        static int Caso(int a, int b)
        {
            unchecked { uint h = (uint)a * 374761393u + (uint)b * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return (int)((h ^ (h >> 16)) % 10000u); }
        }

        /// <summary>Un angolo delle lastre: sul bordo della pista, dove il cemento è mangiato, non sta mai in riga.</summary>
        static Vector3 Angolo(PistaGuerraDati d, int f, int c)
        {
            float v = d.v0 + f * d.lato, u = d.u0 + c * d.lato;
            if (d.Lastra(f, c) == '.' || d.Lastra(f - 1, c) == '.' || d.Lastra(f, c - 1) == '.' || d.Lastra(f - 1, c - 1) == '.')
            {
                v += Caso(f, c) * 0.00006f - 0.3f;
                u += Caso(c, f + 5000) * 0.00006f - 0.3f;
            }
            return P(v, u) + Vector3.up * YLastre;
        }

        static void Lastra(PistaGuerraDati d, MeshBuilder mb, int f, int c)
        {
            // ogni foglio ha quattro lastre: quella col giunto di traverso torna ogni otto, come sulla pista vera; le altre a caso, anche allo specchio
            int k = Caso(f, c), quale = f % 8 == 0 ? 3 : k % 3;
            float u0 = quale % 2 * 0.5f + 0.002f, u1 = u0 + 0.496f, v0 = quale / 2 * 0.5f + 0.002f, v1 = v0 + 0.496f;
            if (k / 3 % 2 == 1) (u0, u1) = (u1, u0);
            if (quale != 3 && k / 6 % 2 == 1) (v0, v1) = (v1, v0);
            int o = mb.vertices.Count;
            mb.vertices.Add(Angolo(d, f, c)); mb.vertices.Add(Angolo(d, f + 1, c)); mb.vertices.Add(Angolo(d, f + 1, c + 1)); mb.vertices.Add(Angolo(d, f, c + 1));
            mb.uvs.Add(new Vector2(u0, v0)); mb.uvs.Add(new Vector2(u0, v1)); mb.uvs.Add(new Vector2(u1, v1)); mb.uvs.Add(new Vector2(u1, v0));
            for (int i = 0; i < 4; i++) mb.normals.Add(Vector3.up);
            mb.triangles.Add(o); mb.triangles.Add(o + 1); mb.triangles.Add(o + 2);
            mb.triangles.Add(o); mb.triangles.Add(o + 2); mb.triangles.Add(o + 3);
        }
    }
}
