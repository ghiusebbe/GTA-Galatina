using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>Cartelli di un tipo (Tools/viabilita.py).</summary>
    [Serializable]
    public class OsmSegnale
    {
        public string k;
        /// <summary>Per ogni cartello: x, y sull'asse della via, verso di chi legge (bussola), larghezza della via
        /// (negativa = senso unico), altezza del centro.</summary>
        public List<float> p = new List<float>();
    }

    /// <summary>
    /// Segnaletica stradale dei paesi: cartelli su palo, linee e scritte di stop, triangoli di precedenza, strisce pedonali.
    /// Posizioni da Tools/viabilita.py, disegni da Tools/genera_segnali.py. Tutto finisce nelle mesh unite del paese;
    /// qui restano solo le linee di stop e precedenza, per le auto del traffico.
    /// </summary>
    public static class Segnaletica
    {
        [Serializable] class Segno { public string k; public int c, f; public float m; }
        [Serializable] class Elenco { public List<Segno> segni = new List<Segno>(); }
        struct Linea { public Vector3 p, verso; public float mezza; public bool stop; }

        const float Vernice = 0.062f;   // come la mezzeria, appena sopra l'asfalto
        static Dictionary<string, Segno> s_segni;
        static readonly Dictionary<string, List<Linea>> s_linee = new Dictionary<string, List<Linea>>();

        public static void Clear(string paese) => s_linee.Remove(paese);

        /// <summary>Metri dal muso alla linea di stop o precedenza davanti; infinito se non c'è.</summary>
        public static float Davanti(Vector3 muso, Vector3 avanti, out Vector3 linea, out bool stop)
        {
            float best = float.PositiveInfinity;
            linea = default; stop = false;
            foreach (var l in s_linee.Values)
                foreach (var b in l)
                {
                    float d = Semafori.Davanti(b.p, b.verso, b.mezza, muso, avanti, 30f);
                    if (d < best) { best = d; linea = b.p; stop = b.stop; }
                }
            return best;
        }

        /// <summary>libero(punto, margine dalle case, margine dalle strade) come per i lampioni.</summary>
        public static System.Collections.IEnumerator Costruisci(OsmTownData data, Vector3 centro, float raggio, MeshBatcher props,
            SalentoMaterials mats, Func<Vector3, float, float, bool> libero, List<Vector2> arredi)
        {
            if (s_segni == null)
            {
                s_segni = new Dictionary<string, Segno>();
                var ta = Resources.Load<TextAsset>("Salento/segnali");
                if (ta != null) foreach (var s in JsonUtility.FromJson<Elenco>(ta.text).segni) s_segni[s.k] = s;
            }
            var linee = s_linee[data.town] = new List<Linea>();
            var palo = props.Get(mats.Zincato);
            var bianco = props.Get(mats.Faro);
            int fatti = 0, senzaPosto = 0;
            foreach (var tipo in data.segnali)
            {
                s_segni.TryGetValue(tipo.k, out var segno);
                for (int i = 0; i + 4 < tipo.p.Count; i += 5)
                {
                    if ((++fatti & 63) == 0) yield return null;
                    Vector3 p = centro + new Vector3(tipo.p[i], 0f, tipo.p[i + 1]);
                    float a = tipo.p[i + 2] * Mathf.Deg2Rad, larga = Mathf.Abs(tipo.p[i + 3]), alto = tipo.p[i + 4];
                    bool unico = tipo.p[i + 3] < 0f;
                    Vector3 verso = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)), destra = new Vector3(verso.z, 0f, -verso.x);
                    if (tipo.k == "strisce")
                    {
                        // larghe mezzo metro, una ogni metro, lunghe 3 m nel verso della via
                        for (float t = -larga * 0.5f + 0.5f; t <= larga * 0.5f - 0.4f; t += 1f)
                            Rettangolo(bianco, p + destra * t, verso, destra, 0.5f, 3f);
                        continue;
                    }
                    if (tipo.k == "stop" || tipo.k == "precedenza")
                    {
                        bool stop = tipo.k == "stop";
                        linee.Add(new Linea { p = p, verso = verso, mezza = larga * 0.5f, stop = stop });
                        // sulle chianche del centro storico non si dipinge
                        if (larga >= 7f || data.Norma(new Vector2(p.x - centro.x, p.z - centro.z)) > 0.45f) ATerra(props, mats, bianco, p, verso, destra, larga, unico, stop);
                    }
                    if (segno == null && tipo.k != "paese") continue;

                    // palo sul marciapiede a destra; dove non c'è posto un po' più avanti o indietro, o rasente al muro
                    bool trovato = false, inStrada = false;
                    Vector3 q = p;
                    for (int t = 0; t < 15 && !trovato; t++)
                    {
                        int lungo = t / 3;                                        // 0, -1, 1, -2, 2
                        float fuori = t % 3 == 0 ? 0.6f : t % 3 == 1 ? 0.3f : -0.2f;
                        q = p + destra * (larga * 0.5f + fuori) + verso * ((lungo & 1) == 1 ? -(lungo + 1) / 2 : lungo / 2);
                        inStrada = fuori < 0f;
                        trovato = libero(q, 0.1f, inStrada ? -0.5f : 0.1f);
                    }
                    if (!trovato) { senzaPosto++; continue; }
                    if (segno == null)
                    {
                        // inizio del centro abitato: 2 x 0,5 m su due pali
                        var img = Resources.Load<Texture2D>("Salento/Cartelli/paese_" + data.town);
                        if (img == null) continue;
                        for (int s = -1; s <= 1; s += 2) palo.AddCylinder(q + destra * (0.7f * s), 0.03f, alto + 0.25f, 5);
                        Lastra(props.Get(mats.Get("cartello_" + data.town, Color.white, 0.1f, img)), palo, q + Vector3.up * alto, verso, destra, 2f, 0.5f, 4, new Rect(0, 0, 1, 1));
                        continue;
                    }
                    float cima = alto + segno.m * 0.5f;
                    palo.AddCylinder(q + verso * 0.05f, 0.03f, cima, 5);
                    if (!inStrada && alto < 3f) DettagliCampagna.AddTronco(Rilievo.Su(q), 0.05f, 2f);
                    arredi.Add(new Vector2(q.x, q.z));
                    Lastra(props.Get(mats.Segnali), palo, q + Vector3.up * alto, verso, destra, segno.m, segno.m, segno.f,
                        new Rect((segno.c % 8) / 8f, 1f - (segno.c / 8 + 1) / 4f, 1f / 8f, 1f / 4f));
                }
            }
            Debug.Log($"[Salento] Segnaletica di {data.town}: {fatti} fra cartelli e strisce, {senzaPosto} cartelli senza posto per il palo");
        }

        /// <summary>Linea d'arresto: mezza via, o tutta se è a senso unico.</summary>
        internal static void Riga(MeshBuilder mb, Vector3 p, Vector3 verso, float larga, bool unico, float spessa)
        {
            var destra = new Vector3(verso.z, 0f, -verso.x);
            Rettangolo(mb, unico ? p : p + destra * (larga * 0.25f), verso, destra, unico ? larga - 0.6f : larga * 0.5f - 0.3f, spessa);
        }

        static void ATerra(MeshBatcher props, SalentoMaterials mats, MeshBuilder bianco, Vector3 p, Vector3 verso, Vector3 destra, float larga, bool unico, bool stop)
        {
            float corsia = unico ? larga - 0.6f : larga * 0.5f - 0.3f;
            Vector3 c = unico ? p : p + destra * (larga * 0.25f);
            if (stop)
            {
                Riga(bianco, p, verso, larga, unico, 0.5f);
                if (corsia >= 1.8f) Rettangolo(props.Get(mats.SegnaliTerra), c - verso * 2f, verso, destra, 1.8f, 1.8f, true);
                return;
            }
            int n = Mathf.Max(2, Mathf.FloorToInt(corsia / 0.75f));
            for (int i = 0; i < n; i++)
            {
                Vector3 b = c + destra * ((i + 0.5f - n * 0.5f) * corsia / n) + Vector3.up * Vernice;   // punta verso chi arriva
                bianco.AddTriangle(b - destra * 0.25f, b + destra * 0.25f, b - verso * 0.7f);
            }
        }

        static void Rettangolo(MeshBuilder mb, Vector3 c, Vector3 verso, Vector3 destra, float largo, float lungo, bool uvIntera = false)
        {
            c.y = Vernice;
            Vector3 l = verso * (lungo * 0.5f), s = destra * (largo * 0.5f);
            int i = mb.uvs.Count;
            mb.AddQuad(c - l - s, c + l - s, c + l + s, c - l + s, 0.1f);
            if (!uvIntera) return;
            mb.uvs[i] = new Vector2(0, 0); mb.uvs[i + 1] = new Vector2(0, 1); mb.uvs[i + 2] = new Vector2(1, 1); mb.uvs[i + 3] = new Vector2(1, 0);
        }

        /// <summary>Lastra ritagliata sulla sagoma del segnale: fronte verso chi arriva, retro grigio.
        /// lati: 3 triangolo, -3 triangolo rovesciato, 4 quadrato, 2 pannello stretto (ZTL), 8 stop, 12 tondo.</summary>
        static void Lastra(MeshBuilder fronte, MeshBuilder retro, Vector3 c, Vector3 verso, Vector3 destra, float largo, float alto, int lati, Rect uv)
        {
            int n = Mathf.Abs(lati) == 3 ? 3 : lati == 2 ? 4 : lati, a = fronte.vertices.Count, b = retro.vertices.Count;
            for (int i = 0; i < n; i++)
            {
                // in senso orario visto da chi legge, nella casella da -0,5 a 0,5
                float g = (lati == 8 ? i + 0.5f : i) * Mathf.PI * 2f / n;
                Vector2 q = lati == 3 ? new Vector2(i == 0 ? 0f : i == 1 ? 0.49f : -0.49f, i == 0 ? 0.457f : -0.393f)
                    : lati == -3 ? new Vector2(i == 0 ? 0f : i == 1 ? -0.49f : 0.49f, i == 0 ? -0.457f : 0.393f)
                    : n == 4 ? new Vector2(i == 0 || i == 3 ? -1f : 1f, i < 2 ? 1f : -1f) * 0.492f
                    : new Vector2(Mathf.Sin(g), Mathf.Cos(g)) * (lati == 8 ? 0.53f : 0.495f);
                if (lati == 2) q.x *= 0.65f;
                Vector3 p = c + destra * (q.x * largo) + Vector3.up * (q.y * alto);
                fronte.vertices.Add(p); fronte.normals.Add(-verso);
                fronte.uvs.Add(new Vector2(uv.x + (q.x + 0.5f) * uv.width, uv.y + (q.y + 0.5f) * uv.height));
                retro.vertices.Add(p + verso * 0.015f); retro.normals.Add(verso); retro.uvs.Add(Vector2.zero);
                if (i < 2) continue;
                fronte.triangles.Add(a); fronte.triangles.Add(a + i - 1); fronte.triangles.Add(a + i);
                retro.triangles.Add(b); retro.triangles.Add(b + i); retro.triangles.Add(b + i - 1);
            }
        }
    }
}
