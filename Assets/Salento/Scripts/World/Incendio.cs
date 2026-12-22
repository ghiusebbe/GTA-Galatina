using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Alberi che bruciano: fiamme al piede e sui rami, e una colonna di fumo che si vede da lontano (Core/Effetti). Lo accende un
    /// passo "incendio" di una missione. Spento, le fiamme calano in pochi secondi e il fumo in un minuto; poi si toglie da solo.
    /// </summary>
    public class Incendio : MonoBehaviour
    {
        const float DurataFiamme = 9f, DurataFumo = 60f;

        class Focolaio { public Vector3 p; public float forza, fase, piede, rami, fumo; }   // gli ultimi tre: contatori di Effetti

        readonly List<Focolaio> m_focolai = new List<Focolaio>();
        Vector3 m_cima;              // sopra il mezzo del campo: lì il fumo si raccoglie
        float m_spentoDa = -1f;      // negativo: brucia ancora

        /// <param name="fuochi">punto a terra (x, y, z) e forza da 0 a 1 (w)</param>
        public static Incendio Accendi(List<Vector4> fuochi)
        {
            var inc = new GameObject("Incendio").AddComponent<Incendio>();
            foreach (var f in fuochi)
            {
                inc.m_focolai.Add(new Focolaio { p = f, forza = Mathf.Clamp01(f.w), fase = f.x * 1.7f + f.z });
                inc.m_cima += (Vector3)f / fuochi.Count;
            }
            return inc;
        }

        /// <summary>Se l'oggetto è un incendio lo spegne (piano) e dice vero; altrimenti non fa niente.</summary>
        public static bool Spegni(GameObject go)
        {
            var inc = go.GetComponent<Incendio>();
            if (inc == null) return false;
            if (inc.m_spentoDa < 0f) inc.m_spentoDa = 0f;
            return true;
        }

        void Update()
        {
            float fiamme = 1f, fumo = 1f;
            if (m_spentoDa >= 0f)
            {
                m_spentoDa += Time.deltaTime;
                if (m_spentoDa > DurataFumo) { Destroy(gameObject); return; }
                fiamme = 1f - m_spentoDa / DurataFiamme;
                fumo = 1f - m_spentoDa / DurataFumo;
            }
            foreach (var f in m_focolai)
            {
                float vivo = f.forza * (0.8f + 0.2f * Mathf.Sin(Time.time * 1.3f + f.fase));   // a folate
                if (fiamme > 0.03f)
                {
                    Effetti.Fiamme(f.p + Vector3.up * 0.2f, Vector3.zero, vivo * fiamme, 1.1f, ref f.piede);
                    Effetti.Fiamme(f.p + Vector3.up * 1.5f, Vector3.zero, vivo * fiamme * 0.8f, 0.55f, ref f.rami);
                }
                Effetti.Colonna(f.p + Vector3.up * 1.8f, m_cima, f.forza * fumo, ref f.fumo);
            }
        }
    }
}
