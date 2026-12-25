using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Il mondo della Gym al posto del Salento: un piano di terra con le stanze di gym.json. Per il resto del gioco è una mappa con due paesi
    /// già caricati: "gym", che è tutta la mappa, e il paesino della stanza 8, che nasce come quelli veri. Traffico, NavMesh, HUD e attività li
    /// leggono come gli altri. Il rilievo non si carica e il suolo è a quota 0.
    /// </summary>
    public partial class SalentoWorld
    {
        const float LatoGym = 1500f;        // la terra attorno, in ogni direzione: oltre c'è solo foschia

        void BuildGym()
        {
            var tempo = System.Diagnostics.Stopwatch.StartNew();
            var gym = Gym.Leggi();
            Data = new SalentoWorldData { name = "Gym", origin = Data.origin, mapScale = 1f, startPoi = Gym.Id };
            Data.towns.Add(new TownData { id = Gym.Id, name = "Gym", lat = Data.origin.lat, lon = Data.origin.lon, radius = 480f, moderno = true });
            Projection = new GeoProjection(Data.origin.lat, Data.origin.lon, 1f);

            m_root = new GameObject("Gym").transform;
            m_root.SetParent(transform, false);
            foreach (var (x, z) in new[] { (-1f, -1f), (1f, -1f), (1f, 1f), (-1f, 1f) }) Coast2D.Add(new Vector2(x, z) * (LatoGym + 500f));
            m_townCenters[Gym.Id] = Vector3.zero;
            m_townExtent[Gym.Id] = 480f;
            PlayableBounds = new Bounds(Vector3.zero, new Vector3(2f * LatoGym - 100f, 4000f, 2f * LatoGym - 100f));

            var inizio = gym.stanze[0];
            Segna(Gym.Id, inizio.Arrivo, inizio.arrivo[2]);
            foreach (var e in gym.pezzi)
                if (!string.IsNullOrEmpty(e.g) && e.g.StartsWith("totem_") && e.f == "cilindro")      // il cerchio viola: lì davanti si apre il pannello
                    Segna("gym_" + e.g.Substring(6), Gym.V(e.p), e.p[2] > 46f ? 0f : 180f);

            var arena = Gym.Trova("arena").riquadro;
            Segna("gym_arena", new Vector3((arena[0] + arena[2]) * 0.5f, 0f, (arena[1] + arena[3]) * 0.5f), 90f);

            // quello che si calpesta si chiama "Terra": FindFreeSpot accetta solo quello come suolo
            var terra = new MeshBatcher(m_root, "Terra", true);
            var solidi = new MeshBatcher(m_root, "Stanze", true, 200f);
            var dettagli = new MeshBatcher(m_root, "Dettagli", false, 200f);
            StendiTerra(terra.Get(Gym.Materiale(Materials, "terra_rossa")), 8f);
            StradeGym(gym, terra);
            var ingombri = new Dictionary<string, MeshBuilder>();
            foreach (var e in gym.pezzi)
            {
                if (Gym.OggettoASe(e)) continue;
                bool suolo = Gym.Calpestabile(e), sottile = Gym.Sottile(e);
                Gym.Aggiungi((sottile ? dettagli : suolo ? terra : solidi).Get(Gym.Materiale(Materials, e.m)), e, Vector3.zero);
                if (suolo || sottile || e.p[1] > 1.8f || e.p[1] + e.d[1] < 0.35f) continue;
                if (!ingombri.TryGetValue(e.s, out var mb)) ingombri[e.s] = mb = new MeshBuilder();
                Gym.Aggiungi(mb, e, Vector3.zero);
            }
            terra.Flush(); solidi.Flush(); dettagli.Flush();
            foreach (var kv in ingombri) NavLuoghi.Add(kv.Value.ToMesh("NavMesh stanza " + kv.Key));
            Gym.CostruisciNelMondo(m_root, Materials);
            var arredi = OsmTownBuilder.Lib(Materials);
            foreach (var a in gym.arredi) arredi.AddInstanced(a.n, Gym.V(a.p), a.r, Vector3.one, 900f);

            m_loadedTowns[Gym.Id] = new TownChunk { root = m_root, solid = solidi, deco = dettagli };
            PaesinoGym();
            GeometryVersion++;
            MeshBatcher.BakePendingColliders();
            Physics.SyncTransforms();
            IsBuilt = true;
            Debug.Log($"[Gym] {gym.stanze.Count} stanze, {gym.pezzi.Count} pezzi, {gym.prove.Count} prove in {tempo.ElapsedMilliseconds} ms");
        }

        /// <summary>Il paesino passa dal costruttore dei paesi veri: case, marciapiedi, semaforo, cartelli e posti auto sono quelli del gioco.</summary>
        void PaesinoGym()
        {
            var ta = Resources.Load<TextAsset>("Salento/" + Gym.Paesino);
            if (ta == null) { Debug.LogError("[Gym] Manca Resources/Salento/gym_paesino.json (python3 Tools/genera_gym.py)"); return; }
            var osm = JsonUtility.FromJson<OsmTownData>(ta.text);
            osm.centerLat = Data.origin.lat;        // il posto lo dà la stanza, non le coordinate
            osm.centerLon = Data.origin.lon;
            var r = Gym.Trova("paesino").riquadro;
            var centro = new Vector3((r[0] + r[2]) * 0.5f, 0f, (r[1] + r[3]) * 0.5f);
            Data.towns.Add(new TownData { id = Gym.Paesino, name = "Paesino", lat = Data.origin.lat, lon = Data.origin.lon, radius = osm.radius, moderno = osm.moderno });
            m_osmTowns[Gym.Paesino] = osm;
            m_townCenters[Gym.Paesino] = centro;
            m_townExtent[Gym.Paesino] = osm.radius;
            LoadTownsAround(centro, 1f);
        }

        void Segna(string id, Vector3 p, float angolo)
        {
            m_poiPositions[id] = new Vector3(p.x, 0f, p.z);
            m_poiRotations[id] = Quaternion.Euler(0f, angolo, 0f);
        }

        /// <summary>Il piano di terra, a riquadri da 100 m: i triangoli enormi la fisica li sopporta male.</summary>
        static void StendiTerra(MeshBuilder mb, float metri)
        {
            const float passo = 100f;
            for (float x = -LatoGym; x < LatoGym; x += passo)
                for (float z = -LatoGym; z < LatoGym; z += passo)
                {
                    int i = mb.vertices.Count;
                    mb.AddQuad(new Vector3(x, 0f, z), new Vector3(x, 0f, z + passo), new Vector3(x + passo, 0f, z + passo), new Vector3(x + passo, 0f, z));
                    for (; i < mb.vertices.Count; i++) mb.uvs[i] = new Vector2(mb.vertices[i].x, mb.vertices[i].z) / metri;
                }
        }

        /// <summary>Le strade: asfalto da vedere e da toccare, e le linee che leggono traffico, navigatore e polvere delle ruote.</summary>
        void StradeGym(Gym.Dati gym, MeshBatcher terra)
        {
            var linee = Gym.Linee(gym.strade);
            for (int k = 0; k < linee.Count; k++)
            {
                var s = gym.strade[k];
                var linea = linee[k].ConvertAll(p => new Vector3(p.x, 0f, p.y));
                terra.Get(Gym.Materiale(Materials, s.tipo)).AddRibbon(linea, s.larghezza, 0.02f + k * 0.003f);     // una sopra l'altra: agli incroci non sfarfallano
                var strada = new RoadData { id = "gym_" + s.id, name = s.id, kind = "provinciale", width = s.larghezza };
                Roads2D.Add((strada, linee[k]));
                DrivablePieces.Add((strada, linea));
            }
        }

        List<Gym.Pezzo> m_strisceGym;

        /// <summary>Il fondo sotto le ruote nella Gym: terra e sabbia solo sulle loro strisce, e la terra fuori dalle stanze e dalle strade.</summary>
        Fondo FondoGym(Vector3 p)
        {
            var q = new Vector2(p.x, p.z);
            if (m_strisceGym == null) m_strisceGym = Gym.Leggi().pezzi.FindAll(e => e.m == "sterrato" || e.m == "sabbia");
            foreach (var e in m_strisceGym)
                if (Mathf.Abs(p.x - e.p[0]) < e.d[0] * 0.5f && Mathf.Abs(p.z - e.p[2]) < e.d[2] * 0.5f) return e.m == "sabbia" ? Fondo.Sabbia : Fondo.Terra;
            foreach (var s in Gym.Leggi().stanze) if (s.Dentro(p)) return Fondo.Duro;
            return DistanceToNearestRoad(q, out var strada) <= 0.3f && strada != null ? Fondo.Duro : Fondo.Terra;
        }
    }
}
