using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La campagna salentina: uliveti secolari (molti seccati dalla Xylella), muretti a secco
    /// lungo le strade e "pajare" (furnieddhri), le capanne coniche in pietra a secco.
    /// </summary>
    public static class CountrysideGenerator
    {
        public static void Build(SalentoWorld world, MeshBatcher solid, MeshBatcher deco, SalentoMaterials m,
            System.Random rng, int groves, float deadRatio)
        {
            System.Func<float> R = () => (float)rng.NextDouble();

            // campagna divisa in blocchi da 600 m (Unity non disegna quelli fuori inquadratura)
            var cs = new ChunkedBatcher(world.transform, "Campagna", true);
            var cd = new ChunkedBatcher(world.transform, "Campagna_foglie", false);
            // modelli da Tools/modelli/props_campagna.py (se ci sono)
            var props = PropLibrary.Load(m);
            var healthy = props.Variants("ulivo_").FindAll(n => !n.Contains("secco"));
            var deadOnes = props.Variants("ulivo_secco_");
            var pajare = props.Variants("pajara_");

            // --- muretti a secco ai lati delle strade extraurbane, con varchi per i poderi
            foreach (var entry in world.Roads2D)
            {
                var road = entry.road;
                var line = entry.line;
                if (road.kind == "statale" || road.kind == "superstrada" || road.kind == "rampa" || road.kind == "ferrovia") continue; // niente muretti
                for (int i = 0; i < line.Count - 1; i++)
                {
                    Vector2 a = line[i], b = line[i + 1];
                    Vector2 dir = (b - a);
                    float len = dir.magnitude;
                    if (len < 1f) continue;
                    dir /= len;
                    Vector2 side = new Vector2(dir.y, -dir.x) * (road.width * 0.5f + 2.5f);
                    for (int s = -1; s <= 1; s += 2)
                    {
                        float t = 0f;
                        while (t < len)
                        {
                            float seg = 8f + R() * 22f;
                            float gap = R() < 0.25f ? 6f : 0f;
                            float segLen = Mathf.Min(seg, len - t);
                            Vector2 mid = a + dir * (t + segLen * 0.5f) + side * s;
                            Vector3 mid3 = new Vector3(mid.x, 0, mid.y);
                            // all'incrocio con un'altra strada il muretto si interrompe (dalla sua dista 2,5 m)
                            bool strada = false;
                            for (float u = -0.5f; u <= 0.5f && !strada; u += 3f / Mathf.Max(segLen, 3f))
                                strada = world.DistanceToNearestRoad(mid + dir * (segLen * u), out _) < 2.2f;
                            if (!strada && segLen > 2f && world.IsOnLand(mid3) && !world.IsInsideAnyTown(mid, 10f) && !world.IsInsidePoiClearance(mid))
                            {
                                float yaw = Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg;
                                // muretto a secco: sezione a trapezio con la texture delle pietre
                                cs.At(mid3).Get(m.PietraSeccaDi(mid3)).AddWall(mid3, segLen, yaw, 0.85f, 0.5f, 0.9f + R() * 0.35f);
                            }
                            t += seg + gap;
                        }
                    }
                }
            }

            Bounds bounds = new Bounds();
            foreach (var v in world.Coast2D) bounds.Encapsulate(new Vector3(v.x, 0, v.y));

            // --- con l'uso del suolo vero: uliveti e campi dove ci sono le colture, pini nelle pinete, lecci nella macchia
            if (Suolo.Caricato)
            {
                int alberi = Pianta(world, props, healthy, deadOnes, pajare, cs, cd, rng, deadRatio, bounds);
                Debug.Log($"[Salento] Campagna: {alberi} alberi dall'uso del suolo");
                // erba, cespugli e sassi: solo attorno alla camera, in gioco
                if (Application.isPlaying && world.GetComponent<DettagliCampagna>() == null)
                {
                    world.gameObject.AddComponent<DettagliCampagna>().Init(world, m);
                    // muretti, vigne, orti, casolari, pali della luce: campo per campo attorno alla camera
                    world.gameObject.AddComponent<Campi>().Init(world, m, props);
                }
                cs.Flush();
                cd.Flush();
                return;
            }

            // --- senza: uliveti sparsi vicino a strade e paesi (dove passa il giocatore), a file regolari

            int placed = 0, attempts = 0;
            while (placed < groves && attempts++ < groves * 20)
            {
                Vector2 c = new Vector2(Mathf.Lerp(bounds.min.x, bounds.max.x, R()), Mathf.Lerp(bounds.min.z, bounds.max.z, R()));
                Vector3 c3 = new Vector3(c.x, 0, c.y);
                if (!world.IsOnLand(c3)) continue;
                float roadDist = world.DistanceToNearestRoad(c, out _);
                if (roadDist < 12f || roadDist > 900f) continue;
                if (world.IsInsideAnyTown(c, 30f) || world.IsInsidePoiClearance(c, 30f)) continue;

                // zone "colpite": macchie di ulivi secchi, come nel Salento di oggi
                bool sickZone = Mathf.PerlinNoise(c.x * 0.0004f + 50f, c.y * 0.0004f + 50f) < deadRatio + 0.2f;
                float yaw = R() * 90f;
                Quaternion q = Quaternion.Euler(0, yaw, 0);
                int rows = 3 + rng.Next(4), cols = 3 + rng.Next(5);
                const float spacing = 10f;
                for (int ix = 0; ix < cols; ix++)
                for (int iz = 0; iz < rows; iz++)
                {
                    Vector3 tp = c3 + q * new Vector3((ix - cols * 0.5f) * spacing + R() * 2f, 0, (iz - rows * 0.5f) * spacing + R() * 2f);
                    Vector2 tp2 = new Vector2(tp.x, tp.z);
                    if (!world.IsOnLand(tp) || world.DistanceToNearestRoad(tp2, out _) < 6f) continue;
                    bool dead = sickZone && R() < 0.75f;
                    var list = dead ? deadOnes : healthy;
                    if (list.Count > 0)
                        props.AddInstanced(list[rng.Next(list.Count)], tp, R() * 360f, Vector3.one * (0.8f + R() * 0.4f), 900f);
                    else
                        Olive(cd.At(tp), cs.At(tp), m, tp, R(), dead);
                }

                // una pajara ogni tanto, ai margini del podere
                if (R() < 0.15f)
                {
                    Vector3 pp = c3 + q * new Vector3(cols * spacing * 0.5f + 7f, 0, 0);
                    if (pajare.Count > 0)
                        props.Add(pajare[rng.Next(pajare.Count)], cs.At(pp), cd.At(pp), pp, R() * 360f, 1f);
                    else
                        Pajara(cs.At(pp), m, pp);
                }

                placed++;
            }

            cs.Flush();
            cd.Flush();
        }

        public const float Campo = 160f;
        static Texture2D s_mappaCampi;

        /// <summary>Numero fra 0 e 1 fisso per il campo (colonna, riga) e per il seme: tipo di campo, tinta.</summary>
        public static float Sorte(int cx, int cz, int seme)
        {
            uint h = (uint)(cx * 73856093) ^ (uint)(cz * 19349663) ^ (uint)(seme * 83492791);
            h ^= h >> 13; h *= 0x5bd1e995; h ^= h >> 15;
            return (h & 0xffffff) / 16777216f;
        }

        /// <summary>Il campo è un seminativo (terra lavorata, alberi solo sul bordo)? Altrimenti è un uliveto.</summary>
        public static bool Seminativo(int cx, int cz) => Sorte(cx, cz, 1) > 0.6f;

        /// <summary>
        /// Alberi secondo l'uso del suolo, a campi da 160 m. Nelle colture: uliveti a file (sani o seccati dalla
        /// Xylella), più radi dove la campagna si apre, e seminativi con gli alberi solo lungo i bordi. Pini fitti
        /// nelle pinete, lecci bassi nella macchia, alberi sparsi negli incolti e nella terra senza dati: da nessuna
        /// parte resta il vuoto. Tutto in instancing; la collisione dei tronchi la crea DettagliCampagna attorno alla camera.
        /// Passa allo shader del terreno la mappa dei campi (seminativo o no, tinta).
        /// </summary>
        // ponytail: alberi fissi per tutta la mappa (64 byte l'uno); a zone attorno al giocatore se la RAM non basta
        static int Pianta(SalentoWorld world, PropLibrary props, System.Collections.Generic.List<string> sani,
            System.Collections.Generic.List<string> secchi, System.Collections.Generic.List<string> pajare,
            ChunkedBatcher cs, ChunkedBatcher cd, System.Random rng, float deadRatio, Bounds bounds)
        {
            const float Passo = 20f, Mezzo = Campo * 0.5f, Giro = Campo * 0.75f;
            System.Func<float> R = () => (float)rng.NextDouble();
            var pini = props.Variants("pino_");
            var lecci = props.Variants("leccio_");
            int cx0 = Mathf.FloorToInt(bounds.min.x / Campo), cz0 = Mathf.FloorToInt(bounds.min.z / Campo);
            int ncx = Mathf.CeilToInt(bounds.max.x / Campo) - cx0, ncz = Mathf.CeilToInt(bounds.max.z / Campo) - cz0;
            var campi = new Color32[ncx * ncz];
            int n = 0;
            for (int iz = 0; iz < ncz; iz++)
            for (int ix = 0; ix < ncx; ix++)
            {
                int cx = cx0 + ix, cz = cz0 + iz;
                bool seminativo = Seminativo(cx, cz);
                campi[iz * ncx + ix] = new Color32((byte)(seminativo ? 255 : 0), (byte)(Sorte(cx, cz, 2) * 255f), 0, 255);
                Vector3 c = new Vector3((cx + 0.5f) * Campo, 0, (cz + 0.5f) * Campo);
                Quaternion q = Quaternion.Euler(0, Sorte(cx, cz, 3) * 90f, 0);
                bool malato = Mathf.PerlinNoise(c.x * 0.0004f + 50f, c.z * 0.0004f + 50f) < deadRatio + 0.2f;
                bool uliveto = false;
                // casolari, pozzi, menhir... e i campi senza alberi in mezzo (vigne, serre, pannelli): gli alberi ci girano attorno
                bool punto = Campi.Punto(world, cx, cz, out Vector3 pp, out float pr, out _, out _);
                bool pieno = seminativo && Campi.UsoDi(cx, cz) <= Campi.Uso.Solare;
                // controlli costosi una volta per campo: albero per albero solo dove servono davvero
                Vector2 c2 = new Vector2(c.x, c.z);
                bool vicinoPaese = world.IsInsideAnyTown(c2, 30f + Giro), vicinoLuogo = world.IsInsidePoiClearance(c2, 4f + Giro);
                bool vicinoStrada = world.DistanceToNearestRoad(c2, out _) < 35f + Giro;
                // le file girano col campo: la griglia sborda e si tengono i punti dentro il campo
                for (float lz = -Campo * 0.72f; lz < Campo * 0.72f; lz += Passo)
                for (float lx = -Campo * 0.72f; lx < Campo * 0.72f; lx += Passo)
                {
                    float r = R(), r2 = R(), r3 = R(), jx = R() - 0.5f, jz = R() - 0.5f;
                    Vector3 p = c + q * new Vector3(lx, 0, lz);
                    float bordo = Mezzo - Mathf.Max(Mathf.Abs(p.x - c.x), Mathf.Abs(p.z - c.z));   // distanza dal confine del campo
                    if (bordo < 0f) continue;
                    if (punto && (p - pp).sqrMagnitude < (pr + 5f) * (pr + 5f)) continue;
                    if (pieno && bordo >= 12f && Suolo.Classe(p.x, p.z) == Suolo.Coltura) continue;
                    // la campagna si apre e si chiude: macchie larghe 300-400 m più o meno fitte
                    float fitto = Mathf.PerlinNoise(p.x * 0.0028f + 9f, p.z * 0.0028f + 3f);
                    int classe = Suolo.Classe(p.x, p.z);
                    System.Collections.Generic.List<string> scelta;
                    float scala = 0.8f + r2 * 0.4f, sparso = 5f;
                    switch (classe)
                    {
                        case Suolo.Coltura:
                            if (seminativo)
                            {
                                // terra lavorata: un filare sul confine, e ogni tanto un albero rimasto in mezzo
                                if (!(bordo < 12f && r3 < 0.55f) && r3 > 0.03f) continue;
                                scelta = r < 0.8f ? sani : lecci;
                            }
                            else
                            {
                                if (r3 > Mathf.Lerp(0.5f, 1.05f, fitto)) continue;
                                scelta = malato && r < 0.75f ? secchi : sani;
                                uliveto = true;
                            }
                            break;
                        case Suolo.Pineta: scelta = pini; scala = 0.75f + r2 * 0.55f; sparso = 14f; break;
                        case Suolo.Macchia: if (r3 > 0.7f) continue; scelta = lecci; scala = 0.45f + r2 * 0.4f; sparso = 14f; break;
                        case Suolo.Incolto: if (r3 > 0.06f + 0.2f * fitto) continue; scelta = r < 0.4f ? secchi : r < 0.7f ? sani : lecci; scala = 0.5f + r2 * 0.5f; sparso = 16f; break;
                        case Suolo.Terra: if (r3 > 0.05f + 0.3f * fitto) continue; scelta = r < 0.65f ? sani : r < 0.85f ? lecci : pini; sparso = 16f; break;
                        default: continue;   // spiaggia, roccia
                    }
                    if (scelta == null || scelta.Count == 0) continue;
                    // nelle pinete due pini per punto: bosco fitto
                    for (int copia = classe == Suolo.Pineta ? 2 : 1; copia > 0; copia--)
                    {
                        Vector3 tp = p + new Vector3(jx * sparso + (copia - 1) * Passo * 0.5f, 0, jz * sparso + (copia - 1) * Passo * 0.5f);
                        Vector2 tp2 = new Vector2(tp.x, tp.z);
                        if (!world.IsOnLand(tp) || (vicinoPaese && world.IsInsideAnyTown(tp2, 30f)) || (vicinoLuogo && world.IsInsidePoiClearance(tp2, 4f))) continue;
                        float strada = vicinoStrada ? world.DistanceToNearestRoad(tp2, out _) : 999f;
                        if (strada < 6f) continue;
                        string nome = scelta[(n + copia) % scelta.Count];
                        // da lontano (e via dalla strada) uno su tre: il campo resta leggibile senza disegnare tutti gli alberi
                        props.AddInstanced(nome, tp, r * 360f, Vector3.one * scala, strada < 35f || n % 3 == 0 ? 900f : 450f);
                        n++;
                    }
                }
                // una pajara ogni tanto, al centro di un uliveto
                if (uliveto && R() < 0.04f && !punto && pajare.Count > 0 && Suolo.Classe(c.x, c.z) == Suolo.Coltura
                    && world.IsOnLand(c) && !world.IsInsideAnyTown(c2, 30f) && world.DistanceToNearestRoad(c2, out _) > 12f)
                    props.Add(pajare[n % pajare.Count], cs.At(c), cd.At(c), c, R() * 360f, 1f);
            }
            // un texel per campo, senza filtro: ogni campo ha la sua terra e la sua tinta (shader Salento/Terreno)
            var mappa = new Texture2D(ncx, ncz, TextureFormat.RGBA32, false, true) { name = "mappa_campi", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Point };
            mappa.SetPixels32(campi);
            mappa.Apply(false, true);
            s_mappaCampi = mappa;   // tenuta: Resources.UnloadUnusedAssets butta le texture che conosce solo lo shader
            Shader.SetGlobalTexture("_SalentoCampi", mappa);
            Shader.SetGlobalVector("_SalentoCampiRect", new Vector4(cx0 * Campo, cz0 * Campo, 1f / (ncx * Campo), 1f / (ncz * Campo)));
            return n;
        }

        public static void Olive(MeshBatcher deco, MeshBatcher solid, SalentoMaterials m, Vector3 p, float r01, bool dead)
        {
            float trunkH = 1.6f + r01 * 1.2f;
            // tronco contorto: due cilindri leggermente sfalsati
            solid.Get(m.Tronco).AddCylinder(p, 0.45f + r01 * 0.25f, trunkH * 0.6f, 6, 0.35f, false);
            deco.Get(m.Tronco).AddCylinder(p + new Vector3(0.15f, trunkH * 0.6f, 0.1f), 0.32f, trunkH * 0.5f, 5, 0.25f, false);
            Vector3 top = p + Vector3.up * trunkH;
            if (dead)
            {
                // rami spogli e grigi
                deco.Get(m.UlivoSecco).AddBox(top, new Vector3(2.8f, 0.25f, 0.25f), r01 * 180f);
                deco.Get(m.UlivoSecco).AddBox(top + Vector3.up * 0.4f, new Vector3(0.25f, 0.25f, 2.4f), r01 * 90f);
            }
            else
            {
                float s = 3.2f + r01 * 1.6f;
                deco.Get(m.Ulivo).AddBox(top, new Vector3(s, 1.8f, s * 0.8f), r01 * 90f);
                deco.Get(m.Ulivo).AddBox(top + Vector3.up * 0.9f, new Vector3(s * 0.7f, 1.2f, s * 0.9f), r01 * 90f + 40f);
            }
        }

        public static void Pine(MeshBatcher deco, MeshBatcher solid, SalentoMaterials m, Vector3 p, float h)
        {
            // pino domestico ("a ombrello"), tipico delle pinete costiere: modello vero (Tools/modelli/alberi_citta.py) se c è
            var lib = OsmTownBuilder.Lib(m);
            int k = Mathf.Abs(Mathf.RoundToInt(p.x * 7.3f + p.z * 3.1f));
            if (lib.Has("pino_1")) { lib.Add(k % 2 == 0 ? "pino_1" : "pino_2", solid, deco, p, k % 360, h / 12f); return; }
            solid.Get(m.Tronco).AddCylinder(p, 0.35f, h, 5, 0.25f, false);
            deco.Get(m.Pino).AddCylinder(p + Vector3.up * (h - 1f), h * 0.45f, 1.2f, 10, h * 0.35f);
            deco.Get(m.Pino).AddCylinder(p + Vector3.up * (h + 0.2f), h * 0.35f, 1.0f, 10, 0f);
        }

        public static void Pajara(MeshBatcher solid, SalentoMaterials m, Vector3 p)
        {
            // tronco di cono a gradoni in pietra a secco
            var pietra = m.PietraSeccaDi(p);
            solid.Get(pietra).AddCylinder(p, 4f, 2.5f, 12, 3.4f);
            solid.Get(pietra).AddCylinder(p + Vector3.up * 2.5f, 3.1f, 1.6f, 12, 2.2f);
            solid.Get(pietra).AddCylinder(p + Vector3.up * 4.1f, 2f, 1f, 12, 1.2f);
        }
    }
}
