using System.Collections.Generic;
using Salento.Missions;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Targhe italiane con le misure vere, al posto di quelle americane dei modelli. I disegni stanno tutti in un foglio solo
    /// (Resources/Salento/targhe.png e targhe.json, da Tools/genera_targhe.py): un materiale per tutte le auto. Il tipo
    /// (moderna, bianca, nera, carabinieri...) è il campo "targa" di veicoli.json; il numero è a caso, lo stesso davanti e
    /// dietro. Dove montarle lo dice targhe_veicoli.json, misurato sui modelli da Tools/posa_targhe.py nel sistema delle
    /// ruote, come per <see cref="Stemmi"/>. Se un veicolo lì non c'è, resta la targa del suo modello.
    /// </summary>
    public static class Targhe
    {
        [System.Serializable] class Formato { public string id; public float larg, alt, raggio, spessore; }
        [System.Serializable] class Cella { public string tipo, formato, testo; public float u, v, w, h; }
        [System.Serializable] class Foglio { public List<Formato> formati; public List<Cella> targhe; }
        [System.Serializable] class Punto { public float f, u, l, pitch, fondo; public string su, formato; }
        [System.Serializable] class Voce { public int model; public Punto ant, post; }
        [System.Serializable] class Elenco { public List<Voce> veicoli; }

        const int PerAngolo = 4;   // punti per ogni angolo tondo

        static Dictionary<int, Voce> s_veicoli;
        static readonly Dictionary<string, Formato> s_formati = new Dictionary<string, Formato>();
        static readonly Dictionary<string, List<string>> s_numeri = new Dictionary<string, List<string>>();   // tipo → numeri
        static readonly Dictionary<(string tipo, string testo, string formato), Cella> s_celle =
            new Dictionary<(string tipo, string testo, string formato), Cella>();
        static readonly Dictionary<(Cella cella, int millimetri), Mesh> s_lastre = new Dictionary<(Cella cella, int millimetri), Mesh>();
        static Material s_mat, s_nascosto;

        public static void Attacca(Transform car, Transform visual, int model, string kind)
        {
            if (car == null || visual == null) return;
            Carica();
            if (!s_veicoli.TryGetValue(model, out var v)) return;
            string tipo = VehicleCatalog.GetEntry(model)?.targa;
            if (string.IsNullOrEmpty(tipo)) tipo = kind == "moto" || kind == "ape" ? "moto" : "moderna";
            if (!s_numeri.TryGetValue(tipo, out var numeri)) return;
            if (!Stemmi.Ruote(car, visual, new Vector3[4], out Vector3 c, out Vector3 fwd)) return;

            NascondiQuelleDelModello(visual);
            string numero = numeri[Random.Range(0, numeri.Count)];
            Monta(car, visual, v.ant, c, fwd, fwd, tipo, numero);
            Monta(car, visual, v.post, c, fwd, -fwd, tipo, numero);
        }

        static void Monta(Transform car, Transform visual, Punto p, Vector3 c, Vector3 fwd, Vector3 fuori, string tipo, string numero)
        {
            if (p == null || string.IsNullOrEmpty(p.su) || string.IsNullOrEmpty(p.formato)) return;   // davanti le moto non ce l'hanno
            if (!s_celle.TryGetValue((tipo, numero, p.formato), out var cella)) return;

            float a = p.pitch * Mathf.Deg2Rad;
            Vector3 n = fuori * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a);
            Vector3 destra = Vector3.Cross(Vector3.up, fwd);   // non da una ruota all'altra: nelle moto sono in fila
            Vector3 pos = c + fwd * p.f + Vector3.up * p.u + destra * p.l;

            var go = new GameObject("Targa");
            go.transform.SetPositionAndRotation(car.TransformPoint(pos),
                car.rotation * Quaternion.LookRotation(-n, Vector3.ProjectOnPlane(Vector3.up, n)));
            go.transform.SetParent(Stemmi.Deep(visual, p.su) ?? visual, true);   // cade col paraurti
            go.AddComponent<MeshFilter>().sharedMesh = Lastra(cella, p.fondo);
            var r = go.AddComponent<MeshRenderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.sharedMaterial = Materiale();
        }

        /// <summary>
        /// Via le targhe del modello: quasi sempre sono un pezzo a parte ("Targhe"); nei modelli più vecchi sono dipinte su un
        /// materiale "targa..." del paraurti, che non si può staccare e quindi si copre con un materiale che non disegna niente.
        /// </summary>
        static void NascondiQuelleDelModello(Transform visual)
        {
            foreach (var r in visual.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (r.name == "Targhe") { r.gameObject.SetActive(false); continue; }
                var mats = r.sharedMaterials;
                bool cambiati = false;
                for (int i = 0; i < mats.Length; i++)
                    if (mats[i] != null && mats[i].name.StartsWith("targa")) { mats[i] = Nascosto(); cambiati = true; }
                if (cambiati) r.sharedMaterials = mats;
            }
        }

        /// <summary>
        /// Lastra con gli angoli tondi: la faccia disegnata è in z = 0 e guarda verso -z (come il Quad di Unity), il bordo va
        /// indietro fino alla carrozzeria. Una per disegno e spessore, condivisa fra tutte le auto.
        /// </summary>
        static Mesh Lastra(Cella cella, float fondo)
        {
            var f = s_formati[cella.formato];
            float s = Mathf.Max(f.spessore, fondo);
            var chiave = (cella, Mathf.RoundToInt(s * 1000f));
            if (s_lastre.TryGetValue(chiave, out var m) && m != null) return m;

            const int giro = PerAngolo * 4;
            var vert = new Vector3[giro * 3];   // faccia, bordo davanti, bordo dietro
            var norm = new Vector3[giro * 3];
            var uv = new Vector2[giro * 3];
            for (int i = 0; i < giro; i++)
            {
                int angolo = i / PerAngolo;     // in alto a destra, in alto a sinistra, in basso a sinistra, in basso a destra
                float a = Mathf.PI / 2f * (angolo + (i % PerAngolo) / (PerAngolo - 1f));
                var dir = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f);
                var p = new Vector3((angolo == 0 || angolo == 3 ? 1f : -1f) * (f.larg / 2f - f.raggio),
                                    (angolo < 2 ? 1f : -1f) * (f.alt / 2f - f.raggio), 0f) + dir * f.raggio;
                vert[i] = vert[giro + i] = p;
                vert[giro * 2 + i] = p + Vector3.forward * s;
                norm[i] = Vector3.back;
                norm[giro + i] = norm[giro * 2 + i] = dir;
                uv[i] = uv[giro + i] = uv[giro * 2 + i] =
                    new Vector2(cella.u + cella.w * (p.x / f.larg + 0.5f), cella.v + cella.h * (p.y / f.alt + 0.5f));
            }
            var tri = new List<int>(giro * 9);
            for (int i = 1; i < giro - 1; i++) { tri.Add(0); tri.Add(i + 1); tri.Add(i); }
            for (int i = 0; i < giro; i++)
            {
                int j = (i + 1) % giro;
                tri.Add(giro + i); tri.Add(giro + j); tri.Add(giro * 2 + j);
                tri.Add(giro + i); tri.Add(giro * 2 + j); tri.Add(giro * 2 + i);
            }
            m = new Mesh { name = "Targa " + cella.testo, vertices = vert, normals = norm, uv = uv };
            m.SetTriangles(tri, 0);
            m.UploadMeshData(true);
            s_lastre[chiave] = m;
            return m;
        }

        static Material Materiale()
        {
            if (s_mat == null)
                s_mat = new Material(Resources.Load<Shader>("Salento/Mondo"))
                    { name = "targhe", mainTexture = Resources.Load<Texture2D>("Salento/targhe") };
            return s_mat;
        }

        static Material Nascosto()
        {
            if (s_nascosto == null) s_nascosto = new Material(Resources.Load<Shader>("Salento/Nascosto")) { name = "nascosto" };
            return s_nascosto;
        }

        static void Carica()
        {
            if (s_veicoli != null) return;
            s_veicoli = new Dictionary<int, Voce>();
            var foglio = Leggi<Foglio>("Salento/targhe");
            var posti = Leggi<Elenco>("Salento/targhe_veicoli");
            if (foglio?.formati == null || foglio.targhe == null || posti?.veicoli == null) return;   // restano quelle dei modelli
            foreach (var f in foglio.formati) s_formati[f.id] = f;
            foreach (var t in foglio.targhe)
            {
                s_celle[(t.tipo, t.testo, t.formato)] = t;
                if (!s_numeri.TryGetValue(t.tipo, out var l)) s_numeri[t.tipo] = l = new List<string>();
                if (!l.Contains(t.testo)) l.Add(t.testo);
            }
            foreach (var v in posti.veicoli) s_veicoli[v.model] = v;
        }

        static T Leggi<T>(string nome) where T : class
        {
            var ta = Resources.Load<TextAsset>(nome);   // targhe.json, non targhe.png: il tipo decide
            return ta != null ? JsonUtility.FromJson<T>(ta.text) : null;
        }
    }
}
