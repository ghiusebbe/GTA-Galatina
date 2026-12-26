using System;
using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La geometria della mappa grande (la disegna Missions/CartaDisegno.cs): poligoni e strisce fatti dai dati veri del
    /// gioco. Così la mappa è nitida a ogni ingrandimento, e più ci si avvicina più cose compaiono. I pezzi: la
    /// <see cref="Regione"/> (costa, boschi, strade fra i paesi), un <see cref="Paese"/>, la <see cref="Base"/> aerea, un quadrato di <see cref="Campagna"/>.
    /// Niente oggetti di Unity: tutto gira in un altro thread mentre il gioco va avanti.
    /// Lo sfondo è piatto e chiaro apposta (col rilievo disegnato la mappa si leggeva male). Le tinte le legge da qui anche
    /// Tools/genera_minimappa.py: se ne cambi una, rilancialo, così la minimappa resta uguale.
    /// </summary>
    public static class Carta
    {
        static Color32 T(byte r, byte g, byte b) => new Color32(r, g, b, 255);
        public static readonly Color32
            Mare = T(104, 160, 194), MareVicino = T(122, 175, 205), MareRiva = T(146, 194, 217),
            Terra = T(236, 231, 212), Riva = T(150, 140, 118), Sabbia = T(246, 233, 190), Cemento = T(216, 212, 203),
            Pineta = T(178, 203, 150), Macchia = T(210, 217, 179), Abitato = T(222, 214, 197),
            Casa = T(201, 181, 160), CasaOrlo = T(160, 138, 118), Capanno = T(212, 199, 181), CapannoOrlo = T(184, 168, 148),
            Pubblico = T(168, 170, 192), PubblicoOrlo = T(116, 120, 148), Chiesa = T(190, 104, 82), ChiesaOrlo = T(122, 56, 42),
            Parco = T(170, 207, 136), Verde = T(206, 217, 172), Piazza = T(252, 244, 220), Parcheggio = T(208, 206, 206),
            Via = T(255, 255, 255), ViaOrlo = T(176, 163, 144), Corso = T(255, 241, 190), CorsoOrlo = T(158, 134, 96),
            Vialetto = T(246, 239, 224), Sterrato = T(214, 188, 146), SterratoOrlo = T(150, 122, 84),
            Provinciale = T(255, 255, 255), ProvincialeOrlo = T(128, 114, 96), Statale = T(250, 206, 92), StataleOrlo = T(150, 106, 30),
            Superstrada = T(231, 108, 76), SuperstradaOrlo = T(134, 46, 30), Spartitraffico = T(255, 226, 206),
            Binario = T(84, 84, 94), BinarioChiaro = T(240, 238, 232), Muro = T(168, 152, 132), Siepe = T(150, 184, 118), Albero = T(134, 176, 104),
            Barca = T(252, 252, 250), BarcaOrlo = T(74, 106, 128), Pontile = T(188, 160, 126), PontileOrlo = T(120, 96, 70),
            Confine = T(214, 206, 180), Filare = T(176, 196, 138), Ulivo = T(178, 194, 148),
            BasePrato = T(203, 211, 166), Pista = T(112, 116, 124), Hangar = T(146, 164, 150), HangarOrlo = T(92, 110, 96), Rete = T(172, 74, 58);

        // chi sta sopra: prima tutti i bordi delle strade, poi le vie, le case, e sopra le strade principali
        const int OAcqua = 0, ORiva = 2, OTerra = 4, OBosco = 5, OSabbia = 7, OCampi = 10, OAbitato = 14, OAree = 16, OMoli = 20, OBarche = 24,
            OVialetti = 30, OBordi = 31, OVie = 41, OBinari = 44, OCase = 50, OAlberi = 56, OStrade = 60, OChiese = 70, OPercorso = 80;

        /// <summary>Triangoli pronti per una Mesh: x = est, y = nord. Nelle strisce <see cref="n"/> dice da che parte allargarle
        /// (x, y) e di quanti metri (z): lo fa lo shader Salento/Carta, così hanno anche una larghezza minima in pixel.</summary>
        public class Foglio
        {
            public readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>();
            public readonly List<int> t = new List<int>();
            internal int Punto(Vector2 p, Vector2 verso, float mezza) { v.Add(p); n.Add(new Vector3(verso.x, verso.y, mezza)); return v.Count - 1; }
            internal void Triangolo(int a, int b, int c) { t.Add(a); t.Add(b); t.Add(c); }
        }

        /// <summary>Un foglio di un colore solo, e quando si vede. I pixel valgono su uno schermo alto 1080.</summary>
        public class Strato
        {
            public int ordine;
            public Foglio foglio;
            public Color32 colore;
            public float da, vista;     // si vede quando lo schermo mostra in altezza più di 'da' e meno di 'vista' metri (0 = sempre)
            public float minimo;        // mezza larghezza minima delle strisce, in pixel
            public float orlo;          // pixel in più da ogni lato: la stessa striscia fa da bordo a se stessa
        }

        /// <summary>Un nome da scrivere lungo una via.</summary>
        public struct Scritta
        {
            public string testo;
            public Vector2 p;
            public float angolo;        // gradi da est verso nord, fra -90 e 90: si legge sempre dritta
            public float lunga;         // metri di via dritta che ci sono per scriverla
            public int classe;          // 0 strada fra i paesi, 1 via principale, 2 via, 3 vialetto
        }

        /// <summary>Le strade di OSM che si vedono anche da lontano.</summary>
        public static bool Principale(string kind) => kind.StartsWith("primary") || kind.StartsWith("secondary") || kind.StartsWith("tertiary");

        static void Metti(List<Strato> esito, int ordine, Foglio f, Color32 colore, float vista = 0f, float minimo = 0f, float orlo = 0f, float da = 0f)
        {
            if (f.t.Count > 0) esito.Add(new Strato { ordine = ordine, foglio = f, colore = colore, vista = vista, minimo = minimo, orlo = orlo, da = da });
        }

        /// <summary>Una strada: la striscia col suo bordo sotto.</summary>
        static void Strada(List<Strato> esito, int livello, int ordine, Foglio f, Color32 colore, Color32 bordo, float vista, float minimo, float orlo)
        {
            Metti(esito, OBordi + livello, f, bordo, vista, minimo, orlo);
            Metti(esito, ordine + livello, f, colore, vista, minimo);
        }

        // ------------------------------------------------------------------ regione

        /// <summary>Tutto quello che si vede anche da lontano: mare, costa, boschi, sagome dei paesi, strade e ferrovia.</summary>
        /// <param name="strade">SalentoWorld.Roads2D (compresa la ferrovia)</param>
        /// <param name="suolo">Suolo.Classe</param>
        public static List<Strato> Regione(List<Vector2> costa, List<(Vector2 centro, OsmTownData dati)> paesi, IReadOnlyList<TownLandMask> maschere,
            List<(RoadData road, List<Vector2> line)> strade, Func<float, float, int> suolo)
        {
            var esito = new List<Strato>();

            // ---- mare e terra. Dentro il cerchio di un paese di mare vale la costa vera della maschera, fuori quella in scala
            Foglio largo = new Foglio(), vicino = new Foglio(), orlo = new Foglio(), scogli = new Foglio(), arena = new Foglio(), molo = new Foglio();
            foreach (var tratto in Fuori(costa, maschere))
            {
                Linea(orlo, tratto, 0f);
                var rado = Snello(tratto, 25f);
                Linea(largo, rado, 900f); Linea(vicino, rado, 330f);
            }
            foreach (var m in maschere)
                foreach (var t in m.Costa)
                {
                    Linea(orlo, t.punti, 0f);
                    Linea(t.tipo == World.Riva.Spiaggia ? arena : t.tipo == World.Riva.Banchina || t.tipo == World.Riva.Ponte ? molo : scogli, t.punti, World.Riva.Rientro(t.tipo) + 0.6f);
                    var rado = Snello(t.punti, 12f);
                    Linea(largo, rado, 900f); Linea(vicino, rado, 330f);
                }
            Metti(esito, OAcqua, largo, MareVicino); Metti(esito, OAcqua + 1, vicino, MareRiva);
            Metti(esito, ORiva, orlo, Riva, 0f, 0.6f, 1f);
            Metti(esito, ORiva + 1, scogli, Riva, 3000f); Metti(esito, ORiva + 1, arena, Sabbia, 3000f); Metti(esito, ORiva + 1, molo, Cemento, 3000f);

            Foglio terra = new Foglio(), cemento = new Foglio(), sabbia = new Foglio();
            var tri = PolygonUtil.Triangulate(costa);
            for (int i = 0; i < tri.Count; i += 3) TerraFuori(terra, costa[tri[i]], costa[tri[i + 1]], costa[tri[i + 2]], maschere);
            foreach (var m in maschere)
            {
                var suoli = new[] { new MeshBuilder(), new MeshBuilder(), new MeshBuilder() };
                TerraPaese.Stendi(m, (r, c) => m.IsLandCell(r, c) && m.Fuori(m.CellCenter(r, c)) < 8f, suoli);
                Copia(terra, suoli[0]); Copia(cemento, suoli[1]); Copia(sabbia, suoli[2]);
            }
            Metti(esito, OTerra, terra, Terra);
            Metti(esito, OSabbia + 1, cemento, Cemento);

            // ---- boschi, macchia e spiagge dall'uso del suolo
            Vector2 min = costa[0], max = costa[0];
            foreach (var p in costa) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); }
            const float cella = 25f;
            min = new Vector2(Mathf.Floor(min.x / cella), Mathf.Floor(min.y / cella)) * cella;
            int nx = Mathf.CeilToInt((max.x - min.x) / cella) + 1, nz = Mathf.CeilToInt((max.y - min.y) / cella) + 1;
            var classi = new byte[nz, nx];
            for (int r = 0; r < nz; r++) for (int c = 0; c < nx; c++) classi[r, c] = (byte)suolo(min.x + c * cella, min.y + r * cella);
            Foglio bosco = new Foglio(), macchia = new Foglio();
            Macchie(bosco, Classe(classi, Suolo.Pineta), min, cella, 0.5f);
            Macchie(macchia, Classe(classi, Suolo.Macchia), min, cella, 0.5f);
            Macchie(sabbia, Classe(classi, Suolo.Spiaggia), min, cella, 0.5f);
            Metti(esito, OBosco, macchia, Macchia); Metti(esito, OBosco + 1, bosco, Pineta); Metti(esito, OSabbia, sabbia, Sabbia);

            // ---- paesi: la sagoma dell'abitato e le vie principali
            Foglio abitato = new Foglio(), corsi = new Foglio(), binari = new Foglio();
            foreach (var (centro, dati) in paesi)
            {
                Sagoma(abitato, centro, dati);
                foreach (var w in dati.ways) if (Principale(w.kind)) Linea(corsi, Punti(w.points, centro), w.width * 0.5f);
            }
            Metti(esito, OAbitato, abitato, Abitato);
            Strada(esito, 2, OStrade, corsi, Corso, CorsoOrlo, 13000f, 1.2f, 1f);

            // ---- strade fra i paesi e ferrovia
            Foglio sterrate = new Foglio(), provinciali = new Foglio(), statali = new Foglio(), super = new Foglio(), mezzo = new Foglio(), traverse = new Foglio(), traverseFitte = new Foglio();
            foreach (var (road, line) in strade)
            {
                switch (road.kind)
                {
                    case "ferrovia": Linea(binari, line, 1.4f); Trattini(traverse, line, 90f, 90f, 0.9f); Trattini(traverseFitte, line, 14f, 14f, 0.9f); break;
                    case "sterrata": Linea(sterrate, line, road.width * 0.5f); break;
                    case "superstrada": Linea(super, line, road.width * 0.5f); Linea(mezzo, line, 0.7f); break;
                    case "statale": Linea(statali, line, road.width * 0.5f); break;
                    default: Linea(provinciali, line, road.width * 0.5f); break;
                }
            }
            Strada(esito, 0, OVie, sterrate, Sterrato, SterratoOrlo, 20000f, 0.9f, 0.9f);
            Strada(esito, 3, OStrade, provinciali, Provinciale, ProvincialeOrlo, 0f, 1.3f, 1f);
            Strada(esito, 4, OStrade, statali, Statale, StataleOrlo, 0f, 2f, 1.1f);
            Strada(esito, 5, OStrade, super, Superstrada, SuperstradaOrlo, 0f, 2.3f, 1.1f);
            Metti(esito, OStrade + 6, mezzo, Spartitraffico, 5000f, 0.5f);
            Metti(esito, OBinari, binari, Binario, 0f, 1.2f);
            Metti(esito, OBinari + 1, traverse, BinarioChiaro, 6500f, 0.7f, 0f, 1000f);
            Metti(esito, OBinari + 1, traverseFitte, BinarioChiaro, 1000f, 0.7f);
            return esito;
        }

        /// <summary>I pezzi della costa in scala fuori dai cerchi dei paesi di mare.</summary>
        static List<List<Vector2>> Fuori(List<Vector2> costa, IReadOnlyList<TownLandMask> maschere)
        {
            var esito = new List<List<Vector2>>();
            List<Vector2> ora = null;
            for (int i = 0; i < costa.Count; i++)
            {
                Vector2 a = costa[i], b = costa[(i + 1) % costa.Count], g = (a + b) * 0.5f;
                float mezzo = (b - a).magnitude * 0.5f;
                bool accanto = false;
                foreach (var m in maschere) if (m.Fuori(new Vector3(g.x, 0f, g.y)) < mezzo + 1f) { accanto = true; break; }
                int passi = accanto ? Mathf.Max(1, Mathf.CeilToInt(mezzo * 2f / 4f)) : 1;
                for (int k = 0; k < passi; k++)
                {
                    Vector2 p = Vector2.Lerp(a, b, (float)k / passi), q = Vector2.Lerp(a, b, (k + 1f) / passi), h = (p + q) * 0.5f;
                    bool dentro = false;
                    if (accanto) foreach (var m in maschere) if (m.Fuori(new Vector3(h.x, 0f, h.y)) < 0f) { dentro = true; break; }
                    if (dentro) { ora = null; continue; }
                    if (ora == null) { ora = new List<Vector2> { p }; esito.Add(ora); }
                    ora.Add(q);
                }
            }
            return esito;
        }

        /// <summary>Un triangolo della terra in scala, senza la parte dentro i paesi di mare: come SalentoWorld.AddSplit.</summary>
        static void TerraFuori(Foglio f, Vector2 a, Vector2 b, Vector2 c, IReadOnlyList<TownLandMask> maschere)
        {
            float ab = (b - a).sqrMagnitude, bc = (c - b).sqrMagnitude, ca = (a - c).sqrMagnitude, lungo = Mathf.Max(ab, Mathf.Max(bc, ca));
            Vector2 g = (a + b + c) / 3f;
            float rad = Mathf.Sqrt(Mathf.Max((a - g).sqrMagnitude, Mathf.Max((b - g).sqrMagnitude, (c - g).sqrMagnitude)));
            bool spezza = false;
            foreach (var m in maschere)
            {
                float d = m.Fuori(new Vector3(g.x, 0f, g.y));
                if (d > rad) continue;
                if (d < -rad) return;
                if (lungo > 256f) { spezza = true; break; }
                if (d < 0f) return;
            }
            if (!spezza) { f.Triangolo(f.Punto(a, default, 0f), f.Punto(b, default, 0f), f.Punto(c, default, 0f)); return; }
            if (bc >= ab && bc >= ca) (a, b, c) = (b, c, a);
            else if (ca >= ab && ca >= bc) (a, b, c) = (c, a, b);
            Vector2 mezzo = (a + b) * 0.5f;
            TerraFuori(f, a, mezzo, c, maschere);
            TerraFuori(f, mezzo, b, c, maschere);
        }

        /// <summary>La sagoma dell'abitato: dove le case sono fitte.</summary>
        static void Sagoma(Foglio f, Vector2 centro, OsmTownData dati)
        {
            const float cella = 22f;
            if (dati.buildings.Count == 0) return;
            Vector2 min = new Vector2(float.MaxValue, float.MaxValue), max = -min;
            var case_ = new List<(Vector2 p, float area)>(dati.buildings.Count);
            var giro = new List<Vector2>();
            foreach (var b in dati.buildings)
            {
                giro.Clear();
                Vector2 g = Vector2.zero;
                for (int i = 0; i + 1 < b.points.Count; i += 2) { var p = centro + new Vector2(b.points[i], b.points[i + 1]); giro.Add(p); g += p; }
                if (giro.Count < 3) continue;
                g /= giro.Count;
                case_.Add((g, Mathf.Min(Mathf.Abs(PolygonUtil.SignedArea(giro)), 900f)));
                min = Vector2.Min(min, g); max = Vector2.Max(max, g);
            }
            min -= Vector2.one * cella * 5f; max += Vector2.one * cella * 5f;
            int nx = Mathf.CeilToInt((max.x - min.x) / cella) + 1, nz = Mathf.CeilToInt((max.y - min.y) / cella) + 1;
            var piena = new float[nz, nx];
            foreach (var (p, area) in case_) piena[Mathf.RoundToInt((p.y - min.y) / cella), Mathf.RoundToInt((p.x - min.x) / cella)] += area / (cella * cella);
            piena = Sfuma(Sfuma(piena));
            Macchie(f, piena, min, cella, 0.085f);
        }

        // ------------------------------------------------------------------ paese

        /// <summary>Il dettaglio di un paese: vie, case, giardini, piazze, porto, muri, alberi.</summary>
        public static List<Strato> Paese(Vector2 centro, OsmTownData dati)
        {
            var esito = new List<Strato>();
            Foglio parchi = new Foglio(), campi = new Foglio(), verdi = new Foglio(), parcheggi = new Foglio(), piazze = new Foglio(), acque = new Foglio();
            foreach (var a in dati.areas)
                Poligono(a.kind == "parco" ? parchi : a.kind == "campo" ? campi : a.kind == "parcheggio" || a.kind == "banchina" ? parcheggi : a.kind == "piazza" ? piazze : a.kind == "acqua" ? acque : verdi, Punti(a.points, centro));
            Metti(esito, OAree, verdi, Verde, 1600f); Metti(esito, OAree + 1, parchi, Parco, 7000f);
            Metti(esito, OAree + 1, campi, Parco, 5000f); Metti(esito, OAree + 2, parcheggi, Parcheggio, 2600f); Metti(esito, OAree + 3, piazze, Piazza, 6000f);
            Metti(esito, OAree + 3, acque, MareRiva, 6000f);

            Foglio vie = new Foglio(), servizi = new Foglio(), pedoni = new Foglio(), sentieri = new Foglio(), binari = new Foglio(), traverse = new Foglio();
            foreach (var w in dati.ways)
            {
                if (Principale(w.kind)) continue;       // stanno nella regione
                var p = Punti(w.points, centro);
                switch (w.kind)
                {
                    case "rail": Linea(binari, p, 1.2f); Trattini(traverse, p, 14f, 14f, 0.8f); break;
                    case "service": Linea(servizi, p, w.width * 0.5f); break;
                    case "track": Linea(sentieri, p, w.width * 0.5f); break;
                    case "footway": Linea(pedoni, p, Mathf.Min(w.width, 4f) * 0.5f); break;
                    default: Linea(vie, p, w.width * 0.5f); break;
                }
            }
            foreach (var s in dati.sentieri) Linea(pedoni, Punti(s.points, centro), s.width * 0.5f);
            Metti(esito, OVialetti, pedoni, Vialetto, 1300f, 0.7f);
            Strada(esito, 0, OVie, sentieri, Sterrato, SterratoOrlo, 3000f, 0.6f, 0.8f);
            Strada(esito, 0, OVie, servizi, Via, ViaOrlo, 2400f, 0.6f, 0.8f);
            Strada(esito, 1, OVie, vie, Via, ViaOrlo, 6500f, 0.8f, 0.8f);
            Metti(esito, OBinari, binari, Binario, 5000f, 0.9f); Metti(esito, OBinari + 1, traverse, BinarioChiaro, 1000f, 0.5f);

            Foglio capanni = new Foglio(), case_ = new Foglio(), uffici = new Foglio(), chiese = new Foglio();
            Foglio orloCapanni = new Foglio(), orloCase = new Foglio(), orloUffici = new Foglio(), orloChiese = new Foglio();
            foreach (var b in dati.buildings)
            {
                var p = Punti(b.points, centro);
                Foglio f = case_, o = orloCase;
                switch (b.kind)
                {
                    case "church": case "chapel": case "basilica": case "cathedral": case "bell_tower": f = chiese; o = orloChiese; break;
                    case "school": case "kindergarten": case "hospital": case "government": case "public": case "civic": case "train_station":
                    case "gymnasium": case "sport": case "grandstand": f = uffici; o = orloUffici; break;
                    case "shed": case "hut": case "service": case "garage": case "garages": case "greenhouse": case "kiosk": case "tent":
                    case "terrace": case "farm_auxiliary": case "ruins": f = capanni; o = orloCapanni; break;
                }
                Poligono(f, p);
                Contorno(o, p, b.comuni);
            }
            Metti(esito, OCase, capanni, Capanno, 2200f); Metti(esito, OCase + 1, orloCapanni, CapannoOrlo, 900f, 0.4f);
            Metti(esito, OCase + 2, case_, Casa, 4600f); Metti(esito, OCase + 3, orloCase, CasaOrlo, 1500f, 0.5f);
            Metti(esito, OCase + 4, uffici, Pubblico, 4600f); Metti(esito, OCase + 5, orloUffici, PubblicoOrlo, 1700f, 0.55f);
            Metti(esito, OChiese, chiese, Chiesa, 7000f); Metti(esito, OChiese + 1, orloChiese, ChiesaOrlo, 2200f, 0.65f);

            Foglio pontili = new Foglio(), barche = new Foglio(), orloBarche = new Foglio();
            foreach (var p in dati.pontili) Linea(pontili, Punti(p.points, centro), p.width * 0.5f, false);
            for (int i = 0; i + 4 < dati.barche.Count; i += 5)
                Barca_(barche, orloBarche, centro + new Vector2(dati.barche[i + 1], dati.barche[i + 2]), dati.barche[i + 3], dati.barche[i + 4]);
            Metti(esito, OMoli, pontili, PontileOrlo, 5000f, 0.8f, 0.7f); Metti(esito, OMoli + 1, pontili, Pontile, 5000f, 0.8f);
            Metti(esito, OBarche, orloBarche, BarcaOrlo, 1300f, 0.6f); Metti(esito, OBarche + 1, barche, Barca, 1300f);

            Foglio alberi = new Foglio(), muri = new Foglio(), siepi = new Foglio();
            foreach (var o in dati.oggetti) if (o.kind == "albero") Tondo(alberi, centro + new Vector2(o.x, o.y), 2.2f);
            for (int i = 0; i + 3 < dati.piante.Count; i += 4) Tondo(alberi, centro + new Vector2(dati.piante[i + 1], dati.piante[i + 2]), dati.piante[i + 3] * 0.5f);
            foreach (var m in dati.muri) Linea(m.kind == "siepe" ? siepi : muri, Punti(m.points, centro), m.kind == "siepe" ? 0.45f : 0.15f, false);
            Metti(esito, OAlberi, muri, Muro, 800f, 0.5f); Metti(esito, OAlberi, siepi, Siepe, 800f, 0.8f); Metti(esito, OAlberi + 1, alberi, Albero, 1000f);
            return esito;
        }

        // ------------------------------------------------------------------ base aerea

        /// <summary>L'aeroporto militare: prato e pista si vedono anche da lontano, il resto avvicinandosi.</summary>
        public static List<Strato> Base(Vector2 centro, AeroportoDati d)
        {
            var esito = new List<Strato>();
            Foglio prato = new Foglio(), cemento = new Foglio(), vie = new Foglio(), pista = new Foglio(), strisce = new Foglio(), rete = new Foglio(), alberi = new Foglio();
            Poligono(prato, Punti(d.recinto, centro));
            foreach (var p in d.piazzali) Poligono(cemento, Punti(p.p, centro));
            foreach (var r in d.raccordi) Linea(cemento, Punti(r.p, centro), r.w * 0.5f);
            foreach (var v in d.strade) Linea(vie, Punti(v.p, centro), v.w * 0.5f);
            foreach (var r in d.reti) Linea(rete, Punti(r.p, centro), 0.2f, false);
            if (d.pista.a.Count > 1 && d.pista.b.Count > 1)
            {
                var asse = new List<Vector2> { centro + new Vector2(d.pista.a[0], d.pista.a[1]), centro + new Vector2(d.pista.b[0], d.pista.b[1]) };
                Linea(pista, asse, d.pista.largo * 0.5f, false);
                Trattini(strisce, asse, 45f, 45f, 0.8f);
            }
            Metti(esito, OAree, prato, BasePrato); Metti(esito, OMoli, cemento, Cemento, 12000f, 0.6f);
            Strada(esito, 0, OVie, vie, Via, ViaOrlo, 4600f, 0.6f, 0.8f);
            Metti(esito, OBinari, pista, Pista, 0f, 1.5f); Metti(esito, OBinari + 1, strisce, Via, 3500f, 0.5f);

            Foglio case_ = new Foglio(), orloCase = new Foglio(), capanni = new Foglio(), orloCapanni = new Foglio(), hangar = new Foglio(), orloHangar = new Foglio();
            foreach (var e in d.edifici)
            {
                bool casa = e.t == "casa";
                var p = Punti(e.p, centro);
                Poligono(casa ? case_ : capanni, p); Contorno(casa ? orloCase : orloCapanni, p, null);
            }
            foreach (var m in d.modelli)
            {
                if (m.a * m.b < 60f) continue;      // cartelli, jersey, camion
                float t = m.r * Mathf.Deg2Rad;
                Vector2 o = centro + new Vector2(m.x, m.y), u = new Vector2(Mathf.Cos(t), -Mathf.Sin(t)) * (m.a * 0.5f), v = new Vector2(Mathf.Sin(t), Mathf.Cos(t)) * (m.b * 0.5f);
                var p = new List<Vector2> { o - u - v, o + u - v, o + u + v, o - u + v };
                Poligono(hangar, p); Contorno(orloHangar, p, null);
            }
            Metti(esito, OCase, capanni, Capanno, 4600f); Metti(esito, OCase + 1, orloCapanni, CapannoOrlo, 1500f, 0.4f);
            Metti(esito, OCase + 2, case_, Casa, 7000f); Metti(esito, OCase + 3, orloCase, CasaOrlo, 1500f, 0.5f);
            Metti(esito, OCase + 4, hangar, Hangar, 7000f); Metti(esito, OCase + 5, orloHangar, HangarOrlo, 2200f, 0.55f);
            for (int i = 0; i + 1 < d.alberi.Count; i += 2) Tondo(alberi, centro + new Vector2(d.alberi[i], d.alberi[i + 1]), 2.6f);
            Metti(esito, OAlberi, rete, Rete, 9000f, 0.7f); Metti(esito, OAlberi + 1, alberi, Albero, 1300f);
            return esito;
        }

        /// <summary>La pista abbandonata di San Pancrazio (PistaGuerra.Sagome): cemento e basta.</summary>
        public static void PistaVecchia(List<Strato> esito, List<List<Vector2>> sagome)
        {
            var cemento = new Foglio();
            foreach (var s in sagome) Poligono(cemento, s);
            Metti(esito, OMoli, cemento, Cemento, 0f, 1f);
        }

        /// <summary>Una barca vista dall'alto: prua a punta.</summary>
        static void Barca_(Foglio f, Foglio orlo, Vector2 p, float verso, float scala)
        {
            float a = verso * Mathf.Deg2Rad;
            Vector2 su = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * scala, lato = new Vector2(su.y, -su.x);
            var giro = new List<Vector2> { p + su * 3.2f, p + su * 1.2f + lato * 1.1f, p - su * 2.8f + lato * 0.9f, p - su * 2.8f - lato * 0.9f, p + su * 1.2f - lato * 1.1f };
            Poligono(f, giro);
            giro.Add(giro[0]);
            Linea(orlo, giro, 0f);
        }

        // ------------------------------------------------------------------ campagna

        static readonly Dictionary<Colture.Uso, Color32> s_colture = new Dictionary<Colture.Uso, Color32>
        {
            { Colture.Uso.Uliveto, T(228, 229, 203) }, { Colture.Uso.Vigna, T(222, 227, 193) }, { Colture.Uso.Orto, T(224, 229, 197) }, { Colture.Uso.Fieno, T(230, 232, 201) },
            { Colture.Uso.Fiorito, T(237, 234, 203) }, { Colture.Uso.Arato, T(234, 225, 202) }, { Colture.Uso.Serre, T(239, 240, 236) }, { Colture.Uso.Solare, T(214, 218, 223) },
        };

        /// <summary>I campi di un quadrato di n x n contrade. Con <paramref name="piante"/> si disegnano invece gli ulivi e i filari.</summary>
        /// <param name="libero">vero dove c'è campagna: terraferma fuori dai paesi</param>
        public static List<Strato> Campagna(Campi campi, int cx0, int cz0, int n, bool piante, Func<Vector2, bool> libero)
        {
            var esito = new List<Strato>();
            var fogli = new Dictionary<Colture.Uso, Foglio>();
            Foglio confini = new Foglio(), ulivi = new Foglio(), filari = new Foglio();
            for (int cz = cz0; cz < cz0 + n; cz++)
                for (int cx = cx0; cx < cx0 + n; cx++)
                    campi.Sagome(cx, cz, (campo, giro) =>
                    {
                        if (!libero(campo.centro)) return;
                        foreach (var p in giro) if (!libero(p)) return;
                        var uso = Colture.UsoDi(campo);
                        if (!piante)
                        {
                            if (!fogli.TryGetValue(uso, out var f)) fogli[uso] = f = new Foglio();
                            Ventaglio(f, giro);
                            for (int i = 0; i < giro.Count; i++) Segmento(confini, giro[i], giro[(i + 1) % giro.Count], 0.3f);
                            return;
                        }
                        if (uso == Colture.Uso.Uliveto)
                        {
                            const float passo = 13f;
                            for (float a = -campo.mezzoU + passo * 0.5f; a < campo.mezzoU; a += passo)
                                for (float b = -campo.mezzoV + passo * 0.5f; b < campo.mezzoV; b += passo)
                                {
                                    Vector2 p = campo.Punto(a, b);
                                    if (PolygonUtil.Contains(giro, p)) Tondo(ulivi, p, 2.6f, 6);
                                }
                        }
                        else if (uso == Colture.Uso.Vigna || uso == Colture.Uso.Orto || uso == Colture.Uso.Serre || uso == Colture.Uso.Solare)
                            for (float b = -campo.mezzoV + 4f; b < campo.mezzoV - 2f; b += 7f)
                                if (Corda(giro, campo.Punto(0f, b), campo.u, 3f, out Vector2 da, out Vector2 fino)) Segmento(filari, da, fino, 0.9f);
                    });
            foreach (var kv in fogli) Metti(esito, OCampi, kv.Value, s_colture[kv.Key], 4600f);
            Metti(esito, OCampi + 1, confini, Confine, 3000f, 0.5f);
            Metti(esito, OCampi + 2, filari, Filare, 1100f, 0.4f); Metti(esito, OCampi + 2, ulivi, Ulivo, 1100f);
            return esito;
        }

        /// <summary>Il pezzo della retta per o lungo d che sta dentro un poligono convesso, accorciato dal margine.</summary>
        static bool Corda(List<Vector2> giro, Vector2 o, Vector2 d, float margine, out Vector2 da, out Vector2 fino)
        {
            float t0 = float.MaxValue, t1 = float.MinValue;
            for (int i = 0; i < giro.Count; i++)
            {
                Vector2 a = giro[i] - o, b = giro[(i + 1) % giro.Count] - o;
                float x = d.x * a.y - d.y * a.x, y = d.x * b.y - d.y * b.x;
                if (x > 0f == y > 0f) continue;
                float t = Vector2.Dot(Vector2.Lerp(a, b, x / (x - y)), d);
                t0 = Mathf.Min(t0, t); t1 = Mathf.Max(t1, t);
            }
            da = o + d * (t0 + margine); fino = o + d * (t1 - margine);
            return t1 - t0 > margine * 2f + 3f;
        }

        /// <summary>La strada da fare fino all'obiettivo, sopra a tutto.</summary>
        public static List<Strato> Percorso(IReadOnlyList<Vector2> punti, Color32 colore)
        {
            var esito = new List<Strato>();
            var f = new Foglio();
            Linea(f, new List<Vector2>(punti), 0f);
            Metti(esito, OPercorso, f, T(32, 10, 42), 0f, 3f, 1.7f);
            Metti(esito, OPercorso + 1, f, colore, 0f, 3f);
            return esito;
        }

        // ------------------------------------------------------------------ nomi delle vie

        /// <summary>Dove scrivere i nomi: nei tratti dritti, i più lunghi prima. Le vie con lo stesso nome spezzate agli incroci si riuniscono.</summary>
        /// <param name="storta">di quanti metri la via può scostarsi dalla scritta</param>
        /// <param name="ogni">un tratto dritto più lungo di così si divide, e il nome si ripete</param>
        public static List<Scritta> Nomi(IEnumerable<(string nome, List<Vector2> linea, int classe)> vie, float storta, float ogni)
        {
            var gruppi = new Dictionary<string, (int classe, List<List<Vector2>> linee)>();
            foreach (var (nome, linea, classe) in vie)
            {
                if (string.IsNullOrEmpty(nome) || linea.Count < 2) continue;
                if (!gruppi.TryGetValue(nome, out var g)) g = (classe, new List<List<Vector2>>());
                g.classe = Mathf.Min(g.classe, classe);
                g.linee.Add(new List<Vector2>(linea));
                gruppi[nome] = g;
            }
            var esito = new List<Scritta>();
            foreach (var kv in gruppi)
            {
                var linee = kv.Value.linee;
                for (int i = 0; i < linee.Count; i++)
                    for (int k = i + 1; k < linee.Count; k++)
                    {
                        if (!Attacca(linee[i], linee[k])) continue;
                        linee.RemoveAt(k);
                        k = i;                          // la linea è cresciuta: si ricomincia a cercare chi la continua
                    }
                foreach (var l in linee)
                    for (int i = 0; i < l.Count - 1;)
                    {
                        int j = i + 1;
                        while (j + 1 < l.Count && Dritta(l, i, j + 1, storta)) j++;
                        Vector2 d = l[j] - l[i];
                        float lunga = d.magnitude;
                        int pezzi = Mathf.Max(1, Mathf.RoundToInt(lunga / ogni));
                        float ang = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
                        if (ang > 90f) ang -= 180f; else if (ang <= -90f) ang += 180f;
                        for (int k = 0; k < pezzi && lunga > 18f; k++)
                            esito.Add(new Scritta { testo = kv.Key, classe = kv.Value.classe, angolo = ang, lunga = lunga / pezzi, p = Sulla(l, i, j, lunga * (k + 0.5f) / pezzi) });
                        i = j;
                    }
            }
            esito.Sort((x, y) => x.classe != y.classe ? x.classe.CompareTo(y.classe) : y.lunga.CompareTo(x.lunga));
            return esito;
        }

        static bool Attacca(List<Vector2> a, List<Vector2> b)
        {
            const float vicino = 0.5f;
            if ((a[a.Count - 1] - b[0]).sqrMagnitude < vicino) { }
            else if ((a[a.Count - 1] - b[b.Count - 1]).sqrMagnitude < vicino) b.Reverse();
            else if ((a[0] - b[b.Count - 1]).sqrMagnitude < vicino) { a.Reverse(); b.Reverse(); }
            else if ((a[0] - b[0]).sqrMagnitude < vicino) a.Reverse();
            else return false;
            for (int i = 1; i < b.Count; i++) a.Add(b[i]);
            return true;
        }

        static bool Dritta(List<Vector2> l, int i, int j, float storta)
        {
            Vector2 a = l[i], b = l[j];
            for (int k = i + 1; k < j; k++) if ((PolygonUtil.ClosestPointOnSegment(a, b, l[k]) - l[k]).sqrMagnitude > storta * storta) return false;
            return true;
        }

        /// <summary>Il punto della linea più vicino a quello a tanti metri lungo la corda fra i e j.</summary>
        static Vector2 Sulla(List<Vector2> l, int i, int j, float metri)
        {
            Vector2 q = Vector2.MoveTowards(l[i], l[j], metri), meglio = q;
            float min = float.MaxValue;
            for (int k = i; k < j; k++)
            {
                Vector2 c = PolygonUtil.ClosestPointOnSegment(l[k], l[k + 1], q);
                if ((c - q).sqrMagnitude < min) { min = (c - q).sqrMagnitude; meglio = c; }
            }
            return meglio;
        }

        // ------------------------------------------------------------------ ferri del mestiere

        public static List<Vector2> Punti(List<float> xy, Vector2 centro)
        {
            var l = new List<Vector2>(xy.Count / 2);
            for (int i = 0; i + 1 < xy.Count; i += 2) l.Add(centro + new Vector2(xy[i], xy[i + 1]));
            return l;
        }

        /// <summary>La stessa linea con meno punti: via quelli a meno di tanti metri dal precedente (gli estremi restano).</summary>
        static List<Vector2> Snello(List<Vector2> l, float passo)
        {
            var r = new List<Vector2> { l[0] };
            for (int i = 1; i < l.Count - 1; i++) if ((l[i] - r[r.Count - 1]).sqrMagnitude > passo * passo) r.Add(l[i]);
            if (l.Count > 1) r.Add(l[l.Count - 1]);
            return r;
        }

        static void Copia(Foglio f, MeshBuilder m)
        {
            int o = f.v.Count;
            foreach (var p in m.vertices) f.Punto(new Vector2(p.x, p.z), default, 0f);
            foreach (int i in m.triangles) f.t.Add(o + i);
        }

        static void Poligono(Foglio f, List<Vector2> giro)
        {
            if (giro.Count > 1 && (giro[0] - giro[giro.Count - 1]).sqrMagnitude < 1e-4f) giro.RemoveAt(giro.Count - 1);
            if (giro.Count < 3) return;
            int o = f.v.Count;
            foreach (var p in giro) f.Punto(p, default, 0f);
            foreach (int i in PolygonUtil.Triangulate(giro)) f.t.Add(o + i);
        }

        static void Ventaglio(Foglio f, List<Vector2> giro)
        {
            int o = f.v.Count;
            foreach (var p in giro) f.Punto(p, default, 0f);
            for (int i = 2; i < giro.Count; i++) f.Triangolo(o, o + i - 1, o + i);
        }

        static void Tondo(Foglio f, Vector2 p, float raggio, int lati = 8)
        {
            int o = f.v.Count;
            for (int i = 0; i < lati; i++)
            {
                float a = i * 2f * Mathf.PI / lati;
                f.Punto(p + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * raggio, default, 0f);
            }
            for (int i = 2; i < lati; i++) f.Triangolo(o, o + i - 1, o + i);
        }

        /// <summary>Il contorno di una casa, senza i muri in comune con quella accanto.</summary>
        static void Contorno(Foglio f, List<Vector2> giro, List<int> comuni)
        {
            for (int i = 0; i < giro.Count; i++)
                if (comuni == null || !comuni.Contains(i)) Segmento(f, giro[i], giro[(i + 1) % giro.Count], 0f);
        }

        static void Segmento(Foglio f, Vector2 a, Vector2 b, float mezza)
        {
            Vector2 d = b - a;
            float l = d.magnitude;
            if (l < 0.05f) return;
            d /= l;
            Vector2 n = new Vector2(-d.y, d.x);
            int i = f.Punto(a, n - d, mezza);          // un filo più lungo: agli angoli i segmenti si toccano
            f.Punto(a, -n - d, mezza); f.Punto(b, n + d, mezza); f.Punto(b, d - n, mezza);
            f.Triangolo(i, i + 1, i + 2); f.Triangolo(i + 1, i + 3, i + 2);
        }

        /// <summary>Una linea tratteggiata: pezzi lunghi 'pieno' ogni 'pieno + vuoto' metri.</summary>
        static void Trattini(Foglio f, List<Vector2> l, float pieno, float vuoto, float mezza)
        {
            float giro = pieno + vuoto, fatto = 0f;
            var pezzo = new List<Vector2>();
            for (int i = 1; i < l.Count; i++)
            {
                Vector2 a = l[i - 1], b = l[i];
                float lungo = (b - a).magnitude, t = 0f;
                while (t < lungo)
                {
                    float dove = Mathf.Repeat(fatto, giro), resta = dove < pieno ? pieno - dove : giro - dove, passo = Mathf.Min(resta, lungo - t);
                    if (dove < pieno)
                    {
                        if (pezzo.Count == 0) pezzo.Add(Vector2.Lerp(a, b, t / lungo));
                        pezzo.Add(Vector2.Lerp(a, b, (t + passo) / lungo));
                    }
                    if (passo == resta || dove >= pieno) { Linea(f, pezzo, mezza, false); pezzo.Clear(); }
                    t += Mathf.Max(passo, 0.01f); fatto += Mathf.Max(passo, 0.01f);
                }
            }
            Linea(f, pezzo, mezza, false);
        }

        /// <summary>Una striscia lungo la linea: gli angoli dolci si piegano, quelli stretti e gli estremi sono tondi.</summary>
        static void Linea(Foglio f, List<Vector2> l, float mezza, bool tonda = true)
        {
            int prima = -1;                 // il vertice a sinistra dell'ultimo punto (quello a destra è il successivo)
            Vector2 a = default, da = default;
            bool cominciata = false;
            for (int i = 0; i < l.Count; i++)
            {
                if (!cominciata) { a = l[i]; cominciata = true; continue; }
                Vector2 b = l[i], d = b - a;
                float lungo = d.magnitude;
                if (lungo < 0.02f) continue;
                d /= lungo;
                Vector2 n = new Vector2(-d.y, d.x);
                if (prima < 0)
                {
                    if (tonda) Punta(f, a, -d, mezza);
                    prima = f.Punto(a, n, mezza); f.Punto(a, -n, mezza);
                }
                else
                {
                    Vector2 m = new Vector2(-da.y, da.x) + n;
                    float q = m.sqrMagnitude * 0.25f;          // coseno al quadrato di mezzo angolo
                    if (q > 0.72f)
                    {
                        m *= 0.5f / q;                          // i due bordi si incontrano sulla bisettrice
                        f.n[prima] = new Vector3(m.x, m.y, mezza); f.n[prima + 1] = new Vector3(-m.x, -m.y, mezza);
                    }
                    else
                    {
                        Punta(f, a, da, mezza); Punta(f, a, -d, mezza);
                        prima = f.Punto(a, n, mezza); f.Punto(a, -n, mezza);
                    }
                }
                int dopo = f.Punto(b, n, mezza); f.Punto(b, -n, mezza);
                f.Triangolo(prima, prima + 1, dopo); f.Triangolo(prima + 1, dopo + 1, dopo);
                prima = dopo; a = b; da = d;
            }
            if (prima >= 0 && tonda) Punta(f, a, da, mezza);
        }

        /// <summary>Mezzo cerchio in fondo a una striscia, dalla parte di d.</summary>
        static void Punta(Foglio f, Vector2 p, Vector2 d, float mezza)
        {
            const int spicchi = 5;
            int o = f.v.Count;
            Vector2 lato = new Vector2(d.y, -d.x);
            for (int i = 0; i <= spicchi; i++)
            {
                float a = Mathf.PI * i / spicchi;
                f.Punto(p, lato * Mathf.Cos(a) + d * Mathf.Sin(a), mezza);
            }
            for (int i = 2; i <= spicchi; i++) f.Triangolo(o, o + i - 1, o + i);
        }

        static float[,] Classe(byte[,] classi, int quale)
        {
            int nz = classi.GetLength(0), nx = classi.GetLength(1);
            var v = new float[nz, nx];
            for (int r = 0; r < nz; r++) for (int c = 0; c < nx; c++) if (classi[r, c] == quale) v[r, c] = 1f;
            return Sfuma(v);
        }

        /// <summary>La media di ogni nodo con gli otto attorno.</summary>
        static float[,] Sfuma(float[,] v)
        {
            int nz = v.GetLength(0), nx = v.GetLength(1);
            float[,] h = new float[nz, nx], r = new float[nz, nx];
            for (int z = 0; z < nz; z++)
                for (int x = 0; x < nx; x++) h[z, x] = (v[z, x] * 2f + v[z, Mathf.Max(0, x - 1)] + v[z, Mathf.Min(nx - 1, x + 1)]) * 0.25f;
            for (int z = 0; z < nz; z++)
                for (int x = 0; x < nx; x++) r[z, x] = (h[z, x] * 2f + h[Mathf.Max(0, z - 1), x] + h[Mathf.Min(nz - 1, z + 1), x]) * 0.25f;
            return r;
        }

        /// <summary>Le zone di una griglia sopra una soglia, col bordo che passa liscio fra un nodo e l'altro.</summary>
        static void Macchie(Foglio f, float[,] v, Vector2 origine, float cella, float soglia)
        {
            int nz = v.GetLength(0), nx = v.GetLength(1);
            var giro = new List<Vector2>(8);
            Vector2 P(float x, float z) => origine + new Vector2(x, z) * cella;
            for (int z = 0; z < nz - 1; z++)
                for (int x = 0; x < nx - 1; x++)
                {
                    bool Piena(int c) => v[z, c] >= soglia && v[z, c + 1] >= soglia && v[z + 1, c] >= soglia && v[z + 1, c + 1] >= soglia;
                    if (Piena(x))
                    {
                        int da = x;
                        while (x + 1 < nx - 1 && Piena(x + 1)) x++;
                        giro.Clear(); giro.Add(P(da, z)); giro.Add(P(x + 1, z)); giro.Add(P(x + 1, z + 1)); giro.Add(P(da, z + 1));
                        Ventaglio(f, giro);
                        continue;
                    }
                    if (v[z, x] < soglia && v[z, x + 1] < soglia && v[z + 1, x] < soglia && v[z + 1, x + 1] < soglia) continue;
                    giro.Clear();
                    for (int k = 0; k < 4; k++)
                    {
                        int ax = x + (k == 1 || k == 2 ? 1 : 0), az = z + (k >= 2 ? 1 : 0), bx = x + (k == 0 || k == 1 ? 1 : 0), bz = z + (k == 1 || k == 2 ? 1 : 0);
                        float a = v[az, ax], b = v[bz, bx];
                        if (a >= soglia) giro.Add(P(ax, az));
                        if (a >= soglia != b >= soglia) giro.Add(Vector2.Lerp(P(ax, az), P(bx, bz), (soglia - a) / (b - a)));
                    }
                    if (giro.Count > 2) Ventaglio(f, giro);
                }
        }
    }
}
