using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// La versione da lontano di un veicolo: un pezzo solo e un materiale solo per tutti, al posto di una ventina di pezzi
    /// e quasi trenta materiali. Nei paesi ci sono una settantina di auto parcheggiate e a frenare il gioco è il
    /// processore che le disegna. Il cambio lo fa un LODGroup oltre <see cref="Distanza"/> metri.
    /// Le forme escono da Tools/veicoli_lontani.py (Resources/Salento/VeicoliLontani/&lt;numero&gt;.bytes), nel sistema delle
    /// ruote: centro delle quattro ruote, z avanti, y in alto. Se il file manca, l'auto resta intera a ogni distanza.
    /// </summary>
    public sealed class AutoLontana
    {
        /// <summary>Oltre questi metri si vede la versione leggera (a 720 righe un'auto lì è lunga una sessantina di punti).</summary>
        public const float Distanza = 40f;

        sealed class Forma
        {
            public Mesh mesh;
            public string[] materiali;   // livree e scritte dipinte: si usa il materiale dell'auto intera con quel nome
        }

        static readonly Dictionary<int, Forma> s_forme = new Dictionary<int, Forma>();   // null = il file non c'è
        static readonly int IdColor = Shader.PropertyToID("_Color"), IdStop = Shader.PropertyToID("_Stop");
        static Material s_mat;

        readonly MeshRenderer m_r;
        readonly MaterialPropertyBlock m_mpb = new MaterialPropertyBlock();

        AutoLontana(MeshRenderer r) { m_r = r; }

        /// <summary>
        /// Da chiamare a veicolo montato (stemmi compresi). "ruote" è il centro delle quattro ruote nello spazio dell'auto.
        /// Restituisce null se per questo modello non c'è la versione da lontano.
        /// </summary>
        public static AutoLontana Attacca(Transform car, Transform visual, int model, Vector3 ruote, Vector3 misure)
        {
            if (car == null || visual == null) return null;
            var forma = Prendi(model);
            if (forma == null) return null;

            var interi = car.GetComponentsInChildren<Renderer>(true);
            var mats = new Material[1 + forma.materiali.Length];
            mats[0] = Materiale();
            for (int i = 0; i < forma.materiali.Length; i++)
                if ((mats[i + 1] = Trova(interi, forma.materiali[i])) == null) return null;   // modello rifatto: meglio intero

            var go = new GameObject("Lontana");
            go.transform.SetPositionAndRotation(car.TransformPoint(ruote), car.rotation);
            go.transform.SetParent(visual, true);   // si piega in curva con la moto
            go.AddComponent<MeshFilter>().sharedMesh = forma.mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterials = mats;

            // il lampeggiante si disegna sempre intero: da lontano è la cosa che si vede di più
            var lontani = new List<Renderer> { mr };
            foreach (var r in interi)
                if (NelLampeggiante(r.transform, visual)) lontani.Add(r);

            var lg = car.gameObject.AddComponent<LODGroup>();
            lg.localReferencePoint = new Vector3(0f, misure.y * 0.5f, 0f);
            lg.size = Mathf.Max(misure.x, misure.y, misure.z);
            // Unity cambia livello per altezza sullo schermo: questa è quella dell'auto vista da Distanza (campo visivo 60 gradi)
            float soglia = Mathf.Clamp(lg.size * QualitySettings.lodBias / (Distanza * 1.1547f), 0.02f, 0.95f);
            lg.SetLODs(new[] { new LOD(soglia, interi), new LOD(0.0005f, lontani.ToArray()) });

            var a = new AutoLontana(mr);
            Color tinta = Looks.PaintOf(car);
            a.Vernicia(tinta);
            var mpb = new MaterialPropertyBlock();
            mpb.SetColor(IdColor, tinta);
            for (int i = 0; i < forma.materiali.Length; i++)      // il colore a caso del traffico (Looks.Vehicle) c'è già sull'auto intera
                if (forma.materiali[i].StartsWith("vernice")) mr.SetPropertyBlock(mpb, i + 1);
            return a;
        }

        /// <summary>Stesso colore della carrozzeria intera. Le livree dipinte le colora già Looks.Paint, dal nome del materiale.</summary>
        public void Vernicia(Color c)
        {
            m_mpb.SetColor(IdColor, c);
            Applica();
        }

        /// <summary>Luci di stop accese o spente.</summary>
        public void Stop(bool accese)
        {
            m_mpb.SetFloat(IdStop, accese ? 1f : 0f);
            Applica();
        }

        void Applica()
        {
            // un relitto è diventato tutto nero (Car.Wreck cambia i materiali): non va ricolorato
            if (m_r != null && m_r.sharedMaterial == s_mat) m_r.SetPropertyBlock(m_mpb, 0);
        }

        static Material Materiale()
        {
            if (s_mat == null)
                s_mat = new Material(Resources.Load<Shader>("Salento/VeicoloLontano")) { name = "auto_lontana", enableInstancing = true };
            return s_mat;
        }

        static Material Trova(Renderer[] pezzi, string nome)
        {
            foreach (var r in pezzi)
                foreach (var m in r.sharedMaterials)
                    if (m != null && m.name == nome) return m;
            return null;
        }

        static bool NelLampeggiante(Transform t, Transform fino)
        {
            for (; t != null && t != fino; t = t.parent)
                if (t.name == "Mod_Lampeggiante") return true;
            return false;
        }

        static Forma Prendi(int model)
        {
            if (s_forme.TryGetValue(model, out var f) && (f == null || f.mesh != null)) return f;
            var ta = Resources.Load<TextAsset>("Salento/VeicoliLontani/" + model);
            f = ta != null ? Leggi(ta.bytes, model) : null;
            if (ta != null) Resources.UnloadAsset(ta);
            s_forme[model] = f;
            return f;
        }

        /// <summary>Formato scritto da Tools/veicoli_lontani.py ("fai"): se cambia uno, cambia l'altro.</summary>
        static Forma Leggi(byte[] dati, int model)
        {
            using (var r = new System.IO.BinaryReader(new System.IO.MemoryStream(dati)))
            {
                if (r.ReadByte() != 'V' || r.ReadByte() != 'L' || r.ReadByte() != 'O' || r.ReadByte() != 'N' || r.ReadByte() != 1)
                {
                    Debug.LogWarning($"[Salento] VeicoliLontani/{model}: formato sconosciuto, rilancia Tools/veicoli_lontani.py");
                    return null;
                }
                r.ReadBytes(32);   // impronta del modello intero: la controlla Tools/validate_salento.py
                float scala = r.ReadSingle() / 32767f;
                int nv = r.ReadUInt16();
                var conta = new List<int> { (int)r.ReadUInt32() };   // indici del pezzo a tinte piatte, poi di ogni livrea
                var nomi = new string[r.ReadByte()];
                for (int i = 0; i < nomi.Length; i++)
                {
                    nomi[i] = System.Text.Encoding.UTF8.GetString(r.ReadBytes(r.ReadByte()));
                    conta.Add((int)r.ReadUInt32());
                }

                var v = new Vector3[nv];
                var n = new Vector3[nv];
                var c = new Color32[nv];
                for (int i = 0; i < nv; i++) v[i] = new Vector3(r.ReadInt16(), r.ReadInt16(), r.ReadInt16()) * scala;
                for (int i = 0; i < nv; i++) n[i] = new Vector3(r.ReadSByte(), r.ReadSByte(), r.ReadSByte()).normalized;
                for (int i = 0; i < nv; i++) c[i] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), r.ReadByte());

                var mesh = new Mesh { name = "Lontana_" + model };
                mesh.SetVertices(v);
                mesh.SetNormals(n);
                mesh.SetColors(c);
                if (nomi.Length > 0)
                {
                    var uv = new Vector2[nv];
                    for (int i = 0; i < nv; i++) uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                    mesh.SetUVs(0, uv);
                }
                mesh.subMeshCount = conta.Count;
                for (int k = 0; k < conta.Count; k++)
                {
                    var t = new ushort[conta[k]];
                    for (int i = 0; i < t.Length; i++) t[i] = r.ReadUInt16();
                    mesh.SetTriangles(t, k);
                }
                mesh.UploadMeshData(true);   // la copia in memoria del processore non serve più
                return new Forma { mesh = mesh, materiali = nomi };
            }
        }
    }
}
