using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Semafori nei punti veri (OpenStreetMap, Tools/semafori.py -> "semafori" nei file dei paesi): a ogni incrocio le vie
    /// della fase 0 e quelle della fase 1 hanno il verde a turno. I pali li mette OsmTownBuilder; qui ci sono i tempi,
    /// le luci accese (una mesh sola) e la domanda che fanno le auto del traffico: "devo fermarmi?".
    /// </summary>
    public class Semafori : MonoBehaviour
    {
        const float Verde = 14f, Giallo = 3f, TuttiRossi = 2f, Ciclo = (Verde + Giallo + TuttiRossi) * 2f;

        public enum Luce { Rosso, Giallo, Verde }

        struct Braccio
        {
            public Vector3 stop, verso;   // in piano: linea d'arresto sull'asse della via e direzione di chi arriva
            public float mezza;           // mezza larghezza della via
            public float sfasa;           // secondi da togliere all'orologio (fase e incrocio)
            public Vector3 palo;          // piede del palo, alla quota vera
        }

        static readonly Dictionary<string, List<Braccio>> s_paesi = new Dictionary<string, List<Braccio>>();
        static bool s_cambiati;

        public static void Add(string paese, Vector3 stop, Vector3 verso, float larga, int fase, int impianto, Vector3 palo)
        {
            if (!s_paesi.TryGetValue(paese, out var l)) s_paesi[paese] = l = new List<Braccio>();
            stop.y = 0f;
            l.Add(new Braccio { stop = stop, verso = verso, mezza = larga * 0.5f, palo = Rilievo.Su(palo),
                sfasa = fase * Ciclo * 0.5f + impianto * 11f });   // incroci diversi non scattano insieme
            s_cambiati = true;
        }

        public static void Clear(string paese) { if (s_paesi.Remove(paese)) s_cambiati = true; }

        public static Luce Stato(float orologio, float sfasa)
        {
            float t = Mathf.Repeat(orologio - sfasa, Ciclo);
            return t < Verde ? Luce.Verde : t < Verde + Giallo ? Luce.Giallo : Luce.Rosso;
        }

        /// <summary>Metri dal muso alla linea del semaforo che impone di fermarsi; infinito se la via è libera.</summary>
        // ponytail: scorre tutti i semafori dei paesi caricati (al massimo un centinaio) per ogni auto, griglia se diventano migliaia
        public static float Arresto(Vector3 muso, Vector3 avanti, float velocita, float entro = 45f)
        {
            float best = float.PositiveInfinity;
            foreach (var l in s_paesi.Values)
                foreach (var b in l)
                {
                    float d = Davanti(b.stop, b.verso, b.mezza, muso, avanti, entro);
                    if (d >= best) continue;
                    var luce = Stato(Time.time, b.sfasa);
                    // col giallo passa chi non fa più in tempo a fermarsi
                    if (luce == Luce.Verde || (luce == Luce.Giallo && d < velocita * velocita / 7f)) continue;
                    best = d;
                }
            return best;
        }

        /// <summary>Metri dal muso a una linea d'arresto sulla via che l'auto sta percorrendo; infinito se già passata, lontana o di un'altra via.</summary>
        public static float Davanti(Vector3 linea, Vector3 verso, float mezza, Vector3 muso, Vector3 avanti, float entro)
        {
            float dx = linea.x - muso.x, dz = linea.z - muso.z;
            float d = dx * verso.x + dz * verso.z;
            return d < -0.8f || d > entro || Mathf.Abs(dx * verso.z - dz * verso.x) > mezza + 1f
                || avanti.x * verso.x + avanti.z * verso.z < 0.7f ? float.PositiveInfinity : d;
        }

        // centri delle lenti nel modello (Tools/modelli/semaforo.py), nell'ordine di Luce
        static readonly float[] Alte = { 3.20f, 2.92f, 2.64f };
        static readonly Color[] Colori = { new Color(1f, 0.1f, 0.04f), new Color(1f, 0.62f, 0.08f), new Color(0.08f, 1f, 0.5f) };

        Mesh m_mesh;
        Material m_mat;
        readonly List<Luce> m_stati = new List<Luce>();
        readonly List<Vector3> m_v = new List<Vector3>(), m_n = new List<Vector3>();
        readonly List<Color> m_c = new List<Color>();
        readonly List<Vector2> m_uv = new List<Vector2>();
        readonly List<int> m_t = new List<int>();

        void Update()
        {
            int i = 0;
            bool rifai = s_cambiati;
            foreach (var l in s_paesi.Values)
                foreach (var b in l)
                {
                    var s = Stato(Time.time, b.sfasa);
                    if (i == m_stati.Count) { m_stati.Add(s); rifai = true; }
                    else if (m_stati[i] != s) { m_stati[i] = s; rifai = true; }
                    i++;
                }
            if (rifai) Costruisci();
            if (m_mesh != null && m_mesh.vertexCount > 0) Graphics.DrawMesh(m_mesh, Matrix4x4.identity, m_mat, 0, null, 0, null, false, false);
        }

        void Costruisci()
        {
            s_cambiati = false;
            if (m_mat == null)
            {
                var sh = Resources.Load<Shader>("Salento/LuceSemaforo");
                if (sh == null) return;
                m_mat = new Material(sh);
                m_mesh = new Mesh { name = "Luci semafori" };
                m_mesh.MarkDynamic();
            }
            m_v.Clear(); m_n.Clear(); m_c.Clear(); m_uv.Clear(); m_t.Clear();
            int i = 0;
            foreach (var l in s_paesi.Values)
                foreach (var b in l)
                {
                    int luce = (int)m_stati[i++], o = m_v.Count;
                    Vector3 p = b.palo + Vector3.up * Alte[luce] - b.verso * 0.2f;
                    for (int k = 0; k < 4; k++)
                    {
                        m_v.Add(p); m_n.Add(-b.verso); m_c.Add(Colori[luce]);
                        m_uv.Add(new Vector2(k == 1 || k == 2 ? 1f : 0f, k > 1 ? 1f : 0f));
                    }
                    m_t.Add(o); m_t.Add(o + 1); m_t.Add(o + 2); m_t.Add(o); m_t.Add(o + 2); m_t.Add(o + 3);
                }
            m_mesh.Clear();
            m_mesh.SetVertices(m_v); m_mesh.SetNormals(m_n); m_mesh.SetColors(m_c); m_mesh.SetUVs(0, m_uv); m_mesh.SetTriangles(m_t, 0);
            m_mesh.RecalculateBounds();
            var bb = m_mesh.bounds; bb.Expand(4f); m_mesh.bounds = bb;   // i quadrati si aprono nel vertex shader
        }

        void OnDestroy() { if (m_mesh != null) Destroy(m_mesh); if (m_mat != null) Destroy(m_mat); s_paesi.Clear(); }
    }
}
