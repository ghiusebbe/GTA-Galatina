using System;
using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    // Formato prodotto da Tools/osm_to_salento.py (coordinate in metri reali rispetto al centro del paese, x = est, y = nord).
    [Serializable]
    public class OsmWay
    {
        public string kind;
        public string name;
        public float width = 7f;
        /// <summary>Larghezza del marciapiede per lato (Tools/dettagli_citta.py): 0 = niente, -1 = non misurato.</summary>
        public float marciapiede = -1f;
        /// <summary>Viabilità vera (Tools/viabilita.py): senso unico (1 nel verso dei punti, -1 al contrario), limite in km/h,
        /// zona a traffico limitato, divieto di sosta. 0 = niente.</summary>
        public int senso, limite, ztl, sosta;
        /// <summary>Di che cos'è fatta (Tools/viabilita.py): 1 = asfalto anche nel centro, 2 = chianche o cubetti anche fuori, 0 = decide il gioco.</summary>
        public int fondo;
        /// <summary>Metri di carreggiata presi dai posti auto dipinti lungo la via (Tools/segnali_minori.py): il traffico sta più al centro.</summary>
        public float stalli;
        public List<float> points = new List<float>();
    }

    /// <summary>Oggetto vero da OSM: albero, lampione, panchina, fontana, fontanella, cestino, monumento.</summary>
    [Serializable]
    public class OsmOggetto
    {
        public string kind;
        public float x, y;
        /// <summary>Solo "paraurti": da che parte finisce il binario, in gradi (0 = nord, 90 = est).</summary>
        public float verso;
        /// <summary>Solo "monumento" (Tools/monumenti.py, natura_paesi.py): caduti, statua, busto, stele, croce, colonna, obelisco, scultura, targa. Vuoto = stele.</summary>
        public string forma;
    }

    /// <summary>Verde vero dentro il paese, a quadretti (Natura.cs): classe, quanti, classe, quanti... per righe da sud a nord.</summary>
    [Serializable]
    public class OsmNatura
    {
        public float cella = 3.5f;
        public int lato;
        public List<int> tratti = new List<int>();
    }

    /// <summary>Sentiero di terra, gradini, scalinata monumentale o cascata di massi (Natura.cs).</summary>
    [Serializable]
    public class OsmSentiero
    {
        public string kind;
        public float width = 1.4f;
        /// <summary>Lo fa già il modello di un luogo: qui serve solo alla carta e a tenere libero il passaggio.</summary>
        public bool modello;
        public List<float> points = new List<float>();
    }

    /// <summary>Incrocio col semaforo (Tools/semafori.py).</summary>
    [Serializable]
    public class OsmSemaforo
    {
        public float x, y;
        /// <summary>Per ogni via che arriva: x, y della linea d'arresto, verso x, y, larghezza (negativa = senso unico), fase (0 o 1).</summary>
        public List<float> bracci = new List<float>();
    }

    /// <summary>Rampa a piedi con i parapetti: x, y e quota di ogni punto.</summary>
    [Serializable]
    public class OsmRampa
    {
        public float largo = 4f;
        public List<float> punti = new List<float>();
        /// <summary>Lato senza parapetto, perché lì c'è già un muro: -1 a sinistra scendendo, 1 a destra, 0 = parapetto da tutti e due, 2 = da nessuno.</summary>
        public int senza;
        /// <summary>Una scalinata: dove sale o scende ci sono i gradini.</summary>
        public bool gradini;
    }

    /// <summary>Catasta di blocchi di pietra accanto a una cava: x, y del centro, verso del lato lungo dei blocchi (gradi da est, antiorari),
    /// quanti blocchi in fila, quante file e quanti strati; "vecchia" = pietra annerita dalle piogge.</summary>
    [Serializable]
    public class OsmCatasta
    {
        public float x, y, giro;
        public int blocchi = 4, file = 3, alta = 2;
        public bool vecchia;
    }

    /// <summary>Porta di città: le due bocche (due punti l'una, x e y; il primo della sinistra è davanti al primo della destra),
    /// la quota della cima, la larghezza e l'altezza del passaggio a volta.</summary>
    [Serializable]
    public class OsmArco
    {
        public List<float> sinistra = new List<float>();
        public List<float> destra = new List<float>();
        public float alto, luce = 3f, passaggio = 4f;
    }

    /// <summary>Muro, siepe o recinzione (OSM barrier, muri di sostegno DBT).</summary>
    [Serializable]
    public class OsmMuro
    {
        public string kind;
        public float height = 1.8f;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmBuilding
    {
        public int levels;
        public float height;
        /// <summary>Altezze della carta tecnica (Tools/altezze_ctr.py): quota s.l.m. della gronda; 0 = altezza del DBT, che
        /// parte dal punto più basso dell'isolato. Con la gronda, height parte dalla strada davanti.</summary>
        public float gronda;
        /// <summary>Con la gronda, in pendio: altezza dal terreno più alto che ha attorno (0 = uguale a height).</summary>
        public float sopra;
        /// <summary>Numeri dei lati che sono muri in comune con la casa accanto: niente porte e finestre.</summary>
        public List<int> comuni;
        public string kind;
        public string name;
        /// <summary>Solo chiese: verso della facciata, gradi come heading (360 = sud); 0 = lo sceglie il gioco.</summary>
        public float facciata;
        /// <summary>Colore vero dell'intonaco ("#rrggbb") delle case che si riconoscono; vuoto = lo sceglie il gioco.</summary>
        public string vernice;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmArea
    {
        /// <summary>piazza, parco, campo, parcheggio, banchina (marciapiede rialzato di stazione)</summary>
        public string kind;
        public string name;
        /// <summary>Solo parcheggi: 1 = a pagamento, strisce blu.</summary>
        public int blu;
        /// <summary>Solo parcheggi: 1 = posti disegnati sulle chianche di una piazza, senza asfalto.</summary>
        public int pietra;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmTownData
    {
        public string town;
        public double centerLat;
        public double centerLon;
        public float radius;
        public List<float> lobi = new List<float>();   // vedi Zona
        public float Fuori(Vector2 dalCentro) => Zona.Fuori(radius, lobi, dalCentro);
        public bool lobiModerni;
        public float Norma(Vector2 dalCentro) => Zona.Norma(radius, lobi, dalCentro, moderno, lobiModerni);
        public bool moderno;            // vedi TownData
        public List<OsmWay> ways = new List<OsmWay>();
        public List<OsmBuilding> buildings = new List<OsmBuilding>();
        public List<OsmArea> areas = new List<OsmArea>();
        public List<OsmOggetto> oggetti = new List<OsmOggetto>();
        public List<OsmMuro> muri = new List<OsmMuro>();
        /// <summary>Rampe che scendono da un pianoro chiuso da mura (Tools/terrapieni.py).</summary>
        public List<OsmRampa> rampe = new List<OsmRampa>();
        /// <summary>I pezzi di via che passano sotto un viadotto (Tools/terrapieni.py): in "ways" lì c'è un buco, li stende Mura.cs.</summary>
        public List<OsmWay> sottovie = new List<OsmWay>();
        /// <summary>Porte della città murata (Mura.cs).</summary>
        public List<OsmArco> archi = new List<OsmArco>();
        /// <summary>Blocchi di pietra accatastati accanto alle cave (Mura.cs).</summary>
        public List<OsmCatasta> cataste = new List<OsmCatasta>();
        public List<OsmSemaforo> semafori = new List<OsmSemaforo>();
        public List<OsmSegnale> segnali = new List<OsmSegnale>();
        /// <summary>Vernice sull'asfalto, targhe sui muri e posti auto lungo le vie (x, y, verso), da Tools/segnali_minori.py.</summary>
        public List<OsmSegnale> terra = new List<OsmSegnale>();
        public List<OsmTarga> targhe = new List<OsmTarga>();
        public List<float> stalli = new List<float>();
        /// <summary>Svolte vietate: x, y di dove si arriva, dell'incrocio e di dove non si può andare.</summary>
        public List<float> svolte = new List<float>();
        /// <summary>Maschera terra/mare (solo paesi di mare): lato cella in metri, celle per lato, tratti di terra per riga.</summary>
        public float maskCell;
        public int maskSize;
        public float maskHalf;   // mezzo lato della maschera (0 = il raggio)
        public List<int> maskRuns = new List<int>();
        // riva e porti (Tools/porti.py): vedi Riva.cs, TownLandMask.cs e Porti.cs
        public List<OsmCosta> costa = new List<OsmCosta>();
        public List<int> cemento = new List<int>();
        public List<int> sabbia = new List<int>();
        public List<OsmCosta> scogliere = new List<OsmCosta>();
        public List<OsmPontile> pontili = new List<OsmPontile>();
        public List<string> barcheModelli = new List<string>();
        /// <summary>Barche ormeggiate, cinque numeri l'una: modello, x, y, verso della prua (gradi da nord), scala.</summary>
        public List<float> barche = new List<float>();
        /// <summary>Barche tirate a terra, sei numeri l'una: come sopra, più i metri dal suolo alla linea d'acqua.</summary>
        public List<float> aSecco = new List<float>();
        public List<OsmBarca> guidabili = new List<OsmBarca>();
        /// <summary>Fanali del porto: x, y, colore (0 rosso, 1 verde).</summary>
        public List<float> fanali = new List<float>();
        // verde vero (Tools/natura_paesi.py): vedi Natura.cs
        public OsmNatura natura = new OsmNatura();
        /// <summary>Alberi, quattro numeri l'uno: tipo (0 pino, 1 leccio o lentisco, 2 ulivo), x, y, larghezza della chioma.</summary>
        public List<float> piante = new List<float>();
        public List<OsmSentiero> sentieri = new List<OsmSentiero>();
    }

    /// <summary>Un tratto di costa di un solo tipo (scoglio, spiaggia, banchina, massi), con la terra a sinistra.</summary>
    [Serializable] public class OsmCosta { public string kind; public List<float> points = new List<float>(); }
    [Serializable] public class OsmPontile { public float width; public List<float> points = new List<float>(); }
    [Serializable] public class OsmBarca { public string kind; public float x, y, heading; }

    /// <summary>
    /// Costruisce un paese a partire dai dati reali di OpenStreetMap: pavimentazione urbana continua
    /// (niente terra rossa dentro l'abitato), marciapiedi, vie, piazze, parchi, binari, sagome vere degli edifici
    /// e arredo urbano salentino (lampioni, panchine, fioriere, dissuasori, tende delle botteghe, alberi).
    /// </summary>
    public static partial class OsmTownBuilder
    {
        // arredi da Resources/Salento/Props (lampioni, panchine, vasi da Poly Haven): caricati una volta per materiali
        static PropLibrary s_lib;
        static SalentoMaterials s_libMats;
        internal static PropLibrary Lib(SalentoMaterials mats)
        {
            if (s_lib == null || s_libMats != mats) { s_lib = PropLibrary.Load(mats); s_libMats = mats; }
            return s_lib;
        }

        /// <summary>Costruisce il paese a pezzi: ogni <c>yield return null</c> è un punto in cui la costruzione
        /// può fermarsi e riprendere al fotogramma dopo (vedi SalentoWorld, caricamento a zone).</summary>
        /// <summary>A che punto è la costruzione del paese: finisce nel log quando un passo dura troppo.</summary>
        public static string Fase = "";

        public static System.Collections.IEnumerator Build(SalentoWorld world, TownData town, Vector3 center, OsmTownData data,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, int seed)
        {
            var rng = new System.Random(seed);
            System.Func<float> R = () => (float)rng.NextDouble();
            // se il file OSM ha un centro diverso da quello di world.json, riallineiamo
            Vector2 shift = world.Projection.RealMetersBetween(town.lat, town.lon, data.centerLat, data.centerLon);
            float radius = data.radius > 0 ? data.radius : town.radius;
            var center2 = new Vector2(center.x, center.z);
            Fase = "suolo";

            // --- 1. pavimentazione urbana continua (copre cortili, marciapiedi, slarghi e vicoli: addio terra rossa in città)
            var natura = Natura.Carica(town.id, data, center2 + shift);
            var suolo = BuildUrbanGround(world, center, shift, radius, data, props, mats, natura);
            world.Pavimenti[town.id] = suolo;
            yield return null;
            Fase = "strade e case";

            // --- 2. piazze, parchi, parcheggi (superfici a terra sopra la pavimentazione urbana)
            var plazaAreas = new List<(string name, List<Vector3> pts)>();
            foreach (var area in data.areas)
            {
                var pts = ToPoints(area.points, center, shift);
                if (pts.Count < 3) continue;
                if (area.kind == "acqua") continue;      // il canale: lo scavano i suoi strati (Mura.cs), qui serve solo alle mappe
                if (area.kind == "banchina")
                {
                    Ferrovia.Marciapiede(buildings, mats, pts);
                    continue;
                }
                Material m = area.kind == "piazza" ? mats.Basolato
                    : area.kind == "parcheggio" ? mats.Asfalto : mats.PratoDi(pts[0]);
                // le piazze a chianche stanno sotto l'asfalto, come le vie del centro (lastricate prima)
                float y = area.kind == "piazza" ? ChiancheY + 0.004f : 0.068f;
                if (area.pietra == 0) Flat(props.Get(m), pts, y);
                if (area.kind == "parco")
                {
                    PlantTrees(world, pts, props, buildings, mats, rng, natura);
                    yield return null;   // ogni albero cerca la strada più vicina fra tutte le vie: a Lecce i parchi tutti insieme erano uno scatto
                }
                else if (area.kind == "piazza")
                    plazaAreas.Add((area.name ?? "", pts));
            }
            yield return null;

            // --- 3. vie, marciapiedi e binari
            var mbBasolato = props.Get(mats.Basolato);
            var mbLastrico = props.Get(mats.Lastrico);
            // nodi condivisi tra vie (incroci): lì il marciapiede rialzato si interrompe e fa da scivolo
            var wayPts = new List<List<Vector3>>(data.ways.Count);
            var nodi = new Dictionary<long, List<int>>();
            for (int w = 0; w < data.ways.Count; w++)
            {
                var pts = ToPoints(data.ways[w].points, center, shift);
                wayPts.Add(pts);
                if (data.ways[w].kind == "rail") continue;
                foreach (var p in pts)
                {
                    long k = NodeKey(p);
                    if (!nodi.TryGetValue(k, out var l)) nodi[k] = l = new List<int>();
                    if (!l.Contains(w)) l.Add(w);
                }
            }
            var mbCordolo = buildings.Get(mats.Cordolo);
            // anche le strade fra i paesi: niente case, alberi o muri dove entrano in paese
            var tutteVie = new List<OsmWay>(data.ways);
            var tuttiPts = new List<List<Vector3>>(wayPts);
            foreach (var (a, b, hw) in StradeVicine(world, center2, radius * 1.2f))
            {
                tutteVie.Add(new OsmWay { kind = "secondary", width = hw * 2f });
                tuttiPts.Add(new List<Vector3> { new Vector3(a.x, 0f, a.y), new Vector3(b.x, 0f, b.y) });
            }
            yield return null;
            var carreggiate = new Carreggiate(tuttiPts, tutteVie);
            yield return null;
            List<(Vector2 a, Vector2 b)> binari = null;
            for (int w = 0; w < data.ways.Count; w++)
            {
                if ((w & 7) == 7) yield return null;
                var way = data.ways[w];
                var pts = wayPts[w];
                if (pts.Count < 2) continue;
                if (way.kind == "rail")
                {
                    // di servizio: quello di corsa lo posa SalentoWorld.BuildRoads, e dove si uniscono comanda lui
                    binari ??= BinariDiCorsa(world, center2, radius * 1.2f);
                    int gia = binari.Count;
                    Ferrovia.Binario(props, Lib(mats), mats, pts, w + 1, p =>
                    {
                        var q = new Vector2(p.x, p.z);
                        for (int i = 0; i < gia; i++)
                            if ((PolygonUtil.ClosestPointOnSegment(binari[i].a, binari[i].b, q) - q).sqrMagnitude < 2.8f * 2.8f) return true;
                        return false;
                    });
                    for (int i = 1; i < pts.Count; i++) binari.Add((new Vector2(pts[i - 1].x, pts[i - 1].z), new Vector2(pts[i].x, pts[i].z)));
                    continue;
                }
                bool isPedestrian = way.kind == "pedestrian" || way.kind == "footway" || way.kind == "living_street";
                bool isTrack = way.kind == "track";
                bool vicolo = Lastricata(way, pts, center, data);
                if (!isPedestrian && !isTrack)
                {
                    // marciapiedi in pietra / lastrico sotto l'asfalto (+1.8 m per lato)
                    Vector3 mid = pts[pts.Count / 2];
                    bool historic = data.Norma(new Vector2(mid.x, mid.z) - center2) < 0.52f;
                    float marc = way.marciapiede >= 0f ? way.marciapiede : 1.8f;
                    if (vicolo)
                    {
                        // vie del centro: chianche da muro a muro, qualche cm sotto asfalto e cemento venuti dopo
                        mbBasolato.AddRibbon(pts, way.width + 2f * marc, ChiancheY, true);
                        continue;
                    }
                    if (marc > 0f)
                    {
                        (historic ? mbBasolato : mbLastrico).AddRibbon(pts, way.width + 2f * marc, 0.036f);
                        RaisedSidewalks(buildings.Get(historic ? mats.Basolato : mats.Lastrico), mbCordolo,
                            pts, way.width * 0.5f, marc, SidewalkGaps(pts, w, nodi, data.ways, marc, carreggiate),
                            way.sosta != 0 && !historic ? (props.Get(mats.RigaGialla), props.Get(mats.VerniceNera)) : default);
                    }
                }
                if (way.kind == "footway" && natura != null && natura.Attraversa(pts))
                {
                    props.Get(mats.Sterrato).AddRibbon(pts, way.width, 0.03f);   // sentiero nel bosco: terra battuta
                    continue;
                }
                float sotto = 0f;
                Material m = isPedestrian || vicolo ? mats.Basolato
                    : isTrack ? mats.Sterrato : way.fondo == 2 ? mats.Basolato : mats.AsfaltoDi(way.kind, way.name, out sotto);
                if (isPedestrian)
                {
                    props.Get(m).AddRibbon(pts, way.width, way.kind == "footway" ? ChiancheY + 0.002f : ChiancheY + 0.001f, true);
                    continue;
                }
                // l'asfalto è steso sopra: bordo verticale di 5 cm dove finisce sulle chianche o sul cemento
                props.Get(m).AddRibbon(pts, way.width, 0.056f - sotto, way.fondo == 2, isTrack ? 0f : 0.05f);
                // teste tonde dove la via tocca un'altra via: due strisce che si uniscono ad angolo lasciavano uno spicchio vuoto
                foreach (var testa in new[] { pts[0], pts[pts.Count - 1] })
                    if (nodi.TryGetValue(NodeKey(testa), out var vieAlNodo) && vieAlNodo.Count > 1)
                        props.Get(m).AddDisc(testa, way.width * 0.5f, 0.056f - sotto, way.fondo == 2);
                // segnaletica sulle vie larghe fuori dal centro storico: mezzeria tratteggiata (3 m ogni 6, da centro abitato),
                // linee di bordo continue sulle vie di scorrimento; niente vernice dentro gli incroci
                if (!isTrack && way.width >= 6.5f && way.fondo != 2)
                {
                    Vector3 midW = pts[pts.Count / 2];
                    if (data.Norma(new Vector2(midW.x, midW.z) - center2) >= 0.52f)
                    {
                        var vernice = props.Get(mats.Faro);
                        int self = w;
                        Func<Vector3, bool> incrocio = p => carreggiate.Copre(p, self);
                        if (way.senso == 0 || way.width >= 9f)   // a senso unico solo se ci sono due corsie
                            vernice.AddDashes(pts, 0f, 0.12f, 0.062f, 3f, 3f, incrocio);
                        if (way.width >= 8f && way.kind != "residential")
                            for (int sgn = -1; sgn <= 1; sgn += 2)
                                vernice.AddDashes(pts, sgn * (way.width * 0.5f - 0.3f), 0.12f, 0.062f, 1f, 0f, incrocio);
                    }
                }
            }

            // --- 4. edifici: le sagome che contengono un monumento con un modello 3D vengono saltate
            var prefabSpots = new List<Vector2>();
            foreach (var poi in world.Data.pois)
                if (world.HasLandmarkPrefab(poi) && world.TryGetPoi(poi.id, out var pp, out _))
                    prefabSpots.Add(new Vector2(pp.x, pp.z));

            var buildingPolys = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            var porte = new List<Vector2>();   // portoni delle case: davanti non ci vanno i pali dei lampioni
            var stili = mats.CaseStili;
            var tendeMats = mats.Tende;
            var sagome = Sagome(data, center, shift);   // per i condomini: dove davanti c'è aria per un balcone
            // le vetrine attaccate a un capanno: quello resta una casa col suo piano terra
            var vetrine = new List<Vector2>();
            foreach (var poi in world.Data.pois)
                if (poi.landmark == "negozio" && poi.town == town.id && world.TryGetPoi(poi.id, out var pv, out _)) vetrine.Add(new Vector2(pv.x, pv.z));
            int nb = 0;
            foreach (var b in data.buildings)
            {
                if ((++nb & 3) == 0) yield return null;
                var pts = ToPoints(b.points, center, shift);
                if (pts.Count < 3) continue;

                Vector3 centroid = Vector3.zero;
                foreach (var p in pts) centroid += p;
                centroid /= pts.Count;
                var c2 = new Vector2(centroid.x, centroid.z);
                if (!world.IsOnLand(centroid) || world.IsInsidePoiClearance(c2)) continue;

                var poly2 = new List<Vector2>(pts.Count);
                Vector2 bmin = new Vector2(float.MaxValue, float.MaxValue), bmax = new Vector2(float.MinValue, float.MinValue);
                foreach (var p in pts)
                {
                    var q = new Vector2(p.x, p.z);
                    poly2.Add(q);
                    bmin = Vector2.Min(bmin, q);
                    bmax = Vector2.Max(bmax, q);
                }
                // sagoma del DBT sopra un edificio già costruito (lo stesso palazzo due volte, da OSM e dal DBT): salta
                if (b.kind == "dbt" && !(b.comuni?.Count > 0))
                {
                    bool doppione = false;
                    foreach (var e in buildingPolys)
                        if (c2.x >= e.min.x && c2.x <= e.max.x && c2.y >= e.min.y && c2.y <= e.max.y && PolygonUtil.Contains(e.poly, c2)) { doppione = true; break; }
                    if (doppione) continue;
                }
                buildingPolys.Add((bmin, bmax, poly2));
                bool replaced = false;
                foreach (var spot in prefabSpots)
                    if (PolygonUtil.Contains(poly2, spot)) { replaced = true; break; }
                if (replaced) continue;

                bool isChurch = b.kind == "church" || b.kind == "basilica" || b.kind == "cathedral" || b.kind == "chapel";
                bool isIndustrial = b.kind == "industrial" || b.kind == "warehouse";
                float distNorm = data.Norma(c2 - center2);
                bool storico = Storico(town.id, c2 - center2, distNorm);
                float area = Mathf.Abs(PolygonUtil.SignedArea(poly2));
                bool capanno = Capanno(b, area), bottega = false;
                if (capanno)
                    foreach (var v in vetrine)
                        if (v.x > bmin.x - 1f && v.x < bmax.x + 1f && v.y > bmin.y - 1f && v.y < bmax.y + 1f
                            && (PolygonUtil.Contains(poly2, v) || (PolygonUtil.ClosestPointOnPolygonEdge(poly2, v, out _) - v).sqrMagnitude < 1f)) { bottega = true; break; }
                float h;
                if (isChurch) h = AltezzaChiesa(poly2, b.height);
                else if (b.height > 0) h = b.height;
                else if (b.levels > 0) h = b.levels * 3.5f;
                else
                {
                    // centro storico (distNorm < 0.45): 70% due piani, 30% tre piani
                    // semicentro (< 0.70): 50% due piani
                    // periferia: 80% un piano
                    float r = R();
                    int floors;
                    if (distNorm < 0.45f)      floors = r < 0.30f ? 3 : r < 0.90f ? 2 : 1;
                    else if (distNorm < 0.70f)  floors = r < 0.50f ? 2 : 1;
                    else                        floors = r < 0.20f ? 2 : 1;
                    if (area < 45f && b.kind != "tower" && b.kind != "bell_tower") floors = 1;   // una casetta così piccola a tre piani sembrava una torre
                    h = floors * 3.5f + R() * 0.4f;
                    if (capanno) h = bottega ? 3.9f : AltezzaCapanno(area, r);
                }
                capanno &= !bottega;

                float piuBasso = float.MaxValue;
                foreach (var p in pts) piuBasso = Mathf.Min(piuBasso, Rilievo.Quota(p.x, p.z));
                float salto = Rilievo.QuotaCasa(pts) - piuBasso;
                // casa a cavallo di una scogliera (dislivello oltre un terzo della sua larghezza): resterebbe in cima
                // a una colonna di tufo. La griglia del rilievo (25 m) lì non sa fare il gradino vero: niente casa
                if (salto >= 4f && salto > 0.35f * (bmax - bmin).magnitude) continue;
                // Isolato lungo su una pendenza dolce (meno dell'8%): segue il terreno, come la via che ha davanti.
                // Tenuto in piano sul punto più alto, a un capo restava un muraglione con sopra un piano solo.
                bool segueIlTerreno = salto >= 1.5f && salto < 0.08f * (bmax - bmin).magnitude;
                // Isolato su una salita vera: tante case attaccate, ognuna alla sua quota. Con una quota sola per tutto
                // l'isolato, a valle il basamento saliva fino a 6 m e copriva portoni e vetrine (via De Pace a Gallipoli)
                if (salto >= 1.5f && !segueIlTerreno && !isChurch && !isIndustrial)
                {
                    // l'altezza vera è dal punto più basso dell'isolato al tetto: sulla salita, in media, metà dislivello in meno
                    float media = b.gronda <= 0 && b.height > 0 ? Mathf.Max(h - salto * 0.5f, Mathf.Min(h, 7f)) : h;
                    // misurata: il tetto vero sta a una quota sola, e a valle non supera l'altezza dalla strada
                    float minima = Mathf.Min(h, 3f), cima = piuBasso + salto + (b.sopra > 0 ? b.sopra : Mathf.Max(h - salto * 0.5f, minima));
                    foreach (var (casa, comuni) in Gradoni(pts, b.comuni))
                    {
                        Vector3 cc = Vector3.zero;
                        foreach (var p in casa) cc += p;
                        float qc = Rilievo.QuotaCasa(casa), giu = qc;
                        foreach (var p in casa) giu = Mathf.Min(giu, Rilievo.Quota(p.x, p.z));
                        float hc = b.gronda > 0 ? Mathf.Clamp(cima - qc, minima, Mathf.Max(minima, h - (qc - giu) * 0.5f)) : media;
                        hc = Mathf.Max(hc + (R() - 0.5f) * 0.9f, minima);   // i tetti di una fila non sono mai pari
                        MeshBatcher.Ancora(qc);
                        int alta = Condominio(b, town.id, hc, storico);
                        if (alta > 0) BuildCondominio(world, buildings, props, mats, casa, hc, alta == 2, porte, comuni, sagome, carreggiate);
                        else if (capanno) BuildCapanno(buildings, props, mats, casa, hc, storico, stili, Caso(cc / casa.Count), b.kind, porte, comuni, sagome);
                        else BuildSalentoBuilding(world, buildings, props, mats, tendeMats, casa, cc / casa.Count, hc, storico, stili, Caso(cc / casa.Count), ZonaDi(town.id), porte, comuni, b.vernice);
                        MeshBatcher.FineAncora();
                    }
                    continue;
                }
                if (!segueIlTerreno)
                {
                    // l'altezza vera (DBT) parte dal punto più basso del terreno; il palazzo è posato su quello più alto:
                    // la differenza la fa la facciata a valle (BuildSalentoBuilding). Mai sotto i due piani (o l'altezza vera, se è
                    // più bassa): il rilievo del gioco è più ripido di quello vero e schiacciava a un piano solo
                    // i centri storici sulle mura (Gallipoli, Castro)
                    if (b.gronda > 0) { if (b.sopra > 0) h = b.sopra; }   // misurata: niente da indovinare
                    else if (b.height > 0) h = Mathf.Max(h - salto, Mathf.Min(h, 7f));
                    MeshBatcher.Ancora(Rilievo.QuotaCasa(pts));   // il palazzo resta rigido: piani e tetto orizzontali
                    if (isChurch || isIndustrial) Basamento(buildings.Get(isChurch ? mats.PietraDi(pts[0]) : mats.Lastrico), pts);
                }
                if (isChurch || isIndustrial)
                {
                    Material mat = isChurch ? mats.PietraDi(pts[0]) : mats.Lastrico;
                    Extrude(buildings.Get(mat), pts, h, !isChurch);
                    if (isChurch)
                    {
                        // tetto di lastre grigie: tutto in pietra gialla, dall'alto la chiesa era un cubo liscio
                        Extrude(buildings.Get(mats.Lastrico), pts, 0.02f, true, h);
                        // e sopra un tetto a falde di coppi: senza, la chiesa era una scatola
                        TettoAFalde(buildings.Get(mats.CoppiDi(pts[0])), pts, h + 0.02f, 0.22f, 3.2f);
                        // cornicione in pietra leccese su tutte le chiese
                        ExtrudeCornice(props.Get(mat), pts, h - 0.18f, 0.28f, 0.24f);
                        // facciata vera verso la via, sagrato coi gradini e campanile (Tools/modelli/chiese_piazze.py)
                        if (h >= 5f) ChiesaDelPaese(buildings, mats, pts, poly2, h, b.kind, b.facciata, carreggiate, plazaAreas, Vicini(data, center, shift, poly2), rng);
                    }
                    else
                    {
                        Extrude(props.Get(mats.Lastrico), pts, 0.45f, false, h);
                        // capannone: tetto a due falde basse di lamiera, non una scatola piatta
                        TettoAFalde(props.Get(mats.Guaina), pts, h + 0.45f, 0.12f, 2.2f);
                    }
                }
                else
                {
                    int alto = Condominio(b, town.id, h, storico);
                    if (alto > 0) BuildCondominio(world, buildings, props, mats, pts, h, alto == 2, porte, Comuni(b, pts.Count), sagome, carreggiate);
                    else if (capanno) BuildCapanno(buildings, props, mats, pts, h, storico, stili, Caso(centroid), b.kind, porte, Comuni(b, pts.Count), sagome);
                    else BuildSalentoBuilding(world, buildings, props, mats, tendeMats, pts, centroid, h, storico, stili, Caso(centroid), ZonaDi(town.id), porte, Comuni(b, pts.Count), b.vernice);
                }
                MeshBatcher.FineAncora();
            }

            // quartieri che OSM non ha mai disegnato: case basse lungo i parcheggi e le vie rimaste vuote. Non dove c'è il verde
            // vero (Natura): lì un vuoto è un prato, uno scoglio o una spiaggia, e le case ci sono già tutte
            Fase = "case nel vuoto";
            var nelVuoto = new List<List<Vector3>>();
            var giardini = new List<SiepiPaese.Giardino>();
            if (natura == null) yield return CaseNelVuoto(world, data, center, shift, radius, wayPts, buildingPolys, carreggiate, new System.Random(seed ^ 0x5ca1e), nelVuoto, giardini);
            if (nelVuoto.Count > 0) Debug.Log($"[Salento] {town.id}: {nelVuoto.Count} case dove OSM non ne ha");
            foreach (var casa in nelVuoto)
            {
                var poly2 = casa.ConvertAll(p => new Vector2(p.x, p.z));
                Vector2 bmin = Vector2.Min(Vector2.Min(poly2[0], poly2[1]), Vector2.Min(poly2[2], poly2[3]));
                Vector2 bmax = Vector2.Max(Vector2.Max(poly2[0], poly2[1]), Vector2.Max(poly2[2], poly2[3]));
                buildingPolys.Add((bmin, bmax, poly2));
                Vector3 cc = (casa[0] + casa[1] + casa[2] + casa[3]) * 0.25f;
                float hc = (rng.NextDouble() < 0.35 ? 2 : 1) * 3.5f + R() * 0.4f;
                MeshBatcher.Ancora(Rilievo.QuotaCasa(casa));
                BuildSalentoBuilding(world, buildings, props, mats, tendeMats, casa, cc, hc, false, stili, Caso(cc), ZonaDi(town.id), porte);
                MeshBatcher.FineAncora();
                yield return null;
            }

            // siepi attorno ai parchi e ai giardini delle villette
            Fase = "siepi";
            var piante = buildingPolys.ConvertAll(b => b.poly);
            yield return Siepi(world, data, center, shift, radius, wayPts, piante, porte, giardini, buildings, props, mats);

            // la NavMesh dei pedoni usa le piante delle case (prismi bassi), non le facciate dettagliate; le siepi si aggirano
            Fase = "piante per la NavMesh";
            yield return world.AddNavFootprints(piante);
            Fase = "posti auto";

            // posti auto con le strisce nei parcheggi: le auto le mette ParkedVehicles, vicino al giocatore
            var stalli = new List<Pose>();
            yield return PostiAuto(world, data, center, shift, buildingPolys, props, mats, stalli);
            world.Stalli[town.id] = stalli;

            Fase = "arredo urbano";
            // --- 5. arredo urbano lungo strade e piazze (lampioni, fioriere, panchine, cestini, dissuasori, alberi)
            yield return PlaceUrbanDetails(town.id, world, data, center, shift, radius, buildingPolys, plazaAreas, props, buildings, mats, rng, nodi, carreggiate, porte, suolo);
        }

        /// <summary>
        /// Pavimentazione urbana continua (basolato nel centro storico, lastrico nei quartieri esterni)
        /// su una griglia leggera attorno a strade ed edifici, così dentro i paesi non traspare la terra rossa
        /// delle campagne. Verifica i 4 angoli su terraferma per non invadere mai il mare nei paesi costieri.
        /// </summary>
        /// <summary>Suolo del paese a celle di 14 m: 0 campagna, 1 lastrico, 2 basolato del centro, 3 cortile (terra, alberi), 5 e 6 lastrico e basolato accanto a uno scavo.</summary>
        internal sealed class Suolo
        {
            public byte[] celle; public int size, half; public float cell; public Vector3 center; public Natura natura;
            public byte At(Vector2 p)
            {
                int gx = Mathf.FloorToInt((p.x - center.x) / cell) + half, gz = Mathf.FloorToInt((p.y - center.z) / cell) + half;
                return gx >= 0 && gx < size && gz >= 0 && gz < size ? celle[gz * size + gx] : (byte)0;
            }
            /// <summary>Qui il suolo è di pietra: né campagna, né cortile di terra, né verde.</summary>
            public bool Lastricato(Vector2 p) => At(p) != 0 && At(p) != 3 && (natura == null || natura.Classe(p.x, p.y) == 0);
        }

        static Suolo BuildUrbanGround(SalentoWorld world, Vector3 center, Vector2 shift, float radius,
            OsmTownData data, MeshBatcher props, SalentoMaterials mats, Natura natura)
        {
            const float Cell = 14f;
            float maxExtent = Mathf.Max(Zona.Massimo(radius, data.lobi) + 60f, 180f);
            int halfCells = Mathf.Min(90, Mathf.CeilToInt(maxExtent / Cell));
            int size = halfCells * 2 + 1;
            var raw = new bool[size * size];
            var viaRaw = new bool[size * size];   // celle con una via, una piazza o un parcheggio
            bool viaOra = false;

            Action<float, float> mark = (wx, wz) =>
            {
                int gx = Mathf.FloorToInt((wx - center.x) / Cell) + halfCells;
                int gz = Mathf.FloorToInt((wz - center.z) / Cell) + halfCells;
                if (gx >= 0 && gx < size && gz >= 0 && gz < size)
                {
                    raw[gz * size + gx] = true;
                    if (viaOra) viaRaw[gz * size + gx] = true;
                }
            };

            foreach (var b in data.buildings)
            {
                var pts = b.points;
                if (pts == null || pts.Count < 6) continue;
                float cx = 0f, cz = 0f;
                int n = pts.Count / 2;
                for (int i = 0; i < n; i++)
                {
                    float wx = center.x + pts[i * 2] + shift.x;
                    float wz = center.z + pts[i * 2 + 1] + shift.y;
                    mark(wx, wz);
                    cx += wx; cz += wz;
                }
                mark(cx / n, cz / n);
            }

            viaOra = true;
            foreach (var w in data.ways)
            {
                if (w.kind == "track" || w.kind == "rail") continue;
                var pts = w.points;
                if (pts == null || pts.Count < 4) continue;
                for (int i = 0; i + 3 < pts.Count; i += 2)
                {
                    float ax = center.x + pts[i] + shift.x, az = center.z + pts[i + 1] + shift.y;
                    float bx = center.x + pts[i + 2] + shift.x, bz = center.z + pts[i + 3] + shift.y;
                    float seg = Mathf.Sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az));
                    int steps = Mathf.Max(1, Mathf.CeilToInt(seg / Cell));
                    for (int s = 0; s <= steps; s++)
                    {
                        float t = (float)s / steps;
                        mark(Mathf.Lerp(ax, bx, t), Mathf.Lerp(az, bz, t));
                    }
                }
            }

            foreach (var a in data.areas)
            {
                if (a.kind != "piazza" && a.kind != "parcheggio") continue;
                var pts = a.points;
                if (pts == null) continue;
                for (int i = 0; i + 1 < pts.Count; i += 2)
                    mark(center.x + pts[i] + shift.x, center.z + pts[i + 1] + shift.y);
            }

            // dilatazione di 1 cella (copre slarghi, marciapiedi, cortili e piazze non poligonate come Piazza Alighieri)
            // usando un byte: 0 = vuoto, 1 = lastrico (esterno), 2 = basolato (centro storico)
            var cells = new byte[size * size];
            for (int gz = 0; gz < size; gz++)
            for (int gx = 0; gx < size; gx++)
            {
                bool hit = false;
                for (int dz = -1; dz <= 1 && !hit; dz++)
                {
                    int nz = gz + dz;
                    if (nz < 0 || nz >= size) continue;
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        int nx = gx + dx;
                        if (nx < 0 || nx >= size) continue;
                        if (raw[nz * size + nx]) { hit = true; break; }
                    }
                }
                if (!hit) continue;

                float x0 = center.x + (gx - halfCells) * Cell;
                float z0 = center.z + (gz - halfCells) * Cell;
                float x1 = x0 + Cell, z1 = z0 + Cell;
                float mx = x0 + Cell * 0.5f, mz = z0 + Cell * 0.5f;

                // sicurezza costa: tutti i vertici devono essere su terraferma
                if (!world.IsOnLand(new Vector3(mx, 0, mz))
                    || !world.IsOnLand(new Vector3(x0, 0, z0))
                    || !world.IsOnLand(new Vector3(x1, 0, z0))
                    || !world.IsOnLand(new Vector3(x1, 0, z1))
                    || !world.IsOnLand(new Vector3(x0, 0, z1)))
                    continue;

                cells[gz * size + gx] = data.Norma(new Vector2(mx - center.x, mz - center.z)) < 0.52f ? (byte)2 : (byte)1;
                // fuori dal centro storico, a più di una cella da vie e piazze: è l'interno dell'isolato, un cortile di terra
                if (cells[gz * size + gx] == 1)
                {
                    bool viaVicina = false;
                    for (int dz = -1; dz <= 1 && !viaVicina; dz++)
                        for (int dx = -1; dx <= 1; dx++)
                        {
                            int nx = gx + dx, nz = gz + dz;
                            if (nx >= 0 && nx < size && nz >= 0 && nz < size && viaRaw[nz * size + nx]) { viaVicina = true; break; }
                        }
                    if (!viaVicina) cells[gz * size + gx] = 3;
                }
                // celle lastricate vicine a uno scavo (fossato): a parte (5 lastrico, 6 basolato), stese a quadretti
                // da 2 m saltando quelli sopra lo scavo; i cortili (3) restano cortili
                if (cells[gz * size + gx] != 3 && world.ScavoVicino(new Vector2(x0, z0), new Vector2(x1, z1)))
                    cells[gz * size + gx] += 4;
            }

            // unisce tratti contigui lungo X per minimizzare i triangoli; UV in coordinate mondo (zero cuciture)
            var mbHist = props.Get(mats.Basolato);
            var mbOuter = props.Get(mats.Lastrico);
            const float GroundY = 0.018f;
            const float UvScale = 0.16f;

            // celle lastricate col verde dentro o accanto (Natura.cs): si lastrica solo dove il verde non c'è
            bool AlVerde(int gx, int gz)
            {
                float x = center.x + (gx - halfCells) * Cell, z = center.z + (gz - halfCells) * Cell;
                return natura != null && natura.Tocca(x, z, x + Cell, z + Cell);
            }
            bool Pavimento(float x, float z)
            {
                int gx = Mathf.FloorToInt((x - center.x) / Cell) + halfCells, gz = Mathf.FloorToInt((z - center.z) / Cell) + halfCells;
                return gx >= 0 && gz >= 0 && gx < size && gz < size && cells[gz * size + gx] != 0 && cells[gz * size + gx] != 3;
            }

            for (int gz = 0; gz < size; gz++)
            {
                int gx = 0;
                while (gx < size)
                {
                    byte kind = cells[gz * size + gx];
                    if (AlVerde(gx, gz))
                    {
                        natura.Lastrica(kind == 2 || kind == 6 ? mbHist : mbOuter, center.x + (gx - halfCells) * Cell, center.z + (gz - halfCells) * Cell,
                            Cell, GroundY, UvScale, Pavimento);
                        gx++;
                        continue;
                    }
                    if (kind == 0 || kind == 3) { gx++; continue; }
                    int start = gx;
                    while (gx < size && cells[gz * size + gx] == kind && !AlVerde(gx, gz)) gx++;

                    float x0 = center.x + (start - halfCells) * Cell;
                    float x1 = center.x + (gx - halfCells) * Cell;
                    float z0 = center.z + (gz - halfCells) * Cell;
                    float z1 = z0 + Cell;

                    var mb = kind == 2 || kind == 6 ? mbHist : mbOuter;
                    if (kind > 4)
                    {
                        const float Sub = 2f;
                        for (float sz = z0; sz < z1 - 0.01f; sz += Sub)
                        for (float sx = x0; sx < x1 - 0.01f; sx += Sub)
                        {
                            float ex = sx + Sub, ez = sz + Sub;
                            if (world.InScavo(new Vector2(sx + Sub * 0.5f, sz + Sub * 0.5f)) || world.InScavo(new Vector2(sx, sz))
                                || world.InScavo(new Vector2(ex, sz)) || world.InScavo(new Vector2(ex, ez)) || world.InScavo(new Vector2(sx, ez)))
                                continue;
                            mb.QuadUV(new Vector3(sx, GroundY, sz), new Vector3(sx, GroundY, ez), new Vector3(ex, GroundY, ez), new Vector3(ex, GroundY, sz),
                                sx * UvScale, ex * UvScale, sz * UvScale, ez * UvScale);
                        }
                        continue;
                    }
                    mb.QuadUV(
                        new Vector3(x0, GroundY, z0),
                        new Vector3(x0, GroundY, z1),
                        new Vector3(x1, GroundY, z1),
                        new Vector3(x1, GroundY, z0),
                        x0 * UvScale, x1 * UvScale, z0 * UvScale, z1 * UvScale);
                }
            }
            return new Suolo { celle = cells, size = size, half = halfCells, cell = Cell, center = center, natura = natura };
        }

        /// <summary>
        /// Edificio secondario salentino dettagliato: facciate texturizzate a campate intere (piano terra con zoccolo,
        /// portone ad arco e finestra ferrata; piani superiori con persiane verdi/legno e marcapiano), tetto a lastrico,
        /// cornicione in pietra leccese, parapetto ("pàramu"), balconi 3D con fioriere, tende di bottega e camini.
        /// </summary>
        /// <summary>Zona architettonica del paese: barocco leccese in pietra o paese di mare a calce bianca.</summary>
        static List<string> s_edicole;      // modelli edicola_* (Tools/modelli/kit_facciate.py)

        static string ZonaDi(string townId)
        {
            switch (townId)
            {
                case "lecce": case "nardo": case "galatone": case "copertino": case "maglie": return "lecce";
                case "gallipoli": case "otranto": case "leuca": case "castro": case "portocesareo": case "sancataldo":
                case "torrecolimena": case "santamaria": case "sanfoca": case "frigole": return "costa";
                default: return "";
            }
        }

        /// <summary>Numero di una casa (o di un muro) dal suo punto di partenza, da sommare alla u della texture: multipli di
        /// 8, così il disegno non si sposta. Lo shader Salento/Facciata ci sceglie crepe e macchie, sempre le stesse per la
        /// stessa casa.</summary>
        static float Casa(Vector3 p)
        {
            unchecked
            {
                uint h = (uint)(Mathf.RoundToInt(p.x * 4f) * 73856093 ^ Mathf.RoundToInt(p.z * 4f) * 19349663);
                h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
                return 8f * (1 + (int)(h % 61u));
            }
        }

        static void BuildSalentoBuilding(SalentoWorld world, MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats,
            Material[] tendeMats, List<Vector3> footprint, Vector3 centroid, float height, bool historic,
            SalentoMaterials.BuildingStyle[] stili, System.Random rng, string zona, List<Vector2> porte, bool[] comuni = null, string vernice = null)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            if (footprint.Count < 3) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;

            // piani dall'altezza vera (DBT): numero di piani e altezza di ognuno, piano terra più alto
            Piani(height, historic, out float groundH, out int upperFloors, out float floorUp);
            float upperH = height - groundH;

            // stili del centro storico o delle case recenti (Resources/Salento/facciate.json)
            var pool = new List<SalentoMaterials.BuildingStyle>();
            // stili comuni a tutto il Salento più quelli della zona del paese (tre volte più frequenti)
            foreach (var s in stili)
            {
                if (s.Storico != historic) continue;
                if (string.IsNullOrEmpty(s.Zona)) pool.Add(s);
                else if (s.Zona == zona) { pool.Add(s); pool.Add(s); pool.Add(s); }
            }
            if (pool.Count == 0) pool.AddRange(stili);
            var dipinta = string.IsNullOrEmpty(vernice) ? null : mats.Verniciato(vernice, historic);
            if (dipinta.HasValue) { pool.Clear(); pool.Add(dipinta.Value); }
            var stile = pool[rng.Next(pool.Count)];
            var mbPlain = buildings.Get(stile.Plain);
            var corrente = stile;
            var mbStone = props.Get(mats.PietraLeccese);
            var mbIron = props.Get(mats.Ferro);
            var mbPot = props.Get(mats.Terracotta);
            var mbLeaf = props.Get(mats.Pino);
            var mbFlower = props.Get(mats.Tenda);
            var lib = Lib(mats);

            // Quanto sta sotto il piano della casa la strada in quel punto. La casa è posata alla quota più alta della sua
            // pianta (MeshBatcher.Ancora): a valle ogni tratto di facciata scende fino alla sua strada, con la porta lì.
            float quotaCasa = Rilievo.QuotaCasa(footprint);
            bool ancorata = MeshBatcher.Ancorato;
            float Vuoto(Vector3 p) => ancorata ? Mathf.Max(0f, quotaCasa - Rilievo.Quota(p.x, p.z)) : 0f;
            var terrazzi = new List<List<Vector2>>();   // già posati: agli angoli due lati si contendono lo stesso tetto
            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 edge = b - a;
                float len = edge.magnitude;
                if (len < 0.05f) continue;
                Vector3 kitOut = Vector3.Cross(Vector3.up, edge / len).normalized;
                float kitYaw = Mathf.Atan2(kitOut.x, kitOut.z) * Mathf.Rad2Deg;

                // un isolato DBT è una fila di case: il lato si divide in tratti di 2-4 campate (3.8 m l'una),
                // ognuno con la sua facciata; i lati corti e i muri in comune fra due case restano a intonaco liscio
                bool comune = comuni != null && comuni[i];
                int baysTot = len >= 2.8f && !comune ? Mathf.Max(1, Mathf.RoundToInt(len / 3.8f)) : 0;
                int fatte = 0;
                // via in salita: case più strette, così ogni porta sta alla quota della sua strada (al massimo 70 cm di zoccolo)
                float ripido = baysTot > 0 ? Mathf.Abs(Vuoto(a) - Vuoto(b)) / baysTot : 0f;
                int gMax = ripido > 0.14f ? Mathf.Max(1, Mathf.FloorToInt(0.7f / ripido)) : 9;
                do
                {
                    int g = baysTot == 0 ? 0 : Mathf.Min(Mathf.Min(baysTot - fatte, gMax), 2 + rng.Next(3));
                    if (baysTot - fatte - g == 1 && g < gMax) g++;   // niente campata singola avanzata in fondo
                    Vector3 ca = baysTot == 0 ? a : a + edge * ((float)fatte / baysTot);
                    Vector3 cb = baysTot == 0 ? b : a + edge * ((float)(fatte + g) / baysTot);
                    fatte += g;
                    float clen = (cb - ca).magnitude;
                    if (baysTot > 0 && rng.NextDouble() < 0.6) corrente = pool[rng.Next(pool.Count)];
                    var cPlain = buildings.Get(corrente.Plain);

                    // piano terra con portone e finestra (u: 512 px = 1 u = 2 campate); case vecchie: umidità alta.
                    // Lo stesso uOff per tutti i piani: finestre e balconi restano in asse con portoni e vetrine
                    float uOff = (rng.Next(2) == 0) ? 0f : 0.5f;
                    float casa = Casa(ca), uCasa = casa + uOff;
                    var pt = g > 0 && corrente.GroundVecchio != null && rng.NextDouble() < (historic ? 0.45 : 0.15)
                        ? corrente.GroundVecchio : corrente.Ground;
                    var elsPt = pt == corrente.GroundVecchio ? corrente.PtVecchio : corrente.Pt;
                    // Il piede di questo tratto (y0T) sta alla quota della strada davanti alla sua porta più alta (se porte
                    // non ne ha, circa a metà); dove la strada scende ancora, lo zoccolo continua fino a terra.
                    // Il piano terra va da lì al primo piano: se è troppo alto per una porta sola si divide in più piani.
                    float va = Vuoto(ca), vb = Vuoto(cb), vm = Vuoto((ca + cb) * 0.5f);
                    float alto = Mathf.Min(va, Mathf.Min(vb, vm)), basso = Mathf.Max(va, Mathf.Max(vb, vm));
                    bool inPiano = basso < 0.12f;
                    float soglia = float.MaxValue;
                    if (!inPiano && g > 0 && elsPt != null)
                        foreach (var e in elsPt)
                            for (float U = Mathf.Floor(uOff) + e.u; e.v < 0.05f && U < uOff + g * 0.5f; U += 1f)
                                if (U > uOff)
                                {
                                    Vector3 pd = ca + (cb - ca) * ((U - uOff) / (g * 0.5f));
                                    soglia = Mathf.Min(soglia, Mathf.Min(Vuoto(pd), Vuoto(pd + kitOut * 0.3f)));
                                }
                    float y0T = inPiano ? 0f : 0.03f - (soglia < float.MaxValue ? Mathf.Clamp(soglia, alto, alto + 1.2f) : alto + Mathf.Min(0.6f, (basso - alto) * 0.5f));
                    float altoT = groundH - y0T;
                    int sotto = y0T < -0.5f && altoT >= 6f ? Mathf.Max(1, Mathf.RoundToInt(altoT / 3.5f) - 1) : 0;   // piani in più
                    float sottoH = sotto > 0 ? altoT / (sotto + 1.1f) : 0f, primoH = altoT - sotto * sottoH;
                    Vector3 piede = Vector3.up * y0T;
                    if (g > 0)
                    {
                        // la texture copre il piano terra fino a 4.5 m (si stira poco: è disegnata per 3.8 m);
                        // nei piani unici più alti sopra resta intonaco liscio
                        float yTex = Mathf.Min(primoH, 4.5f);
                        Vector3 cimaT = piede + Vector3.up * yTex, cimaP = piede + Vector3.up * primoH;
                        buildings.Get(pt).QuadUV(ca + piede, ca + cimaT, cb + cimaT, cb + piede, uCasa, uCasa + g * 0.5f, 0f, 1f);
                        if (!inPiano)   // lo zoccolo (l'ultima riga del disegno) giù fino alla strada
                            buildings.Get(pt).QuadUV(ca, ca + piede, cb + piede, cb, uCasa, uCasa + g * 0.5f, 0f, 0.03f);
                        if (yTex < primoH - 0.05f)
                            cPlain.QuadUV(ca + cimaT, ca + cimaP, cb + cimaP, cb + cimaT,
                                casa, casa + clen * 0.25f, yTex * 0.25f, primoH * 0.25f);
                        // a valle: i piani fra quello della strada e quello della casa, con finestre normali
                        for (int f = 0; f < sotto; f++)
                        {
                            Vector3 s0 = cimaP + Vector3.up * (f * sottoH), s1 = s0 + Vector3.up * sottoH;
                            int fascia = 1 + (f + (int)casa / 8) % 2;
                            float v0 = fascia * 0.25f + 20 + f;
                            buildings.Get(corrente.Upper).QuadUV(ca + s0, ca + s1, cb + s1, cb + s0, uCasa, uCasa + g * 0.5f, v0, v0 + 0.25f);
                            if (corrente.Su != null && fascia < corrente.Su.Length)
                                PosaKit(lib, corrente.Su[fascia], ca, cb, kitOut, kitYaw, uOff, g * 0.5f, s0.y, sottoH);
                            if (historic) mbStone.AddBox((ca + cb) * 0.5f + s0 + Vector3.down * 0.18f + kitOut * 0.035f, new Vector3(clen, 0.18f, 0.07f), kitYaw);
                        }
                        // pezzi 3D del kit sopra portoni, finestre e serrande disegnati
                        PosaKit(lib, elsPt, ca, cb, kitOut, kitYaw, uOff, g * 0.5f, y0T, yTex);
                        if (elsPt != null)
                            foreach (var e in elsPt)
                            {
                                if (!e.k.StartsWith("kit_portale") && !e.k.StartsWith("kit_portone")) continue;
                                for (float U = Mathf.Floor(uOff) + e.u; U < uOff + g * 0.5f; U += 1f)
                                    if (U > uOff)
                                    {
                                        Vector3 pd = ca + (cb - ca) * ((U - uOff) / (g * 0.5f));
                                        porte.Add(new Vector2(pd.x, pd.z));
                                        // la strada qui è più bassa della soglia: gradini di pietra da 17 cm al massimo (se
                                        // è molto più bassa lì c'è un salto, non una strada)
                                        float sale = y0T + Vuoto(pd + kitOut * 0.3f);
                                        int gradini = inPiano || sale < 0.08f || sale > 0.9f ? 0 : Mathf.CeilToInt(sale / 0.17f);
                                        for (int q = 0; q < gradini; q++)
                                            mbStone.AddBox(pd + kitOut * (0.14f * (q + 1)) + Vector3.up * (y0T - sale - 0.1f),
                                                new Vector3(1.5f + 0.12f * q, sale * (gradini - q) / gradini + 0.1f, 0.28f * (q + 1)), kitYaw);
                                    }
                            }
                        // tenda di bottega sopra qualche serranda disegnata: telo inclinato dal muro, guance e mantovana
                        if (elsPt != null && rng.NextDouble() < (historic ? 0.5 : 0.3))
                        {
                            MeshBuilder mbT = props.Get(tendeMats[rng.Next(tendeMats.Length)]), mbRighe = props.Get(mats.TelaChiara);
                            int forma = SiepiTende.Seme(ca);
                            Vector3 dirF = (cb - ca) / clen;
                            float altoS = 196f / 256f * yTex;                     // cima della serranda (genera_texture_citta.py)
                            float mezza = 0.95f * clen / (g * 3.8f);              // serranda larga 1.5 m, la tenda un po' di più
                            foreach (var e in elsPt)
                            {
                                if (!e.k.StartsWith("kit_serranda")) continue;
                                for (float U = Mathf.Floor(uOff) + e.u; U < uOff + g * 0.5f; U += 1f)
                                {
                                    if (U <= uOff) continue;
                                    Vector3 c = ca + piede + (cb - ca) * ((U - uOff) / (g * 0.5f));
                                    if (world.IsInsidePoiClearance(new Vector2(c.x + kitOut.x, c.z + kitOut.z), 1.5f)) continue;
                                    Vector3 w0 = c + Vector3.up * (altoS + 0.3f), w1 = c + Vector3.up * (altoS - 0.05f) + kitOut * 1.1f;
                                    Vector3 sx = dirF * mezza;
                                    // tutte le tende di una casa uguali: stesso disegno, stessa forma
                                    bool chiusa = SiepiTende.AddTenda(mbT, mbRighe, w0, dirF, kitOut, mezza, 1.1f, 0.35f, 0.25f, forma);
                                    // cassonetto contro il muro e due bracci in ferro dal muro al bordo davanti
                                    mbIron.AddBox(c + Vector3.up * (altoS + 0.22f) + kitOut * 0.08f, new Vector3(mezza * 2f + 0.06f, 0.16f, 0.16f), kitYaw);
                                    mbIron.AddBox(w1 - Vector3.up * 0.04f, new Vector3(mezza * 2f, 0.04f, 0.04f), kitYaw);
                                    if (chiusa) continue;                           // ha il telaio dentro
                                    foreach (var s in new[] { -sx, sx })
                                        Barra(mbIron, c + s * 0.97f + Vector3.up * (altoS - 0.45f), w1 + s * 0.97f - Vector3.up * 0.03f, 0.025f);
                                }
                            }
                        }
                        // gradino di pietra consumato davanti ai portoni di qualche casa vecchia, oltre la soglia
                        if (historic && elsPt != null && rng.NextDouble() < 0.3 && lib.Has("gradini_1") && inPiano)
                            foreach (var e in elsPt)
                            {
                                if (!e.k.StartsWith("kit_portale") && !e.k.StartsWith("kit_portone")) continue;
                                for (float U = Mathf.Floor(uOff) + e.u; U < uOff + g * 0.5f; U += 1f)
                                {
                                    if (U <= uOff) continue;
                                    Vector3 pg = ca + (cb - ca) * ((U - uOff) / (g * 0.5f)) + kitOut * 0.3f;
                                    lib.AddInstanced("gradini_1", pg, kitYaw, new Vector3(clen / (g * 3.8f), 1f, 1f), KitDistance, false);
                                }
                            }
                        // edicola votiva ogni tanto (una per facciata al massimo), a metà fra portone e finestra
                        if (historic && rng.NextDouble() < 0.12)
                        {
                            if (s_edicole == null) s_edicole = lib.Variants("edicola_");
                            float U = Mathf.Floor(uOff) + 0.5f;
                            if (U <= uOff) U += 1f;
                            if (s_edicole.Count > 0 && U < uOff + g * 0.5f)
                            {
                                Vector3 pe = ca + piede + (cb - ca) * ((U - uOff) / (g * 0.5f)) + Vector3.up * (120f / 256f * yTex) + kitOut * 0.005f;
                                lib.AddInstanced(s_edicole[rng.Next(s_edicole.Count)], pe, kitYaw, Vector3.one, KitDistance, false);
                            }
                        }
                    }
                    else
                    {
                        cPlain.QuadUV(ca, ca + Vector3.up * groundH, cb + Vector3.up * groundH, cb, casa, casa + clen * 0.25f, 0f, groundH * 0.25f);
                        // il piede segue il terreno: l'intonaco scende con lui, senza stirarsi
                        int k = cPlain.uvs.Count;
                        cPlain.uvs[k - 4] = new Vector2(casa, -va * 0.25f); cPlain.uvs[k - 1] = new Vector2(casa + clen * 0.25f, -vb * 0.25f);
                    }

                    // piani superiori: fascia 0 piano nobile, 1-2 piani normali alternati, 3 ultimo piano (finestre basse)
                    if (upperH > 0.2f)
                    {
                        if (g > 0 && upperFloors > 0)
                        {
                            var mbUp = buildings.Get(corrente.Upper);
                            int alterna = rng.Next(2);
                            for (int f = 0; f < upperFloors; f++)
                            {
                                Vector3 y0 = Vector3.up * (groundH + f * floorUp), y1 = Vector3.up * (groundH + (f + 1) * floorUp);
                                int fascia = f == 0 ? 0 : (f == upperFloors - 1 && upperFloors >= 3) ? 3 : 1 + (f + alterna) % 2;
                                float v0 = fascia * 0.25f + f + 1;   // il numero del piano: due piani con lo stesso disegno, crepe diverse
                                float uFine = uOff + g * 0.5f;
                                int loggia = f == 0 && historic ? Loggia(world, lib, ca, cb, g) : 0;
                                if (loggia == 0)
                                    mbUp.QuadUV(ca + y0, ca + y1, cb + y1, cb + y0, uCasa, casa + uFine, v0, v0 + 0.25f);
                                // loggia: le due campate centrali (1 u di texture) restano senza muro, c'è il modello
                                float lu0 = uOff + (g - 2) / 2 * 0.5f, lu1 = lu0 + 1f;
                                if (loggia > 0)
                                {
                                    Vector3 P(float u) => ca + (cb - ca) * ((u - uOff) / (g * 0.5f));
                                    Vector3 la = P(lu0), lb = P(lu1);
                                    if (lu0 > uOff) mbUp.QuadUV(ca + y0, ca + y1, la + y1, la + y0, uCasa, casa + lu0, v0, v0 + 0.25f);
                                    if (lu1 < uFine) mbUp.QuadUV(lb + y0, lb + y1, cb + y1, cb + y0, casa + lu1, casa + uFine, v0, v0 + 0.25f);
                                    var scalaL = new Vector3((lb - la).magnitude / 7.6f, floorUp / 4.3f, 1f);
                                    Vector3 pl = (la + lb) * 0.5f + y0;
                                    // l'intonaco della loggia (arcata, pareti, soffitto) è quello della casa: stessa texture e tinta
                                    var intonaco = corrente.Plain;
                                    System.Func<Material, Material> tinta = m => m.name == "prop_loggia_intonaco" ? intonaco : m;
                                    lib.AddInstanced($"loggia_{loggia}_vano", pl, kitYaw, scalaL, MeshBatcher.DistanzaDettagli, true, tinta);   // più in là la casa è un pezzo a tinta piatta
                                    lib.AddInstanced($"loggia_{loggia}", pl, kitYaw, scalaL, KitDistance, true, tinta);
                                }
                                if (corrente.Su != null && fascia < corrente.Su.Length)
                                    PosaKit(lib, corrente.Su[fascia], ca, cb, kitOut, kitYaw, uOff, g * 0.5f, y0.y, floorUp,
                                        loggia > 0 ? lu0 : 0f, loggia > 0 ? lu1 : 0f);
                            }
                        }
                        else
                        {
                            Vector3 y0 = Vector3.up * groundH, y1 = Vector3.up * height;
                            cPlain.QuadUV(ca + y0, ca + y1, cb + y1, cb + y0, casa, casa + clen * 0.25f, 4f, 4f + upperH * 0.25f);
                        }
                    }
                    // parapetto del terrazzo ("pàramu") sopra questa casa, col suo intonaco: un muretto vero (si vede anche
                    // dal terrazzo), alto diverso da casa a casa
                    float parH = 0.45f + (float)rng.NextDouble() * 0.6f;
                    props.Get(corrente.Plain).AddBox((ca + cb) * 0.5f - kitOut * 0.1f + Vector3.up * (height + 0.04f),
                        new Vector3(clen, parH, 0.2f), kitYaw);
                    // il terrazzo di questa casa: una fascia di tetto col suo materiale e il muretto che la divide dal vicino
                    // (un isolato intero aveva un tetto solo, enorme e tutto uguale)
                    if (g > 0 && clen > 3f)
                    {
                        float prof = 6f + (float)rng.NextDouble() * 6f;
                        Vector2 A2 = new Vector2(ca.x, ca.z), B2 = new Vector2(cb.x, cb.z), in2 = new Vector2(-kitOut.x, -kitOut.z);
                        while (prof >= 3f && !(PolygonUtil.Contains(poly, A2 + in2 * prof) && PolygonUtil.Contains(poly, B2 + in2 * prof)
                            && PolygonUtil.Contains(poly, (A2 + B2) * 0.5f + in2 * prof) && PolygonUtil.Contains(poly, (A2 + B2) * 0.5f + in2 * (prof * 0.5f))))
                            prof *= 0.6f;
                        if (prof >= 3f)
                        {
                            double rtc = rng.NextDouble();
                            var terrazzo = rtc < 0.4 ? mats.Calce : rtc < 0.75 ? mats.Lastrico : mats.Guaina;
                            Vector3 fondo = -kitOut * prof;
                            // una casa su tre ha una stanza sul terrazzo, arretrata dalla strada: i tetti non sono tutti pari
                            // ma la facciata resta alta quanto quella vera (prima c'era un piano intero in più)
                            float stanza = prof >= 5.5f && height < 15f && rng.NextDouble() < 0.4 ? 2.8f : 0f;
                            var pianta = new List<Vector2> { A2, B2, B2 + in2 * prof, A2 + in2 * prof };
                            if (terrazzi.Exists(t => SiCoprono(t, pianta))) continue;
                            terrazzi.Add(pianta);
                            float davanti = stanza > 0f ? 2f + (float)rng.NextDouble() * 1.2f : prof;   // terrazzo libero davanti alla stanza
                            Vector3 su = Vector3.up * (height + 0.02f), filo = -kitOut * davanti;
                            QuadSu(props.Get(terrazzo), ca + su, cb + su, cb + filo + su, ca + filo + su);
                            props.Get(corrente.Plain).AddBox(ca - kitOut * (davanti * 0.5f) + Vector3.up * height, new Vector3(0.18f, 0.4f, davanti), kitYaw);
                            if (stanza > 0f)
                            {
                                Vector3 y0 = Vector3.up * height, y1 = Vector3.up * (height + stanza);
                                Vector3 sa = ca + filo, sb = cb + filo, fa = ca + fondo, fb = cb + fondo;
                                float fianco = prof - davanti;
                                buildings.Get(corrente.Upper).QuadUV(sa + y0, sa + y1, sb + y1, sb + y0, uCasa, uCasa + g * 0.5f, 12.25f, 12.5f);
                                float lato1 = Casa(cb), dietro = Casa(fb), lato2 = Casa(fa);
                                cPlain.QuadUV(sb + y0, sb + y1, fb + y1, fb + y0, lato1, lato1 + fianco * 0.25f, 0f, stanza * 0.25f);
                                cPlain.QuadUV(fb + y0, fb + y1, fa + y1, fa + y0, dietro, dietro + clen * 0.25f, 0f, stanza * 0.25f);
                                cPlain.QuadUV(fa + y0, fa + y1, sa + y1, sa + y0, lato2, lato2 + fianco * 0.25f, 0f, stanza * 0.25f);
                                props.Get(corrente.Plain).AddBox((sa + sb) * 0.5f - kitOut * 0.1f + y1, new Vector3(clen, 0.3f, 0.2f), kitYaw);
                                QuadSu(buildings.Get(terrazzo), sa + y1, sb + y1, fb + y1, fa + y1);   // ci si cammina sopra
                            }
                        }
                    }
                } while (fatte < baysTot);

                Vector3 dir = edge / len;
                Vector3 outward = Vector3.Cross(Vector3.up, dir).normalized;
                float yaw = Mathf.Atan2(outward.x, outward.z) * Mathf.Rad2Deg;
                Vector3 mid = (a + b) * 0.5f;

                // vasi in terracotta ai lati del portone su fronti lunghi del centro storico
                if (historic && !comune && len >= 7.5f && rng.NextDouble() < 0.22)
                {
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 potPos = mid + dir * (s * 1.65f) + outward * 0.38f;
                        potPos.y = -Vuoto(potPos);
                        if (world.IsInsidePoiClearance(new Vector2(potPos.x, potPos.z), 1f)) continue;
                        if (lib.Has("vaso_pianta")) { lib.Add("vaso_pianta", props, props, potPos, (float)rng.NextDouble() * 360f, 0.9f); continue; }
                        mbPot.AddCylinder(potPos, 0.20f, 0.42f, 7, 0.26f);
                        mbLeaf.AddCylinder(potPos + Vector3.up * 0.40f, 0.28f, 0.46f, 7, 0.14f);
                    }
                }

                // lanterna in ferro a braccio sulle facciate del centro storico, vicino a un angolo
                // (le tende stanno sopra le serrande, a metà campata); di notte si accende col vetro caldo
                if (historic && !comune && height >= 4.4f && len >= 6f && rng.NextDouble() < 0.2 && lib.Has("lanterna_muro"))
                {
                    Vector3 lp = a + dir * 0.9f + Vector3.up * 2.5f;
                    lp.y -= Vuoto(lp);
                    if (!world.IsInsidePoiClearance(new Vector2(lp.x, lp.z), 1f))
                        lib.Add("lanterna_muro", props, props, lp, yaw, 1f);
                }

            }

            // tetto piano ("lastrico solare"): cemento, calce bianca o guaina, con collider
            double rt = rng.NextDouble();
            var mbRoof = buildings.Get(rt < 0.5 ? mats.Lastrico : rt < 0.82 ? mats.Calce : mats.Guaina);
            int start = mbRoof.vertices.Count;
            foreach (var p in poly)
            {
                mbRoof.vertices.Add(new Vector3(p.x, height, p.y));
                mbRoof.normals.Add(Vector3.up);
                mbRoof.uvs.Add(p * 0.35f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mbRoof.triangles.Add(start + idx);

            // rilievi lungo le facciate: marcapiano a ogni piano e cantonali in pietra agli angoli (case storiche)
            if (historic)
            {
                for (int f = 0; f < upperFloors; f++)
                    ExtrudeCornice(mbStone, footprint, groundH + f * floorUp - 0.21f * (floorUp / 3.8f), 0.21f * (floorUp / 3.8f), 0.07f, comuni);
                for (int i = 0; i < footprint.Count; i++)
                {
                    if (comuni != null && comuni[i]) continue;   // muro fra due case: intonaco e basta
                    Vector3 p0 = footprint[i], p1 = footprint[(i + 1) % footprint.Count];
                    if (!ccw) { var t = p0; p0 = p1; p1 = t; }
                    Vector3 e = p1 - p0;
                    float l = e.magnitude;
                    if (l < 2f) continue;
                    Vector3 d = e / l, o = Vector3.Cross(Vector3.up, d).normalized;
                    float y = Mathf.Atan2(o.x, o.z) * Mathf.Rad2Deg;
                    foreach (var (q, s) in new[] { (p0, 1f), (p1, -1f) })
                        mbStone.AddBox(q + d * (s * 0.24f) + o * 0.03f, new Vector3(0.48f, height, 0.06f), y);
                    // doccioni in pietra che scaricano il lastrico solare, uno ogni 5-8 m sotto il parapetto
                    int nd = Mathf.Max(1, Mathf.RoundToInt(l / 6.5f));
                    for (int k = 0; k < nd; k++)
                        lib.AddInstanced("kit_doccione", p0 + d * (l * (k + 0.5f) / nd) + Vector3.up * (height - 0.2f) + o * 0.005f,
                            y, Vector3.one, KitDistance, true);
                }
            }

            // cornicione aggettante in pietra leccese (il parapetto sopra lo fa ogni casa col suo intonaco)
            ExtrudeCornice(mbStone, footprint, height - 0.16f, 0.22f, 0.20f, comuni);

            // sul terrazzo: cisterna dell'acqua, antenna TV, pannello solare (punti a caso dentro la sagoma)
            Vector3 RoofSpot()
            {
                for (int k = 0; k < 6; k++)
                {
                    var c = new Vector2(centroid.x, centroid.z);
                    var q = Vector2.Lerp(c, poly[rng.Next(poly.Count)], 0.25f + (float)rng.NextDouble() * 0.5f);
                    if (PolygonUtil.Contains(poly, q)) return new Vector3(q.x, height, q.y);
                }
                return new Vector3(centroid.x, height, centroid.z);
            }
            float roofArea = Mathf.Abs(PolygonUtil.SignedArea(poly));
            // un giro di arredi ogni 150 m2 di tetto: un isolato intero aveva una cisterna sola
            int giri = Mathf.Clamp(Mathf.RoundToInt(roofArea / 150f), 1, 10);
            for (int giro = 0; giro < giri && roofArea > 40f; giro++)
            {
                var mbWhite = props.Get(mats.Faro);
                if (rng.NextDouble() < 0.45)
                {
                    Vector3 tp = RoofSpot();
                    mbIron.AddBox(tp, new Vector3(1.1f, 0.35f, 1.1f), 0f);
                    mbWhite.AddCylinder(tp + Vector3.up * 0.35f, 0.6f, 1.2f, 10);
                }
                if (rng.NextDouble() < 0.3)
                {
                    Vector3 ap = RoofSpot();
                    mbIron.AddCylinder(ap, 0.03f, 2.6f, 4);
                    float ay = (float)rng.NextDouble() * 180f;
                    mbIron.AddBox(ap + Vector3.up * 2.2f, new Vector3(1.2f, 0.03f, 0.03f), ay);
                    mbIron.AddBox(ap + Vector3.up * 2.45f, new Vector3(0.8f, 0.03f, 0.03f), ay);
                }
                if (!historic && rng.NextDouble() < 0.25)
                {
                    // pannello solare termico verso sud, col suo serbatoio
                    Vector3 sp = RoofSpot();
                    props.Get(mats.Get("pannello_solare", new Color(0.12f, 0.16f, 0.26f), 0.7f)).AddBox(sp + Vector3.up * 0.3f, new Vector3(2f, 0.06f, 1.1f), 0f);
                    mbIron.AddBox(sp, new Vector3(1.9f, 0.3f, 0.06f), 0f);
                    mbWhite.AddBox(sp + new Vector3(0f, 0.8f, 0.55f), new Vector3(1.8f, 0.45f, 0.45f), 0f);
                }
            }

            // torrino delle scale che sbuca sul terrazzo, sui tetti grandi
            for (int giro = 0; giro < giri && roofArea > 250f; giro++)
                if (rng.NextDouble() < 0.4)
                {
                    Vector3 tp = RoofSpot();
                    props.Get(stile.Plain).AddBox(tp, new Vector3(2.6f, 2.4f, 3.2f), (float)rng.NextDouble() * 90f);
                }

            // camino salentino sul terrazzo (~35% delle case)
            for (int giro = 0; giro < giri; giro++)
            if (rng.NextDouble() < 0.35)
            {
                float ch = 1.15f + (float)rng.NextDouble() * 0.55f;
                Vector3 cpos = giri == 1 ? new Vector3(centroid.x, height, centroid.z) : RoofSpot();
                props.Get(stile.Plain).AddBox(cpos, new Vector3(0.65f, ch, 0.65f), 0f);
                mbStone.AddBox(cpos + Vector3.up * ch, new Vector3(0.82f, 0.14f, 0.82f), 0f);
            }
        }

        /// <summary>Due rettangoli si coprono per più di 10 cm: nessuno dei loro lati li separa.</summary>
        static bool SiCoprono(List<Vector2> p, List<Vector2> q)
        {
            foreach (var r in new[] { p, q })
                for (int i = 0; i < 2; i++)
                {
                    Vector2 asse = (r[i + 1] - r[i]).normalized;
                    float p0 = float.MaxValue, p1 = float.MinValue, q0 = float.MaxValue, q1 = float.MinValue;
                    foreach (var v in p) { float x = Vector2.Dot(v, asse); p0 = Mathf.Min(p0, x); p1 = Mathf.Max(p1, x); }
                    foreach (var v in q) { float x = Vector2.Dot(v, asse); q0 = Mathf.Min(q0, x); q1 = Mathf.Max(q1, x); }
                    if (p1 < q0 + 0.1f || q1 < p0 + 0.1f) return false;
                }
            return true;
        }

        /// <summary>Distanza fino a cui si disegnano i pezzi 3D delle facciate: oltre basta la texture dipinta.</summary>
        const float KitDistance = 170f;

        /// <summary>
        /// Posa i pezzi del kit lungo un tratto di facciata ca-cb su cui la texture va da u = uOff a uOff + uLen
        /// (1 u = 2 campate = 7.6 m) e, in verticale, da yBase per hFascia metri (256 px = 3.8 m, si stira come il disegno).
        /// </summary>
        /// <summary>Asta a sezione quadrata da a a b (bracci delle tende).</summary>
        static void Barra(MeshBuilder mb, Vector3 a, Vector3 b, float r)
        {
            Vector3 d = (b - a).normalized;
            Vector3 u = Vector3.Cross(d, Mathf.Abs(d.y) > 0.9f ? Vector3.right : Vector3.up).normalized * r;
            Vector3 v = Vector3.Cross(d, u).normalized * r;
            Vector3[] q = { u + v, u - v, -u - v, -u + v };
            for (int i = 0; i < 4; i++)
            {
                Vector3 p0 = q[i], p1 = q[(i + 1) % 4];
                mb.AddQuad(a + p0, a + p1, b + p1, b + p0);
                mb.AddQuad(b + p0, b + p1, a + p1, a + p0);
            }
        }

        static void PosaKit(PropLibrary lib, SalentoMaterials.Elemento[] els, Vector3 ca, Vector3 cb, Vector3 fuori, float yaw,
            float uOff, float uLen, float yBase, float hFascia, float saltaU0 = 0f, float saltaU1 = 0f)
        {
            if (els == null || els.Length == 0) return;
            Vector3 seg = cb - ca;
            float clen = seg.magnitude;
            if (clen < 0.5f) return;
            Vector3 dir = seg / clen;
            var scala = new Vector3(clen / (uLen * 7.6f), hFascia / 3.8f, 1f);
            // balconi: una variante per facciata (stessa per tutti i balconi del tratto), dal punto d'inizio del muro.
            // 0 ringhiera dipinta, 1 panciuta verde, 2 a riccioli coi gerani, 3 lamiera anni '60
            int h = Mathf.Abs(Mathf.RoundToInt(ca.x * 3f) * 73856093 ^ Mathf.RoundToInt(ca.z * 3f) * 19349663);
            int[] pesi = { 0, 0, 0, 1, 1, 2, 2, 2, 3, 3 };
            int variante = pesi[h % pesi.Length];
            foreach (var e in els)
                for (float U = Mathf.Floor(uOff) + e.u; U < uOff + uLen; U += 1f)
                {
                    if (U <= uOff || (U > saltaU0 && U < saltaU1)) continue;   // dove c'è la loggia non c'è muro
                    float t = (U - uOff) / uLen;
                    Vector3 p = ca + dir * (t * clen) + Vector3.up * (yBase + e.v * hFascia) + fuori * 0.005f;
                    // ombre solo dai balconi: per cornici e persiane basta la normal map (e costano metà dei disegni)
                    string k = e.k;
                    if (variante > 0 && k.StartsWith("kit_balcone") && lib.Has(k + "_v" + variante)) k += "_v" + variante;
                    lib.AddInstanced(k, p, yaw, scala, KitDistance, k.StartsWith("kit_balcone"));
                }
        }

        /// <summary>
        /// Loggia del piano nobile (Tools/modelli/logge.py) per questa facciata: variante 1-3, o 0 se non ce n'è.
        /// Solo facciate di almeno 3 campate, circa una su sei, e mai vicino a negozi o luoghi con un modello proprio:
        /// il muro aperto scoprirebbe l'insegna o il modello dentro la casa.
        /// </summary>
        static int Loggia(SalentoWorld world, PropLibrary lib, Vector3 ca, Vector3 cb, int g)
        {
            if (g < 3 || !lib.Has("loggia_1_vano")) return 0;
            int h = Mathf.Abs(Mathf.RoundToInt(ca.x * 7f) * 19349663 ^ Mathf.RoundToInt(ca.z * 7f) * 73856093);
            if (h % 6 != 0) return 0;
            var meta = new Vector2((ca.x + cb.x) * 0.5f, (ca.z + cb.z) * 0.5f);
            if (world.PoiVicino(meta, (cb - ca).magnitude * 0.5f + 4f)) return 0;
            return 1 + h / 6 % 3;
        }

        /// <summary>Le piante degli altri edifici a meno di 20 m da questo, anche di quelli non ancora costruiti.</summary>
        static List<(Vector2 min, Vector2 max, List<Vector2> poly)> Vicini(OsmTownData data, Vector3 center, Vector2 shift, List<Vector2> poly)
        {
            Riquadro(poly, out var min, out var max, out var c);
            var vicini = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            foreach (var b in data.buildings)
            {
                var q = ToPoints(b.points, center, shift).ConvertAll(p => new Vector2(p.x, p.z));
                if (q.Count < 3) continue;
                Riquadro(q, out var qmin, out var qmax, out var qc);
                if (qmin.x > max.x + 20f || qmax.x < min.x - 20f || qmin.y > max.y + 20f || qmax.y < min.y - 20f) continue;
                // la chiesa stessa, o la sua copia nei dati DBT
                if (PolygonUtil.Contains(poly, qc) || PolygonUtil.Contains(q, c)) continue;
                vicini.Add((qmin, qmax, q));
            }
            return vicini;
        }

        static void Riquadro(List<Vector2> poly, out Vector2 min, out Vector2 max, out Vector2 centro)
        {
            min = max = poly[0];
            centro = Vector2.zero;
            foreach (var p in poly) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); centro += p / poly.Count; }
        }

        /// <summary>
        /// Altezza di una chiesa: il DBT a volte dà la quota del campanile (Maglie: 48 m) o quella della strada (2-3 m,
        /// e la chiesa restava una scatola bassa). Se il numero non torna con la pianta, si usa quello tipico.
        /// </summary>
        static float AltezzaChiesa(List<Vector2> poly, float h)
        {
            float tipica = Mathf.Min(18f, 4f + 0.5f * Mathf.Sqrt(Mathf.Abs(PolygonUtil.SignedArea(poly))));
            return (h >= 5f && h >= 0.4f * tipica && h <= 1.4f * tipica) || (h > 0f && h < 5f && tipica < 6f) ? h : tipica;
        }

        /// <summary>Lati della sagoma in senso antiorario; quelli quasi in fila (meno di 10 gradi) diventano uno solo.</summary>
        static List<(Vector2 a, Vector2 b)> LatiChiesa(List<Vector2> poly)
        {
            var p = new List<Vector2>(poly);
            if (p.Count > 3 && (p[0] - p[p.Count - 1]).sqrMagnitude < 0.01f) p.RemoveAt(p.Count - 1);
            if (PolygonUtil.SignedArea(p) < 0) p.Reverse();
            var buoni = new List<Vector2>(p.Count);
            for (int i = 0; i < p.Count; i++)
                if (Vector2.Angle(p[i] - p[(i + p.Count - 1) % p.Count], p[(i + 1) % p.Count] - p[i]) >= 10f) buoni.Add(p[i]);
            if (buoni.Count < 3) buoni = p;
            var lati = new List<(Vector2 a, Vector2 b)>(buoni.Count);
            for (int i = 0; i < buoni.Count; i++) lati.Add((buoni[i], buoni[(i + 1) % buoni.Count]));
            return lati;
        }

        /// <summary>
        /// Chiesa senza modello proprio: facciata (barocca a due ordini, a capanna col rosone, intonacata con la vela,
        /// cappella) sul lato corto che guarda la via o la piazza (o dove dice `verso`), scalata sulla larghezza e l'altezza vere;
        /// davanti il sagrato a chianche con i gradini e i paracarri, se c'è spazio prima della carreggiata;
        /// nelle chiese alte un campanile sull'angolo.
        /// </summary>
        static void ChiesaDelPaese(MeshBatcher buildings, SalentoMaterials mats, List<Vector3> pts, List<Vector2> poly,
            float h, string kind, float verso, Carreggiate carreggiate, List<(string name, List<Vector3> pts)> piazze,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> altri, System.Random rng)
        {
            var lib = Lib(mats);
            if (!lib.Has("chiesa_semplice")) return;
            // facciata, lesene, finestroni e campanile sono modelli: prendono la stessa pietra dei muri di questa chiesa
            Material suaPietra = mats.PietraDi(pts[0]);
            System.Func<Material, Material> tinta = m => m.name == "prop_chiesa_pietra" ? suaPietra : m;
            bool Libero(Vector2 q)
            {
                foreach (var o in altri)
                    if (q.x > o.min.x && q.x < o.max.x && q.y > o.min.y && q.y < o.max.y && PolygonUtil.Contains(o.poly, q)) return false;
                return true;
            }
            bool InPiazza(Vector2 q)
            {
                foreach (var pz in piazze)
                {
                    var pp = new List<Vector2>(pz.pts.Count);
                    foreach (var v in pz.pts) pp.Add(new Vector2(v.x, v.z));
                    if (PolygonUtil.Contains(pp, q)) return true;
                }
                return false;
            }

            // Lato della facciata (stesso criterio di Tools/controlla_aerea.py): un lato corto, in prima fila, vicino a una
            // via o a una piazza. Con `verso` nei dati decide quello: il lato più avanti che guarda da quella parte.
            var lati = LatiChiesa(poly);
            if (lati.Count < 3) return;
            var misure = new List<(float len, Vector2 fuori, float largo, float fondo, float arretra)>(lati.Count);
            float stretto = float.MaxValue;
            foreach (var (a, b) in lati)
            {
                float len = Vector2.Distance(a, b);
                Vector2 d = (b - a) / len, fuori = new Vector2(d.y, -d.x);
                float d0 = float.MaxValue, d1 = float.MinValue, f0 = float.MaxValue, f1 = float.MinValue;
                foreach (var q in poly)
                {
                    float qd = Vector2.Dot(q, d), qf = Vector2.Dot(q, fuori);
                    d0 = Mathf.Min(d0, qd); d1 = Mathf.Max(d1, qd); f0 = Mathf.Min(f0, qf); f1 = Mathf.Max(f1, qf);
                }
                misure.Add((len, fuori, d1 - d0, f1 - f0, f1 - Vector2.Dot(a, fuori)));
                stretto = Mathf.Min(stretto, Mathf.Min(d1 - d0, f1 - f0));
            }
            int best = -1; float bestScore = float.MaxValue, bestD = 0f;
            for (int i = 0; i < lati.Count; i++)
            {
                var mi = misure[i];
                if (mi.len < (verso > 0f ? 3.5f : Mathf.Max(3.5f, Mathf.Min(8f, 0.45f * stretto)))) continue;
                Vector2 m = (lati[i].a + lati[i].b) * 0.5f;
                float D = 16f;
                for (float t = 0.5f; t < 16f; t += 0.5f)
                {
                    Vector2 q = m + mi.fuori * t;
                    if (!Libero(q)) { D = 60f; break; }
                    if (carreggiate.Copre(new Vector3(q.x, 0f, q.y), -1)) { D = t; break; }
                    if (InPiazza(q)) { D = t + 5f; break; }
                }
                float score;
                if (verso > 0f)
                {
                    float g = (verso + 180f) * Mathf.Deg2Rad, accordo = mi.fuori.x * Mathf.Sin(g) + mi.fuori.y * Mathf.Cos(g);
                    if (accordo < 0.8f) continue;
                    score = mi.arretra - mi.len * 0.3f - accordo * 10f;
                    if (D > 50f) D = 0f;   // si sa che è lì: niente sagrato, ma la facciata sì
                }
                else score = D + mi.arretra * 0.7f + (mi.largo > mi.fondo * 1.25f ? 10f : 0f);
                if (score < bestScore) { bestScore = score; best = i; bestD = D; }
            }
            if (best < 0 || bestD > 50f) return;
            var (A, B) = lati[best];
            float L = Vector2.Distance(A, B);
            Vector2 dir2 = (B - A) / L, out2 = new Vector2(dir2.y, -dir2.x);
            Vector3 dir = new Vector3(dir2.x, 0f, dir2.y), outV = new Vector3(out2.x, 0f, out2.y);
            Vector3 mid = new Vector3((A.x + B.x) * 0.5f, 0f, (A.y + B.y) * 0.5f);
            float yaw = Mathf.Atan2(outV.x, outV.z) * Mathf.Rad2Deg;

            // sagrato: chianche alla quota dell'ultimo gradino, gradini da 15 cm verso la via, paracarri agli angoli
            float prof = Mathf.Clamp(bestD - 0.8f, 0f, 7f);
            int gradini = prof >= 3.5f ? 3 : prof >= 2.2f ? 2 : prof >= 1.2f ? 1 : 0;
            float quota = gradini * 0.15f;
            if (gradini > 0)
            {
                float wS = L + 1.2f, piano = prof - gradini * 0.4f;
                var chianche = buildings.Get(mats.Basolato);
                var pietra = buildings.Get(suaPietra);
                chianche.AddBox(mid + outV * (piano * 0.5f), new Vector3(wS, quota, piano), yaw);
                for (int k = 0; k < gradini; k++)
                    pietra.AddBox(mid + outV * (piano + 0.4f * k + 0.2f), new Vector3(wS - 0.001f * k, quota - 0.15f * k, 0.4f), yaw);
                for (int s = -1; s <= 1; s += 2)
                    pietra.AddCylinder(mid + dir * (s * (wS * 0.5f - 0.25f)) + outV * (prof - 0.3f), 0.2f, 0.75f, 8, 0.15f);
            }

            // facciata: barocca nelle chiese grandi, cappella nelle piccole, altrimenti capanna o intonacata
            string nome; float W0, H0;
            double r = rng.NextDouble();
            if (kind == "chapel" || L < 6.5f || h < 8f) { nome = "chiesa_cappella"; W0 = 6f; H0 = 7f; }
            else if (L >= 9.5f && h >= 12f && (r < 0.55 || L > 12.5f)) { nome = "chiesa_barocca"; W0 = 12f; H0 = 14f; }
            else if (L >= 8f && r < 0.75) { nome = "chiesa_capanna"; W0 = 10f; H0 = 10f; }
            else { nome = "chiesa_semplice"; W0 = 8f; H0 = 9f; }
            // su un fronte molto largo la facciata resta in proporzione al centro; ai lati il muro delle navate, finito come i fianchi
            float sx = Mathf.Min(L / W0, 1.35f), sy = Mathf.Clamp((h - quota) / H0, sx * 0.8f, sx * 1.3f);
            lib.AddInstanced(nome, mid + Vector3.up * quota + outV * 0.02f, yaw, new Vector3(sx, sy, Mathf.Min(sx, 1.3f)), 600f, true, tinta);

            for (int i = 0; i < lati.Count; i++)
                if (i != best) FiancoChiesa(buildings.Get(suaPietra), lib, tinta, lati[i].a, lati[i].b, h, Libero);
            Vector2 meta = dir2 * (W0 * sx * 0.5f), centro = (A + B) * 0.5f;
            FiancoChiesa(buildings.Get(suaPietra), lib, tinta, A, centro - meta, h, Libero);
            FiancoChiesa(buildings.Get(suaPietra), lib, tinta, centro + meta, B, h, Libero);

            // campanile sull'angolo, un po' dietro la facciata (quella a vela ce l'ha già)
            if (h >= 11f && nome != "chiesa_cappella" && nome != "chiesa_semplice")
            {
                int lato = rng.Next(2) == 0 ? -1 : 1;
                Vector3 angolo = mid + dir * (lato * (Mathf.Min(L * 0.5f, W0 * sx * 0.5f + 3f) - 1.7f)) - outV * 1.9f;
                float sT = Mathf.Clamp(L / 10f, 0.85f, 1.25f);
                float hT = Mathf.Max(h + 8f, 18f);
                lib.AddInstanced(rng.Next(2) == 0 ? "campanile_1" : "campanile_2", angolo, yaw, new Vector3(sT, hT / 22f, sT), 900f, true, tinta);
            }
        }

        /// <summary>
        /// Muro di chiesa fuori dalla facciata, a campate di circa 4.5 m: zoccolo, lesene, finestroni in alto e, sui lati
        /// lunghi, una porta al centro. Si saltano le campate contro un'altra casa.
        /// </summary>
        static void FiancoChiesa(MeshBuilder pietra, PropLibrary lib, System.Func<Material, Material> tinta, Vector2 a, Vector2 b, float h, System.Func<Vector2, bool> libero)
        {
            float len = Vector2.Distance(a, b);
            if (len < 3f) return;
            Vector2 d = (b - a) / len, fuori = new Vector2(d.y, -d.x);
            float yaw = Mathf.Atan2(fuori.x, fuori.y) * Mathf.Rad2Deg;
            int campate = Mathf.Max(1, Mathf.RoundToInt(len / 4.5f));
            float larga = len / campate;
            float s = Mathf.Clamp(h / 12f, 0.6f, 1.6f);   // finestre e porta crescono con la chiesa, senza deformarsi
            Vector3 In(float t, float y) => new Vector3(a.x + d.x * t, y, a.y + d.y * t);
            void Zoccolo(float t0, float t1) =>
                pietra.AddBox(In((t0 + t1) * 0.5f, 0f) + new Vector3(fuori.x, 0f, fuori.y) * 0.05f, new Vector3(t1 - t0, 0.7f, 0.16f), yaw);
            bool prima = false;
            for (int k = 0; k <= campate; k++)
            {
                float t = k * larga;
                bool aperta = k < campate && libero(a + d * (t + larga * 0.5f) + fuori * 1.2f);
                // lesena fra due campate (agli spigoli rientra di mezza larghezza)
                if (aperta || prima)
                    lib.AddInstanced("chiesa_lesena", In(Mathf.Clamp(t, 0.45f, len - 0.45f), 0f), yaw, new Vector3(1f, (h - 0.2f) / 10f, 1f), KitDistance, false, tinta);
                prima = aperta;
                if (!aperta) continue;
                float m = t + larga * 0.5f, mezzaPorta = 1.15f * s;
                bool porta = len >= 12f && k == campate / 2;
                if (porta)
                {
                    lib.AddInstanced("chiesa_porta_lato", In(m, 0f), yaw, Vector3.one * s, KitDistance, false, tinta);
                    Zoccolo(t, m - mezzaPorta);
                    Zoccolo(m + mezzaPorta, t + larga);
                }
                else Zoccolo(t, t + larga);
                lib.AddInstanced("chiesa_finestrone", In(m, h * 0.55f), yaw, Vector3.one * s, KitDistance, false, tinta);
            }
        }

        /// <summary>Lato per lato, i muri in comune con la casa accanto (null = nessuno).</summary>
        static bool[] Comuni(OsmBuilding b, int lati)
        {
            if (b.comuni == null || b.comuni.Count == 0) return null;
            var r = new bool[lati];
            foreach (int i in b.comuni) if (i < lati) r[i] = true;
            return r;
        }

        /// <summary>
        /// Piani dall'altezza vera dell'edificio. Centro storico: piano terra a volta ~1.15 volte gli altri (~3.8 m);
        /// case recenti: piani da ~3.05 m, piano terra appena più alto. Mai piani più bassi di 3.2 m (storico) / 2.7 m.
        /// </summary>
        public static void Piani(float height, bool historic, out float groundH, out int upperFloors, out float floorUp)
        {
            float tipico = historic ? 3.8f : 3.05f, minimo = historic ? 3.2f : 2.7f, pesoTerra = historic ? 1.15f : 1.05f;
            int n = Mathf.RoundToInt((height - (pesoTerra - 1f) * tipico) / tipico);
            n = Mathf.Max(1, Mathf.Min(n, Mathf.FloorToInt(height / minimo - pesoTerra + 1f)));   // mai piani sotto il minimo
            if (n == 1) { groundH = height; upperFloors = 0; floorUp = 0f; return; }
            floorUp = height / (pesoTerra + n - 1);
            groundH = floorUp * pesoTerra;
            upperFloors = n - 1;
        }

        /// <summary>Divide la pianta di un isolato in pendenza in case larghe 5-10 m, ognuna con meno di un metro di dislivello:
        /// si taglia a metà (più o meno) nel verso in cui sale di più, finché basta, e dove è più lunga di 20 m. 'comuni' = lati che sono muri fra due case.</summary>
        static List<(List<Vector3> casa, bool[] comuni)> Gradoni(List<Vector3> pianta, List<int> giaComuni = null)
        {
            const float Salto = 0.9f, LatoMinimo = 9f, LatoMassimo = 20f, AreaMinima = 14f;
            var fatte = new List<(List<Vector3>, bool[])>();
            var primo = new List<(Vector2 p, bool taglio)>(pianta.Count);
            for (int i = 0; i < pianta.Count; i++) primo.Add((new Vector2(pianta[i].x, pianta[i].z), giaComuni != null && giaComuni.Contains(i)));
            if (primo.Count > 3 && (primo[0].p - primo[primo.Count - 1].p).sqrMagnitude < 0.01f) primo.RemoveAt(primo.Count - 1);
            var daFare = new Stack<List<(Vector2 p, bool taglio)>>();
            daFare.Push(primo);
            // gli assi della casa: il lato più lungo e il suo traverso
            Vector2 asse = Vector2.right;
            float lungo = 0f;
            for (int i = 0; i < primo.Count; i++)
            {
                Vector2 e = primo[(i + 1) % primo.Count].p - primo[i].p;
                if (e.magnitude > lungo) { lungo = e.magnitude; asse = e / lungo; }
            }
            while (daFare.Count > 0)
            {
                var c = daFare.Pop();
                float alto = float.MinValue, basso = float.MaxValue;
                foreach (var v in c) { float q = Rilievo.Quota(v.p.x, v.p.y); alto = Mathf.Max(alto, q); basso = Mathf.Min(basso, q); }
                List<List<(Vector2 p, bool taglio)>> pezzi = null;
                if (fatte.Count + daFare.Count < 200)
                {
                    var versi = new List<(float quanto, Vector2 d, float da, float a)>();
                    foreach (var d in new[] { asse, new Vector2(-asse.y, asse.x) })
                    {
                        float da = float.MaxValue, a = float.MinValue;
                        foreach (var v in c) { float t = Vector2.Dot(v.p, d); da = Mathf.Min(da, t); a = Mathf.Max(a, t); }
                        if (a - da < LatoMinimo) continue;
                        // quanto sale in questo verso: media dei vertici della metà alta meno quella bassa
                        float s1 = 0f, s2 = 0f; int n1 = 0, n2 = 0;
                        foreach (var v in c)
                            if (Vector2.Dot(v.p, d) < (da + a) * 0.5f) { s1 += Rilievo.Quota(v.p.x, v.p.y); n1++; }
                            else { s2 += Rilievo.Quota(v.p.x, v.p.y); n2++; }
                        float sale = alto - basso > Salto ? Mathf.Abs(s1 / Mathf.Max(1, n1) - s2 / Mathf.Max(1, n2)) : 0f;
                        if (sale < 0.25f) sale = a - da > LatoMassimo ? 0.001f * (a - da) : 0f;   // in piano ma troppo lunga: due case
                        if (sale > 0f) versi.Add((sale, d, da, a));
                    }
                    versi.Sort((x, y) => y.quanto.CompareTo(x.quanto));
                    foreach (var (_, d, da, a) in versi)
                    {
                        // non proprio a metà: le case vere non sono tutte larghe uguali. Se ne esce uno spicchio troppo
                        // piccolo per essere una casa (piante a L, a pettine...) si prova un po' più in qua o in là
                        float dove = Mathf.Lerp(0.43f, 0.57f, SiepiTende.Seme(new Vector3(da, 0f, a)) % 100 / 99f);
                        for (int prova = 0; prova < 7 && pezzi == null; prova++)
                        {
                            float qui = dove + (prova + 1) / 2 * 0.09f * (prova % 2 == 0 ? 1f : -1f);
                            pezzi = new List<List<(Vector2 p, bool taglio)>>();
                            PolygonUtil.Taglia(c, d * Mathf.Lerp(da, a, qui), new Vector2(-d.y, d.x), pezzi);
                            if (pezzi.Count < 2 || pezzi.Exists(z => Mathf.Abs(PolygonUtil.SignedArea(z.ConvertAll(v => v.p))) < AreaMinima)) pezzi = null;
                        }
                        if (pezzi != null) break;
                    }
                }
                if (pezzi != null) foreach (var z in pezzi) daFare.Push(z);
                else fatte.Add((c.ConvertAll(v => new Vector3(v.p.x, 0f, v.p.y)), c.ConvertAll(v => v.taglio).ToArray()));
            }
            return fatte;
        }

        /// <summary>Muro di sostegno sotto una chiesa o un capannone in pendenza (le case scendono con la facciata, vedi
        /// BuildSalentoBuilding). Il palazzo è posato alla quota più alta della pianta
        /// (MeshBatcher.Ancora): a valle il piede del muro scende fino a terra e la facciata si stira. Qui un basamento
        /// della stessa pietra, sporgente di 35 cm, copre quel tratto dal piano del palazzo fino al terreno.
        /// Va chiamato dentro l'ancora: il bordo alto resta rigido, quello basso segue il terreno.</summary>
        static void Basamento(MeshBuilder mb, List<Vector3> pianta)
        {
            const float Sporge = 0.35f, Cima = 0.03f, DislivelloMinimo = 1.5f;
            float quota = Rilievo.QuotaCasa(pianta), piuBasso = quota;
            var poly = new List<Vector2>(pianta.Count);
            foreach (var p in pianta) { poly.Add(new Vector2(p.x, p.z)); piuBasso = Mathf.Min(piuBasso, Rilievo.Quota(p.x, p.z)); }
            if (quota - piuBasso < DislivelloMinimo) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            for (int i = 0; i < pianta.Count; i++)
            {
                Vector3 a = pianta[i], b = pianta[(i + 1) % pianta.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                a.y = b.y = Cima;
                Vector3 lato = b - a;
                float len = lato.magnitude;
                if (len < 0.1f) continue;
                Vector3 dir = lato / len, fuori = Vector3.Cross(Vector3.up, dir);
                Vector3 a1 = a + (fuori - dir) * Sporge, b1 = b + (fuori + dir) * Sporge;   // filo esterno, allungato agli spigoli
                float da = quota + Cima - Rilievo.Quota(a1.x, a1.z), db = quota + Cima - Rilievo.Quota(b1.x, b1.z);
                if (da < 0.3f && db < 0.3f) continue;   // lato a monte: niente da coprire
                Vector3 a0 = a1, b0 = b1;
                a0.y = b0.y = 0f;                       // a terra: segue il terreno
                int v = mb.vertices.Count;
                mb.AddQuad(a1, b1, b0, a0);
                // coordinate texture dalle misure vere (in piano il muro è alto 3 cm)
                float u = (len + 2f * Sporge) * 0.25f;
                mb.uvs[v] = new Vector2(0f, 0f); mb.uvs[v + 1] = new Vector2(u, 0f);
                mb.uvs[v + 2] = new Vector2(u, -db * 0.25f); mb.uvs[v + 3] = new Vector2(0f, -da * 0.25f);
                mb.AddQuad(a, b, b1, a1);               // copertina fra il muro del palazzo e il filo esterno
            }
        }

        /// <summary>Cornicione aggettante attorno al perimetro dell'edificio, tranne sui muri in comune con la casa accanto.</summary>
        static void ExtrudeCornice(MeshBuilder mb, List<Vector3> footprint, float baseY, float height, float outset, bool[] comuni = null)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            if (footprint.Count < 3) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (comuni != null && comuni[i]) continue;
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 edge = b - a;
                float len = edge.magnitude;
                if (len < 0.1f) continue;
                Vector3 dir = edge / len;
                Vector3 outN = Vector3.Cross(Vector3.up, dir).normalized;
                Vector3 center = (a + b) * 0.5f + outN * (outset * 0.5f) + Vector3.up * baseY;
                float yaw = Mathf.Atan2(outN.x, outN.z) * Mathf.Rad2Deg;
                mb.AddBox(center, new Vector3(len + outset * 2f, height, outset), yaw);
            }
        }

        /// <summary>
        /// Arredo urbano salentino: lampioni in ferro battuto, cestini, fioriere in pietra/terracotta,
        /// panchine in legno e pietra leccese, dissuasori nelle zone pedonali, alberi lungo i viali larghi
        /// e arredi perimetrali in tutte le piazze dei paesi.
        /// </summary>
        static System.Collections.IEnumerator PlaceUrbanDetails(string paese, SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift, float radius,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> buildingPolys,
            List<(string name, List<Vector3> pts)> plazaAreas,
            MeshBatcher props, MeshBatcher solid, SalentoMaterials mats, System.Random rng,
            Dictionary<long, List<int>> nodi, Carreggiate carreggiate, List<Vector2> porte, Suolo suolo)
        {
            var mbIron = props.Get(mats.Ferro);
            var mbLantern = props.Get(mats.Lanterna);
            var mbStone = props.Get(mats.PietraLeccese);
            var mbWood = props.Get(mats.Legno);
            var mbPot = props.Get(mats.Terracotta);
            var mbOlive = props.Get(mats.Ulivo);
            var mbPine = props.Get(mats.Pino);
            var mbTrunk = props.Get(mats.Tronco);

            var lamps = new List<Vector2>();
            var furniture = new List<Vector2>();
            var trees = new List<Vector2>();

            // segmenti delle carreggiate carrabili: evita di piazzare alberi/panchine/lampioni dentro un incrocio!
            var roadSegs = new List<(Vector2 a, Vector2 b, float halfW)>();
            foreach (var w in data.ways)
            {
                if (w.kind == "footway" || w.kind == "track" || w.kind == "rail") continue;
                var wpts = ToPoints(w.points, center, shift);
                float hw = w.width * 0.5f;
                for (int i = 0; i < wpts.Count - 1; i++)
                    roadSegs.Add((new Vector2(wpts[i].x, wpts[i].z), new Vector2(wpts[i + 1].x, wpts[i + 1].z), hw));
            }
            roadSegs.AddRange(StradeVicine(world, new Vector2(center.x, center.z), radius * 1.2f));
            world.TownRoadSegs[paese] = roadSegs;   // al posto di quelle di prima: il paese si ricarica ogni volta che ci si torna

            // griglie per i controlli di FreePoint; oltre questi margini si torna a controllare tutto
            const float GridBuildingMargin = 2.5f, GridRoadMargin = 1f;
            var buildingGrid = new CellGrid();
            for (int i = 0; i < buildingPolys.Count; i++)
                buildingGrid.Add(i, buildingPolys[i].min - Vector2.one * GridBuildingMargin, buildingPolys[i].max + Vector2.one * GridBuildingMargin);
            var roadGrid = new CellGrid();
            for (int i = 0; i < roadSegs.Count; i++)
            {
                var s = roadSegs[i];
                var m = Vector2.one * (s.halfW + GridRoadMargin);
                roadGrid.Add(i, Vector2.Min(s.a, s.b) - m, Vector2.Max(s.a, s.b) + m);
            }

            bool OnAnyRoad(Vector2 p, float extraMargin)
            {
                var ids = extraMargin <= GridRoadMargin ? roadGrid.At(p) : null;
                int n = ids != null ? ids.Count : roadSegs.Count;
                for (int k = 0; k < n; k++)
                {
                    var s = roadSegs[ids != null ? ids[k] : k];
                    float lim = s.halfW + extraMargin;
                    if (lim <= 0f) continue;          // margine negativo più grande della via: la via non conta
                    float minX = Mathf.Min(s.a.x, s.b.x) - lim, maxX = Mathf.Max(s.a.x, s.b.x) + lim;
                    if (p.x < minX || p.x > maxX) continue;
                    float minY = Mathf.Min(s.a.y, s.b.y) - lim, maxY = Mathf.Max(s.a.y, s.b.y) + lim;
                    if (p.y < minY || p.y > maxY) continue;
                    Vector2 ab = s.b - s.a;
                    float lenSq = ab.sqrMagnitude;
                    float t = lenSq > 0.0001f ? Mathf.Clamp01(Vector2.Dot(p - s.a, ab) / lenSq) : 0f;
                    Vector2 proj = s.a + ab * t;
                    if ((p - proj).sqrMagnitude < lim * lim) return true;
                }
                return false;
            }

            bool TooClose(List<Vector2> list, Vector2 p, float minDistSq)
            {
                for (int k = 0; k < list.Count; k++)
                    if ((list[k] - p).sqrMagnitude < minDistSq) return true;
                return false;
            }

            var lib = Lib(mats);

            void AddLamp(Vector3 p)
            {
                // sulla strada del ponte di Gallipoli i lampioni sono quelli a tre lanterne (Tools/modelli/gallipoli_mercato.py)
                int strato = Rilievo.Strato(p.x, p.z);
                if (strato > 0 && Rilievo.Terrapieni[strato - 1].genere == Rilievo.Terrapieno.Strada && lib.Has("lampione_tre"))
                {
                    Lampioni.AddTesta(paese, p + Vector3.up * 3.35f);
                    lib.Add("lampione_tre", props, props, p, (float)rng.NextDouble() * 360f, 1f, 450f);
                    return;
                }
                Lampioni.Add(paese, p);
                // fino a 450 m (prima 900): oltre è alto 4-5 pixel su 480 righe; di notte da lontano restano le corone di luce.
                // Lecce, 15/12/2026: 1.700 lampioni da 1.178 triangoli, 2 milioni di triangoli
                if (lib.Has("lampione")) { lib.Add("lampione", props, props, p, (float)rng.NextDouble() * 360f, 1f, 450f); return; }
                mbIron.AddCylinder(p, 0.13f, 0.65f, 5, 0.08f);
                mbIron.AddCylinder(p + Vector3.up * 0.65f, 0.065f, 3.55f, 5, 0.048f);
                mbIron.AddBox(p + Vector3.up * 4.58f, new Vector3(0.46f, 0.12f, 0.46f), 0f);
                mbLantern.AddBox(p + Vector3.up * 4.18f, new Vector3(0.34f, 0.40f, 0.34f), 0f);
            }

            void AddTrashBin(Vector3 p)
            {
                mbIron.AddCylinder(p, 0.19f, 0.78f, 6, 0.21f);
            }

            void AddPlanter(Vector3 p, float yaw, bool terracotta)
            {
                if (terracotta && lib.Has("vaso_terracotta"))
                {
                    // vaso di coccio vero (0.27 m -> ~0.6 m) con il cespuglio d'ulivo sopra
                    lib.Add("vaso_terracotta", props, props, p, yaw, 2.3f);
                    mbOlive.AddCylinder(p + Vector3.up * 0.46f, 0.42f, 0.62f, 6, 0.16f);
                }
                else if (terracotta)
                {
                    mbPot.AddCylinder(p, 0.30f, 0.52f, 6, 0.40f);
                    mbOlive.AddCylinder(p + Vector3.up * 0.48f, 0.46f, 0.68f, 6, 0.18f);
                }
                else
                {
                    mbStone.AddBox(p, new Vector3(0.95f, 0.46f, 0.62f), yaw);
                    Vector3 lungo = Quaternion.Euler(0, yaw, 0) * new Vector3(0.44f, 0f, 0f), terra = p + Vector3.up * 0.42f;
                    SiepiTende.AddSiepe(mats, props, props, terra - lungo, terra + lungo, 0.56f, 0.50f, SalentoMaterials.SpecieDi(p, true));
                }
            }

            void AddBench(Vector3 p, float yaw)
            {
                // panchina in ghisa e legno: il modello ha lo schienale verso +Z, la vecchia verso -Z
                if (lib.Has("panchina")) { lib.Add("panchina", props, props, p, yaw + 180f, 1f); return; }
                Quaternion q = Quaternion.Euler(0, yaw, 0);
                mbStone.AddBox(p + q * new Vector3(-0.68f, 0f, 0f), new Vector3(0.18f, 0.42f, 0.48f), yaw);
                mbStone.AddBox(p + q * new Vector3(0.68f, 0f, 0f), new Vector3(0.18f, 0.42f, 0.48f), yaw);
                mbWood.AddBox(p + Vector3.up * 0.42f, new Vector3(1.75f, 0.08f, 0.46f), yaw);
                mbWood.AddBox(p + q * new Vector3(0f, 0.58f, -0.22f), new Vector3(1.75f, 0.36f, 0.07f), yaw);
            }

            void AddStreetTree(Vector3 p, float h)
            {
                // aiuola in pietra leccese + tronco slanciato + chioma a ombrello mediterraneo alta da terra
                mbStone.AddBox(p, new Vector3(1.25f, 0.16f, 1.25f), 0f);
                // leccio (e ogni tanto una palma) da Tools/modelli/alberi_citta.py; se mancano, la chioma a dischi
                int k = Mathf.Abs(Mathf.RoundToInt(p.x * 7.3f + p.z * 3.1f));
                string nome = k % 7 == 0 ? "palma_1" : (k % 2 == 0 ? "leccio_1" : "leccio_2");
                if (lib.Has(nome)) { lib.Add(nome, props, props, p + Vector3.up * 0.15f, k % 360, h / (nome == "palma_1" ? 6.5f : 6f)); return; }
                mbTrunk.AddCylinder(p + Vector3.up * 0.15f, 0.16f, h * 0.66f, 5, 0.11f);
                mbPine.AddCylinder(p + Vector3.up * (h * 0.62f), h * 0.34f, h * 0.18f, 7, h * 0.36f);
                mbOlive.AddCylinder(p + Vector3.up * (h * 0.78f), h * 0.32f, h * 0.18f, 7, h * 0.10f);
            }

            bool FreePoint(Vector3 p, float buildingMargin = 0.4f, float roadMargin = 0.15f)
            {
                var p2 = new Vector2(p.x, p.z);
                return world.IsOnLand(p)
                    && !world.IsInsidePoiClearance(p2, 1.2f)
                    && !InsideAnyBuilding(p2, buildingPolys, buildingMargin, buildingMargin <= GridBuildingMargin ? buildingGrid.At(p2) : null)
                    && !OnAnyRoad(p2, roadMargin);
            }

            // Lungomari e città murate: l'arredo di una via resta sul piano della via. Se cade sul filo del muro o al di là, metà
            // andrebbe sopra e metà sotto (i lampioni di Corso Annibale a Torre San Giovanni con la lanterna staccata dal palo)
            bool piani = Mura.Di(center).Count > 0;
            // Sui viadotti niente: la strada ha solo cordolo e guard-rail
            bool StessoPiano(Vector3 asse, Vector3 p) => !piani || !Rilievo.SulViadotto(asse.x, asse.z) && Rilievo.StessoPiano(p.x, p.z, Rilievo.Strato(asse.x, asse.z), 0.6f);

            // Lanterna a muro dei vicoli: dove il palo non ci sta (la via è stretta), la lanterna sta sul muro della casa,
            // su un braccio in ferro a 3.9 m, come nei centri storici del Salento
            bool AddWallLamp(Vector3 c, Vector3 versoMuro, float daCentro, float yaw)
            {
                for (float t = daCentro; t < daCentro + 4f; t += 0.2f)
                {
                    var q = c + versoMuro * t;
                    var q2 = new Vector2(q.x, q.z);
                    if (!InsideAnyBuilding(q2, buildingPolys, 0f, buildingGrid.At(q2))) continue;
                    if (t < 1.2f) return false;   // muro troppo vicino al centro della via: è un incrocio o un vicolo cieco
                    Vector3 muro = c + versoMuro * (t - 0.05f);
                    Vector3 testa = muro - versoMuro * 0.55f;
                    float y = c.y + 3.9f;
                    var dentro = Quaternion.LookRotation(versoMuro);
                    mbIron.AddBox(new Vector3((muro.x + testa.x) * 0.5f, y + 0.42f, (muro.z + testa.z) * 0.5f), new Vector3(0.04f, 0.04f, 0.58f), dentro.eulerAngles.y);
                    mbIron.AddBox(new Vector3(muro.x, y + 0.18f, muro.z) - versoMuro * 0.03f, new Vector3(0.12f, 0.36f, 0.04f), dentro.eulerAngles.y);
                    mbIron.AddBox(new Vector3(testa.x, y + 0.36f, testa.z), new Vector3(0.3f, 0.06f, 0.3f), yaw);
                    mbLantern.AddBox(new Vector3(testa.x, y, testa.z), new Vector3(0.22f, 0.36f, 0.22f), yaw);
                    Lampioni.AddTesta(paese, new Vector3(testa.x, y + 0.1f, testa.z));
                    return true;
                }
                return false;
            }

            // --- 0. oggetti e muri veri (OSM / DBT): prima di quelli generati, che poi stanno alla larga
            var natura = suolo.natura;
            if (natura != null)
            {
                yield return natura.Pianta(data, new Vector2(center.x + shift.x, center.z + shift.y), FreePoint, lib);
                yield return Natura.Sentieri(data, new Vector2(center.x + shift.x, center.z + shift.y), props, solid, mats, lib);
            }
            bool NelVerde(Vector3 p) => natura != null && natura.Attorno(p);

            yield return PlaceRealObjects(world, data, center, shift, roadSegs, FreePoint, lamps, furniture, trees,
                AddLamp, AddBench, AddTrashBin, AddStreetTree, props, solid, carreggiate, mats);

            // --- 1. lungo le strade urbane
            const float LampSpacing = 12f;          // nei centri storici una luce ogni 12 m circa (pali o lanterne a muro)
            const float LampMinSq = 9f * 9f;
            const float LampVerdeSq = 32f * 32f;    // sulle strade in mezzo al bosco un palo ogni tanto
            const float FurnSpacing = 24f;
            const float FurnMinSq = 18f * 18f;
            const float TreeSpacing = 32f;
            const float TreeMinSq = 24f * 24f;
            int lampCounter = 0;

            for (int wi = 0; wi < data.ways.Count; wi++)
            {
                if ((wi & 15) == 15) yield return null;
                var way = data.ways[wi];
                bool isPed = way.kind == "pedestrian" || way.kind == "living_street";
                bool isMain = way.kind == "secondary" || way.kind == "tertiary" || way.kind == "primary";
                bool isRes = way.kind == "residential";
                bool isMinor = way.kind == "unclassified" || way.kind == "service" || way.kind == "footway";
                if (!isPed && !isMain && !isRes && !isMinor) continue;

                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;
                if (way.kind == "footway" && natura != null && natura.Attraversa(pts)) continue;   // sentiero nel bosco

                float lampAcc = LampSpacing * 0.45f;
                float furnAcc = FurnSpacing * 0.75f;
                float treeAcc = TreeSpacing * 0.5f;
                float bollardAcc = 5f;
                int sideSign = 1;
                bool aMuro = false;   // si alternano palo e lanterna a muro (se una delle due non ci sta, si mette l'altra)
                // sul marciapiede rialzato gli oggetti stanno a quota AltMarc, tranne nei buchi degli incroci
                float marcW = Lastricata(way, pts, center, data) ? 0f : way.marciapiede >= 0f ? way.marciapiede : 1.8f;
                var gapsW = isPed || marcW <= 0f ? null : SidewalkGaps(pts, wi, nodi, data.ways, marcW, carreggiate);
                float sSeg = 0f;
                Vector3 Su(Vector3 p, float off, float s)
                {
                    if (gapsW == null || off > way.width * 0.5f + marcW) return p;
                    foreach (var g in gapsW) if (s > g.x && s < g.y) return p;
                    return p + Vector3.up * AltMarc;
                }
                float curbOffset = way.width * 0.5f + (way.marciapiede >= 0f ? Mathf.Max(0.4f, way.marciapiede * 0.5f) : 0.55f);

                for (int i = 0; i < pts.Count - 1; i++)
                {
                    Vector3 a = pts[i], b = pts[i + 1];
                    float seg = Vector3.Distance(a, b);
                    if (seg < 0.5f) { sSeg += seg; continue; }
                    Vector3 dir = (b - a) / seg;
                    Vector3 side = Vector3.Cross(Vector3.up, dir).normalized;
                    float wayYaw = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;

                    // lampioni + cestini
                    float pos = lampAcc;
                    while (pos < seg)
                    {
                        if (!StessoPiano(a + dir * pos, a + dir * pos + side * (sideSign * curbOffset))) sideSign = -sideSign;
                        Vector3 p = a + dir * pos + side * (sideSign * curbOffset);
                        var p2 = new Vector2(p.x, p.z);
                        bool vicino = TooClose(lamps, p2, NelVerde(p) ? LampVerdeSq : LampMinSq);
                        if (!vicino && aMuro && AddWallLamp(a + dir * pos, side * sideSign, way.width * 0.5f, wayYaw))
                        {
                            lamps.Add(p2);
                            sideSign = -sideSign;
                            aMuro = false;
                        }
                        // palo: mai davanti a un portone, se no lanterna a muro (ponytail: scansione lineare dei portoni, griglia se la costruzione rallenta)
                        else if (!vicino && FreePoint(p, 0.4f) && StessoPiano(a + dir * pos, p) && !TooClose(porte, p2, 1.8f * 1.8f))
                        {
                            aMuro = true;
                            lamps.Add(p2);
                            AddLamp(Su(p, curbOffset, sSeg + pos));
                            lampCounter++;
                            if (lampCounter % 3 == 0)
                            {
                                Vector3 binP = p + dir * 0.85f;
                                if (FreePoint(binP, 0.3f) && StessoPiano(p, binP) && !NelVerde(p)) AddTrashBin(Su(binP, curbOffset, sSeg + pos + 0.85f));
                            }
                            sideSign = -sideSign;
                        }
                        else if (!vicino && !aMuro && AddWallLamp(a + dir * pos, side * sideSign, way.width * 0.5f, wayYaw))
                        {
                            lamps.Add(p2);
                            sideSign = -sideSign;
                        }
                        pos += LampSpacing;
                    }
                    lampAcc = pos - seg;

                    // fioriere e panchine sul marciapiede opposto
                    pos = isMinor ? seg + 1f : furnAcc;   // vicoli e vie di servizio: solo luci, niente fioriere
                    while (pos < seg)
                    {
                        float fSide = -sideSign;
                        Vector3 p = a + dir * pos + side * (fSide * (curbOffset + 0.35f));
                        var p2 = new Vector2(p.x, p.z);
                        if (FreePoint(p, 0.65f) && StessoPiano(a + dir * pos, p) && !NelVerde(p) && !TooClose(furniture, p2, FurnMinSq) && !TooClose(lamps, p2, 4f))
                        {
                            furniture.Add(p2);
                            float faceYaw = Mathf.Atan2(-fSide * side.x, -fSide * side.z) * Mathf.Rad2Deg;
                            Vector3 pu = Su(p, curbOffset + 0.35f, sSeg + pos);
                            if ((isPed || way.width >= 8.5f) && rng.NextDouble() < 0.42)
                                AddBench(pu, faceYaw);
                            else
                                AddPlanter(pu, wayYaw, rng.NextDouble() < 0.55);
                        }
                        pos += FurnSpacing;
                    }
                    furnAcc = pos - seg;

                    // dissuasori sulle vie pedonali
                    if (isPed)
                    {
                        pos = bollardAcc;
                        while (pos < seg)
                        {
                            for (int s = -1; s <= 1; s += 2)
                            {
                                Vector3 bp = a + dir * pos + side * (s * (way.width * 0.5f + 0.15f));
                                if (FreePoint(bp, 0.3f) && StessoPiano(a + dir * pos, bp))
                                    mbIron.AddCylinder(bp, 0.08f, 0.76f, 6, 0.07f);
                            }
                            pos += 9.5f;
                        }
                        bollardAcc = pos - seg;
                    }

                    // alberi urbani lungo i viali larghi (secondary/tertiary/primary >= 8 m)
                    if (isMain && way.width >= 8f)
                    {
                        pos = treeAcc;
                        while (pos < seg)
                        {
                            Vector3 tp = a + dir * pos + side * (sideSign * (way.width * 0.5f + 1.35f));
                            var tp2 = new Vector2(tp.x, tp.z);
                            if (FreePoint(tp, 2.2f, 0.9f) && StessoPiano(a + dir * pos, tp) && !NelVerde(tp) && !TooClose(trees, tp2, TreeMinSq) && !TooClose(lamps, tp2, 9f))
                            {
                                trees.Add(tp2);
                                AddStreetTree(Su(tp, way.width * 0.5f + 1.35f, sSeg + pos), 5.4f + (float)rng.NextDouble() * 1.4f);
                            }
                            pos += TreeSpacing;
                        }
                        treeAcc = pos - seg;
                    }
                    sSeg += seg;
                }
            }

            // al centro delle piazze grandi senza un monumento vero: fontana, colonna votiva o niente
            // (Tools/modelli/chiese_piazze.py), con un blocco di pietra nascosto dentro la base per la collisione
            void CentroPiazza(List<Vector2> poly2)
            {
                float area = Mathf.Abs(PolygonUtil.SignedArea(poly2));
                if (area < 700f || !lib.Has("fontana_piazza")) return;
                foreach (var o in data.oggetti)
                    if ((o.kind == "fontana" || o.kind == "monumento")
                        && PolygonUtil.Contains(poly2, new Vector2(center.x + o.x + shift.x, center.z + o.y + shift.y))) return;
                // baricentro; se cade fuori (piazze a L) si prova il punto più interno fra i vertici e il baricentro
                Vector2 c = Vector2.zero;
                foreach (var q in poly2) c += q;
                c /= poly2.Count;
                Vector3 p = new Vector3(c.x, 0f, c.y);
                if (!PolygonUtil.Contains(poly2, c) || !FreePoint(p, 3.5f, 3.5f) || TooClose(furniture, c, 25f)) return;
                double r = rng.NextDouble();
                float yaw = rng.Next(4) * 90f;
                if (r >= 0.65) return;   // i monumenti ai caduti sono solo quelli veri, dai dati del paese
                string nome = area >= 2500f && r < 0.35 ? "colonna_votiva" : "fontana_piazza";
                lib.AddInstanced(nome, p + Vector3.up * ChiancheY, yaw, Vector3.one, 700f, true);
                var blocco = solid.Get(mats.PietraLeccese);
                if (nome == "fontana_piazza") blocco.AddBox(p, new Vector3(3.6f, 0.75f, 3.6f), yaw);
                else blocco.AddBox(p, new Vector3(1.8f, 3.3f, 1.8f), yaw);
                furniture.Add(c);
                lamps.Add(c);
            }

            // --- 2. arredo perimetrale delle piazze OSM (esclusa Piazza San Pietro che ha il suo prefab CC0)
            foreach (var plaza in plazaAreas)
            {
                yield return null;
                if (plaza.name.IndexOf("San Pietro", StringComparison.OrdinalIgnoreCase) >= 0)
                    continue;
                var pts = plaza.pts;
                if (pts.Count < 3) continue;
                var poly2 = new List<Vector2>(pts.Count);
                foreach (var q in pts) poly2.Add(new Vector2(q.x, q.z));
                if (poly2.Count > 3 && (poly2[0] - poly2[poly2.Count - 1]).sqrMagnitude < 0.01f)
                    poly2.RemoveAt(poly2.Count - 1);
                if (poly2.Count < 3) continue;
                bool ccw = PolygonUtil.SignedArea(poly2) > 0;
                CentroPiazza(poly2);

                float walked = 0f;
                for (int i = 0; i < poly2.Count; i++)
                {
                    Vector2 a2 = poly2[i], b2 = poly2[(i + 1) % poly2.Count];
                    if (!ccw) { var tmp = a2; a2 = b2; b2 = tmp; }
                    float ln = Vector2.Distance(a2, b2);
                    if (ln < 6f) continue;
                    Vector2 u = (b2 - a2) / ln;
                    Vector2 inward = new Vector2(-u.y, u.x); // verso l'interno della piazza (poligono CCW)
                    float t = 4.5f;
                    while (t < ln - 3.5f)
                    {
                        Vector2 p2 = a2 + u * t + inward * 2.4f;
                        Vector3 p = new Vector3(p2.x, 0f, p2.y);
                        if (PolygonUtil.Contains(poly2, p2) && FreePoint(p, 1.0f) && !TooClose(furniture, p2, 81f))
                        {
                            furniture.Add(p2);
                            float faceYaw = Mathf.Atan2(inward.x, inward.y) * Mathf.Rad2Deg;
                            int slot = Mathf.RoundToInt((walked + t) / 10f);
                            if (slot % 2 == 0)
                            {
                                AddBench(p, faceYaw);
                                Vector3 potP = p + new Vector3(u.x, 0f, u.y) * 1.45f;
                                if (FreePoint(potP, 0.6f)) AddPlanter(potP, faceYaw, true);
                            }
                            else if (!TooClose(lamps, p2, 121f))
                            {
                                lamps.Add(p2);
                                AddLamp(p);
                                Vector3 binP = p + new Vector3(u.x, 0f, u.y) * 0.9f;
                                if (FreePoint(binP, 0.4f)) AddTrashBin(binP);
                            }
                        }
                        t += 11f;
                    }
                    walked += ln;
                }
            }

            yield return CortiliECampagna(paese, world, suolo, data, FreePoint, carreggiate, solid, mats, lib);
        }

        /// <summary>
        /// Alberi nei cortili di terra dentro gli isolati di periferia (uno o due per cella, ulivi e lecci) e una fascia di
        /// uliveti a file regolari, fino a tre celle (~40 m) attorno all'abitato dentro il cerchio del paese, così il paese
        /// sfuma nei campi; muretti a secco sul lato verso la campagna aperta. Alberi istanziati, disegnati solo da vicino.
        /// </summary>
        static System.Collections.IEnumerator CortiliECampagna(string paese, SalentoWorld world, Suolo suolo, OsmTownData data,
            Func<Vector3, float, float, bool> libero, Carreggiate vie, MeshBatcher solid, SalentoMaterials mats, PropLibrary lib)
        {
            var rng = new System.Random(SalentoWorld.Hash(paese) ^ 0x0717);
            var sani = lib.Variants("ulivo_").FindAll(n => !n.Contains("secco"));
            var secchi = lib.Variants("ulivo_secco_");
            if (sani.Count == 0) yield break;
            const float DistAlberi = 300f;
            int n = suolo.size, alberi = 0;
            float cs = suolo.cell;
            // distanza (in celle) dall'abitato, per le celle di campagna: 1..3 = fascia degli uliveti
            var dist = new byte[n * n];
            for (int i = 0; i < n * n; i++) dist[i] = suolo.celle[i] != 0 ? (byte)0 : (byte)255;
            for (int passo = 1; passo <= 4; passo++)
                for (int gz = 0; gz < n; gz++)
                    for (int gx = 0; gx < n; gx++)
                    {
                        if (dist[gz * n + gx] != 255) continue;
                        for (int k = 0; k < 4; k++)
                        {
                            int nx = gx + (k == 0 ? 1 : k == 1 ? -1 : 0), nz = gz + (k == 2 ? 1 : k == 3 ? -1 : 0);
                            if (nx >= 0 && nx < n && nz >= 0 && nz < n && dist[nz * n + nx] == passo - 1) { dist[gz * n + gx] = (byte)passo; break; }
                        }
                    }
            bool Libero(Vector3 p, float margine) => libero(p, margine, 1.5f) && !vie.Copre(p, -1) && !world.SullaSabbia(p) && (suolo.natura == null || suolo.natura.Classe(p) == 0);
            for (int gz = 0; gz < n; gz++)
            {
                if ((gz & 7) == 7) yield return null;
                for (int gx = 0; gx < n; gx++)
                {
                    byte tipo = suolo.celle[gz * n + gx];
                    float x0 = suolo.center.x + (gx - suolo.half) * cs, z0 = suolo.center.z + (gz - suolo.half) * cs;
                    if (tipo == 3)
                    {
                        // cortile: uno o due alberi lontani dai muri
                        int quanti = rng.Next(3);
                        for (int i = 0; i < quanti; i++)
                        {
                            var p = new Vector3(x0 + 2f + (float)rng.NextDouble() * (cs - 4f), 0f, z0 + 2f + (float)rng.NextDouble() * (cs - 4f));
                            if (!Libero(p, 2.5f)) continue;
                            string nome = rng.NextDouble() < 0.3 && lib.Has("leccio_1") ? "leccio_1" : sani[rng.Next(sani.Count)];
                            lib.AddInstanced(nome, p, (float)rng.NextDouble() * 360f, Vector3.one * (0.7f + (float)rng.NextDouble() * 0.3f), DistAlberi);
                            alberi++;
                        }
                        continue;
                    }
                    byte d = dist[gz * n + gx];
                    if (tipo != 0 || d < 1 || d > 3 || suolo.natura != null) continue;   // con Natura gli alberi attorno al paese sono quelli veri
                    Vector2 mid = new Vector2(x0 + cs * 0.5f, z0 + cs * 0.5f);
                    if (data.Fuori(mid - new Vector2(suolo.center.x, suolo.center.z)) > data.radius * 0.1f) continue;
                    if (!world.IsOnLand(new Vector3(mid.x, 0f, mid.y))) continue;
                    // uliveto a file: punti di una maglia di 8 m fissa nel mondo (le file continuano da una cella all'altra)
                    bool malato = Mathf.PerlinNoise(mid.x * 0.004f + 13f, mid.y * 0.004f + 7f) < 0.35f;
                    for (float x = Mathf.Ceil(x0 / 8f) * 8f; x < x0 + cs; x += 8f)
                        for (float z = Mathf.Ceil(z0 / 8f) * 8f; z < z0 + cs; z += 8f)
                        {
                            var p = new Vector3(x + (float)rng.NextDouble() - 0.5f, 0f, z + (float)rng.NextDouble() - 0.5f);
                            if (rng.NextDouble() < 0.15 || !Libero(p, 2.5f)) continue;   // 2.5 m: entro il margine della griglia delle case
                            bool secco = malato && secchi.Count > 0 && rng.NextDouble() < 0.6;
                            var lista = secco ? secchi : sani;
                            lib.AddInstanced(lista[rng.Next(lista.Count)], p, (float)rng.NextDouble() * 360f,
                                Vector3.one * (0.75f + (float)rng.NextDouble() * 0.35f), DistAlberi);
                            alberi++;
                        }
                    // muretto a secco sui lati verso la campagna aperta (fuori dalla fascia), con qualche varco
                    if (d != 3) continue;
                    for (int k = 0; k < 4; k++)
                    {
                        int nx = gx + (k == 0 ? 1 : k == 1 ? -1 : 0), nz = gz + (k == 2 ? 1 : k == 3 ? -1 : 0);
                        if (nx >= 0 && nx < n && nz >= 0 && nz < n && dist[nz * n + nx] <= 3) continue;
                        if (rng.NextDouble() < 0.2) continue;
                        bool lungoX = k >= 2;
                        Vector3 c = lungoX ? new Vector3(x0 + cs * 0.5f, 0f, k == 2 ? z0 + cs : z0) : new Vector3(k == 0 ? x0 + cs : x0, 0f, z0 + cs * 0.5f);
                        Vector3 asse = lungoX ? Vector3.right : Vector3.forward;
                        if (!Libero(c, 1f) || !Libero(c + asse * (cs * 0.45f), 1f) || !Libero(c - asse * (cs * 0.45f), 1f)) continue;
                        Muretto.Tratto(solid, lib, mats, c - asse * (cs * 0.5f), c + asse * (cs * 0.5f), rng, new Muretto.Stile(rng));
                    }
                }
            }
            Debug.Log($"[Salento] {paese}: {alberi} alberi nei cortili e attorno al paese");
        }

        static System.Collections.IEnumerator PlaceRealObjects(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift,
            List<(Vector2 a, Vector2 b, float halfW)> roadSegs, Func<Vector3, float, float, bool> free,
            List<Vector2> lamps, List<Vector2> furniture, List<Vector2> trees,
            Action<Vector3> addLamp, Action<Vector3, float> addBench, Action<Vector3> addBin, Action<Vector3, float> addTree,
            MeshBatcher props, MeshBatcher solid, Carreggiate vie, SalentoMaterials mats)
        {
            // segmento di carreggiata più vicino: direzione della via e mezza larghezza
            bool NearestRoad(Vector2 p, float maxDist, out Vector2 dir, out float halfW, out Vector2 proj)
            {
                float best = maxDist * maxDist; dir = Vector2.up; halfW = 0f; proj = p;
                foreach (var s in roadSegs)
                {
                    Vector2 ab = s.b - s.a;
                    float l2 = ab.sqrMagnitude;
                    if (l2 < 0.01f) continue;
                    Vector2 q = s.a + ab * Mathf.Clamp01(Vector2.Dot(p - s.a, ab) / l2);
                    float d2 = (p - q).sqrMagnitude;
                    if (d2 < best) { best = d2; dir = ab / Mathf.Sqrt(l2); halfW = s.halfW; proj = q; }
                }
                return best < maxDist * maxDist;
            }

            var mbStone = props.Get(mats.PietraLeccese);
            var mbIron = props.Get(mats.Ferro);
            var mbWhite = props.Get(mats.Faro);
            for (int i = 0; i < data.semafori.Count; i++)
            {
                var b = data.semafori[i].bracci;
                for (int k = 0; k + 5 < b.Count; k += 6)
                {
                    Vector3 stop = center + new Vector3(b[k] + shift.x, 0f, b[k + 1] + shift.y), verso = new Vector3(b[k + 2], 0f, b[k + 3]);
                    Vector3 destra = new Vector3(verso.z, 0f, -verso.x);
                    float larga = Mathf.Abs(b[k + 4]), yaw = Mathf.Atan2(-verso.x, -verso.z) * Mathf.Rad2Deg;
                    // palo sul marciapiede a destra; se lì c'è un muro o un'altra via, più stretto o un po' più indietro
                    Vector3 palo = stop + destra * (larga * 0.5f + 0.2f);
                    for (int t = 0; t < 12; t++)
                    {
                        Vector3 q = stop + destra * (larga * 0.5f + 0.75f - 0.25f * (t % 3)) - verso * (t / 3);
                        if (!free(q, 0.12f, 0.1f)) continue;
                        palo = q;
                        break;
                    }
                    Lib(mats).AddInstanced("semaforo", palo, yaw, Vector3.one, 300f);
                    DettagliCampagna.AddTronco(Rilievo.Su(palo), 0.08f, 3f);
                    Semafori.Add(data.town, stop, verso, larga, (int)b[k + 5], i, palo);
                    lamps.Add(new Vector2(palo.x, palo.z));
                    furniture.Add(new Vector2(palo.x, palo.z));
                    Segnaletica.Riga(mbWhite, stop, verso, larga, b[k + 4] < 0f, 0.4f);
                }
            }
            yield return Segnaletica.Costruisci(data, center + new Vector3(shift.x, 0f, shift.y), data.radius, props, mats, free, furniture);
            var banchine = data.areas.FindAll(a => a.kind == "banchina").ConvertAll(a => ToPoints(a.points, center, shift).ConvertAll(q => new Vector2(q.x, q.z)));
            int no = 0;
            foreach (var o in data.oggetti)
            {
                if ((++no & 15) == 0) yield return null;   // NearestRoad scorre tutte le vie: a Lecce sono secondi
                Vector3 p = center + new Vector3(o.x + shift.x, 0f, o.y + shift.y);
                var p2 = new Vector2(p.x, p.z);
                if (!free(p, 0.3f, 0f) || (o.kind != "monumento" && Natura.SuSentiero(data, o.x, o.y))) continue;
                if (banchine.Exists(b => PolygonUtil.Contains(b, p2))) p += Vector3.up * Ferrovia.AltoMarciapiede;
                switch (o.kind)
                {
                    case "paraurti": Ferrovia.Paraurti(solid, mats, p, o.verso); break;
                    case "albero": addTree(p, 6.5f); trees.Add(p2); break;
                    case "lampione": addLamp(p); lamps.Add(p2); break;
                    case "cestino": addBin(p); furniture.Add(p2); break;
                    case "panchina":
                    {
                        // seduta rivolta verso la via più vicina
                        float yaw = 0f;
                        if (NearestRoad(p2, 30f, out _, out _, out var q))
                            yaw = Mathf.Atan2(q.x - p2.x, q.y - p2.y) * Mathf.Rad2Deg;
                        addBench(p, yaw); furniture.Add(p2); break;
                    }
                    case "fontana" when Lib(mats).Has("fontana_piazza"):
                        Lib(mats).AddInstanced("fontana_piazza", p + Vector3.up * ChiancheY, 0f, Vector3.one * 0.75f, 700f, true);
                        furniture.Add(p2); break;
                    case "monumento" when Natura.Monumento(o.forma, p, NearestRoad(p2, 60f, out _, out _, out var via) ? Mathf.Atan2(via.x - p2.x, via.y - p2.y) * Mathf.Rad2Deg : 0f, solid, mats):
                        furniture.Add(p2); lamps.Add(p2); break;
                    case "monumento" when o.forma == "obelisco" && Lib(mats).Has("colonna_votiva"):
                        Lib(mats).AddInstanced("colonna_votiva", p + Vector3.up * ChiancheY, 0f, Vector3.one, 700f, true);
                        solid.Get(mats.PietraLeccese).AddBox(p, new Vector3(1.8f, 3.3f, 1.8f), 0f);
                        furniture.Add(p2); break;
                    case "monumento" when o.forma == "caduti" && Lib(mats).Has("monumento_caduti"):
                        Lib(mats).AddInstanced("monumento_caduti", p + Vector3.up * ChiancheY, 0f, Vector3.one * 0.8f, 700f, true);
                        solid.Get(mats.PietraLeccese).AddBox(p, new Vector3(1.5f, 3.2f, 1.5f), 0f);   // nascosto nel dado: ci si sbatte contro
                        furniture.Add(p2); break;
                    case "fontana":
                        mbStone.AddCylinder(p, 1.9f, 0.55f, 14);
                        props.Get(mats.Mare).AddCylinder(p + Vector3.up * 0.5f, 1.65f, 0.02f, 14);
                        mbStone.AddCylinder(p + Vector3.up * 0.5f, 0.35f, 1.3f, 8, 0.22f);
                        mbStone.AddCylinder(p + Vector3.up * 1.8f, 0.7f, 0.18f, 10, 0.5f);
                        furniture.Add(p2); break;
                    case "fontanella":
                        // fontanina in ghisa
                        mbIron.AddCylinder(p, 0.22f, 1.15f, 8, 0.16f);
                        mbIron.AddBox(p + Vector3.up * 0.75f + Vector3.forward * 0.2f, new Vector3(0.06f, 0.06f, 0.25f), 0f);
                        furniture.Add(p2); break;
                    case "monumento":
                        // basamento e stele in pietra leccese
                        mbStone.AddBox(p, new Vector3(1.6f, 0.5f, 1.6f), 0f);
                        mbStone.AddBox(p + Vector3.up * 0.5f, new Vector3(0.9f, 2.4f, 0.9f), 0f);
                        furniture.Add(p2); break;
                }
            }

            // solidi: ci si sbatte contro
            var mbWall = solid.Get(mats.Tufo);           // muri di cinta: conci di tufo con la copertina, non pietra a secco
            var mbCopertina = solid.Get(mats.PietraLeccese);
            var mbFence = solid.Get(mats.Cancellata);
            foreach (var m in data.muri)
            {
                yield return null;
                var pts = ToPoints(m.points, center, shift);
                int specie = pts.Count > 0 ? SalentoMaterials.SpecieDi(pts[0], false) : 0;
                for (int i = 0; i + 1 < pts.Count; i++)
                {
                    Vector3 a = pts[i], b = pts[i + 1];
                    float len = Vector3.Distance(a, b);
                    if (len < 0.2f) continue;
                    Vector3 mid = (a + b) * 0.5f;
                    var mid2 = new Vector2(mid.x, mid.z);
                    if (!world.IsOnLand(mid) || world.IsInsidePoiClearance(mid2, 1f)) continue;
                    float yaw = Mathf.Atan2(b.x - a.x, b.z - a.z) * Mathf.Rad2Deg;
                    float h = Mathf.Clamp(m.height, 0.6f, 5f);
                    // niente muri in mezzo alla carreggiata (OSM e DBT non sempre combaciano): si tengono solo i pezzi fuori
                    int passi = Mathf.Max(1, Mathf.CeilToInt(len / 1.5f));
                    for (int k = 0, da = 0; k <= passi; k++)
                    {
                        if (k < passi && !vie.Copre(Vector3.Lerp(a, b, (k + 0.5f) / passi), -1)) continue;
                        float l = len * (k - da) / passi;
                        Vector3 c = Vector3.Lerp(a, b, (da + k) * 0.5f / passi);
                        da = k + 1;
                        if (l < 0.1f) continue;
                        if (m.kind == "siepe")
                        {
                            Vector3 mezzo = (b - a) / len * (l * 0.5f);
                            SiepiTende.AddSiepe(mats, solid, props, c - mezzo, c + mezzo, 0.8f, h, specie);
                        }
                        else if (m.kind == "recinzione") Cancellata(mbFence, mbIron, c, (b - a) / len, l, h);
                        else
                        {
                            mbWall.AddWall(c, l + 0.1f, yaw, 0.4f, 0.36f, h, 2f);
                            mbCopertina.AddBox(c + Vector3.up * h, new Vector3(0.46f, 0.08f, l + 0.12f), yaw);
                        }
                    }
                }
            }
        }

        /// <summary>Recinzione di ferro: sbarre ritagliate dalla texture (un metro per il lungo, tutta l'altezza in verticale) che si vedono dalle
        /// due parti, il corrente in cima e un paletto ogni 2,5 m. Ci si sbatte contro come prima.</summary>
        /// <param name="c">centro della base, a terra</param><param name="d">direzione</param>
        internal static void Cancellata(MeshBuilder sbarre, MeshBuilder ferro, Vector3 c, Vector3 d, float lungo, float alto)
        {
            int n = Mathf.Max(1, Mathf.RoundToInt(lungo / 2.5f));
            float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, passo = lungo / n;
            Vector3 su = Vector3.up * alto;
            for (int i = 0; i <= n; i++)
            {
                Vector3 p = c + d * (i * passo - lungo * 0.5f);
                ferro.AddBox(p, new Vector3(0.07f, alto + 0.06f, 0.07f), yaw);
                if (i == n) break;
                Vector3 q = p + d * passo;
                ferro.AddBox((p + q) * 0.5f + Vector3.up * (alto - 0.04f), new Vector3(0.05f, 0.04f, passo), yaw);
                float u = Mathf.Max(1f, Mathf.Round(passo));        // sbarre intere da un paletto all'altro
                Viadotti.Faccia(sbarre, p, p + su, q + su, q, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(u, 1f), new Vector2(u, 0f), Vector3.Cross(d, Vector3.up));
                Viadotti.Faccia(sbarre, p, p + su, q + su, q, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(u, 1f), new Vector2(u, 0f), Vector3.Cross(Vector3.up, d));
            }
        }

        /// <summary>Griglia di celle da 32 m: ogni punto controlla solo gli edifici e le strade della sua cella,
        /// non tutti quelli del paese (era la parte più lenta dell'arredo urbano).</summary>
        sealed class CellGrid
        {
            const float Cell = 32f;
            static readonly List<int> s_none = new List<int>();
            readonly Dictionary<Vector2Int, List<int>> m_cells = new Dictionary<Vector2Int, List<int>>();

            public void Add(int id, Vector2 min, Vector2 max)
            {
                for (int x = Mathf.FloorToInt(min.x / Cell); x <= Mathf.FloorToInt(max.x / Cell); x++)
                    for (int y = Mathf.FloorToInt(min.y / Cell); y <= Mathf.FloorToInt(max.y / Cell); y++)
                    {
                        var k = new Vector2Int(x, y);
                        if (!m_cells.TryGetValue(k, out var l)) m_cells[k] = l = new List<int>();
                        l.Add(id);
                    }
            }

            public List<int> At(Vector2 p) =>
                m_cells.TryGetValue(new Vector2Int(Mathf.FloorToInt(p.x / Cell), Mathf.FloorToInt(p.y / Cell)), out var l) ? l : s_none;
        }

        /// <summary>only: indici degli edifici da controllare (dalla griglia); null = tutti.</summary>
        /// <summary>
        /// Case dove OSM non le ha (quartieri nuovi mai disegnati): file di case basse di 2-3 campate, profonde 9-11 m,
        /// lungo i lati dei parcheggi (dietro un marciapiede di 2.5 m) e lungo le vie fuori dal centro storico (dietro il
        /// marciapiede, ogni tanto staccate come le villette di periferia). Una casa si salta se tocca una via, un'altra casa,
        /// una piazza, un parco o un parcheggio, il mare o un luogo con il suo modello, o se dietro c'è già una casa vera
        /// (il lotto è suo: niente case nel giardino); se non ci sta si prova 2 m più avanti.
        /// Lungo le vie quasi metà sono villette (dove il giardino ci sta): arretrate, col giardino davanti (la siepe la mette Siepi).
        /// </summary>
        /// A passi (misurato a Lecce il 13/12/2026: tutto in una volta fermava il gioco per 1,1 secondi); riempie case_.
        static System.Collections.IEnumerator CaseNelVuoto(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift, float radius,
            List<List<Vector3>> wayPts, List<(Vector2 min, Vector2 max, List<Vector2> poly)> edifici, Carreggiate vie, System.Random rng,
            List<List<Vector3>> case_, List<SiepiPaese.Giardino> giardini)
        {
            var aree = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            foreach (var a in data.areas)
            {
                var pa = ToPoints(a.points, center, shift);
                if (pa.Count < 3) continue;
                var pp = pa.ConvertAll(p => new Vector2(p.x, p.z));
                Vector2 amin = pp[0], amax = pp[0];
                foreach (var p in pp) { amin = Vector2.Min(amin, p); amax = Vector2.Max(amax, p); }
                aree.Add((amin, amax, pp));
            }
            // griglia di 32 m sulle case (vere e nuove): ogni posto guarda solo le case della sua zona
            const float G = 32f;
            var tutte = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>(edifici);
            var griglia = new Dictionary<long, List<int>>();
            void InGriglia(int i)
            {
                var e = tutte[i];
                for (int gx = Mathf.FloorToInt(e.min.x / G); gx <= Mathf.FloorToInt(e.max.x / G); gx++)
                    for (int gz = Mathf.FloorToInt(e.min.y / G); gz <= Mathf.FloorToInt(e.max.y / G); gz++)
                    {
                        long key = ((long)gx << 32) ^ (uint)gz;
                        if (!griglia.TryGetValue(key, out var l)) griglia[key] = l = new List<int>();
                        l.Add(i);
                    }
            }
            for (int i = 0; i < tutte.Count; i++) InGriglia(i);
            var visto = new int[tutte.Count + 4096];
            int giro = 0;
            var vicini = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            var areeVicine = new List<List<Vector2>>();
            bool Occupato(Vector2 q)
            {
                if (!world.IsOnLand(new Vector3(q.x, 0f, q.y)) || world.IsInsidePoiClearance(q, 2f)) return true;
                if (vie.Copre(new Vector3(q.x, 0f, q.y), -1)) return true;
                if (InsideAnyBuilding(q, vicini, 0.5f)) return true;
                // sul lungomare non si inventa niente: fra la via e il mare c'è la passeggiata (Piazza Malta a Gallipoli)
                int strato = Rilievo.Strato(q.x, q.y);
                if (strato > 0 && Rilievo.Terrapieni[strato - 1].genere == Rilievo.Terrapieno.Lungomare) return true;
                foreach (var a in areeVicine) if (PolygonUtil.Contains(a, q)) return true;
                return false;
            }
            // una fila di case lungo il tratto a-b, sul lato o, a "arretra" metri dal tratto
            void Fila(Vector2 a, Vector2 b, Vector2 o, float arretra, float stacco)
            {
                float len = (b - a).magnitude;
                Vector2 d = (b - a) / len;
                for (float t = 0.5f; ;)
                {
                    float w = rng.NextDouble() < 0.5 ? 7.6f : 11.4f, prof = 9f + (float)rng.NextDouble() * 2f;
                    if (t + w > len - 0.5f) break;
                    float giardino = stacco > 0f && rng.NextDouble() < 0.6 ? Giardino : 0f;
                riprova:
                    Vector2 p0 = a + d * t + o * (arretra + giardino), p1 = p0 + d * w, p2 = p1 + o * prof, p3 = p0 + o * prof;
                    // solo le case vicine a questo posto (a Lecce sono migliaia); dietro guarda 6 m in più
                    Vector2 mn = Vector2.Min(Vector2.Min(p0 - o * giardino, p1 - o * giardino), Vector2.Min(p2 + o * 6f, p3 + o * 6f)) - Vector2.one * 2f;
                    Vector2 mx = Vector2.Max(Vector2.Max(p0 - o * giardino, p1 - o * giardino), Vector2.Max(p2 + o * 6f, p3 + o * 6f)) + Vector2.one * 2f;
                    vicini.Clear();
                    areeVicine.Clear();
                    giro++;
                    int vere = 0;
                    for (int gx = Mathf.FloorToInt(mn.x / G); gx <= Mathf.FloorToInt(mx.x / G); gx++)
                        for (int gz = Mathf.FloorToInt(mn.y / G); gz <= Mathf.FloorToInt(mx.y / G); gz++)
                            if (griglia.TryGetValue(((long)gx << 32) ^ (uint)gz, out var l))
                                foreach (int i in l)
                                {
                                    if (visto[i] == giro) continue;
                                    visto[i] = giro;
                                    var e = tutte[i];
                                    if (e.max.x > mn.x && e.min.x < mx.x && e.max.y > mn.y && e.min.y < mx.y)
                                    {
                                        vicini.Add(e);
                                        if (i < edifici.Count) vere++;
                                    }
                                }
                    foreach (var ar in aree) if (ar.max.x > mn.x && ar.min.x < mx.x && ar.max.y > mn.y && ar.min.y < mx.y) areeVicine.Add(ar.poly);
                    bool ok = true;
                    for (float u = 0.4f; u <= w - 0.4f && ok; u += 1.5f)
                        for (float v = -giardino; v <= prof + 1f && ok; v += 1.5f)
                            if (Occupato(p0 + d * u + o * v)) ok = false;
                    if (ok && vere > 0)
                        for (float u = 0.4f; u <= w - 0.4f && ok; u += 2f)
                            for (float v = prof + 1f; v <= prof + 6f && ok; v += 2.5f)
                                if (InsideAnyBuilding(p0 + d * u + o * v, vicini, 0f)) ok = false;
                    // il giardino va guardato più fitto: è un prato, e coprirebbe un pezzo d'asfalto o lo spigolo di una casa
                    for (float u = 0.1f; u < w && ok && giardino > 0f; u += (w - 0.2f) / 16f)
                        for (float v = -giardino; v <= 0f && ok; v += giardino / 5f)
                            if (Occupato(p0 + d * u + o * v)) ok = false;
                    if (!ok && giardino > 0f) { giardino = 0f; goto riprova; }   // il giardino non ci sta: casa sul marciapiede
                    if (ok)
                    {
                        // nella griglia va anche il giardino: la casa di un'altra via non ci deve finire dentro
                        var pianta = new List<Vector2> { p0 - o * giardino, p1 - o * giardino, p2, p3 };
                        tutte.Add((Vector2.Min(Vector2.Min(pianta[0], pianta[1]), Vector2.Min(p2, p3)), Vector2.Max(Vector2.Max(pianta[0], pianta[1]), Vector2.Max(p2, p3)), pianta));
                        if (tutte.Count > visto.Length) System.Array.Resize(ref visto, tutte.Count * 2);
                        InGriglia(tutte.Count - 1);
                        case_.Add(new List<Vector2> { p0, p1, p2, p3 }.ConvertAll(p => new Vector3(p.x, 0f, p.y)));
                        if (giardino > 0f) giardini.Add(new SiepiPaese.Giardino { a = pianta[0], b = pianta[1], dentro = o * giardino });
                        t += w + (rng.NextDouble() < stacco ? 2f + (float)rng.NextDouble() * 3f : 0f);
                    }
                    else t += 2f;   // non ci sta: prova un po' più avanti
                }
            }

            // 1. lati dei parcheggi
            foreach (var area in data.areas)
            {
                if (area.kind != "parcheggio") continue;
                var poly = ToPoints(area.points, center, shift).ConvertAll(p => new Vector2(p.x, p.z));
                if (poly.Count < 3) continue;
                for (int i = 0; i < poly.Count; i++)
                {
                    Vector2 a = poly[i], b = poly[(i + 1) % poly.Count];
                    if ((b - a).magnitude < 9f) continue;
                    Vector2 d = (b - a).normalized, o = new Vector2(d.y, -d.x);
                    if (PolygonUtil.Contains(poly, (a + b) * 0.5f + o)) o = -o;   // o = verso fuori dal parcheggio
                    Fila(a, b, o, 2.5f, 0f);
                }
                yield return null;
            }

            // 2. vie fuori dal centro storico: dietro il marciapiede, su tutti e due i lati
            var c2 = new Vector2(center.x, center.z);
            for (int w = 0; w < data.ways.Count; w++)
            {
                string k = data.ways[w].kind;
                if (k != "residential" && k != "unclassified" && k != "tertiary" && k != "secondary" && k != "living_street") continue;
                var pts = wayPts[w];
                float arretra = data.ways[w].width * 0.5f + (data.ways[w].marciapiede >= 0f ? data.ways[w].marciapiede : 1.8f) + 0.8f;
                for (int i = 0; i + 1 < pts.Count; i++)
                {
                    Vector2 a = new Vector2(pts[i].x, pts[i].z), b = new Vector2(pts[i + 1].x, pts[i + 1].z);
                    if ((b - a).magnitude < 9f) continue;
                    float dn = data.Norma((a + b) * 0.5f - c2);
                    if (dn < 0.45f || dn > 0.95f) continue;
                    Vector2 d = (b - a).normalized, o = new Vector2(d.y, -d.x);
                    Fila(a, b, o, arretra, 0.5f);
                    Fila(b, a, -o, arretra, 0.5f);
                }
                if ((w & 3) == 3) yield return null;
            }
        }

        /// <summary>Profondità del giardino davanti alle villette, in metri.</summary>
        const float Giardino = 3.8f;

        /// <summary>
        /// Siepi attorno ai parchi (non tutti, e al massimo SiepiMax metri per paese) e ai giardini delle villette, col prato e
        /// due pilastrini al cancello. Lontano da vie, marciapiedi, vialetti, case, portoni, negozi, muri e oggetti veri.
        /// Aggiunge a 'piante' l'ingombro di ogni siepe, così i pedoni le aggirano.
        /// </summary>
        static System.Collections.IEnumerator Siepi(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift, float radius,
            List<List<Vector3>> wayPts, List<List<Vector2>> piante, List<Vector2> porte, List<SiepiPaese.Giardino> giardini,
            MeshBatcher solid, MeshBatcher props, SalentoMaterials mats)
        {
            const float SiepiMax = 2500f;
            var siepi = new SiepiPaese(q => !world.IsOnLand(new Vector3(q.x, 0f, q.y)) || world.IsInsidePoiClearance(q, 1.5f));
            for (int w = 0; w < data.ways.Count; w++)
            {
                var way = data.ways[w];
                float r = way.width * 0.5f + (way.kind == "footway" || way.kind == "track" ? 0.6f : (way.marciapiede >= 0f ? way.marciapiede : 1.8f) + 0.45f);
                for (int i = 0; i + 1 < wayPts[w].Count; i++)
                    siepi.Evita(new Vector2(wayPts[w][i].x, wayPts[w][i].z), new Vector2(wayPts[w][i + 1].x, wayPts[w][i + 1].z), r);
                if ((w & 63) == 63) yield return null;
            }
            foreach (var (a, b, hw) in StradeVicine(world, new Vector2(center.x, center.z), radius * 1.2f)) siepi.Evita(a, b, hw + 1.5f);
            yield return null;
            for (int i = 0; i < piante.Count; i++)
            {
                siepi.Evita(piante[i], 0.8f);
                if ((i & 127) == 127) yield return null;
            }
            foreach (var p in porte) siepi.Evita(p, p, 2.2f);
            foreach (var o in data.oggetti)
            {
                var p = new Vector2(center.x + o.x + shift.x, center.z + o.y + shift.y);
                siepi.Evita(p, p, o.kind == "fontana" || o.kind == "monumento" ? 3f : 1.2f);
            }
            foreach (var m in data.muri)
            {
                var pts = ToPoints(m.points, center, shift);
                for (int i = 0; i + 1 < pts.Count; i++) siepi.Evita(new Vector2(pts[i].x, pts[i].z), new Vector2(pts[i + 1].x, pts[i + 1].z), 1.2f);
            }
            foreach (var poi in world.Data.pois)
                if (poi.town == data.town && world.TryGetPoi(poi.id, out var pp, out _)) siepi.Evita(new Vector2(pp.x, pp.z), new Vector2(pp.x, pp.z), 4f);
            yield return null;

            // le villette prima: sono di più e contano di più per la via
            var prato = props.Get(mats.PratoDi(center));
            var tufo = solid.Get(mats.Tufo);
            int fatte = 0;
            foreach (var g in giardini)
            {
                if ((++fatte & 31) == 0) yield return null;
                int specie = SalentoMaterials.SpecieDi(new Vector3(g.a.x, 0f, g.a.y), false);
                if (!siepi.Villetta(g, specie, out var cancello)) continue;
                Flat(prato, new List<Vector2> { g.a, g.b, g.b + g.dentro, g.a + g.dentro }.ConvertAll(q => new Vector3(q.x, 0f, q.y)), 0.068f);
                Vector2 d = (g.b - g.a).normalized;
                float yaw = Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg;
                foreach (float lato in new[] { -1f, 1f })
                {
                    Vector2 q = cancello + d * (lato * SiepiPaese.Cancello * 0.5f);
                    tufo.AddBox(new Vector3(q.x, 0f, q.y), new Vector3(0.3f, 1.25f, 0.3f), yaw);
                }
            }
            yield return null;

            // le piazze e i parcheggi confinanti restano aperti
            var parchi = new List<(float area, List<Vector2> poly)>();
            foreach (var area in data.areas)
            {
                var poly = ToPoints(area.points, center, shift).ConvertAll(p => new Vector2(p.x, p.z));
                if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f) poly.RemoveAt(poly.Count - 1);
                if (poly.Count < 3) continue;
                float mq = Mathf.Abs(PolygonUtil.SignedArea(poly));
                if (area.kind == "piazza" || area.kind == "parcheggio" || area.kind == "campo" || area.kind == "acqua") siepi.Evita(poly, 0.5f);
                else if (area.kind == "parco" && mq >= 150f) parchi.Add((mq, poly));
            }
            parchi.Sort((a, b) => b.area.CompareTo(a.area));
            // le aiuole di uno stesso giardino (a meno di 10 m) fanno tutte come la più grande: stessa siepe, o nessuna
            var fatti = new List<(Vector2 min, Vector2 max, int specie)>();
            foreach (var (_, poly) in parchi)
            {
                if (siepi.Metri > SiepiMax) break;
                Vector2 min = poly[0], max = poly[0];
                foreach (var q in poly) { min = Vector2.Min(min, q); max = Vector2.Max(max, q); }
                var qui = new Vector3(poly[0].x, 0f, poly[0].y);
                int specie = SiepiTende.Seme(qui) % 10 < 7 ? SalentoMaterials.SpecieDi(qui, false) : -1;
                foreach (var f in fatti)
                    if (min.x < f.max.x + 10f && max.x > f.min.x - 10f && min.y < f.max.y + 10f && max.y > f.min.y - 10f) { specie = f.specie; break; }
                fatti.Add((min, max, specie));
                if (specie < 0) continue;
                siepi.Parco(poly, specie);
                yield return null;
            }

            fatte = 0;
            foreach (var t in siepi.tratti)
            {
                SiepiTende.AddSiepe(mats, solid, props, new Vector3(t.a.x, 0f, t.a.y), new Vector3(t.b.x, 0f, t.b.y), SiepiPaese.Larga, t.alto, t.specie);
                Vector2 d = (t.b - t.a).normalized * 0.1f, n = new Vector2(-d.y, d.x) * (SiepiPaese.Larga * 5f);
                piante.Add(new List<Vector2> { t.a - n, t.b - n, t.b + n, t.a + n });
                if ((++fatte & 31) == 0) yield return null;
            }
            if (fatte > 0) Debug.Log($"[Salento] {data.town}: {siepi.Metri:0} m di siepi, {giardini.Count} giardini di villette");
        }

        /// <summary>
        /// Posti auto 2.5 x 5 m nei parcheggi di OSM: file doppie parallele al lato più lungo, corsia di 6 m fra una coppia
        /// e l'altra, solo dove il posto sta tutto dentro il parcheggio e lontano dalle case. Disegna le strisce bianche.
        /// </summary>
        /// <summary>Riempie <paramref name="posti"/>, a pezzi: ogni posto controlla tutte le case del paese, e a Lecce
        /// tutto insieme erano 130 ms fermi.</summary>
        static System.Collections.IEnumerator PostiAuto(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> edifici, MeshBatcher props, SalentoMaterials mats, List<Pose> posti)
        {
            int prove = 0;
            // lungo le vie: le righe le dipinge Segnaletica, qui solo dove va l'auto
            for (int i = 0; i + 2 < data.stalli.Count; i += 3)
                posti.Add(new Pose(center + new Vector3(data.stalli[i] + shift.x, 0f, data.stalli[i + 1] + shift.y), Quaternion.Euler(0f, data.stalli[i + 2], 0f)));
            foreach (var area in data.areas)
            {
                if (area.kind != "parcheggio") continue;
                var strisce = props.Get(area.blu != 0 ? mats.VerniceBlu : mats.Faro);
                var pts = ToPoints(area.points, center, shift);
                if (pts.Count < 3) continue;
                var poly = pts.ConvertAll(p => new Vector2(p.x, p.z));
                Vector2 d = Vector2.right;
                float lato = 0f;
                for (int i = 0; i < poly.Count; i++)
                {
                    var e = poly[(i + 1) % poly.Count] - poly[i];
                    if (e.sqrMagnitude > lato) { lato = e.sqrMagnitude; d = e.normalized; }
                }
                var n = new Vector2(-d.y, d.x);
                float u0 = float.MaxValue, u1 = float.MinValue, v0 = float.MaxValue, v1 = float.MinValue;
                foreach (var p in poly)
                {
                    float u = Vector2.Dot(p, d), v = Vector2.Dot(p, n);
                    u0 = Mathf.Min(u0, u); u1 = Mathf.Max(u1, u); v0 = Mathf.Min(v0, v); v1 = Mathf.Max(v1, v);
                }
                float yaw = Mathf.Atan2(n.x, n.y) * Mathf.Rad2Deg;   // le auto stanno lungo n
                int quanti = 0;
                for (float v = v0 + 0.4f; v + 5f <= v1 && quanti < 300; v += 6f)   // 6 m di corsia dopo ogni coppia di file
                    for (int fila = 0; fila < 2 && v + 5f <= v1; fila++, v += 5f)
                        for (float u = u0 + 0.4f; u + 2.5f <= u1 && quanti < 300; u += 2.5f)
                        {
                            if ((++prove & 31) == 0) yield return null;
                            Vector2 c = d * (u + 1.25f) + n * (v + 2.5f);
                            if (!PolygonUtil.Contains(poly, c + d * 1.2f + n * 2.4f) || !PolygonUtil.Contains(poly, c - d * 1.2f + n * 2.4f)
                                || !PolygonUtil.Contains(poly, c + d * 1.2f - n * 2.4f) || !PolygonUtil.Contains(poly, c - d * 1.2f - n * 2.4f))
                                continue;
                            if (InsideAnyBuilding(c, edifici, 2.6f) || world.IsInsidePoiClearance(c, 2f) || !world.IsOnLand(new Vector3(c.x, 0f, c.y)))
                                continue;
                            // il primo posto è per i disabili: righe gialle e simbolo
                            if (quanti == 0) Segnaletica.Simbolo(props, mats, "disabili", new Vector3(c.x, 0f, c.y), yaw + (fila == 0 ? 180f : 0f), 0.074f);
                            foreach (float s in new[] { -1.25f, 1.25f })
                            {
                                Vector2 l = c + d * s;
                                (quanti == 0 ? props.Get(mats.RigaGialla) : strisce).AddBox(new Vector3(l.x, 0.07f, l.y), new Vector3(0.1f, 0.006f, 5f), yaw);
                            }
                            posti.Add(new Pose(new Vector3(c.x, 0f, c.y), Quaternion.Euler(0f, yaw + (fila == 0 ? 180f : 0f), 0f)));
                            quanti++;
                        }
            }
        }

        internal static bool InsideAnyBuilding(Vector2 p, List<(Vector2 min, Vector2 max, List<Vector2> poly)> polys, float margin = 0.3f, List<int> only = null)
        {
            int n = only != null ? only.Count : polys.Count;
            for (int k = 0; k < n; k++)
            {
                var b = polys[only != null ? only[k] : k];
                if (p.x < b.min.x - margin || p.x > b.max.x + margin || p.y < b.min.y - margin || p.y > b.max.y + margin)
                    continue;
                if (PolygonUtil.Contains(b.poly, p)) return true;
                if (margin > 0.5f)
                {
                    // verifica rapida dei 4 punti cardinali attorno al margine per alberi/arredi larghi
                    if (PolygonUtil.Contains(b.poly, p + new Vector2(margin, 0))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(-margin, 0))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(0, margin))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(0, -margin)))
                        return true;
                }
            }
            return false;
        }

        internal static void Flat(MeshBuilder mb, List<Vector3> pts, float y)
        {
            var poly = new List<Vector2>(pts.Count);
            foreach (var p in pts) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f) poly.RemoveAt(poly.Count - 1);
            int start = mb.vertices.Count;
            foreach (var p in poly)
            {
                mb.vertices.Add(new Vector3(p.x, y, p.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(p * 0.16f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mb.triangles.Add(start + idx);
        }

        static void PlantTrees(SalentoWorld world, List<Vector3> pts, MeshBatcher deco, MeshBatcher solid, SalentoMaterials mats, System.Random rng, Natura natura)
        {
            var poly = new List<Vector2>(pts.Count);
            foreach (var p in pts) poly.Add(new Vector2(p.x, p.z));
            Vector2 min = poly[0], max = poly[0];
            foreach (var p in poly) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); }
            int count = Mathf.Clamp(Mathf.RoundToInt((max - min).x * (max - min).y / 120f), 1, 60);
            for (int i = 0; i < count * 3 && count > 0; i++)
            {
                var q = new Vector2(Mathf.Lerp(min.x, max.x, (float)rng.NextDouble()), Mathf.Lerp(min.y, max.y, (float)rng.NextDouble()));
                if (!PolygonUtil.Contains(poly, q)) continue;
                if (world.DistanceToNearestRoad(q, out _) < 2f) continue;
                if (natura != null && natura.Classe(q.x, q.y) != 0) continue;   // lì gli alberi veri li mette Natura
                if (world.IsInsidePoiClearance(q, 1f)) continue;      // lì gli alberi li mette il modello del luogo (arredi)
                if (world.SullaSabbia(new Vector3(q.x, 0f, q.y))) continue;
                CountrysideGenerator.Pine(deco, solid, mats, new Vector3(q.x, 0, q.y), 7f + (float)rng.NextDouble() * 4f);
                count--;
            }
        }

        /// <summary>Via del centro storico (non le strade di scorrimento): come a Galatina vera è lastricata a chianche da muro a
        /// muro, senza asfalto né marciapiede rialzato. Non quelle che si sanno asfaltate.</summary>
        static bool Lastricata(OsmWay way, List<Vector3> pts, Vector3 center, OsmTownData data)
        {
            if (way.fondo == 1 || (way.kind != "residential" && way.kind != "unclassified" && way.kind != "service")) return false;
            Vector3 mid = pts[pts.Count / 2];
            return data.Norma(new Vector2(mid.x - center.x, mid.z - center.z)) < 0.45f;
        }

        /// <summary>I tratti della linea ferroviaria di corsa dentro un paese.</summary>
        static List<(Vector2 a, Vector2 b)> BinariDiCorsa(SalentoWorld world, Vector2 centro, float raggio)
        {
            var o = new List<(Vector2, Vector2)>();
            foreach (var (road, line) in world.Roads2D)
                for (int i = 0; road.kind == "ferrovia" && i < line.Count - 1; i++)
                    if ((PolygonUtil.ClosestPointOnSegment(line[i], line[i + 1], centro) - centro).magnitude < raggio) o.Add((line[i], line[i + 1]));
            return o;
        }

        /// <summary>Tratti delle strade fra i paesi che passano entro <paramref name="raggio"/> dal centro.</summary>
        static IEnumerable<(Vector2 a, Vector2 b, float halfW)> StradeVicine(SalentoWorld world, Vector2 centro, float raggio)
        {
            foreach (var (road, line) in world.Roads2D)
                for (int i = 0; i < line.Count - 1; i++)
                    if ((PolygonUtil.ClosestPointOnSegment(line[i], line[i + 1], centro) - centro).magnitude < raggio)
                        yield return (line[i], line[i + 1], road.width * 0.5f);
        }

        /// <summary>Carreggiate delle vie in una griglia da 16 m, per sapere se un punto cade sulla strada di un'altra via.</summary>
        sealed class Carreggiate
        {
            const float Cell = 16f;
            readonly Dictionary<long, List<(Vector2 a, Vector2 b, float hw, int w)>> m_celle = new Dictionary<long, List<(Vector2, Vector2, float, int)>>();
            readonly HashSet<long> m_segnate = new HashSet<long>();

            public Carreggiate(List<List<Vector3>> wayPts, List<OsmWay> ways)
            {
                for (int w = 0; w < ways.Count; w++)
                {
                    string k = ways[w].kind;
                    if (k == "footway" || k == "track" || k == "rail") continue;
                    var p = wayPts[w];
                    for (int i = 0; i < p.Count - 1; i++)
                    {
                        var a = new Vector2(p[i].x, p[i].z); var b = new Vector2(p[i + 1].x, p[i + 1].z);
                        float hw = ways[w].width * 0.5f;
                        // si cammina lungo il tratto a passi di mezza casella e si segnano le caselle attorno: prima si
                        // riempiva tutto il rettangolo che lo contiene, e un tratto lungo in diagonale ne toccava centinaia
                        // inutili (a Lecce 146 ms fermi)
                        int passi = Mathf.Max(1, Mathf.CeilToInt((b - a).magnitude / (Cell * 0.5f)));
                        float m = hw + Cell * 0.5f;
                        m_segnate.Clear();
                        for (int s = 0; s <= passi; s++)
                        {
                            var q = Vector2.Lerp(a, b, (float)s / passi);
                            int x0 = Mathf.FloorToInt((q.x - m) / Cell), x1 = Mathf.FloorToInt((q.x + m) / Cell);
                            int z0 = Mathf.FloorToInt((q.y - m) / Cell), z1 = Mathf.FloorToInt((q.y + m) / Cell);
                            for (int x = x0; x <= x1; x++)
                                for (int z = z0; z <= z1; z++)
                                {
                                    long key = ((long)x << 32) ^ (uint)z;
                                    if (!m_segnate.Add(key)) continue;
                                    if (!m_celle.TryGetValue(key, out var l)) m_celle[key] = l = new List<(Vector2, Vector2, float, int)>();
                                    l.Add((a, b, hw, w));
                                }
                        }
                    }
                }
            }

            public bool Copre(Vector3 p, int self)
            {
                long key = ((long)Mathf.FloorToInt(p.x / Cell) << 32) ^ (uint)Mathf.FloorToInt(p.z / Cell);
                if (!m_celle.TryGetValue(key, out var l)) return false;
                var q = new Vector2(p.x, p.z);
                foreach (var (a, b, hw, w) in l)
                {
                    if (w == self) continue;
                    Vector2 ab = b - a;
                    float t = Mathf.Clamp01(Vector2.Dot(q - a, ab) / Mathf.Max(ab.sqrMagnitude, 1e-4f));
                    if ((a + ab * t - q).sqrMagnitude < hw * hw) return true;
                }
                return false;
            }
        }

        /// <summary>Quota delle chianche (vie del centro, isole pedonali, piazze): sotto l'asfalto a 0.056.</summary>
        public const float ChiancheY = 0.02f;

        /// <summary>Altezza del piano del marciapiede rialzato (il cordolo sporge ~10 cm sull'asfalto a 0.056).</summary>
        public const float AltMarc = 0.15f;

        static long NodeKey(Vector3 p) => ((long)Mathf.RoundToInt(p.x * 4f) << 32) ^ (uint)Mathf.RoundToInt(p.z * 4f);

        /// <summary>Tratti (in metri lungo la via) dove il marciapiede si interrompe: attorno a ogni nodo condiviso con un'altra via.</summary>
        static List<Vector2> SidewalkGaps(List<Vector3> pts, int self, Dictionary<long, List<int>> nodi, List<OsmWay> ways, float marc,
            Carreggiate carreggiate)
        {
            var gaps = new List<Vector2>();
            float s = 0f;
            // anche dove il marciapiede passa sopra la carreggiata di un'altra via che non condivide il nodo
            // (rotatorie, vie che si sfiorano, svincoli): lì niente marciapiede rialzato in mezzo all'asfalto
            float half = ways[self].width * 0.5f, sc = 0f;
            for (int i = 0; i < pts.Count - 1; i++)
            {
                Vector3 a = pts[i], b = pts[i + 1];
                float len = Vector3.Distance(a, b);
                if (len < 0.05f) continue;
                Vector3 dir = (b - a) / len, side = Vector3.Cross(Vector3.up, dir);
                for (float t = 0.5f; t < len; t += 1f)
                    foreach (float k in new[] { 0.3f, 0.95f })
                    {
                        Vector3 c = a + dir * t;
                        if (carreggiate.Copre(c + side * (half + marc * k), self) || carreggiate.Copre(c - side * (half + marc * k), self))
                        { gaps.Add(new Vector2(sc + t - 1f, sc + t + 1f)); break; }
                    }
                sc += len;
            }
            for (int i = 0; i < pts.Count; i++)
            {
                if (i > 0) s += Vector3.Distance(pts[i - 1], pts[i]);
                if (!nodi.TryGetValue(NodeKey(pts[i]), out var l)) continue;
                float g = 0f;
                foreach (int o in l)
                    if (o != self) g = Mathf.Max(g, ways[o].width * 0.5f + marc + 0.4f);
                if (g > 0f) gaps.Add(new Vector2(s - g, s + g));
            }
            return gaps;
        }

        /// <summary>Marciapiedi rialzati con cordolo sui due lati della via, interrotti negli intervalli <paramref name="gaps"/>.
        /// Il piano ha UV in coordinate mondo, così i pezzi che si sovrappongono nelle curve non si notano.</summary>
        static void RaisedSidewalks(MeshBuilder top, MeshBuilder curb, List<Vector3> pts, float half, float marc, List<Vector2> gaps,
            (MeshBuilder giallo, MeshBuilder nero) divieto = default)
        {
            float s0 = 0f;
            for (int i = 0; i < pts.Count - 1; i++)
            {
                Vector3 a = pts[i], b = pts[i + 1];
                a.y = b.y = 0f;
                float len = Vector3.Distance(a, b);
                if (len < 0.05f) continue;
                Vector3 dir = (b - a) / len;
                // nelle curve: sul lato esterno il pezzo si allunga un po' per chiudere lo spicchio; su quello interno si
                // accorcia, altrimenti il marciapiede di un tratto finisce sulla carreggiata del tratto dopo
                float extA = 0f, extB = 0f, rientroA = 0f, rientroB = 0f;
                int esternoA = 0, esternoB = 0;
                if (i > 0) Curva(pts[i - 1], a, b, half, marc, len, out extA, out rientroA, out esternoA);
                if (i < pts.Count - 2) Curva(a, b, pts[i + 2], half, marc, len, out extB, out rientroB, out esternoB);
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    float from = esternoA == 0 ? 0f : lato == esternoA ? -extA : rientroA;
                    float to = len + (esternoB == 0 ? 0f : lato == esternoB ? extB : -rientroB);
                    // tratti liberi = [from, to] meno i buchi degli incroci
                    var cuts = s_cuts;
                    cuts.Clear();
                    foreach (var g in gaps)
                        if (g.y - s0 > from && g.x - s0 < to) cuts.Add(new Vector2(g.x - s0, g.y - s0));
                    cuts.Sort((p, q) => p.x.CompareTo(q.x));
                    float t = from;
                    foreach (var c in cuts)
                    {
                        if (c.x > t) SidewalkBox(top, curb, a, dir, t, c.x, half, marc, lato, divieto);
                        t = Mathf.Max(t, c.y);
                    }
                    if (to > t) SidewalkBox(top, curb, a, dir, t, to, half, marc, lato, divieto);
                }
                s0 += len;
            }
        }

        static readonly List<Vector2> s_cuts = new List<Vector2>();

        static float BendExt(Vector3 p0, Vector3 p1, Vector3 p2, float r)
        {
            Vector3 d0 = p1 - p0, d1 = p2 - p1; d0.y = d1.y = 0f;
            if (d0.sqrMagnitude < 1e-4f || d1.sqrMagnitude < 1e-4f) return 0f;
            float ang = Vector3.Angle(d0, d1) * Mathf.Deg2Rad;
            return Mathf.Min(r * Mathf.Tan(ang * 0.5f), 1.5f);
        }

        /// <summary>Curva in p1: di quanto allungare il marciapiede sul lato esterno, di quanto accorciarlo su quello
        /// interno (dove il filo strada incontra quello del tratto vicino) e qual è il lato esterno (+1 / -1 rispetto a
        /// Cross(up, direzione); 0 = via dritta).</summary>
        static void Curva(Vector3 p0, Vector3 p1, Vector3 p2, float half, float marc, float len, out float allunga, out float rientro, out int esterno)
        {
            allunga = BendExt(p0, p1, p2, half + marc);
            rientro = 0f; esterno = 0;
            Vector3 d0 = p1 - p0, d1 = p2 - p1; d0.y = d1.y = 0f;
            if (d0.sqrMagnitude < 1e-4f || d1.sqrMagnitude < 1e-4f) return;
            float giro = Vector3.Cross(d0.normalized, d1.normalized).y;
            if (Mathf.Abs(giro) < 0.02f) return;
            esterno = giro < 0f ? 1 : -1;
            float ang = Vector3.Angle(d0, d1) * Mathf.Deg2Rad;
            rientro = Mathf.Min(half * Mathf.Tan(ang * 0.5f), len * 0.5f);
        }

        static void SidewalkBox(MeshBuilder top, MeshBuilder curb, Vector3 a, Vector3 dir, float t0, float t1, float half, float marc, int lato,
            (MeshBuilder giallo, MeshBuilder nero) divieto = default)
        {
            if (t1 - t0 < 0.4f) return;
            Vector3 side = Vector3.Cross(Vector3.up, dir);
            Vector3 up = Vector3.up * AltMarc;
            {
                int sgn = lato;
                Vector3 n = side * sgn;
                Vector3 i0 = a + dir * t0 + n * half, i1 = a + dir * t1 + n * half;           // filo strada
                Vector3 o0 = i0 + n * marc, o1 = i1 + n * marc;                                // filo case
                WorldQuad(top, i0 + up, i1 + up, o1 + up, o0 + up, Vector3.up);
                curb.AddQuad(i0, i1, i1 + up, i0 + up, 1f); FixFacing(curb, -n);
                curb.AddQuad(o0, o1, o1 + up, o0 + up, 1f); FixFacing(curb, n);
                curb.AddQuad(i0, o0, o0 + up, i0 + up, 1f); FixFacing(curb, -dir);
                curb.AddQuad(i1, o1, o1 + up, i1 + up, 1f); FixFacing(curb, dir);
                // divieto di sosta: cordolo a strisce gialle e nere di un metro
                if (divieto.giallo != null)
                    for (int k = 0; k < Mathf.CeilToInt(t1 - t0); k++)
                    {
                        var mb = (k & 1) == 0 ? divieto.giallo : divieto.nero;
                        Vector3 g0 = i0 + dir * k - n * 0.006f, g1 = i0 + dir * Mathf.Min(k + 1f, t1 - t0) - n * 0.006f;
                        mb.AddQuad(g0, g1, g1 + up, g0 + up, 1f); FixFacing(mb, -n);
                    }
            }
        }

        /// <summary>Quad con UV dalle coordinate mondo (come <see cref="Flat"/>), girato verso <paramref name="want"/>.</summary>
        static void WorldQuad(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 want)
        {
            int i = mb.vertices.Count;
            mb.vertices.Add(a); mb.vertices.Add(b); mb.vertices.Add(c); mb.vertices.Add(d);
            for (int k = 0; k < 4; k++) mb.normals.Add(want);
            mb.uvs.Add(new Vector2(a.x, a.z) * 0.16f); mb.uvs.Add(new Vector2(b.x, b.z) * 0.16f);
            mb.uvs.Add(new Vector2(c.x, c.z) * 0.16f); mb.uvs.Add(new Vector2(d.x, d.z) * 0.16f);
            bool flip = Vector3.Dot(Vector3.Cross(b - a, d - a), want) < 0f;
            if (!flip) { mb.triangles.Add(i); mb.triangles.Add(i + 1); mb.triangles.Add(i + 3); mb.triangles.Add(i + 1); mb.triangles.Add(i + 2); mb.triangles.Add(i + 3); }
            else { mb.triangles.Add(i); mb.triangles.Add(i + 3); mb.triangles.Add(i + 1); mb.triangles.Add(i + 1); mb.triangles.Add(i + 3); mb.triangles.Add(i + 2); }
        }

        /// <summary>Se l'ultimo quad aggiunto guarda dal lato sbagliato, inverte triangoli e normali.</summary>
        static void FixFacing(MeshBuilder mb, Vector3 want)
        {
            int v = mb.vertices.Count - 4, t = mb.triangles.Count - 6;
            if (Vector3.Dot(mb.normals[v], want) >= 0f) return;
            for (int k = 0; k < 4; k++) mb.normals[v + k] = -mb.normals[v + k];
            for (int k = 0; k < 6; k += 3) { int tmp = mb.triangles[t + k + 1]; mb.triangles[t + k + 1] = mb.triangles[t + k + 2]; mb.triangles[t + k + 2] = tmp; }
        }

        static List<Vector3> Offset(List<Vector3> pts, float d)
        {
            var res = new List<Vector3>(pts.Count);
            for (int i = 0; i < pts.Count; i++)
            {
                Vector3 dir = (pts[Mathf.Min(i + 1, pts.Count - 1)] - pts[Mathf.Max(i - 1, 0)]);
                dir.y = 0;
                Vector3 side = Vector3.Cross(Vector3.up, dir.normalized);
                res.Add(pts[i] + side * d);
            }
            return res;
        }

        static List<Vector3> ToPoints(List<float> flat, Vector3 center, Vector2 shift)
        {
            var list = new List<Vector3>(flat.Count / 2);
            for (int i = 0; i + 1 < flat.Count; i += 2)
                list.Add(center + new Vector3(flat[i] + shift.x, 0, flat[i + 1] + shift.y));
            return list;
        }

        /// <summary>Tetto a falde su una pianta qualunque: colmo lungo il lato più lungo, in mezzo; ogni lato della pianta
        /// sale fino al colmo (sui lati corti viene la falda di testa). pendenza = salita per metro di mezza larghezza.</summary>
        static void TettoAFalde(MeshBuilder mb, List<Vector3> pts, float y, float pendenza, float maxSalita)
        {
            int n = pts.Count;
            if (n > 3 && (pts[0] - pts[n - 1]).sqrMagnitude < 0.01f) n--;
            if (n < 3) return;
            Vector3 d = Vector3.right; float lungo = 0f;
            for (int i = 0; i < n; i++)
            {
                Vector3 e = pts[(i + 1) % n] - pts[i]; e.y = 0f;
                if (e.sqrMagnitude > lungo) { lungo = e.sqrMagnitude; d = e.normalized; }
            }
            Vector3 lato = new Vector3(-d.z, 0f, d.x);
            float a0 = float.MaxValue, a1 = float.MinValue, b0 = float.MaxValue, b1 = float.MinValue;
            for (int i = 0; i < n; i++)
            {
                float a = Vector3.Dot(pts[i], d), b = Vector3.Dot(pts[i], lato);
                a0 = Mathf.Min(a0, a); a1 = Mathf.Max(a1, a); b0 = Mathf.Min(b0, b); b1 = Mathf.Max(b1, b);
            }
            float mezza = (b1 - b0) * 0.5f, salita = Mathf.Min(mezza * pendenza, maxSalita);
            float c0 = a0 + mezza, c1 = a1 - mezza;            // capi del colmo, rientrati di mezza larghezza
            if (c0 > c1) c0 = c1 = (a0 + a1) * 0.5f;
            Vector3 Colmo(Vector3 p) => d * Mathf.Clamp(Vector3.Dot(p, d), c0, c1) + lato * ((b0 + b1) * 0.5f) + Vector3.up * (y + salita);
            for (int i = 0; i < n; i++)
            {
                Vector3 p = pts[i], q = pts[(i + 1) % n];
                p.y = y; q.y = y;
                Vector3 cp = Colmo(p), cq = Colmo(q);
                if ((cp - cq).sqrMagnitude < 0.0001f) TriSu(mb, p, q, cp);
                else { TriSu(mb, p, q, cq); TriSu(mb, p, cq, cp); }
            }
        }

        static void TriSu(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c)
        {
            Vector3 nrm = Vector3.Cross(b - a, c - a);
            if (nrm.sqrMagnitude < 1e-6f) return;
            if (nrm.y < 0f) { var t = b; b = c; c = t; nrm = -nrm; }
            nrm.Normalize();
            // le file di coppi scendono lungo la falda: V dalla gronda al colmo, U di traverso
            var traverso = new Vector3(-nrm.z, 0f, nrm.x);
            traverso = traverso.sqrMagnitude > 1e-6f ? traverso.normalized : Vector3.right;
            Vector3 salita = Vector3.Cross(traverso, nrm);
            if (salita.y < 0f) salita = -salita;
            int i = mb.vertices.Count;
            foreach (var v in new[] { a, b, c })
            {
                mb.vertices.Add(v); mb.normals.Add(nrm);
                mb.uvs.Add(new Vector2(Vector3.Dot(v, traverso), Vector3.Dot(v, salita)) * 0.35f);
            }
            mb.triangles.Add(i); mb.triangles.Add(i + 1); mb.triangles.Add(i + 2);
        }

        /// <summary>Quadrilatero orizzontale girato verso l'alto, qualunque sia il verso dei punti (UV dal mondo).</summary>
        static void QuadSu(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            if (Vector3.Cross(b - a, c - a).y < 0f) { var t = b; b = d; d = t; }
            int i = mb.vertices.Count;
            foreach (var v in new[] { a, b, c, d })
            {
                mb.vertices.Add(v);
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(new Vector2(v.x, v.z) * 0.35f);
            }
            mb.triangles.Add(i); mb.triangles.Add(i + 1); mb.triangles.Add(i + 2);
            mb.triangles.Add(i); mb.triangles.Add(i + 2); mb.triangles.Add(i + 3);
        }

        public static void Extrude(MeshBuilder mb, List<Vector3> footprint, float height, bool roof = true, float baseY = 0f)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            // rimuovi il punto di chiusura duplicato
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            bool ccw = PolygonUtil.SignedArea(poly) > 0;

            // pareti: per un poligono antiorario (visto dall'alto) l'esterno è a destra di ogni lato; normale = up x (b-a)
            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 up = Vector3.up * height, b0 = Vector3.up * baseY;
                float len = (b - a).magnitude;
                mb.QuadUV(a + b0, a + b0 + up, b + b0 + up, b + b0, 0f, len * 0.25f, 0f, height * 0.25f);
            }

            if (!roof) return;

            // tetto piano
            int start = mb.vertices.Count;
            foreach (var p in poly)
            {
                mb.vertices.Add(new Vector3(p.x, baseY + height, p.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(p * 0.25f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mb.triangles.Add(start + idx);
        }
    }
}
