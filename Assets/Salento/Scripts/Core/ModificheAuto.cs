using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// I pezzi dell'officina di Don Mimmo montati su un'auto: alettoni, motori a vista, strisce, passaruota, scarichi, neon, cerchi.
    /// Quali sono lo dice CatalogoOfficina. I modelli non li hanno: le forme sono fatte su misura per ognuno da Tools/modifiche_veicoli.py
    /// (Resources/Salento/VeicoliModifiche/&lt;numero&gt;.bytes; le ruote coi cerchi nuovi, uguali per tutti, in cerchi.bytes).
    /// I file si aprono solo quando qualcuno chiede un pezzo: il traffico non li carica mai. Si passa sempre da Car.SetVisualModule.
    /// </summary>
    public sealed class ModificheAuto
    {
        sealed class Dati
        {
            public Vector3[] ruote;        // raggio, faccia interna ed esterna rispetto al perno; raggio 0 = lì la ruota non c'è
            public Dictionary<string, Mesh> pezzi;
        }

        const float Passo = 0.0003f;       // le posizioni nel file sono interi, a passi di tre decimi di millimetro

        static readonly Dictionary<string, Dati> s_dati = new Dictionary<string, Dati>();   // null = il file non c'è
        static readonly int IdColor = Shader.PropertyToID("_Color"), IdStop = Shader.PropertyToID("_Stop");
        static Material s_mat, s_neon;

        readonly Car m_car;
        readonly Transform m_visual;
        readonly Vector3 m_centro;                     // centro delle quattro ruote nello spazio dell'auto
        readonly Transform[] m_ruote;
        readonly Quaternion[] m_ferme;                 // come sta girata ogni ruota da ferma e dritta, rispetto all'auto
        readonly CarParts m_sportelli;                 // null sui modelli senza parti mobili
        readonly Dictionary<string, List<MeshRenderer>> m_pezzi = new Dictionary<string, List<MeshRenderer>>();
        readonly HashSet<string> m_montati = new HashSet<string>();
        readonly List<Renderer> m_ruoteDiSerie = new List<Renderer>();
        readonly MaterialPropertyBlock m_mpb = new MaterialPropertyBlock();
        Color m_vernice, m_coloreCerchi;
        bool m_stop;

        internal ModificheAuto(Car car, Transform visual, Vector3 centroRuote, Transform[] ruote, Quaternion[] ferme, CarParts sportelli)
        {
            m_car = car;
            m_visual = visual;
            m_centro = centroRuote;
            m_ruote = ruote;
            m_ferme = ferme;
            m_sportelli = sportelli;
            m_vernice = Looks.PaintOf(car.transform);
            m_coloreCerchi = Looks.WheelPaintOf(car.transform);
        }

        /// <summary>Per questo modello il pezzo esiste.</summary>
        public static bool Ha(int model, string nome)
        {
            var v = CatalogoOfficina.Trova(nome);
            if (v == null || !v.Per(model) || CatalogoOfficina.Vietata(model)) return false;
            var d = Prendi(model.ToString());
            if (d == null) return false;
            if (v.ruota) return Prendi("cerchi") != null && Prendi("cerchi").pezzi.ContainsKey(nome);
            foreach (var forma in v.forme)
                if (!d.pezzi.ContainsKey(forma) && !d.pezzi.ContainsKey(forma + "@Porta0")) return false;
            return true;
        }

        public bool Montato(string nome) => m_montati.Contains(nome);
        public IEnumerable<string> Montati => m_montati;
        public bool HaCerchi => m_ruoteDiSerie.Count > 0 && !m_ruoteDiSerie[0].enabled;
        public Color ColoreCerchi => m_coloreCerchi;

        /// <summary>Monta o smonta un pezzo; montarlo smonta quello dello stesso gruppo. Falso se per questo modello non c'è.</summary>
        public bool Monta(string nome, bool su)
        {
            if (!Ha(m_car.Model, nome)) return false;
            if (su == m_montati.Contains(nome)) return true;
            var v = CatalogoOfficina.Trova(nome);
            if (su)
            {
                SmontaGruppo(v.gruppo);
                if (!m_pezzi.ContainsKey(nome)) Crea(v);
            }
            Mostra(v, su);
            return true;
        }

        public void SmontaGruppo(string gruppo)
        {
            if (string.IsNullOrEmpty(gruppo)) return;
            foreach (var nome in new List<string>(m_montati))
            {
                var v = CatalogoOfficina.Trova(nome);
                if (v.gruppo == gruppo) Mostra(v, false);
            }
        }

        /// <summary>L'auto è diventata un relitto: il neon si spegne, il resto lo annerisce Car.Wreck.</summary>
        public void Spegni() => SmontaGruppo(CatalogoOfficina.Neon);

        void Mostra(CatalogoOfficina.Pezzo v, bool su)
        {
            foreach (var r in m_pezzi[v.id]) if (r != null) r.gameObject.SetActive(su);
            if (su) { m_montati.Add(v.id); Colora(v); }
            else m_montati.Remove(v.id);
            if (v.ruota)
                foreach (var r in m_ruoteDiSerie) if (r != null) r.enabled = !su;
        }

        void Crea(CatalogoOfficina.Pezzo v)
        {
            var lista = new List<MeshRenderer>();
            m_pezzi[v.id] = lista;
            var d = Prendi(m_car.Model.ToString());
            if (v.ruota) { CreaRuote(v.id, d, lista); return; }
            foreach (var forma in v.forme)
            {
                if (d.pezzi.TryGetValue(forma, out var mesh)) lista.Add(Attacca(v, mesh, m_visual));
                for (int i = 0; i < 4; i++)
                {
                    // il tratto di adesivo che sta su uno sportello si apre con lui: si attacca mentre lo sportello è chiuso
                    string porta = "Porta" + i;
                    if (!d.pezzi.TryGetValue(forma + "@" + porta, out mesh) || m_sportelli == null || !m_sportelli.Sportello(porta, out var t, out var chiuso)) continue;
                    var adesso = t.localRotation;
                    t.localRotation = chiuso;
                    lista.Add(Attacca(v, mesh, t));
                    t.localRotation = adesso;
                }
            }
        }

        MeshRenderer Attacca(CatalogoOfficina.Pezzo v, Mesh mesh, Transform padre)
        {
            var t = m_car.transform;
            bool neon = v.gruppo == CatalogoOfficina.Neon;
            var r = Oggetto(v.id, mesh, neon ? MaterialeNeon() : Materiale(), t.TransformPoint(m_centro), t.rotation, Vector3.one, padre);
            if (neon || v.pellicola) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            if (v.pellicola) SoloDaVicino(r);    // la carrozzeria da lontano è semplificata: la pellicola ci passerebbe attraverso
            return r;
        }

        void CreaRuote(string nome, Dati d, List<MeshRenderer> lista)
        {
            var mesh = Prendi("cerchi").pezzi[nome];
            bool prima = m_ruoteDiSerie.Count == 0;
            for (int i = 0; i < 4; i++)
            {
                var ruota = m_ruote[i];
                if (ruota == null || d.ruote[i].x <= 0f) continue;
                if (prima) m_ruoteDiSerie.AddRange(ruota.GetComponentsInChildren<MeshRenderer>(true));
                // nel sistema dell'auto con la ruota dritta: x è verso destra, e a sinistra il cerchio guarda dall'altra parte
                var assi = ruota.rotation * Quaternion.Inverse(m_ferme[i]);
                bool sinistra = m_car.transform.InverseTransformPoint(ruota.position).x < 0f;
                float raggio = d.ruote[i].x, da = d.ruote[i].y, a = d.ruote[i].z;
                var r = Oggetto(nome, mesh, Materiale(), ruota.position + assi * new Vector3((da + a) * 0.5f, 0f, 0f),
                    assi * Quaternion.Euler(0f, sinistra ? 180f : 0f, 0f), new Vector3(a - da, raggio, raggio), ruota);
                lista.Add(r);
                SoloDaVicino(r);
            }
        }

        static MeshRenderer Oggetto(string nome, Mesh mesh, Material mat, Vector3 pos, Quaternion rot, Vector3 scala, Transform padre)
        {
            var go = new GameObject("Officina_" + nome);     // non "Mod_*": quelli sono i pezzi del modello, li gestisce VehicleCustomizer
            go.transform.SetPositionAndRotation(pos, rot);
            go.transform.localScale = scala;
            go.transform.SetParent(padre, true);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            return r;
        }

        /// <summary>Oltre i 40 m, dove si vede AutoLontana, questo pezzo non si disegna.</summary>
        void SoloDaVicino(Renderer r)
        {
            var lg = m_car.GetComponent<LODGroup>();
            if (lg == null) return;
            var lod = lg.GetLODs();
            if (lod.Length == 0) return;
            var tutti = new List<Renderer>(lod[0].renderers) { r };
            lod[0].renderers = tutti.ToArray();
            lg.SetLODs(lod);
        }

        // ------------------------------------------------------------------ colori

        public void Vernicia(Color c)
        {
            m_vernice = c;
            Ricolora();
        }

        public void VerniciaCerchi(Color c)
        {
            m_coloreCerchi = c;
            Ricolora();
        }

        /// <summary>Terza luce di stop, sugli alettoni del tetto.</summary>
        public void Stop(bool accesa)
        {
            if (m_stop == accesa) return;
            m_stop = accesa;
            foreach (var nome in m_montati)
            {
                var v = CatalogoOfficina.Trova(nome);
                if (v.gruppo == CatalogoOfficina.Alettone) Colora(v);
            }
        }

        void Ricolora()
        {
            foreach (var nome in m_montati) Colora(CatalogoOfficina.Trova(nome));
        }

        void Colora(CatalogoOfficina.Pezzo v)
        {
            m_mpb.Clear();
            m_mpb.SetColor(IdColor, v.HaTinta ? v.Tinta : v.ruota ? m_coloreCerchi : m_vernice);
            m_mpb.SetFloat(IdStop, m_stop ? 1f : 0f);
            foreach (var r in m_pezzi[v.id])
                if (r != null && (r.sharedMaterial == s_mat || r.sharedMaterial == s_neon)) r.SetPropertyBlock(m_mpb);   // un relitto resta nero
        }

        static Material Materiale()
        {
            if (s_mat == null)
                s_mat = new Material(Resources.Load<Shader>("Salento/VeicoloLontano")) { name = "auto_officina", enableInstancing = true };
            return s_mat;
        }

        static Material MaterialeNeon()
        {
            if (s_neon == null)
                s_neon = new Material(Resources.Load<Shader>("Salento/NeonAuto")) { name = "auto_neon" };
            return s_neon;
        }

        // ------------------------------------------------------------------ file

        static Dati Prendi(string nome)
        {
            if (s_dati.TryGetValue(nome, out var d) && (d == null || Vive(d))) return d;
            var ta = Resources.Load<TextAsset>("Salento/VeicoliModifiche/" + nome);
            d = ta != null ? Leggi(ta.bytes, nome) : null;
            if (ta != null) Resources.UnloadAsset(ta);
            s_dati[nome] = d;
            return d;
        }

        /// <summary>Uscendo da Play nell'editor le mesh spariscono, ma la tabella statica resta.</summary>
        static bool Vive(Dati d)
        {
            foreach (var m in d.pezzi.Values) return m != null;
            return true;
        }

        /// <summary>
        /// Formato scritto da Tools/modifiche_veicoli.py ("scrivi"): se cambia uno, cambia l'altro. Dopo l'impronta è compresso; di ogni pezzo
        /// ci sono le differenze fra un vertice e il successivo, una colonna alla volta e i byte bassi prima degli alti.
        /// </summary>
        static Dati Leggi(byte[] dati, string file)
        {
            if (dati.Length < 37 || dati[0] != 'V' || dati[1] != 'M' || dati[2] != 'O' || dati[3] != 'D' || dati[4] != 2)
            {
                Debug.LogWarning($"[Salento] VeicoliModifiche/{file}: formato sconosciuto, rilancia Tools/modifiche_veicoli.py");
                return null;
            }
            // dal 5 al 36 c'è l'impronta del modello su cui sono stati misurati: la controlla Tools/validate_salento.py
            byte[] b;
            using (var chiuso = new DeflateStream(new MemoryStream(dati, 37, dati.Length - 37), CompressionMode.Decompress))
            using (var aperto = new MemoryStream())
            {
                chiuso.CopyTo(aperto);
                b = aperto.ToArray();
            }
            using (var r = new BinaryReader(new MemoryStream(b)))
            {
                var d = new Dati { ruote = new Vector3[4], pezzi = new Dictionary<string, Mesh>() };
                for (int i = 0; i < 4; i++) d.ruote[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                int quanti = r.ReadByte();
                for (int k = 0; k < quanti; k++)
                {
                    string nome = System.Text.Encoding.UTF8.GetString(r.ReadBytes(r.ReadByte()));
                    int nv = r.ReadUInt16(), ni = (int)r.ReadUInt32();
                    var x = Colonna(r, nv);
                    var y = Colonna(r, nv);
                    var z = Colonna(r, nv);
                    byte[] nx = Corta(r, nv), ny = Corta(r, nv), nz = Corta(r, nv);
                    byte[] cr = Corta(r, nv), cg = Corta(r, nv), cb = Corta(r, nv), ca = Corta(r, nv);
                    var v = new Vector3[nv];
                    var n = new Vector3[nv];
                    var c = new Color32[nv];
                    for (int i = 0; i < nv; i++)
                    {
                        v[i] = new Vector3((short)x[i], (short)y[i], (short)z[i]) * Passo;
                        n[i] = new Vector3((sbyte)nx[i], (sbyte)ny[i], (sbyte)nz[i]).normalized;
                        c[i] = new Color32(cr[i], cg[i], cb[i], ca[i]);
                    }
                    var mesh = new Mesh { name = nome + "_" + file };
                    mesh.SetVertices(v);
                    mesh.SetNormals(n);
                    mesh.SetColors(c);
                    mesh.SetTriangles(Colonna(r, ni), 0);
                    mesh.UploadMeshData(true);
                    d.pezzi[nome] = mesh;
                }
                return d;
            }
        }

        static ushort[] Colonna(BinaryReader r, int n)
        {
            var b = r.ReadBytes(n * 2);
            var v = new ushort[n];
            int s = 0;
            for (int i = 0; i < n; i++)
            {
                s = (s + (b[i] | b[n + i] << 8)) & 0xFFFF;
                v[i] = (ushort)s;
            }
            return v;
        }

        static byte[] Corta(BinaryReader r, int n)
        {
            var b = r.ReadBytes(n);
            int s = 0;
            for (int i = 0; i < n; i++)
            {
                s = (s + b[i]) & 0xFF;
                b[i] = (byte)s;
            }
            return b;
        }
    }
}
