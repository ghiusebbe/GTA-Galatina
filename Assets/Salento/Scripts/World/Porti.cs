using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I porti veri dei paesi di mare, dai dati di Tools/porti.py (OpenStreetMap e foto aerea): pontili galleggianti e
    /// moletti di pietra, barche ormeggiate e a secco, scogliere di massi, bitte lungo le banchine, fanali all'imboccatura.
    /// Il muro delle banchine e gli scogli li fa Riva. Le barche con cui si parte le mette BoatManager (Core/Boat.cs).
    /// </summary>
    public static class Porti
    {
        /// <summary>Nome del collider unico di barche e massi: ci si sbatte, ma non ci si sbarca sopra.</summary>
        public const string Urti = "Urti porto";
        const float Acqua = -0.6f, Tavolato = -0.03f;
        static readonly int[] s_facce = { 0, 2, 3, 0, 3, 1, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 6, 7, 2, 7, 3, 0, 4, 6, 0, 6, 2, 1, 3, 7, 1, 7, 5 };

        public static System.Collections.IEnumerator Costruisci(string paese, Transform parent, OsmTownData data, TownLandMask mask,
            Vector3 centro, MeshBatcher solid, SalentoMaterials mats, PropLibrary lib)
        {
            var urti = new MeshBuilder();
            var rng = new System.Random(SalentoWorld.Hash(paese) ^ 977);
            Vector2 In(float x, float y) => new Vector2(centro.x + x, centro.z + y);

            // pontili
            if (data.pontili != null)
                foreach (var p in data.pontili)
                {
                    var asse = new List<Vector2>();
                    for (int i = 0; i + 1 < p.points.Count; i += 2) asse.Add(In(p.points[i], p.points[i + 1]));
                    if (asse.Count < 2) continue;
                    if (p.width >= 3f) Moletto(asse, p.width * 0.5f, solid, mats);
                    else Pontile(asse, p.width * 0.5f, solid, mats, lib);
                }
            yield return null;

            // barche: cinque numeri l'una (modello, x, y, verso, scala)
            if (data.barche != null && data.barcheModelli != null)
                for (int i = 0; i + 4 < data.barche.Count; i += 5)
                {
                    string nome = data.barcheModelli[Mathf.Clamp((int)data.barche[i], 0, data.barcheModelli.Count - 1)];
                    var p = In(data.barche[i + 1], data.barche[i + 2]);
                    // ogni barca è carica a modo suo: qualche grado di sbandamento e un paio di centimetri di pescaggio
                    var rot = Quaternion.Euler((float)rng.NextDouble() * 2.4f - 1.2f, data.barche[i + 3], (float)rng.NextDouble() * 4f - 2f);
                    var m = Matrix4x4.TRS(new Vector3(p.x, Acqua + (float)rng.NextDouble() * 0.05f - 0.02f, p.y), rot, Vector3.one * data.barche[i + 4]);
                    SuAcqua(lib, nome, m, 420f);
                    Scatole(urti, lib.Scatole(nome), m);
                    if (i % 500 == 495) yield return null;
                }
            yield return null;

            // barche a secco: sul piazzale, la chiglia su due travetti di legno
            if (data.aSecco != null && data.aSecco.Count > 5 && data.barcheModelli != null)
            {
                var legno = solid.Get(mats.Legno);
                for (int i = 0; i + 5 < data.aSecco.Count; i += 6)
                {
                    string nome = data.barcheModelli[Mathf.Clamp((int)data.aSecco[i], 0, data.barcheModelli.Count - 1)];
                    var p = In(data.aSecco[i + 1], data.aSecco[i + 2]);
                    float verso = data.aSecco[i + 3], scala = data.aSecco[i + 4];
                    var rot = Quaternion.Euler(0f, verso, (float)rng.NextDouble() * 5f - 2.5f);
                    var qui = new Vector3(p.x, data.aSecco[i + 5], p.y);
                    lib.AddInstanced(nome, Matrix4x4.TRS(qui, rot, Vector3.one * scala), 420f, true);
                    Scatole(urti, lib.Scatole(nome), Matrix4x4.TRS(Rilievo.Su(qui), rot, Vector3.one * scala));
                    var avanti = Quaternion.Euler(0f, verso, 0f) * Vector3.forward;
                    for (int k = -1; k <= 1; k += 2)
                        legno.AddBox(new Vector3(p.x, 0f, p.y) + avanti * (k * 1.15f * scala), new Vector3(1.5f, 0.34f, 0.22f), verso);
                }
                yield return null;
            }

            // massi: tre file lungo la costa a scogliera, cinque dove la scogliera sta da sola in mezzo al mare
            var massi = lib.Variants("masso_");
            if (massi.Count > 0)
            {
                foreach (var t in mask.Costa)
                {
                    if (t.tipo != Riva.Massi) continue;
                    Massi(t.punti, new[] { (0.3f, 0.12f), (2.3f, -0.42f), (4.3f, -1.05f) }, massi, lib, rng);
                    Rilevato(urti, t.punti, s_costa);
                    yield return null;
                }
                if (data.scogliere != null)
                    foreach (var s in data.scogliere)
                    {
                        var asse = new List<Vector2>();
                        for (int i = 0; i + 1 < s.points.Count; i += 2) asse.Add(In(s.points[i], s.points[i + 1]));
                        if (asse.Count < 2) continue;
                        Massi(asse, new[] { (-4.0f, -1.3f), (-2.0f, -0.55f), (0f, 0.0f), (2.0f, -0.55f), (4.0f, -1.3f) }, massi, lib, rng);
                        Rilevato(urti, asse, s_isolata);
                    }
            }

            // bitte: ogni nove metri circa, a mezzo metro dal bordo delle banchine
            foreach (var t in mask.Costa)
            {
                if (t.tipo != Riva.Banchina) continue;
                Lungo(t.punti, 9f, 4.5f, (p, d, s) =>
                {
                    var q = p - Destra(d) * 0.27f;
                    if (SalentoWorld.Instance.IsInsidePoiClearance(q)) return;      // dove parte la passerella di un luogo
                    var su = new Vector3(q.x, 0.07f, q.y);
                    lib.AddInstanced("porto_bitta", su, 0f, Vector3.one, 130f, false);
                    Scatole(urti, lib.Scatole("porto_bitta"), Matrix4x4.Translate(Rilievo.Su(su)));
                });
            }

            // fanali: rosso a sinistra e verde a destra entrando in porto
            if (data.fanali != null)
                for (int i = 0; i + 2 < data.fanali.Count; i += 3)
                {
                    string nome = data.fanali[i + 2] < 0.5f ? "porto_fanale_rosso" : "porto_fanale_verde";
                    var p = In(data.fanali[i], data.fanali[i + 1]);
                    var su = new Vector3(p.x, 0.02f, p.y);
                    lib.AddInstanced(nome, su, 0f, Vector3.one, 700f);
                    Scatole(urti, lib.Scatole(nome), Matrix4x4.Translate(Rilievo.Su(su)));
                    foreach (var l in lib.Luci(nome)) Lampioni.AddTesta(paese, su + l);
                }

            if (urti.triangles.Count == 0) yield break;
            var go = new GameObject(Urti);
            go.transform.SetParent(parent, false);
            go.isStatic = true;
            solid.AccodaCollider(go, urti.ToMesh(Urti));
        }

        /// <summary>Approdo fuori dai paesi: un moletto di pietra con qualche gozzo su un lato. L'altro resta libero per la
        /// barca con cui si parte (Core/Boat.cs). La costa è circa quattro metri davanti a <paramref name="p"/>.</summary>
        public static void Approdo(Transform parent, Vector3 p, Vector3 mare, MeshBatcher solid, SalentoMaterials mats, PropLibrary lib)
        {
            var d = new Vector2(mare.x, mare.z).normalized;
            Vector2 In(float x, float z) => new Vector2(p.x, p.z) + Destra(d) * x + d * z;
            Moletto(new List<Vector2> { In(-4.5f, 1f), In(-4.5f, 26f) }, 1.5f, solid, mats);

            var urti = new MeshBuilder();
            var gozzi = lib.Variants("barca_gozzo_");
            var rng = new System.Random(SalentoWorld.Hash("approdo") + Mathf.RoundToInt(p.x));
            float yaw = Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg;
            for (int i = 0; i < 3 && gozzi.Count > 0; i++)
            {
                string nome = gozzi[rng.Next(gozzi.Count)];
                Vector2 q = In(-7.9f - (float)rng.NextDouble() * 0.5f, 10f + i * 6.6f);
                var m = Matrix4x4.TRS(new Vector3(q.x, Acqua, q.y), Quaternion.Euler(0f, yaw + (float)rng.NextDouble() * 12f - 6f, (float)rng.NextDouble() * 4f - 2f), Vector3.one);
                SuAcqua(lib, nome, m, 420f);
                Scatole(urti, lib.Scatole(nome), m);
            }
            if (urti.triangles.Count == 0) return;
            var go = new GameObject(Urti);
            go.transform.SetParent(parent, false);
            go.isStatic = true;
            go.AddComponent<MeshCollider>().sharedMesh = urti.ToMesh(Urti);
        }

        static Vector2 Destra(Vector2 d) => new Vector2(d.y, -d.x);

        /// <summary>Una copia a quota assoluta: l'instancing ci sommerebbe il terreno, che sotto l'acqua non c'entra.</summary>
        internal static void SuAcqua(PropLibrary lib, string nome, Matrix4x4 m, float distanza, bool ombre = true)
        {
            m.m13 -= Rilievo.Quota(m.m03, m.m23);
            lib.AddInstanced(nome, m, distanza, ombre);
        }

        internal static void Scatole(MeshBuilder mb, List<float> s, Matrix4x4 m)
        {
            if (s == null) return;
            for (int i = 0; i + 5 < s.Count; i += 6)
            {
                int o = mb.vertices.Count;
                for (int n = 0; n < 8; n++)
                    Vertice(mb, m.MultiplyPoint3x4(new Vector3(s[i] + ((n & 1) - 0.5f) * s[i + 3], s[i + 1] + ((n >> 1 & 1) - 0.5f) * s[i + 4], s[i + 2] + ((n >> 2) - 0.5f) * s[i + 5])));
                foreach (int f in s_facce) mb.triangles.Add(o + f);
            }
        }

        static void Vertice(MeshBuilder mb, Vector3 p) { mb.vertices.Add(p); mb.normals.Add(Vector3.up); mb.uvs.Add(Vector2.zero); }

        /// <summary>Cammina lungo una linea e chiama <paramref name="fai"/> ogni tanti metri (punto, direzione, metri dall'inizio).</summary>
        static void Lungo(List<Vector2> linea, float passo, float da, Action<Vector2, Vector2, float> fai)
        {
            float fatti = 0f, prossimo = da;
            for (int i = 0; i + 1 < linea.Count; i++)
            {
                Vector2 d = linea[i + 1] - linea[i];
                float l = d.magnitude;
                if (l < 0.01f) continue;
                d /= l;
                while (prossimo <= fatti + l) { fai(linea[i] + d * (prossimo - fatti), d, prossimo); prossimo += passo; }
                fatti += l;
            }
        }

        // ------------------------------------------------------------------ massi

        /// <summary>File di massi: ogni masso ha la sua forma, misura e giacitura, e sta un po' fuori posto.</summary>
        static void Massi(List<Vector2> linea, (float o, float y)[] file, List<string> forme, PropLibrary lib, System.Random rng)
        {
            float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            for (int f = 0; f < file.Length; f++)
            {
                var (o, y) = file[f];
                Lungo(linea, 2.05f, 0.3f + f * 0.9f % 2f, (p, d, s) =>
                {
                    var q = p + Destra(d) * (o + R(-0.55f, 0.55f)) + d * R(-0.6f, 0.6f);
                    // di piatto: mai dritti in piedi, girati a caso attorno alla verticale e un po' coricati
                    var rot = Quaternion.Euler(R(-24f, 24f), R(0f, 360f), R(-24f, 24f));
                    var scala = new Vector3(R(0.95f, 1.55f), R(0.75f, 1.2f), R(0.95f, 1.55f));
                    SuAcqua(lib, forme[rng.Next(forme.Count)], Matrix4x4.TRS(new Vector3(q.x, y + R(-0.2f, 0.25f), q.y), rot, scala), 380f);
                });
            }
        }

        static readonly float[] s_costa = { -1.0f, 0f, 0.1f, 0.62f, 2.4f, 0.22f, 4.3f, -0.3f, 5.8f, -3f };
        static readonly float[] s_isolata = { -5.8f, -3f, -4f, -0.75f, -2f, 0.1f, 0f, 0.62f, 2f, 0.1f, 4f, -0.75f, 5.8f, -3f };

        /// <summary>Collider dei massi: un rilevato solo sotto le punte, che si scala a piedi (sezione: metri dalla linea, quota).</summary>
        static void Rilevato(MeshBuilder mb, List<Vector2> linea, float[] sez)
        {
            int w = sez.Length / 2, off = mb.vertices.Count, n = 0;
            for (int i = 0; i < linea.Count; i++)
            {
                Vector2 d = (linea[Mathf.Min(i + 1, linea.Count - 1)] - linea[Mathf.Max(i - 1, 0)]).normalized;
                if (d == Vector2.zero) continue;
                for (int k = 0; k < w; k++) { var q = linea[i] + Destra(d) * sez[k * 2]; Vertice(mb, new Vector3(q.x, sez[k * 2 + 1], q.y)); }
                n++;
            }
            for (int s = 0; s + 1 < n; s++)
                for (int k = 0; k + 1 < w; k++)
                {
                    int a = off + s * w + k, b = a + w;
                    mb.triangles.Add(a); mb.triangles.Add(b); mb.triangles.Add(b + 1);
                    mb.triangles.Add(a); mb.triangles.Add(b + 1); mb.triangles.Add(a + 1);
                }
        }

        // ------------------------------------------------------------------ pontili

        /// <summary>Moletto di pietra: banchina tutt'attorno al suo asse, col piano a lastroni.</summary>
        static void Moletto(List<Vector2> asse, float mezzo, MeshBatcher solid, SalentoMaterials mats)
        {
            var mb = solid.Get(mats.RivaDi(Riva.Banchina));
            mb.posata = true;
            Riva.Costruisci(new List<Riva.Tratto> { Riva.Contorno(asse, mezzo, Riva.Banchina) }, (k, p) => mb, null, 1f, 0f, mezzo);
        }

        /// <summary>Pontile galleggiante: tavolato a filo della banchina, cassoni sotto, una colonnina di acqua e luce ogni tanto.</summary>
        static void Pontile(List<Vector2> asse, float mezzo, MeshBatcher solid, SalentoMaterials mats, PropLibrary lib)
        {
            var mb = solid.Get(mats.Pontile);
            var sotto = solid.Get(mats.Galleggiante);
            mb.posata = sotto.posata = true;
            var n = new Vector2[asse.Count];
            for (int i = 0; i < n.Length; i++)
            {
                Vector2 d1 = i > 0 ? (asse[i] - asse[i - 1]).normalized : (asse[1] - asse[0]).normalized;
                Vector2 d2 = i < n.Length - 1 ? (asse[i + 1] - asse[i]).normalized : d1;
                Vector2 m = Destra(d1) + Destra(d2);
                n[i] = m / Mathf.Max(m.sqrMagnitude * 0.5f, 0.5f) * mezzo;
            }
            Vector3 P(Vector2 q, float y) => new Vector3(q.x, y, q.y);
            float fatti = 0f;
            for (int i = 0; i + 1 < asse.Count; i++)
            {
                Vector2 a = asse[i], b = asse[i + 1];
                float l = (b - a).magnitude;
                // a pezzi di dodici metri, come i moduli veri: fra l'uno e l'altro una fessura
                int pezzi = Mathf.Max(1, Mathf.RoundToInt(l / 12f));
                for (int k = 0; k < pezzi; k++)
                {
                    float t0 = (float)k / pezzi, t1 = (k + 1f) / pezzi, g = k < pezzi - 1 ? 0.03f / l : 0f;
                    Vector2 c0 = Vector2.Lerp(a, b, t0), c1 = Vector2.Lerp(a, b, t1 - g), n0 = Vector2.Lerp(n[i], n[i + 1], t0), n1 = Vector2.Lerp(n[i], n[i + 1], t1 - g);
                    float u0 = (fatti + l * t0) * 0.5f, u1 = (fatti + l * t1) * 0.5f;
                    Vector3 s0 = P(c0 - n0, Tavolato), s1 = P(c1 - n1, Tavolato), r0 = P(c0 + n0, Tavolato), r1 = P(c1 + n1, Tavolato), giu = Vector3.down * 0.24f;
                    mb.QuadUV(r0, s0, s1, r1, u0, u1, 0f, 1f);                       // tavole
                    mb.QuadUV(r0 + giu, r0, r1, r1 + giu, u0, u1, 0f, 0.1f);         // fianchi
                    mb.QuadUV(s1 + giu, s1, s0, s0 + giu, u1, u0, 0f, 0.1f);
                    mb.QuadUV(r1 + giu, r1, s1, s1 + giu, u0, u0 + 1f, 0f, 0.1f);    // testate
                    mb.QuadUV(s0 + giu, s0, r0, r0 + giu, u0, u0 + 1f, 0f, 0.1f);
                }
                Vector2 d = (b - a) / Mathf.Max(l, 0.01f);
                float yaw = Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg;
                for (float s = 1.6f; s < l - 1f; s += 4f)
                    sotto.AddBox(P(a + d * s, -1.0f), new Vector3(mezzo * 1.7f, 0.76f, 2.2f), yaw);
                fatti += l;
            }
            int lato = 1;
            Lungo(asse, 12f, 7f, (p, d, s) =>
            {
                lato = -lato;
                var q = p + Destra(d) * (lato * (mezzo - 0.2f));
                var m = Matrix4x4.TRS(P(q, Tavolato), Quaternion.Euler(0f, Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg, 0f), Vector3.one);
                SuAcqua(lib, "porto_colonnina", m, 140f, false);
            });
        }
    }
}
