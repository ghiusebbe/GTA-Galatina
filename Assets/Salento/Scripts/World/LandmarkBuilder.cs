using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Monumenti e luoghi speciali, in versione "low poly" riconoscibile:
    /// chiese in pietra leccese, la Guglia di Soleto, castelli, il faro di Leuca, porti, masserie...
    /// Sono segnaposto: si possono sostituire con modelli veri mettendo un prefab in
    /// Resources/Salento/Landmarks/&lt;id del POI&gt;.prefab (viene usato al posto della forma generata), oppure un modello
    /// della libreria (Resources/Salento/Props/&lt;modello&gt;.json, fatto da uno script Python senza Blender).
    /// </summary>
    public static class LandmarkBuilder
    {
        // I materiali degli FBX arrivano con smoothness 0.5: la pietra riflette il cielo e diventa grigio-azzurra.
        // Copia per materiale (condivisa fra tutti i monumenti) con la lucidità giusta per il nome.
        static readonly System.Collections.Generic.Dictionary<Material, Material> s_opachi =
            new System.Collections.Generic.Dictionary<Material, Material>();

        static Material[] Opachi(Material[] mats)
        {
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m == null || !m.HasProperty("_Glossiness")) continue;
                if (!s_opachi.TryGetValue(m, out var c))
                {
                    c = new Material(m) { name = m.name };
                    string n = m.name;
                    float g = n.StartsWith("vetr") ? 0.85f
                            : n.StartsWith("marmo") || n.StartsWith("oro") ? 0.45f
                            : n.StartsWith("ferro") || n.StartsWith("bronzo") || n.StartsWith("cera") ? 0.3f
                            : 0.08f;
                    c.SetFloat("_Glossiness", g);
                    s_opachi[m] = c;
                }
                mats[i] = c;
            }
            return mats;
        }

        /// <summary>Dimentica le copie: quelle dei monumenti ancora caricati restano vive nei loro Renderer, le altre le
        /// libera Resources.UnloadUnusedAssets (finché stanno in una variabile statica Unity le tiene in memoria).</summary>
        internal static void DimenticaOpachi() => s_opachi.Clear();

        /// <summary>Alberi e arredi della libreria attorno a un modello 3D (campo "arredi" del luogo): così i pini di una
        /// villetta sono gli stessi delle pinete, disegnati in instancing, e non pesano dentro il modello.</summary>
        /// <param name="paese">se c'è, gli arredi che hanno delle lanterne (campo "luci" del pezzo) si accendono la sera coi lampioni di quel paese</param>
        /// <param name="fondi">niente instancing: tutto nelle mesh dei due batcher (per i gruppi che si accendono e si spengono, CambiLuogo)</param>
        internal static void Arredi(string elenco, Vector3 p, Quaternion r, MeshBatcher solid, MeshBatcher deco, SalentoMaterials m, bool fondi = false,
            string paese = null)
        {
            if (string.IsNullOrEmpty(elenco)) return;
            var lib = OsmTownBuilder.Lib(m);
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            var stile = System.Globalization.NumberStyles.Float;
            foreach (string voce in elenco.Split(';'))
            {
                int i = voce.IndexOf(':');
                if (i <= 0) continue;
                string nome = voce.Substring(0, i).Trim();
                string[] n = voce.Substring(i + 1).Split(',');
                if (n.Length < 2 || !lib.Has(nome)) continue;
                if (!float.TryParse(n[0], stile, inv, out float x) || !float.TryParse(n[1], stile, inv, out float z)) continue;
                float s = 1f;
                if (n.Length > 2 && (!float.TryParse(n[2], stile, inv, out s) || s <= 0f)) s = 1f;
                Vector3 q = p + r * new Vector3(x, 0f, z);
                float yaw = Mathf.Abs(Mathf.RoundToInt(q.x * 7.3f + q.z * 3.1f)) % 360;
                if (n.Length > 3 && float.TryParse(n[3], stile, inv, out float giro)) yaw = r.eulerAngles.y + giro;
                if (n.Length > 4 && float.TryParse(n[4], stile, inv, out float su)) q.y += su;     // su un'aiuola o una roccia del modello
                lib.Add(nome, solid, deco, q, yaw, s, fondi: fondi);
                if (paese != null)
                    foreach (var l in lib.Luci(nome)) Lampioni.AddTesta(paese, q + Quaternion.Euler(0f, yaw, 0f) * l * s);
            }
        }

        /// <summary>I muretti a secco del luogo (campo "muretti"): ogni spezzata ha il suo stile e finisce con le sue testate.</summary>
        static void Muretti(PoiData poi, Vector3 p, Quaternion r, MeshBatcher solid, SalentoMaterials m)
        {
            if (string.IsNullOrEmpty(poi.muretti)) return;
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            var stile = System.Globalization.NumberStyles.Float;
            var lib = OsmTownBuilder.Lib(m);
            var rng = new System.Random(SalentoWorld.Hash(poi.id));
            int tinta = rng.Next(3);        // la stessa pietra per tutto il luogo
            foreach (string spezzata in poi.muretti.Split('|'))
            {
                var punti = new System.Collections.Generic.List<Vector3>();
                foreach (string voce in spezzata.Split(';'))
                {
                    string[] n = voce.Split(',');
                    if (n.Length == 2 && float.TryParse(n[0], stile, inv, out float x) && float.TryParse(n[1], stile, inv, out float z))
                        punti.Add(p + r * new Vector3(x, 0f, z));
                }
                var muro = new Muretto.Stile(rng, tinta);
                for (int i = 1; i < punti.Count; i++)
                    Muretto.Tratto(solid, lib, m, punti[i - 1], punti[i], rng, muro, i == 1, i == punti.Count - 1);
            }
        }

        public static void Build(SalentoWorld world, PoiData poi, Vector3 p, Quaternion r,
            MeshBatcher solid, MeshBatcher deco, SalentoMaterials m)
        {
            // modello 3D (prefab o FBX in Resources/Salento/Landmarks/<id>)
            var prefab = Resources.Load<GameObject>("Salento/Landmarks/" + poi.NomeModello);
            if (prefab != null)
            {
                var go = Object.Instantiate(prefab, Rilievo.A(p), r * Quaternion.Euler(0, poi.modelYaw, 0), world.BuildParent);   // p è in piano
                go.name = poi.name;
                // senza collider si passerebbe attraverso i muri: uno per ogni pezzo del modello
                // (prefab fatto a mano, senza collider: se il modello ha il pezzo "<id>_collider" fa da collisione lui e non si disegna)
                if (go.GetComponentInChildren<Collider>() == null)
                {
                    bool haCollider = false;
                    foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                        if (mf.name.EndsWith("_collider")) haCollider = true;
                    foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                    {
                        if (haCollider && !mf.name.EndsWith("_collider")) continue;
                        mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
                        var disegno = mf.GetComponent<Renderer>();
                        if (haCollider && disegno != null) disegno.enabled = false;
                    }
                }
                // RAM: i pezzi che si disegnano e basta (LOD) non servono in memoria, restano sulla scheda video.
                // Il pezzo che fa da collisione no: la fisica lo deve ancora leggere.
                if (Application.isPlaying)
                {
                    var fisica = new System.Collections.Generic.HashSet<Mesh>();
                    foreach (var mc in go.GetComponentsInChildren<MeshCollider>(true)) fisica.Add(mc.sharedMesh);
                    foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
                        if (mf.sharedMesh != null && mf.sharedMesh.isReadable && !fisica.Contains(mf.sharedMesh))
                            mf.sharedMesh.UploadMeshData(true);
                }
                if (Ferrovia.EStazione(poi)) Ferrovia.Stazione(world, poi, p, r);
                Arredi(poi.arredi, p, go.transform.rotation, solid, deco, m, paese: poi.town);
                CambiLuogo.Crea(poi, p, go.transform.rotation, world.BuildParent, m);
                Muretti(poi, p, go.transform.rotation, solid, m);
                var rends = go.GetComponentsInChildren<Renderer>();
                foreach (var rr in rends) rr.sharedMaterials = Opachi(rr.sharedMaterials);
                // punti luce del modello (oggetti "luce_..." esportati da Blender): luci calde, per gli interni
                bool interno = false;
                foreach (var t in go.GetComponentsInChildren<Transform>())
                {
                    if (!t.name.StartsWith("luce")) continue;
                    if (!interno && rends.Length > 0)
                    {
                        // interno = sagoma del modello senza i 2 m esterni (gradini, protiro), in coordinate locali
                        interno = true;
                        var lb = new Bounds(go.transform.InverseTransformPoint(rends[0].bounds.center), Vector3.zero);
                        foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                        {
                            var rb = mf.sharedMesh.bounds;
                            for (int k = 0; k < 8; k++)
                                lb.Encapsulate(go.transform.InverseTransformPoint(mf.transform.TransformPoint(new Vector3(
                                    (k & 1) == 0 ? rb.min.x : rb.max.x, (k & 2) == 0 ? rb.min.y : rb.max.y, (k & 4) == 0 ? rb.min.z : rb.max.z))));
                        }
                        lb.Expand(new Vector3(-4f, 0f, -4f));
                        SalentoAtmosphere.Interni.Add((go.transform, lb));
                    }
                    var l = t.gameObject.AddComponent<Light>();
                    l.type = LightType.Point;
                    l.range = 14f;
                    l.intensity = 1.3f;
                    l.color = new Color(1f, 0.86f, 0.62f);
                    l.shadows = LightShadows.None;
                }
                if (Application.isPlaying && poi.faro != null && poi.faro.periodo > 0f)
                    LuceFaro.Crea(go.transform, poi.faro);
                Fontana.Crea(go.transform, poi.fontana, m);
                Laghi.Crea(poi.id, poi.lago, Rilievo.A(p), r, world.BuildParent, m);
                return;
            }

            // modello della libreria: fuso nelle mesh del paese come le case, quindi segue il terreno e si spegne da lontano
            var libreria = string.IsNullOrEmpty(poi.modello) ? null : OsmTownBuilder.Lib(m);
            if (libreria != null && libreria.Has(poi.modello))
            {
                if (poi.rigido) MeshBatcher.Ancora(Rilievo.Quota(p.x, p.z));
                libreria.Add(poi.modello, solid, deco, p, r.eulerAngles.y + poi.modelYaw, 1f, fondi: true);
                MeshBatcher.FineAncora();
                foreach (var l in libreria.Luci(poi.modello)) Lampioni.AddTesta(poi.town, p + r * l);
                if (Ferrovia.EStazione(poi)) Ferrovia.Stazione(world, poi, p, r);
                Arredi(poi.arredi, p, r, solid, deco, m, paese: poi.town);
                CambiLuogo.Crea(poi, p, r, world.BuildParent, m);
                Muretti(poi, p, r, solid, m);
                Cascata.Crea(p, r, world.BuildParent, poi.cascata, m);
                return;
            }

            float yaw = r.eulerAngles.y;
            var P = new Placer(p, r);

            switch (poi.landmark)
            {
                case "insegna":
                    // edificio vero (da OpenStreetMap o da un modello 3D): aggiungiamo solo l'insegna (logo o nome)
                    if (!Logo(world, poi.id, P.L(0, 4.5f, -1.5f), r, 5f))
                        Sign(world, poi.name, P.L(0, 5f, -1.5f), r);
                    break;

                case "negozio":
                {
                    if (world.NegozioSuMonumento(p)) break;   // niente vetrina addosso a un monumento
                    // locale al piano terra di un edificio esistente: il punto è sulla facciata, rivolto alla strada
                    Color c;
                    if (string.IsNullOrEmpty(poi.color) || !ColorUtility.TryParseHtmlString(poi.color, out c))
                        c = new Color(0.65f, 0.15f, 0.15f);
                    var tenda = m.Tela(poi.color ?? "", c);
                    // vetrina con cornice, porta a vetri e scaffali (Tools/modelli/vetrine.py); se manca, le scatole di prima
                    if (poi.garage)
                    {
                        // officina: al posto della vetrina una serranda da cui si entra con l'auto, con stipiti e architrave
                        float lp = Salento.Missions.OfficinaGarage.LargaPorta, ap = Salento.Missions.OfficinaGarage.AltaPorta;
                        foreach (float sx in new[] { -1f, 1f })
                            P.Box(deco, m.PietraLeccese, sx * (lp / 2f + 0.17f), -0.1f, 0.34f, ap + 0.3f, 0.3f);
                        P.Box(deco, m.PietraLeccese, 0, -0.1f, lp + 0.68f, 0.3f, 0.3f, ap);
                        if (Application.isPlaying) Salento.Missions.OfficinaGarage.Crea(world, poi, p, r * Vector3.back, m);
                    }
                    else
                    {
                    var libV = OsmTownBuilder.Lib(m);
                    string vName = (poi.id.GetHashCode() & 1) == 0 ? "vetrina_1" : "vetrina_2";
                    if (libV.Has(vName)) libV.Add(vName, deco, deco, P.L(0, 0, 0), yaw + 180f, 1f);
                    else
                    {
                        P.Box(deco, m.Infisso, -1.5f, -0.08f, 1.3f, 2.3f, 0.16f);
                        P.Box(deco, m.Vetro, 1.3f, -0.07f, 2.4f, 1.7f, 0.12f, 0.5f);
                    }
                    // tenda inclinata sotto l'insegna (dal muro a 2.5 m giù fino a 2.15 m, sporge 1.1 m) vista da sopra e da sotto, con le guance
                    // righe color crema, o del colore delle scritte se la tenda è già chiara
                    var righe = c.grayscale < 0.7f ? m.TelaChiara : m.Tela(poi.signTesto ?? "scura", ParseColor(poi.signTesto, new Color(0.35f, 0.2f, 0.15f)));
                    SiepiTende.AddTenda(deco.Get(tenda), deco.Get(righe), P.L(0, 2.5f, -0.2f), r * Vector3.right, r * Vector3.back,
                        2.7f, 1.1f, 0.35f, 0.28f, SiepiTende.Seme(p));
                    Dehors(world, poi, P, yaw, deco, m);
                    }
                    if (!Bandiera(world, poi.id, P, deco, m) && !Logo(world, poi.id, P.L(0, 3.1f, -0.1f), r, 3.2f))
                    {
                        if (!string.IsNullOrEmpty(poi.signTitolo))
                            ComposedSign(world, poi, P, r, deco, m);
                        else
                            Sign(world, ShortName(poi), P.L(0, 3.1f, -0.15f), r);
                    }
                    break;
                }

                case "piazza":
                    deco.Get(m.Basolato).AddCylinder(p + Vector3.up * 0.02f, poi.clearRadius * 0.9f, 0.06f, 24);
                    // colonna o fontana al centro
                    solid.Get(m.PietraLeccese).AddBox(p, new Vector3(3f, 1.2f, 3f), yaw);
                    solid.Get(m.PietraLeccese).AddCylinder(p + Vector3.up * 1.2f, 0.8f, poi.id == "lecce_santoronzo" ? 22f : 6f, 10);
                    deco.Get(m.Ferro).AddCylinder(p + Vector3.up * (poi.id == "lecce_santoronzo" ? 23.2f : 7.2f), 0.5f, 2f, 6);
                    // panchine
                    for (int i = 0; i < 6; i++)
                    {
                        Quaternion q = Quaternion.Euler(0, i * 60f, 0);
                        solid.Get(m.PietraLeccese).AddBox(p + q * new Vector3(0, 0, poi.clearRadius * 0.6f), new Vector3(3f, 0.5f, 0.7f), i * 60f);
                    }
                    break;

                case "chiesa":
                    P.Box(solid, m.PietraLeccese, 0, 8, 16, 14, 26);          // navata
                    P.Box(solid, m.PietraLeccese, 0, -5.5f, 20, 19, 2);        // facciata barocca
                    P.Box(deco, m.PietraLeccese, 0, -6.2f, 6, 4, 1, 19);       // timpano
                    P.Box(solid, m.PietraLeccese, 11, 16, 6, 34, 6);           // campanile
                    deco.Get(m.PietraLeccese).AddCylinder(P.L(11, 34, 16), 2.8f, 5, 8, 0f);
                    P.Box(deco, m.Legno, 0, -6.6f, 3.2f, 5.5f, 0.3f);          // portone
                    Sign(world, poi.name, P.L(0, 15.5f, -7f), r);
                    break;

                case "basilica":
                    P.Box(solid, m.PietraLeccese, 0, 12, 22, 17, 40);
                    P.Box(solid, m.PietraLeccese, 0, -8.5f, 26, 24, 3);
                    solid.Get(m.PietraLeccese).AddCylinder(P.L(0, 17, 24), 7f, 6f, 16);
                    deco.Get(m.Lastrico).AddCylinder(P.L(0, 23, 24), 7f, 6f, 16, 1f);
                    // rosone
                    deco.Get(m.Vetro).AddCylinder(P.L(0, 14, -10.1f), 3f, 0.3f, 16);
                    P.Box(deco, m.Legno, 0, -10.2f, 4f, 7f, 0.3f);
                    Sign(world, poi.name, P.L(0, 21, -10.4f), r);
                    break;

                case "cappella":
                    P.Box(solid, m.PietraLeccese, 0, 0, 8, 9, 10);
                    deco.Get(m.PietraLeccese).AddCylinder(P.L(0, 9, 0), 3.5f, 3f, 8, 0f);
                    P.Box(deco, m.Legno, 0, -5.1f, 2f, 3.2f, 0.2f);
                    // il pozzo di San Paolo, cui si attribuiva l'acqua che guariva i tarantati
                    solid.Get(m.PietraSecca).AddCylinder(P.L(-7, 0, -3), 1.1f, 1f, 10);
                    Sign(world, poi.name, P.L(0, 10.5f, -5.3f), r);
                    break;

                case "guglia":
                    // Guglia di Raimondello Orsini del Balzo, ~45 m: secondo la leggenda costruita in una notte dai diavoli
                    P.Box(solid, m.PietraLeccese, 0, 0, 10, 14, 10);
                    P.Box(solid, m.PietraLeccese, 0, 0, 8.5f, 11, 8.5f, 14);
                    P.Box(solid, m.PietraLeccese, 0, 0, 7, 9, 7, 25);
                    P.Box(solid, m.PietraLeccese, 0, 0, 5.5f, 5, 5.5f, 34);
                    solid.Get(m.PietraLeccese).AddCylinder(P.L(0, 39, 0), 3.6f, 7f, 8, 0f);
                    Sign(world, poi.name, P.L(0, 4, -5.2f), r);
                    break;

                case "castello":
                    float s = poi.clearRadius * 0.75f;
                    P.Box(solid, m.Tufo, 0, -s, 2 * s, 12, 3);
                    P.Box(solid, m.Tufo, 0, s, 2 * s, 12, 3);
                    P.Box(solid, m.Tufo, -s, 0, 3, 12, 2 * s);
                    P.Box(solid, m.Tufo, s, 0, 3, 12, 2 * s);
                    for (int i = 0; i < 4; i++)
                    {
                        float x = (i % 2 == 0 ? -1 : 1) * s, z = (i < 2 ? -1 : 1) * s;
                        solid.Get(m.Tufo).AddCylinder(P.L(x, 0, z), 6f, 16f, 14, 5.5f);
                    }
                    // ingresso (varco nel muro sud coperto da un ponte)
                    P.Box(deco, m.Legno, 0, -s - 4f, 5, 0.4f, 8, 0.2f);
                    Sign(world, poi.name, P.L(0, 13, -s - 1.6f), r);
                    break;

                case "faro":
                    // Faro di Santa Maria di Leuca: ~47 m, sulla punta "de finibus terrae"
                    P.Box(solid, m.Calce, 0, 0, 14, 6, 10);
                    solid.Get(m.Faro).AddCylinder(P.L(0, 6, 0), 3.4f, 40f, 12, 2.6f);
                    deco.Get(m.Ferro).AddCylinder(P.L(0, 46, 0), 3.4f, 0.6f, 12);
                    deco.Get(m.Vetro).AddCylinder(P.L(0, 46.6f, 0), 2.2f, 3f, 12);
                    deco.Get(m.Ferro).AddCylinder(P.L(0, 49.6f, 0), 2.6f, 2f, 12, 0f);
                    var light = new GameObject("Luce del faro").AddComponent<Light>();
                    light.transform.SetParent(world.BuildParent, false);
                    light.transform.position = Rilievo.Su(P.L(0, 48, 0));
                    light.type = LightType.Point; light.range = 120f; light.intensity = 3f; light.color = new Color(1f, 0.95f, 0.8f);
                    light.gameObject.AddComponent<LighthouseBeacon>();
                    break;

                case "stazione":
                    P.Box(solid, m.Ocra, 0, 0, 36, 8, 9);
                    P.Box(deco, m.Lastrico, 0, 0, 37, 0.4f, 10, 8);
                    P.Box(solid, m.PietraSecca, 0, 9, 60, 0.6f, 6);             // banchina
                    for (int i = -1; i <= 1; i += 2)                            // binari
                        deco.Get(m.Ferro).AddRibbon(new[] { P.L(-400, 0, 15 + i * 0.75f), P.L(400, 0, 15 + i * 0.75f) }, 0.15f, 0.12f);
                    Sign(world, "GALATINA", P.L(0, 6.5f, -4.7f), r);
                    break;

                case "pasticceria":
                case "bar":
                case "palazzo":
                case "casa":
                case "mercato":
                case "frantoio":
                case "fornace":
                    float h = poi.landmark == "palazzo" ? 11f : poi.landmark == "frantoio" ? 3f : 7.2f;
                    var mat = poi.landmark == "palazzo" ? m.PietraLeccese : poi.landmark == "fornace" ? m.Tufo : m.Calce;
                    P.Box(solid, mat, 0, 4, 12, h, 9);
                    if (poi.landmark == "pasticceria" || poi.landmark == "bar" || poi.landmark == "mercato")
                        SiepiTende.AddTenda(deco.Get(m.Tende[0]), deco.Get(m.TelaChiara), P.L(0, 3.2f, -0.1f), r * Vector3.right, r * Vector3.back,
                            5f, 2.2f, 0.45f, 0.28f, SiepiTende.Seme(p));   // tenda sul marciapiede
                    if (poi.landmark == "fornace")
                        solid.Get(m.Tufo).AddCylinder(P.L(4, h, 6), 1f, 10f, 8, 0.7f);
                    if (poi.landmark == "frantoio")
                        P.Box(deco, m.PietraSecca, 0, -1f, 3f, 0.3f, 2f);       // scala che scende nell'ipogeo
                    P.Box(deco, m.Infisso, 0, -0.55f, 2.2f, 2.6f, 0.15f);
                    if (!Logo(world, poi.id, P.L(0, 3.9f, -0.62f), r, 6f))
                        Sign(world, ShortName(poi), P.L(0, 3.6f, -0.7f), r);
                    break;

                case "masseria":
                    // masseria fortificata: corpo principale, torre colombaia, muro di cinta
                    TownGenerator.Wall(solid.Get(m.PietraSecca), p, 46, 40, yaw, 3.2f);
                    P.Box(solid, m.Calce, 0, 8, 22, 8, 12);
                    P.Box(solid, m.Calce, -14, 10, 8, 13, 8);
                    P.Box(deco, m.Legno, 0, -20.4f, 4f, 3f, 0.6f);               // portale
                    Sign(world, ShortName(poi), P.L(0, 3.8f, -20.8f), r);
                    break;

                case "porto":
                    // nei paesi coi porti veri (Tools/porti.py) banchine e barche ci sono già: qui solo l'insegna
                    if (string.IsNullOrEmpty(poi.town) || !world.TryGetOsmTown(poi.town, out var porto) || porto.costa == null || porto.costa.Count == 0)
                        Porti.Approdo(world.BuildParent, p, r * Vector3.forward, solid, m, OsmTownBuilder.Lib(m));
                    Sign(world, poi.name, P.L(0, 2.5f, 0), r);
                    break;

                case "aeroporto":
                    Aeroporto.Costruisci(world, p, solid, deco, m);
                    break;

                case "pista":
                    PistaGuerra.Costruisci(world, p, m);
                    break;

                case "cava":
                    // cava di pietra: blocchi squadrati accatastati e pareti di tufo.
                    // Le dodici pareti si toccano: l'ingresso è quella che manca, dal lato dove guarda il luogo
                    // ("heading" come per le facciate: 0 = sud, 90 = ovest)
                    var rng = new System.Random(SalentoWorld.Hash(poi.id));
                    float ingresso = yaw + 180f;
                    for (int i = 0; i < 40; i++)
                    {
                        float a = (float)rng.NextDouble() * 360f, d = 15f + (float)rng.NextDouble() * (poi.clearRadius - 18f);
                        Vector3 bp = p + Quaternion.Euler(0, a, 0) * new Vector3(0, 0, d);
                        int stack = 1 + rng.Next(3);
                        if (Mathf.Abs(Mathf.DeltaAngle(a, ingresso)) < 22f) continue;   // la corsia dall'ingresso al centro resta libera
                        for (int k = 0; k < stack; k++)
                            solid.Get(m.Tufo).AddBox(bp + Vector3.up * (k * 1.05f), new Vector3(2.5f, 1f, 1.2f), a);
                    }
                    for (int i = 0; i < 12; i++)
                    {
                        if (Mathf.Abs(Mathf.DeltaAngle(i * 30f, ingresso)) < 15f) continue;   // l'ingresso
                        Quaternion q = Quaternion.Euler(0, i * 30f, 0);
                        solid.Get(m.Tufo).AddBox(p + q * new Vector3(0, 0, poi.clearRadius), new Vector3(poi.clearRadius * 0.55f, 9f, 4f), i * 30f);
                    }
                    break;

                case "pineta":
                    var rng2 = new System.Random(SalentoWorld.Hash(poi.id));
                    for (int i = 0; i < 70; i++)
                    {
                        float a = (float)rng2.NextDouble() * 360f, d = (float)rng2.NextDouble() * poi.clearRadius * 1.4f;
                        Vector3 tp = p + Quaternion.Euler(0, a, 0) * new Vector3(0, 0, d);
                        if (!world.IsOnLand(tp)) continue;
                        CountrysideGenerator.Pine(deco, solid, m, tp, 8f + (float)rng2.NextDouble() * 6f);
                    }
                    break;

                case "quercia":
                    solid.Get(m.Tronco).AddCylinder(p, 1.6f, 6f, 10, 1.2f);
                    deco.Get(m.Pino).AddCylinder(p + Vector3.up * 5f, 13f, 4f, 14, 9f);
                    deco.Get(m.Pino).AddCylinder(p + Vector3.up * 9f, 9f, 3f, 14, 0f);
                    Sign(world, poi.name, p + Vector3.up * 2.5f + r * new Vector3(0, 0, -2f), r);
                    break;

                case "giardino":
                    TownGenerator.Wall(solid.Get(m.Calce), p, poi.clearRadius * 1.6f, poi.clearRadius * 1.6f, yaw, 1.2f);
                    for (int i = 0; i < 10; i++)
                        CountrysideGenerator.Pine(deco, solid, m, p + Quaternion.Euler(0, i * 36f, 0) * new Vector3(0, 0, poi.clearRadius * 0.55f), 9f);
                    break;

                case "porta":
                    P.Box(solid, m.PietraLeccese, -5, 0, 4, 14, 4);
                    P.Box(solid, m.PietraLeccese, 5, 0, 4, 14, 4);
                    P.Box(solid, m.PietraLeccese, 0, 0, 14, 6, 4, 8);
                    P.Box(deco, m.PietraLeccese, 0, 0, 8, 3, 3, 14);
                    Sign(world, poi.name, P.L(0, 15, -2.2f), r);
                    break;
            }
        }

        static readonly string[] Ristoro = { "bar", "caff", "café", "pasticceria", "gelateria", "pizzeria", "ristorante",
            "trattoria", "osteria", "enoteca", "pub", "bistrot", "panificio", "rosticceria" };

        /// <summary>Bar e ristoranti: due tavolini sotto la tenda e la lavagnetta col menù, se lì non passa la strada.</summary>
        static void Dehors(SalentoWorld world, PoiData poi, Placer P, float yaw, MeshBatcher deco, SalentoMaterials m)
        {
            string n = (poi.name ?? "").ToLowerInvariant();
            bool ristoro = false;
            foreach (var r in Ristoro) if (n.StartsWith(r)) { ristoro = true; break; }
            if (!ristoro) return;
            var lib = OsmTownBuilder.Lib(m);
            bool Libero(Vector3 q) => !world.IsOnTownRoad(new Vector2(q.x, q.z), 0.4f);
            foreach (float x in new[] { -1.6f, 1.6f })
            {
                Vector3 q = P.L(x, 0f, -1.5f);
                if (Libero(q) && lib.Has("tavolino_bar")) lib.Add("tavolino_bar", deco, deco, q, yaw + 90f, 1f);
            }
            Vector3 lv = P.L(-3.4f, 0f, -0.7f);
            if (Libero(lv) && lib.Has("lavagnetta")) lib.Add("lavagnetta", deco, deco, lv, yaw + 180f, 1f);
        }

        static string ShortName(PoiData poi)
        {
            string n = poi.name;
            int i = n.IndexOf(" (");
            return (i > 0 ? n.Substring(0, i) : n).ToUpperInvariant();
        }

        static Texture2D s_iconAtlas;
        static Material s_iconMaterial;
        const int IconColumns = 8, IconRows = 4;

        static Color ParseColor(string hex, Color fallback) =>
            !string.IsNullOrEmpty(hex) && ColorUtility.TryParseHtmlString(hex, out var c) ? c : fallback;

        /// <summary>
        /// Insegna montata dal gioco: pannello col colore del locale, bordo e testi col colore del testo,
        /// icona dalla griglia _icone.png. Niente immagini per locale: 1.500 insegne pesano pochissimo.
        /// </summary>
        static void ComposedSign(SalentoWorld world, PoiData poi, Placer P, Quaternion r, MeshBatcher deco, SalentoMaterials m)
        {
            Color bg = ParseColor(poi.color, new Color(0.15f, 0.25f, 0.4f));
            Color fg = ParseColor(poi.signTesto, Color.white);
            P.Box(deco, m.Get("insegna_bordo_" + poi.signTesto, fg), 0, -0.05f, 3.34f, 1.14f, 0.06f, 2.53f);
            P.Box(deco, m.Get("insegna_fondo_" + poi.color, bg), 0, -0.08f, 3.2f, 1.0f, 0.08f, 2.6f);

            var root = new GameObject("Insegna " + poi.name);
            root.transform.SetParent(world.BuildParent, false);
            root.transform.SetPositionAndRotation(Rilievo.Su(P.L(0, 0, -0.13f)), r);

            string titolo = poi.signTitolo ?? "";
            float fit = Mathf.Min(1f, 12f / Mathf.Max(1, titolo.Length));
            Text(root.transform, poi.signNome, new Vector3(0.38f, 3.44f, 0), 0.024f, fg);
            Text(root.transform, titolo, new Vector3(0.38f, 3.13f, 0), 0.05f * fit, fg);
            float fitMotto = Mathf.Min(1f, 30f / Mathf.Max(1, (poi.signMotto ?? "").Length));
            Text(root.transform, poi.signMotto, new Vector3(0.38f, 2.81f, 0), 0.018f * fitMotto, fg);
            Icon(root.transform, poi.icon, new Vector3(-1.18f, 3.1f, 0), 0.72f, fg);
        }

        internal static Transform Text(Transform parent, string text, Vector3 localPos, float charSize, Color color)
        {
            if (string.IsNullOrEmpty(text)) return null;
            EnsureFont();
            var go = new GameObject("Testo");
            go.layer = MeshBatcher.LayerDettagli;   // le scritte delle insegne si disegnano solo da vicino
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            var tm = go.AddComponent<TextMesh>();
            tm.text = text;
            tm.anchor = TextAnchor.MiddleCenter;
            tm.alignment = TextAlignment.Center;
            tm.fontSize = 64;
            tm.characterSize = charSize;
            tm.color = color;
            if (s_font != null)
            {
                tm.font = s_font;
                if (s_matScritte == null) s_matScritte = new Material(Resources.Load<Shader>("Salento/Scritta")) { mainTexture = s_font.material.mainTexture, name = "scritte" };
                go.GetComponent<MeshRenderer>().sharedMaterial = s_matScritte;
            }
            return go.transform;
        }

        internal static void Icon(Transform parent, int index, Vector3 localPos, float size, Color color)
        {
            if (s_iconAtlas == null)
            {
                s_iconAtlas = Resources.Load<Texture2D>("Salento/Insegne/_icone");
                if (s_iconAtlas == null) return;
                var sh = Shader.Find("Sprites/Default") ?? Shader.Find("Unlit/Transparent");
                s_iconMaterial = new Material(sh) { mainTexture = s_iconAtlas, name = "icone_insegne" };
            }
            index = Mathf.Clamp(index, 0, IconColumns * IconRows - 1);
            float u0 = (index % IconColumns) / (float)IconColumns, u1 = u0 + 1f / IconColumns;
            float v1 = 1f - (index / IconColumns) / (float)IconRows, v0 = v1 - 1f / IconRows;
            float h = size * 0.5f;
            var mesh = new Mesh { name = "icona" };
            mesh.vertices = new[] { new Vector3(-h, -h, 0), new Vector3(h, -h, 0), new Vector3(h, h, 0), new Vector3(-h, h, 0) };
            mesh.uv = new[] { new Vector2(u0, v0), new Vector2(u1, v0), new Vector2(u1, v1), new Vector2(u0, v1) };
            mesh.colors = new[] { color, color, color, color };
            mesh.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            mesh.RecalculateBounds();
            var go = new GameObject("Icona");
            go.layer = MeshBatcher.LayerDettagli;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = s_iconMaterial;
        }

        static Material s_matScritte;

        static void EnsureFont()
        {
            if (s_font != null) return;
#if UNITY_2022_2_OR_NEWER
            s_font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
#else
            s_font = Resources.GetBuiltinResource<Font>("Arial.ttf");
#endif
        }

        /// <summary>
        /// Insegna con immagine: se esiste Resources/Salento/Insegne/&lt;id del luogo&gt;.png viene appesa sulla facciata.
        /// La larghezza è in metri, l'altezza segue le proporzioni dell'immagine.
        /// </summary>
        public static bool Logo(SalentoWorld world, string poiId, Vector3 pos, Quaternion rot, float width)
        {
            var tex = Resources.Load<Texture2D>("Salento/Insegne/" + poiId);
            if (tex == null) return false;

            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name = "Insegna " + poiId;
            SalentoWorld.SafeDestroy(quad.GetComponent<Collider>());
            quad.transform.SetParent(world.BuildParent, false);
            quad.transform.SetPositionAndRotation(Rilievo.Su(pos), rot);
            quad.transform.localScale = new Vector3(width, width * tex.height / Mathf.Max(1f, tex.width), 1f);
            var mat = new Material(SalentoMaterials.Insegna) { mainTexture = tex, name = "insegna_" + poiId };
            quad.GetComponent<MeshRenderer>().sharedMaterial = mat;
            return true;
        }

        /// <summary>Pixel per metro dei pannelli a bandiera (Tools/prepara_grafica.py --bandiera usa lo stesso valore).</summary>
        const float BandieraPxPerMetro = 400f;

        /// <summary>
        /// Insegna a bandiera: se esiste Resources/Salento/Insegne/&lt;id&gt;_bandiera.png il pannello dipinto sporge dal muro
        /// a sinistra della vetrina, perpendicolare alla facciata e leggibile dai due lati, appeso con due catenelle a un
        /// braccio di ferro. La misura del pannello viene dall'immagine (400 px = 1 m).
        /// </summary>
        static bool Bandiera(SalentoWorld world, string poiId, Placer P, MeshBatcher deco, SalentoMaterials m)
        {
            var tex = Resources.Load<Texture2D>("Salento/Insegne/" + poiId + "_bandiera");
            if (tex == null) return false;

            float w = tex.width / BandieraPxPerMetro, h = tex.height / BandieraPxPerMetro;
            const float x = -3.0f, zw = -0.12f, y0 = 2.75f;      // fuori dalla tenda (che va da -2.7 a 2.7), sopra i 2.5 m
            float y1 = y0 + h, zo = zw - w, yBar = y1 + 0.22f;
            // staffa: piastra al muro, braccio orizzontale, due catenelle
            P.Box(deco, m.Ferro, x, -0.02f, 0.04f, 0.55f, 0.04f, yBar - 0.4f);
            P.Box(deco, m.Ferro, x, (zw + zo) * 0.5f - 0.05f, 0.03f, 0.035f, w + 0.22f, yBar);
            foreach (float zc in new[] { zw - w * 0.18f, zo + w * 0.18f })
                P.Box(deco, m.Ferro, x, zc, 0.012f, yBar - y1, 0.012f, y1);

            // pannello: due facce con le UV scambiate, così la scritta si legge dritta da tutti e due i lati
            // vertici relativi al punto sul muro, appoggiato al terreno come le altre insegne (Rilievo.Su)
            Vector3 b = P.L(x, y0, zw);
            Vector3 W0 = Vector3.zero, W1 = P.L(x, y1, zw) - b, O0 = P.L(x, y0, zo) - b, O1 = P.L(x, y1, zo) - b;
            var mesh = new Mesh { name = "bandiera_" + poiId };
            mesh.vertices = new[] { W0, W1, O1, O0, W0, W1, O1, O0 };
            mesh.uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0),
                              new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1), new Vector2(0, 0) };
            mesh.triangles = new[] { 0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6 };
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();

            var go = new GameObject("Insegna a bandiera " + poiId);
            go.transform.SetParent(world.BuildParent, false);
            go.transform.SetPositionAndRotation(Rilievo.Su(b), Quaternion.identity);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = new Material(SalentoMaterials.Insegna) { mainTexture = tex, name = "bandiera_" + poiId };
            return true;
        }

        static Font s_font;

        /// <summary>Insegna 3D col nome del luogo.</summary>
        public static void Sign(SalentoWorld world, string text, Vector3 pos, Quaternion rot)
        {
            if (s_font == null)
            {
#if UNITY_2022_2_OR_NEWER
                s_font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
#else
                s_font = Resources.GetBuiltinResource<Font>("Arial.ttf");
#endif
            }
            var go = new GameObject("Insegna " + text);
            go.transform.SetParent(world.BuildParent, false);
            go.transform.SetPositionAndRotation(Rilievo.Su(pos), rot);
            var tm = go.AddComponent<TextMesh>();
            tm.text = text;
            tm.anchor = TextAnchor.MiddleCenter;
            tm.alignment = TextAlignment.Center;
            tm.characterSize = 0.12f;
            tm.fontSize = 48;
            tm.color = new Color(0.25f, 0.18f, 0.1f);
            if (s_font != null)
            {
                tm.font = s_font;
                go.GetComponent<MeshRenderer>().sharedMaterial = s_font.material;
            }
        }
    }

    /// <summary>Posiziona pezzi in coordinate locali del monumento (x = destra, z = dietro la facciata).</summary>
    class Placer
    {
        readonly Vector3 m_p;
        readonly Quaternion m_r;
        readonly float m_yaw;

        public Placer(Vector3 p, Quaternion r)
        {
            m_p = p; m_r = r; m_yaw = r.eulerAngles.y;
        }

        public Vector3 L(float x, float y, float z) => m_p + m_r * new Vector3(x, y, z);

        public void Box(MeshBatcher b, Material mat, float x, float z, float sx, float sy, float sz, float y = 0f) =>
            b.Get(mat).AddBox(L(x, y, z), new Vector3(sx, sy, sz), m_yaw);
    }

    /// <summary>Fa lampeggiare la luce del faro.</summary>
    public class LighthouseBeacon : MonoBehaviour
    {
        Light m_light;
        void Awake() => m_light = GetComponent<Light>();
        void Update()
        {
            if (m_light != null)
                m_light.intensity = Mathf.PingPong(Time.time * 1.5f, 1f) > 0.85f ? 6f : 0.5f;
        }
    }
}
