using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Salento.World;
using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.Missions
{
    /// <summary>
    /// Disegna la mappa grande con la geometria di World/Carta.cs in una RenderTexture grande come lo schermo. I pezzi (la
    /// regione, i paesi, i quadrati di campagna) si preparano in un altro thread quando entrano nella vista, e quelli
    /// lontani si buttano. L'immagine si rifà solo se la vista è cambiata o è arrivato un pezzo nuovo.
    /// </summary>
    public class CartaDisegno
    {
        const int Insieme = 2;                          // pezzi preparati nello stesso momento
        const int Tenuti = 90, PaesiTenuti = 6;         // pezzi in memoria: oltre, via quelli fuori vista
        const float VistaPaese = 7000f, VistaCampi = 4600f, VistaPiante = 1100f;   // metri in altezza sotto cui servono (vedi Carta)

        class Pezzo
        {
            public Rect zona;
            public Func<(List<Carta.Strato> strati, List<Carta.Scritta> nomi)> prepara;
            public Task<(List<Carta.Strato> strati, List<Carta.Scritta> nomi)> lavoro;
            public List<(Carta.Strato strato, Mesh mesh)> fogli;     // nullo finché non è pronto
            public List<Carta.Scritta> nomi;
        }

        readonly SalentoWorld m_world;
        readonly Material m_mat;
        readonly Pezzo m_regione, m_base, m_strada = new Pezzo();
        readonly List<Pezzo> m_paesi = new List<Pezzo>();
        readonly Dictionary<(int x, int z, bool piante), Pezzo> m_campagna = new Dictionary<(int x, int z, bool piante), Pezzo>();
        readonly List<Pezzo> m_visti = new List<Pezzo>(), m_lavori = new List<Pezzo>();
        readonly List<(Carta.Strato strato, Mesh mesh)> m_ordine = new List<(Carta.Strato strato, Mesh mesh)>();
        static readonly Comparison<(Carta.Strato strato, Mesh mesh)> s_sotto = (a, b) => a.strato.ordine.CompareTo(b.strato.ordine);
        static readonly int s_vista = Shader.PropertyToID("_CartaVista"), s_riga = Shader.PropertyToID("_CartaRiga"), s_colore = Shader.PropertyToID("_CartaColore");
        readonly CommandBuffer m_cmd = new CommandBuffer { name = "Mappa grande" };
        RenderTexture m_rt;
        Vector2 m_centro;
        float m_vista;
        int m_versioneStrada = -1;
        bool m_daRifare;

        /// <summary>L'immagine della vista chiesta per ultima; nulla finché la regione non è pronta (o se lo shader manca).</summary>
        public Texture Immagine => m_rt != null && m_regione.fogli != null ? m_rt : null;

        public CartaDisegno(SalentoWorld world)
        {
            m_world = world;
            var shader = Resources.Load<Shader>("Salento/Carta");
            if (shader == null || !shader.isSupported) { Debug.LogWarning("[Salento] shader Salento/Carta mancante: la mappa grande resta a riquadri"); return; }
            m_mat = new Material(shader) { hideFlags = HideFlags.DontSave };

            _ = Suolo.Caricato;     // Resources si legge solo dal thread principale
            var paesi = new List<(Vector2 centro, OsmTownData dati)>();
            foreach (var t in world.Data.towns)
            {
                if (!world.TryGetOsmTown(t.id, out var dati)) continue;
                Vector3 c = world.GetTownCenter(t.id);
                Vector2 centro = new Vector2(c.x, c.z) + world.Projection.RealMetersBetween(t.lat, t.lon, dati.centerLat, dati.centerLon);
                paesi.Add((centro, dati));
                m_paesi.Add(new Pezzo { zona = Attorno(centro, dati), prepara = () => (Carta.Paese(centro, dati), NomiPaese(centro, dati)) });
            }
            m_regione = new Pezzo { prepara = () => (Carta.Regione(world.Coast2D, paesi, world.Maschere, world.Roads2D, Suolo.Classe), NomiStrade(world)) };
            var pianta = Aeroporto.Dati;
            var vecchia = PistaGuerra.Sagome();
            if (pianta != null)
            {
                var centro = new Vector2(Aeroporto.Centro.x, Aeroporto.Centro.z);
                m_base = new Pezzo
                {
                    prepara = () =>
                    {
                        var strati = Carta.Base(centro, pianta);
                        Carta.PistaVecchia(strati, vecchia);
                        return (strati, null);
                    }
                };
            }
        }

        static Rect Attorno(Vector2 centro, OsmTownData d)
        {
            Vector2 min = centro - Vector2.one * d.radius, max = centro + Vector2.one * d.radius;
            for (int i = 0; i + 2 < d.lobi.Count; i += 3)
            {
                Vector2 c = centro + new Vector2(d.lobi[i], d.lobi[i + 1]), r = Vector2.one * d.lobi[i + 2];
                min = Vector2.Min(min, c - r); max = Vector2.Max(max, c + r);
            }
            const float margine = 150f;     // vie e case sporgono un po' dal cerchio
            return Rect.MinMaxRect(min.x - margine, min.y - margine, max.x + margine, max.y + margine);
        }

        static List<Carta.Scritta> NomiPaese(Vector2 centro, OsmTownData d)
        {
            var vie = new List<(string nome, List<Vector2> linea, int classe)>();
            foreach (var w in d.ways)
                if (w.kind != "rail") vie.Add((w.name, Carta.Punti(w.points, centro), Carta.Principale(w.kind) ? 1 : w.kind == "footway" || w.kind == "service" || w.kind == "track" ? 3 : 2));
            return Carta.Nomi(vie, 2.5f, 260f);
        }

        /// <summary>I nomi delle strade fra i paesi. Le statali no: hanno la targhetta blu col numero.</summary>
        static List<Carta.Scritta> NomiStrade(SalentoWorld world)
        {
            var vie = new List<(string nome, List<Vector2> linea, int classe)>();
            foreach (var (road, line) in world.Roads2D)
                if (road.kind != "ferrovia" && road.kind != "superstrada" && road.kind != "statale" && road.kind != "rampa" && !road.name.StartsWith("SS"))
                    vie.Add((road.name, line, 0));
            return Carta.Nomi(vie, 12f, 1200f);
        }

        /// <summary>Prepara quello che serve per la vista e, se qualcosa è cambiato, rifà l'immagine.</summary>
        /// <param name="vista">metri mostrati in altezza</param>
        public void Aggiorna(Vector2 centro, float vista, int larga, int alta, IReadOnlyList<Vector2> strada, int versioneStrada)
        {
            if (m_mat == null || larga < 8 || alta < 8) return;
            if (centro != m_centro || vista != m_vista) { m_centro = centro; m_vista = vista; m_daRifare = true; }
            if (versioneStrada != m_versioneStrada)
            {
                m_versioneStrada = versioneStrada;
                Butta(m_strada);
                m_daRifare = true;   // anche quando la linea sparisce: l'immagine vecchia la contiene ancora
                if (strada.Count > 1) Carica(m_strada, Carta.Percorso(strada, LineaPercorso.Viola));
            }

            // i lavori finiti diventano mesh: pochi per fotogramma, così il gioco non fa scatti
            for (int i = 0, fatti = 0; i < m_lavori.Count && fatti < 2; i++)
            {
                var p = m_lavori[i];
                if (!p.lavoro.IsCompleted) continue;
                m_lavori.RemoveAt(i--);
                fatti++;
                if (p.lavoro.IsFaulted) { Debug.LogException(p.lavoro.Exception); p.fogli = new List<(Carta.Strato strato, Mesh mesh)>(); }
                else { p.nomi = p.lavoro.Result.nomi; Carica(p, p.lavoro.Result.strati); }
                p.lavoro = null;
            }

            m_visti.Clear();
            Serve(m_regione);
            if (m_base != null) Serve(m_base);
            float mezzaH = vista * 0.5f, mezzaW = mezzaH * larga / alta;
            var vede = Rect.MinMaxRect(centro.x - mezzaW, centro.y - mezzaH, centro.x + mezzaW, centro.y + mezzaH);
            if (vista < VistaPaese) foreach (var p in m_paesi) if (p.zona.Overlaps(vede)) Serve(p);
            if (vista < VistaCampi) Campagna(vede, 4, false);
            if (vista < VistaPiante) Campagna(vede, 2, true);
            Serve(m_strada);
            Sfoltisci(Tenuti, PaesiTenuti);

            if (m_regione.fogli == null) return;
            if (m_rt == null || m_rt.width != larga || m_rt.height != alta)
            {
                ButtaImmagine();
                m_rt = new RenderTexture(larga, alta, 0, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "Mappa grande", hideFlags = HideFlags.DontSave };
            }
            if (m_daRifare || !m_rt.IsCreated()) Dipingi(larga, alta);
        }

        void Serve(Pezzo p)
        {
            m_visti.Add(p);
            if (p.fogli != null || p.lavoro != null || p.prepara == null || m_lavori.Count >= Insieme) return;
            p.lavoro = Task.Run(p.prepara);
            m_lavori.Add(p);
        }

        /// <summary>I quadrati di n x n contrade che toccano la vista.</summary>
        void Campagna(Rect vede, int n, bool piante)
        {
            var campi = m_world.Campi;
            if (campi == null) return;
            float lato = Campi.Lato * n, bordo = Campi.Lato * 0.6f;     // le contrade sporgono dal loro quadrato
            int x0 = Mathf.FloorToInt((vede.xMin - bordo) / lato), x1 = Mathf.FloorToInt((vede.xMax + bordo) / lato);
            int z0 = Mathf.FloorToInt((vede.yMin - bordo) / lato), z1 = Mathf.FloorToInt((vede.yMax + bordo) / lato);
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    if (!m_campagna.TryGetValue((x, z, piante), out var p))
                    {
                        int cx = x * n, cz = z * n;
                        p = new Pezzo { prepara = () => (Carta.Campagna(campi, cx, cz, n, piante, Libero), null) };
                        m_campagna[(x, z, piante)] = p;
                    }
                    Serve(p);
                }
        }

        bool Libero(Vector2 p) => m_world.IsOnLand(new Vector3(p.x, 0f, p.y)) && !m_world.IsInsideAnyTown(p) && !Aeroporto.Dentro(new Vector3(p.x, 0f, p.y));

        void Carica(Pezzo p, List<Carta.Strato> strati)
        {
            p.fogli = new List<(Carta.Strato strato, Mesh mesh)>(strati.Count);
            Carta.Foglio prima = null;
            Mesh mesh = null;
            foreach (var s in strati)
            {
                if (s.foglio != prima)      // il bordo e la strada usano lo stesso foglio, uno dopo l'altro
                {
                    prima = s.foglio;
                    mesh = new Mesh { name = "Carta", hideFlags = HideFlags.DontSave, indexFormat = prima.v.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                    mesh.SetVertices(prima.v);
                    mesh.SetUVs(0, prima.n);
                    mesh.SetTriangles(prima.t, 0);
                    mesh.UploadMeshData(true);
                }
                p.fogli.Add((s, mesh));
            }
            foreach (var s in strati) s.foglio = null;      // ormai è sulla scheda video
            m_daRifare = true;
        }

        void Dipingi(int larga, int alta)
        {
            m_daRifare = false;
            m_ordine.Clear();
            foreach (var p in m_visti) if (p.fogli != null) m_ordine.AddRange(p.fogli);
            m_ordine.Sort(s_sotto);

            float pixel = m_vista / alta * (alta / 1080f);      // metri di un pixel, come su uno schermo alto 1080
            m_cmd.Clear();
            m_cmd.SetRenderTarget(m_rt);
            m_cmd.ClearRenderTarget(false, true, Carta.Mare);
            m_cmd.SetGlobalVector(s_vista, new Vector4(m_centro.x, m_centro.y, 2f * alta / (m_vista * larga), 2f / m_vista));
            foreach (var (s, mesh) in m_ordine)
            {
                // compare e sparisce sfumando
                float alfa = 1f;
                if (s.vista > 0f) alfa = Mathf.Min(alfa, (s.vista - m_vista) / (s.vista * 0.12f));
                if (s.da > 0f) alfa = Mathf.Min(alfa, (m_vista - s.da) / (s.da * 0.12f));
                if (alfa <= 0f) continue;
                Color c = s.colore;
                m_cmd.SetGlobalVector(s_colore, new Vector4(c.r, c.g, c.b, alfa));
                m_cmd.SetGlobalVector(s_riga, new Vector4(s.minimo * pixel, s.orlo * pixel, 0f, 0f));
                m_cmd.DrawMesh(mesh, Matrix4x4.identity, m_mat, 0, 0);
            }
            var prima = RenderTexture.active;
            Graphics.ExecuteCommandBuffer(m_cmd);
            RenderTexture.active = prima;
        }

        /// <summary>I nomi delle vie dei pezzi in vista, dal più importante: prima le strade fra i paesi.</summary>
        public void Nomi(List<List<Carta.Scritta>> liste)
        {
            liste.Clear();
            foreach (var p in m_visti) if (p.nomi != null) liste.Add(p.nomi);
        }

        // ------------------------------------------------------------------ memoria

        /// <summary>La mappa si chiude: resta solo la regione (pochi MB), il resto si rifà in un attimo.</summary>
        public void Chiudi()
        {
            ButtaImmagine();
            m_visti.Clear();
            Sfoltisci(0, 0);
        }

        public void ButtaTutto()
        {
            Chiudi();
            Butta(m_regione); Butta(m_base); Butta(m_strada);
            m_cmd.Release();
            if (m_mat != null) UnityEngine.Object.Destroy(m_mat);
        }

        /// <summary>Se i pezzi in memoria sono più di così, via quelli fuori vista.</summary>
        void Sfoltisci(int campagna, int paesi)
        {
            int pronti = 0;
            foreach (var p in m_paesi) if (p.fogli != null) pronti++;
            if (pronti > paesi) foreach (var p in m_paesi) if (!m_visti.Contains(p)) Butta(p);
            if (m_campagna.Count <= campagna) return;
            m_via.Clear();
            foreach (var kv in m_campagna) if (kv.Value.lavoro == null && !m_visti.Contains(kv.Value)) m_via.Add(kv.Key);
            foreach (var k in m_via) { Butta(m_campagna[k]); m_campagna.Remove(k); }
        }
        readonly List<(int x, int z, bool piante)> m_via = new List<(int x, int z, bool piante)>();

        static void Butta(Pezzo p)
        {
            if (p?.fogli == null) return;
            Mesh prima = null;
            foreach (var (_, mesh) in p.fogli)
            {
                if (mesh != prima) UnityEngine.Object.Destroy(mesh);
                prima = mesh;
            }
            p.fogli = null; p.nomi = null;
        }

        void ButtaImmagine()
        {
            if (m_rt == null) return;
            m_rt.Release();
            UnityEngine.Object.Destroy(m_rt);
            m_rt = null;
            m_daRifare = true;
        }
    }
}
