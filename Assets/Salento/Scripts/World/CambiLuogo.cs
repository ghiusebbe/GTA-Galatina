using System;
using System.Collections.Generic;
using System.Globalization;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Un luogo che cambia con la storia (campo "cambi" in world.json): un gruppo di arredi che c'è prima di una missione e uno
    /// che c'è dopo, come gli ulivi secchi di nonna Tetta che diventano ulivi bruciati col cartello del parco. Fa fede il
    /// salvataggio; il passo di missione "incendio" anticipa il cambio e accende i "fuochi" del luogo. Se la missione fallisce si
    /// torna indietro, ma solo quando il giocatore è lontano: davanti agli occhi non cambia niente.
    /// </summary>
    public class CambiLuogo : MonoBehaviour
    {
        /// <summary>Dice se una missione è compiuta: lo imposta chi tiene il salvataggio (MissionManager).</summary>
        public static Func<string, bool> Compiuta;

        const float Lontano = 300f;
        static readonly List<CambiLuogo> s_tutti = new List<CambiLuogo>();

        string m_poi, m_missione;
        Vector3 m_centro;
        GameObject m_prima, m_dopo;
        readonly List<Mesh> m_mesh = new List<Mesh>();
        readonly List<Vector4> m_fuochi = new List<Vector4>();   // punto a terra e forza
        bool m_mostraDopo, m_inCorso, m_controllato;
        float m_prossimo;

        /// <summary>Costruisce i due gruppi di ogni cambio del luogo (p in piano, come il resto del luogo).</summary>
        public static void Crea(PoiData poi, Vector3 p, Quaternion r, Transform parent, SalentoMaterials m)
        {
            if (poi.cambi == null) return;
            foreach (var c in poi.cambi)
            {
                var go = new GameObject("Cambio " + poi.id);
                go.transform.SetParent(parent, false);
                var k = go.AddComponent<CambiLuogo>();
                k.m_poi = poi.id;
                k.m_missione = c.missione;
                k.m_centro = Rilievo.A(p);
                k.m_prima = k.Gruppo("Prima", c.prima, p, r, m);
                k.m_dopo = k.Gruppo("Dopo", c.dopo, p, r, m);
                foreach (string voce in (c.fuochi ?? "").Split(';'))
                {
                    string[] n = voce.Split(',');
                    if (n.Length < 2 || !Numero(n[0], out float x) || !Numero(n[1], out float z)) continue;
                    if (n.Length < 3 || !Numero(n[2], out float forza)) forza = 1f;
                    Vector3 q = Rilievo.A(p + r * new Vector3(x, 0f, z));
                    k.m_fuochi.Add(new Vector4(q.x, q.y, q.z, forza));
                }
                k.Mostra(Compiuta != null && Compiuta(c.missione));
            }
        }

        static bool Numero(string s, out float v) => float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out v);

        GameObject Gruppo(string nome, string elenco, Vector3 p, Quaternion r, SalentoMaterials m)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(transform, false);
            var solid = new MeshBatcher(go.transform, "Cambio", true) { Subito = true, Leggibile = true };
            var deco = new MeshBatcher(go.transform, "Dettagli", false);
            LandmarkBuilder.Arredi(elenco, p, r, solid, deco, m, fondi: true);
            solid.Flush();
            deco.Flush();
            m_mesh.AddRange(solid.Meshes);
            m_mesh.AddRange(deco.Meshes);
            return go;
        }

        /// <summary>La missione dà fuoco al luogo: passa subito a com'è dopo e accende i fuochi. Null se il luogo non ne ha.
        /// Va chiamato mentre il giocatore è lontano (il passo sta all'inizio della missione).</summary>
        public static Incendio Incendia(string poi, string missione)
        {
            foreach (var k in s_tutti)
            {
                if (k.m_poi != poi || k.m_missione != missione || k.m_fuochi.Count == 0) continue;
                k.m_inCorso = true;
                k.Mostra(true);
                return Incendio.Accendi(k.m_fuochi);
            }
            return null;
        }

        /// <summary>Missione finita, bene o male: da qui decide di nuovo il salvataggio.</summary>
        public static void FineMissione()
        {
            foreach (var k in s_tutti) k.m_inCorso = false;
        }

        void Awake() => s_tutti.Add(this);

        void OnDestroy()
        {
            s_tutti.Remove(this);
            foreach (var mesh in m_mesh) SalentoWorld.SafeDestroy(mesh);   // con il GameObject non se ne vanno
        }

        void Update()
        {
            if (Compiuta == null || Time.time < m_prossimo) return;
            m_prossimo = Time.time + 1f;
            bool dopo = m_inCorso || Compiuta(m_missione);
            bool prima = !m_controllato;     // appena caricata la partita: si mette a posto dovunque sia il giocatore
            m_controllato = true;
            if (dopo == m_mostraDopo) return;
            var cam = Camera.main;
            if (!prima && cam != null && (cam.transform.position - m_centro).sqrMagnitude < Lontano * Lontano) return;
            Mostra(dopo);
        }

        void Mostra(bool dopo)
        {
            m_mostraDopo = dopo;
            m_prima.SetActive(!dopo);
            m_dopo.SetActive(dopo);
        }
    }
}
