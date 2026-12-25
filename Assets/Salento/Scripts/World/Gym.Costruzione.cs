using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Dai pezzi di gym.json alla geometria. Le direzioni si calcolano con seno e coseno e non con Quaternion: così gli stessi conti si
    /// provano fuori da Unity (Tools/ e sessioni cloud), confrontandoli con l'anteprima di Blender.
    /// </summary>
    public static partial class Gym
    {
        /// <summary>Ogni quanti metri si ripete la texture di un materiale (come TESSUTI in Tools/anteprima_gym.py). Gli altri sono tinte unite.</summary>
        static readonly Dictionary<string, float> s_metri = new Dictionary<string, float>
        {
            { "gym_griglia", 4f }, { "gym_si", 4f }, { "gym_no", 4f }, { "tufo", 4f }, { "cordolo", 2f }, { "basolato", 5f }, { "asfalto", 10f }, { "asfalto_nuovo", 10f },
            { "sterrato", 5f }, { "sabbia", 5f }, { "terra_rossa", 8f },
        };

        static readonly Dictionary<string, Color> s_tinte = new Dictionary<string, Color>
        {
            { "ferro", new Color(0.36f, 0.37f, 0.38f) }, { "bianco", new Color(0.93f, 0.91f, 0.86f) }, { "legno", new Color(0.62f, 0.46f, 0.30f) },
            { "rosso", new Color(0.72f, 0.16f, 0.12f) }, { "scuro", new Color(0.13f, 0.12f, 0.12f) }, { "vernice", new Color(0.92f, 0.90f, 0.84f) },
            { "viola", new Color(0.52f, 0.26f, 0.62f) }, { "spenta", new Color(0.45f, 0.45f, 0.43f) },
            { "verde", new Color(0.16f, 0.72f, 0.24f) }, { "accesa_no", new Color(0.92f, 0.14f, 0.10f) },     // le lampade accese
        };

        static readonly Dictionary<string, Color> s_inchiostri = new Dictionary<string, Color>
        {
            { "scuro", new Color(0.15f, 0.12f, 0.10f) }, { "chiaro", new Color(0.96f, 0.94f, 0.88f) }, { "verde", new Color(0.16f, 0.45f, 0.20f) },
            { "rosso", new Color(0.70f, 0.13f, 0.10f) }, { "ambra", new Color(0.78f, 0.44f, 0.05f) },
        };

        static float Metri(string materiale) => s_metri.TryGetValue(materiale, out float m) ? m : 1f;

        public static Material Materiale(SalentoMaterials mats, string nome)
        {
            if (s_tinte.TryGetValue(nome, out var tinta)) return mats.Get("gym " + nome, tinta);
            var tex = Resources.Load<Texture2D>("Salento/Textures/" + nome);
            if (tex != null) tex.wrapMode = TextureWrapMode.Repeat;
            return mats.Get("gym " + nome, tex != null ? Color.white : Color.gray, 0.08f, tex);
        }

        // ------------------------------------------------------------------ forme

        /// <summary>Aggiunge un pezzo. <paramref name="origine"/> si toglie dalle posizioni: per gli oggetti che hanno il loro perno.</summary>
        public static void Aggiungi(MeshBuilder mb, Pezzo e, Vector3 origine)
        {
            float metri = Metri(e.m), a = e.r * Mathf.Deg2Rad, sen = Mathf.Sin(a), cos = Mathf.Cos(a);
            var c = V(e.p);
            // x = a destra, z = nel verso del pezzo (0 = nord, 90 = est)
            Vector3 P(float x, float y, float z) => new Vector3(c.x + x * cos + z * sen, c.y + y, c.z - x * sen + z * cos);
            int da = mb.vertices.Count;

            void Parete(Vector3 p, Vector3 q, float h)          // da p a q con chi guarda davanti: p a sinistra
            {
                float larga = new Vector2(q.x - p.x, q.z - p.z).magnitude;
                mb.QuadUV(p, p + Vector3.up * h, q + Vector3.up * h, q, 0f, larga / metri, 0f, h / metri);
            }
            void Piano(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3)      // orizzontale: la texture segue il mondo e continua da un pezzo all'altro
            {
                int i = mb.vertices.Count;
                mb.AddQuad(p0, p1, p2, p3);
                for (; i < mb.vertices.Count; i++) mb.uvs[i] = new Vector2(mb.vertices[i].x, mb.vertices[i].z) / metri;
            }

            if (e.f == "cilindro")
            {
                float r0 = e.d[0], h = e.d[1], r1 = e.d[2];
                const int lati = 16;
                for (int i = 0; i < lati; i++)
                {
                    float a0 = i * Mathf.PI * 2f / lati, a1 = (i + 1) * Mathf.PI * 2f / lati;
                    Vector3 d0 = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)), su = c + Vector3.up * h;
                    mb.QuadUV(c + d0 * r0, su + d0 * r1, su + d1 * r1, c + d1 * r0, a0 * r0 / metri, a1 * r0 / metri, 0f, h / metri);
                    int k = mb.vertices.Count;
                    mb.AddTriangle(su, su + d1 * r1, su + d0 * r1);
                    for (; k < mb.vertices.Count; k++) mb.uvs[k] = new Vector2(mb.vertices[k].x, mb.vertices[k].z) / metri;
                }
            }
            else
            {
                float x = e.d[0] * 0.5f, h = e.d[1], z = e.d[2] * 0.5f;
                Vector3 so = P(-x, 0f, -z), se = P(x, 0f, -z), ne = P(x, 0f, z), no = P(-x, 0f, z), su = Vector3.up * h;
                if (e.f == "rampa")
                {
                    Parete(ne, no, h);
                    Triangolo(mb, se, ne + su, ne, metri);
                    Triangolo(mb, so, no, no + su, metri);
                    mb.QuadUV(so, no + su, ne + su, se, 0f, e.d[0] / metri, 0f, new Vector2(e.d[2], h).magnitude / metri);
                }
                else
                {
                    Parete(so, se, h);
                    Parete(se, ne, h);
                    Parete(ne, no, h);
                    Parete(no, so, h);
                    Piano(so + su, no + su, ne + su, se + su);
                    if (c.y > 0.07f) Piano(so, se, ne, no);          // staccato da terra: si vede anche da sotto
                }
            }
            for (int i = da; i < mb.vertices.Count; i++) mb.vertices[i] -= origine;
        }

        /// <summary>Il fianco di una rampa: triangolo in piedi, con la texture misurata lungo la base.</summary>
        static void Triangolo(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, float metri)
        {
            int i = mb.vertices.Count;
            mb.AddTriangle(a, b, c);
            for (int k = i; k < i + 3; k++)
            {
                var v = mb.vertices[k];
                mb.uvs[k] = new Vector2(new Vector2(v.x - a.x, v.z - a.z).magnitude, v.y - a.y) / metri;
            }
        }

        // ------------------------------------------------------------------ dove finisce ogni pezzo

        /// <summary>Lampade, sagome e coni sono oggetti a sé; tutto il resto è geometria ferma, unita per materiale.</summary>
        public static bool OggettoASe(Pezzo e) => !string.IsNullOrEmpty(e.g) && (e.g.StartsWith("luce_") || Spostabile(e.g));
        /// <summary>Cade se lo si urta o gli si spara.</summary>
        public static bool Spostabile(string gruppo) => gruppo.StartsWith("sagoma_") || gruppo.StartsWith("cono_");
        /// <summary>Ci si cammina sopra: pavimenti e gradini bassi. Il resto per chi insegue è un muro da aggirare.</summary>
        public static bool Calpestabile(Pezzo e) => e.f != "rampa" && e.p[1] + e.d[1] < 0.12f;
        /// <summary>Vernice, targhe, riquadri disegnati: un centimetro di spessore, niente collisione.</summary>
        public static bool Sottile(Pezzo e) => e.f == "scatola" ? Mathf.Min(e.d[0], Mathf.Min(e.d[1], e.d[2])) < 0.015f : e.d[1] < 0.03f;

        /// <summary>Gli oggetti e le scritte: tutto quello che non è geometria unita.</summary>
        internal static void CostruisciNelMondo(Transform radice, SalentoMaterials mats)
        {
            Transform Cassetto(string nome) { var t = new GameObject(nome).transform; t.SetParent(radice, false); return t; }
            CostruisciOggetti(Cassetto("Oggetti"), mats);
            CostruisciScritte(Cassetto("Scritte"));
        }

        /// <summary>Le linee delle strade, con un punto in più dove un'altra strada ci finisce contro o la attraversa: la rete del traffico fa gli incroci solo
        /// dove due linee hanno un punto in comune.</summary>
        public static List<List<Vector2>> Linee(List<Strada> strade)
        {
            var linee = new List<List<Vector2>>();
            foreach (var s in strade)
            {
                var l = new List<Vector2>();
                for (int i = 0; i + 1 < s.punti.Length; i += 2) l.Add(new Vector2(s.punti[i], s.punti[i + 1]));
                linee.Add(l);
            }
            foreach (var chi in linee)
                foreach (var capo in new[] { chi[0], chi[chi.Count - 1] })
                    foreach (var altra in linee)
                    {
                        if (altra == chi || altra.Exists(p => (p - capo).sqrMagnitude < 1f)) continue;
                        for (int i = 1; i < altra.Count; i++)
                        {
                            Vector2 a = altra[i - 1], ab = altra[i] - a;
                            float t = Vector2.Dot(capo - a, ab) / ab.sqrMagnitude;
                            if (t <= 0f || t >= 1f || (a + ab * t - capo).sqrMagnitude > 0.25f) continue;
                            altra.Insert(i, capo);
                            break;
                        }
                    }
            // e dove si attraversano
            for (int a = 0; a < linee.Count; a++)
                for (int b = a + 1; b < linee.Count; b++)
                    for (int i = 1; i < linee[a].Count; i++)
                        for (int k = 1; k < linee[b].Count; k++)
                        {
                            Vector2 p = linee[a][i - 1], r = linee[a][i] - p, q = linee[b][k - 1], s = linee[b][k] - q;
                            float n = r.x * s.y - r.y * s.x;
                            if (Mathf.Abs(n) < 0.001f) continue;
                            float t = ((q.x - p.x) * s.y - (q.y - p.y) * s.x) / n, u = ((q.x - p.x) * r.y - (q.y - p.y) * r.x) / n;
                            if (t < 0.001f || t > 0.999f || u < 0.001f || u > 0.999f) continue;
                            linee[a].Insert(i, p + r * t);
                            linee[b].Insert(k, p + r * t);
                        }
            return linee;
        }

        /// <summary>I gruppi che sono oggetti a sé, col perno al centro della base.</summary>
        static void CostruisciOggetti(Transform padre, SalentoMaterials mats)
        {
            var gruppi = new Dictionary<string, List<Pezzo>>();
            foreach (var e in Leggi().pezzi)
            {
                if (!OggettoASe(e)) continue;
                if (!gruppi.TryGetValue(e.g, out var l)) gruppi[e.g] = l = new List<Pezzo>();
                l.Add(e);
            }
            s_oggetti.Clear();
            foreach (var kv in gruppi)
            {
                Vector3 perno = V(kv.Value[0].p);
                var perMateriale = new Dictionary<string, MeshBuilder>();
                foreach (var e in kv.Value)
                {
                    if (!perMateriale.TryGetValue(e.m, out var mb)) perMateriale[e.m] = mb = new MeshBuilder();
                    Aggiungi(mb, e, perno);
                }
                // una mesh sola, un pezzo per materiale
                var mesh = new Mesh { name = kv.Key, subMeshCount = perMateriale.Count };
                var tutto = new MeshBuilder();
                var tratti = new List<(int da, int quanti)>();
                var materiali = new List<Material>();
                foreach (var m in perMateriale)
                {
                    int da = tutto.triangles.Count;
                    tutto.Unisci(m.Value);
                    tratti.Add((da, tutto.triangles.Count - da));
                    materiali.Add(Materiale(mats, m.Key));
                }
                mesh.SetVertices(tutto.vertices); mesh.SetNormals(tutto.normals); mesh.SetUVs(0, tutto.uvs);
                for (int i = 0; i < tratti.Count; i++) mesh.SetTriangles(tutto.triangles, tratti[i].da, tratti[i].quanti, i);
                mesh.RecalculateBounds();

                var go = new GameObject(kv.Key);
                go.transform.SetParent(padre, false);
                go.transform.position = perno;
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterials = materiali.ToArray();
                s_oggetti[kv.Key] = go;
                if (!Spostabile(kv.Key)) continue;
                var box = go.AddComponent<BoxCollider>();
                box.center = mesh.bounds.center;
                box.size = mesh.bounds.size;
                var rb = go.AddComponent<Rigidbody>();
                rb.mass = kv.Key.StartsWith("cono_") ? 2.5f : 6f;
                rb.centerOfMass = new Vector3(0f, mesh.bounds.size.y * 0.3f, 0f);
                rb.Sleep();
            }
        }

        // ------------------------------------------------------------------ scritte

        static void CostruisciScritte(Transform padre)
        {
            var font = Resources.Load<Font>("Salento/Hud/SalentoTufo");
            var sh = Resources.Load<Shader>("Salento/Scritta");
            if (font == null || sh == null) { Debug.LogWarning("[Gym] Mancano il carattere o lo shader delle scritte"); return; }
            var mat = new Material(sh) { mainTexture = font.material.mainTexture, name = "scritte gym" };
            foreach (var e in Leggi().scritte)
            {
                var go = new GameObject("Scritta " + e.t) { layer = MeshBatcher.LayerDettagli };
                go.transform.SetParent(padre, false);
                // una scritta si legge guardando verso il suo +Z: sul muro che guarda a r, +Z entra nel muro
                var dentro = Quaternion.Euler(0f, e.r + 180f, 0f);
                go.transform.SetPositionAndRotation(V(e.p), e.terra ? Quaternion.LookRotation(Vector3.down, dentro * Vector3.forward) : dentro);
                var tm = go.AddComponent<TextMesh>();
                tm.font = font;
                tm.fontSize = 64;
                tm.anchor = TextAnchor.MiddleCenter;
                tm.alignment = TextAlignment.Center;
                tm.characterSize = e.h / 0.72f * 10f / 64f;       // e.h è l'altezza delle maiuscole
                tm.color = s_inchiostri.TryGetValue(e.c, out var c) ? c : Color.black;
                tm.text = e.t;
                var mr = go.GetComponent<MeshRenderer>();
                mr.sharedMaterial = mat;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }
    }
}
