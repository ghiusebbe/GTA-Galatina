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

            // --- muretti a secco ai lati delle strade: solo nei tratti scelti da Tools/bordi_strade.py, il resto è aperto sui campi
            foreach (var (line, lato, da, a) in world.Muretti)
            {
                var stile = new Muretto.Stile(rng);
                var sez = Superstrada.Tratto(line, da, a, 40f);
                for (int i = 1; i < sez.Count; i++)
                {
                    Vector3 p = sez[i - 1].c + sez[i - 1].r * lato, q = sez[i].c + sez[i].r * lato, mid = (p + q) * 0.5f;
                    if (!world.IsOnLand(p) || !world.IsOnLand(q) || world.IsInsidePoiClearance(new Vector2(mid.x, mid.z))) continue;
                    Muretto.Tratto(cs.At(mid), props, m, p, q, rng, stile, i == 1, i == sez.Count - 1);
                }
            }

            Bounds bounds = new Bounds();
            foreach (var v in world.Coast2D) bounds.Encapsulate(new Vector3(v.x, 0, v.y));

            // --- con l'uso del suolo vero: uliveti e campi dove ci sono le colture, pini nelle pinete, lecci nella macchia
            if (Suolo.Caricato)
            {
                int alberi = Pianta(world, m, props, healthy, deadOnes, pajare, cs, cd, rng, deadRatio, bounds);
                Debug.Log($"[Salento] Campagna: {alberi} alberi dall'uso del suolo");
                // erba, cespugli e sassi: solo attorno alla camera, in gioco
                if (Application.isPlaying && world.GetComponent<DettagliCampagna>() == null)
                    world.gameObject.AddComponent<DettagliCampagna>().Init(world, m);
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

        static Texture2D s_mappaCampi;

        /// <summary>
        /// Alberi secondo l'uso del suolo, campo per campo (Campi: misure e orientamento irregolari). Nelle colture:
        /// uliveti a file parallele al campo (sani o seccati dalla Xylella), più radi dove la campagna si apre, e
        /// seminativi con gli alberi solo su qualche lato. Pini fitti nelle pinete, lecci bassi nella macchia, alberi
        /// sparsi negli incolti e nella terra senza dati: da nessuna parte resta il vuoto. Tutto in instancing; la
        /// collisione dei tronchi la crea DettagliCampagna attorno alla camera.
        /// Passa allo shader del terreno la mappa dei campi.
        /// </summary>
        // ponytail: alberi fissi per tutta la mappa (64 byte l'uno); a zone attorno al giocatore se la RAM non basta
        static int Pianta(SalentoWorld world, SalentoMaterials m, PropLibrary props, System.Collections.Generic.List<string> sani,
            System.Collections.Generic.List<string> secchi, System.Collections.Generic.List<string> pajare,
            ChunkedBatcher cs, ChunkedBatcher cd, System.Random rng, float deadRatio, Bounds bounds)
        {
            const float Passo = 22f, Orlo = 5f;   // fra un albero e l'altro; dal confine
            System.Func<float> R = () => (float)rng.NextDouble();
            var pini = props.Variants("pino_");
            var lecci = props.Variants("leccio_");
            var campi = new Campi(bounds, p => world.DistanceToNearestRoad(p, out _, out var lungo) < 700f ? lungo : Vector2.zero);
            int n = 0;
            campi.Ognuno((campo, bordoContrada) =>
            {
                Vector2 c2 = campo.centro;
                Vector3 c = new Vector3(c2.x, 0, c2.y);
                float giro = Mathf.Sqrt(campo.mezzoU * campo.mezzoU + campo.mezzoV * campo.mezzoV);
                bool sbieco = bordoContrada(c2) < giro + Orlo;       // tagliato dal confine della contrada
                bool malato = Mathf.PerlinNoise(c.x * 0.0004f + 50f, c.z * 0.0004f + 50f) < deadRatio + 0.2f;
                // casolari, pozzi, menhir... e i campi senza alberi in mezzo (vigne, serre, pannelli): gli alberi ci girano attorno
                bool punto = Colture.Punto(world, campo, bordoContrada, out Vector3 casa, out float largo, out _, out _);
                bool pieno = campo.seminativo && Colture.UsoDi(campo) <= Colture.Uso.Fieno;
                // controlli costosi una volta per campo: albero per albero solo dove servono davvero
                bool vicinoPaese = world.IsInsideAnyTown(c2, 30f + giro), vicinoLuogo = world.LuogoVicino(c2, 4f + giro);
                bool vicinoStrada = world.DistanceToNearestRoad(c2, out _) < 35f + giro;

                // una pajara ogni tanto, nell'angolo di un uliveto
                Vector2 pajara = campo.Punto(campo.mezzoU - 8f, campo.mezzoV - 8f);
                Vector3 pp = new Vector3(pajara.x, 0, pajara.y);
                bool conPajara = !punto && !campo.seminativo && R() < 0.015f && pajare.Count > 0 && campo.mezzoU > 25f && campo.mezzoV > 20f
                    && bordoContrada(pajara) > 9f && Suolo.Classe(pp.x, pp.z) == Suolo.Coltura && world.IsOnLand(pp)
                    && !world.IsInsideAnyTown(pajara, 30f) && !world.IsInsidePoiClearance(pajara, 8f) && !Confine.Occupato(pajara, 8f) && world.DistanceToNearestRoad(pajara, out _) > 12f;
                if (conPajara) props.Add(pajare[n % pajare.Count], cs.At(pp), cd.At(pp), pp, R() * 360f, 1f);

                // le file seguono il campo e lo riempiono da un confine all'altro
                int nu = Mathf.Max(1, Mathf.RoundToInt((campo.mezzoU - Orlo) * 2f / Passo) + 1), nv = Mathf.Max(1, Mathf.RoundToInt((campo.mezzoV - Orlo) * 2f / Passo) + 1);
                for (int iv = 0; iv < nv; iv++)
                for (int iu = 0; iu < nu; iu++)
                {
                    float r = R(), r2 = R(), r3 = R(), jx = R() - 0.5f, jz = R() - 0.5f;
                    float pu = nu > 1 ? Mathf.Lerp(Orlo - campo.mezzoU, campo.mezzoU - Orlo, iu / (nu - 1f)) : 0f;
                    float pv = nv > 1 ? Mathf.Lerp(Orlo - campo.mezzoV, campo.mezzoV - Orlo, iv / (nv - 1f)) : 0f;
                    Vector2 q = campo.Punto(pu, pv);
                    if (sbieco && bordoContrada(q) < Orlo + 2f) continue;
                    if (conPajara && (q - pajara).sqrMagnitude < 81f) continue;
                    Vector3 p = new Vector3(q.x, 0, q.y);
                    if (punto && (p - casa).sqrMagnitude < (largo + 5f) * (largo + 5f)) continue;
                    // la campagna si apre e si chiude: macchie larghe 300-400 m più o meno fitte
                    float fitto = Mathf.PerlinNoise(p.x * 0.0028f + 9f, p.z * 0.0028f + 3f);
                    int classe = Suolo.Classe(p.x, p.z);
                    System.Collections.Generic.List<string> scelta;
                    float scala = 0.8f + r2 * 0.4f, sparso = 5f;
                    switch (classe)
                    {
                        case Suolo.Coltura:
                            if (campo.seminativo)
                            {
                                // terra lavorata: i filari sul confine, e ogni tanto un albero rimasto in mezzo
                                if (!((campo.FilareV && iv == 0) || (campo.FilareU && iu == 0)) && (pieno || r3 > 0.03f)) continue;
                                if (r3 > 0.75f) continue;
                                scelta = r < 0.8f ? sani : lecci;
                                sparso = 4f;
                            }
                            else
                            {
                                if (r3 > Mathf.Lerp(0.5f, 1.05f, fitto)) continue;
                                scelta = malato && r < 0.75f ? secchi : sani;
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
                        // mai a cavallo del confine: lì c'è il muretto
                        float largoU = Mathf.Max(0f, campo.mezzoU - 2.5f), largoV = Mathf.Max(0f, campo.mezzoV - 2.5f);
                        Vector2 tp2 = campo.Punto(Mathf.Clamp(pu + jx * sparso + (copia - 1) * Passo * 0.5f, -largoU, largoU),
                                                  Mathf.Clamp(pv + jz * sparso + (copia - 1) * Passo * 0.5f, -largoV, largoV));
                        if (sbieco && bordoContrada(tp2) < Orlo + 1f) continue;
                        Vector3 tp = new Vector3(tp2.x, 0, tp2.y);
                        if (!world.IsOnLand(tp) || (vicinoPaese && world.IsInsideAnyTown(tp2, 30f)) || (vicinoLuogo && world.IsInsidePoiClearance(tp2, 4f))) continue;
                        float strada = vicinoStrada ? world.DistanceToNearestRoad(tp2, out _) : 999f;
                        if (strada < 6f || Spiagge.Asciutta(tp2.x, tp2.y) || Confine.Occupato(tp2, 3f)) continue;
                        string nome = scelta[(n + copia) % scelta.Count];
                        // da lontano (e via dalla strada) uno su tre: il campo resta leggibile senza disegnare tutti gli alberi
                        props.AddInstanced(nome, tp, r * 360f, Vector3.one * scala, strada < 35f || n % 3 == 0 ? 900f : 450f);
                        n++;
                    }
                }
            });
            world.Campi = campi;
            s_mappaCampi = campi.Mappa();   // tenuta: Resources.UnloadUnusedAssets butta le texture che conosce solo lo shader
            Shader.SetGlobalTexture("_SalentoCampi", s_mappaCampi);
            Shader.SetGlobalVector("_SalentoCampiRect", campi.Rect);
            // muretti veri sui confini dei campi: solo attorno alla camera, in gioco
            if (Application.isPlaying && world.GetComponent<MurettiCampi>() == null)
                world.gameObject.AddComponent<MurettiCampi>().Init(world, m, campi);
            // vigne, orti, casolari, pali della luce: lo stesso
            if (Application.isPlaying && world.GetComponent<Colture>() == null)
                world.gameObject.AddComponent<Colture>().Init(world, props, campi);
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
