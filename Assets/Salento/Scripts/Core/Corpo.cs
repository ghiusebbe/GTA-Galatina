using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>Una corporatura di personaggi.json: per ogni forma del corpo quanto se ne mette [da, a], su 100. Fra i due numeri si pesca, così due panciuti non sono uguali.</summary>
    [Serializable]
    public class Corporatura
    {
        public string id, nome;
        public float[] pancia, grosso, magro, muscoli;
        /// <summary>Come cammina un uomo fatto così, se dal suo archetipo gli è toccata la camminata di tutti.</summary>
        public List<AndaturaPeso> andature = new List<AndaturaPeso>();
    }

    /// <summary>
    /// Il corpo di una persona: mette le forme "Corpo_*" del suo modello (Tools/corporature.py: la differenza fra due corpi di MakeHuman, portata sui
    /// vestiti) e, a chi è largo, scosta un po' le braccia dai fianchi: le animazioni sono fatte su un corpo medio e le mani ci finirebbero dentro.
    /// Se il modello non ha le forme non succede niente.
    /// </summary>
    [DefaultExecutionOrder(-20)]      // prima del telefonino e delle carte, che mettono le mani dove servono
    public class Corpo : MonoBehaviour
    {
        const string Inizio = "Corpo_";
        static readonly string[] s_forme = { "Pancia", "Grosso", "Magro", "Muscoli" };
        const float ApreGrosso = 6f, AprePancia = 3f;      // gradi, a forma piena: misurati su tutte le andature
        const float Vicina = 0.10f, Libera = 0.17f;        // metri dal centro del bacino al polso: dietro la schiena o giunte davanti, le mani restano dove sono

        readonly float[] m_pesi = new float[4], m_primi = new float[4];
        readonly Transform[] m_ossa = new Transform[6];    // braccio, avambraccio, mano: destra e sinistra
        readonly Quaternion[] m_letto = new Quaternion[2], m_scritto = new Quaternion[2];
        SkinnedMeshRenderer m_smr;
        Transform m_bacino;
        Ped m_ped;
        float m_apre, m_quanto;

        /// <summary>È una forma del corpo (e non del viso)?</summary>
        public static bool Forma(string nome) => nome.IndexOf(Inizio, StringComparison.Ordinal) >= 0;

        /// <summary>Dà ad "aspetto" quella corporatura; caso sono quattro numeri da 0 a 1, uno per forma. suo = è il suo corpo vero, quello a cui <see cref="Torna"/>.</summary>
        public static void Metti(Transform aspetto, Corporatura c, Vector4 caso, bool suo = true)
        {
            if (aspetto == null || c == null) return;
            var corpo = Di(aspetto);
            if (corpo == null) return;
            corpo.m_pesi[0] = Fra(c.pancia, caso.x);
            corpo.m_pesi[1] = Fra(c.grosso, caso.y);
            corpo.m_pesi[2] = Fra(c.magro, caso.z);
            corpo.m_pesi[3] = Fra(c.muscoli, caso.w);
            if (suo) corpo.m_pesi.CopyTo(corpo.m_primi, 0);
            corpo.Applica();
        }

        /// <summary>Di nuovo il corpo con cui è comparso (lo usa la Gym).</summary>
        public static void Torna(Transform aspetto)
        {
            var corpo = aspetto != null ? aspetto.GetComponent<Corpo>() : null;
            if (corpo == null) return;
            corpo.m_primi.CopyTo(corpo.m_pesi, 0);
            corpo.Applica();
        }

        static float Fra(float[] v, float caso) => v == null || v.Length == 0 ? 0f : Mathf.Lerp(v[0], v[v.Length - 1], caso);

        static Corpo Di(Transform aspetto)
        {
            var corpo = aspetto.GetComponent<Corpo>();
            if (corpo != null) return corpo;
            foreach (var r in aspetto.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (r.sharedMesh == null || Indice(r.sharedMesh, 0) < 0) continue;
                corpo = aspetto.gameObject.AddComponent<Corpo>();
                corpo.m_smr = r;
                return corpo;
            }
            return null;
        }

        static int Indice(Mesh m, int forma)
        {
            for (int i = m.blendShapeCount - 1; i >= 0; i--)      // sono le ultime: prima vengono quelle del viso
                if (m.GetBlendShapeName(i).EndsWith(Inizio + s_forme[forma], StringComparison.Ordinal)) return i;
            return -1;
        }

        void Applica()
        {
            for (int f = 0; f < s_forme.Length; f++)
            {
                int i = Indice(m_smr.sharedMesh, f);
                if (i >= 0) m_smr.SetBlendShapeWeight(i, m_pesi[f]);
            }
            m_apre = (ApreGrosso * m_pesi[1] + AprePancia * m_pesi[0]) / 100f;
            enabled = m_apre > 0.5f;
        }

        /// <summary>Se si spegne (corpo cambiato nella Gym) il braccio resta all'animazione, che lo riscrive al fotogramma dopo.</summary>
        void OnDisable() => m_quanto = 0f;

        bool Ossa()
        {
            if (m_bacino != null) return true;
            foreach (var t in GetComponentsInChildren<Transform>())
                switch (t.name)
                {
                    case "DEF-hips": m_bacino = t; break;
                    case "DEF-upper_arm.R": m_ossa[0] = t; break;
                    case "DEF-forearm.R": m_ossa[1] = t; break;
                    case "DEF-hand.R": m_ossa[2] = t; break;
                    case "DEF-upper_arm.L": m_ossa[3] = t; break;
                    case "DEF-forearm.L": m_ossa[4] = t; break;
                    case "DEF-hand.L": m_ossa[5] = t; break;
                }
            m_ped = GetComponentInParent<Ped>();
            if (m_bacino != null && Array.IndexOf(m_ossa, null) < 0) return true;
            m_bacino = null;
            enabled = false;                                      // altro scheletro
            return false;
        }

        void LateUpdate()
        {
            if (!Ossa()) return;
            bool libere = m_ped == null || !(m_ped.IsInCraft || m_ped.IsSwimming || m_ped.IsDead || m_ped.ATerra || m_ped.Armato);
            for (int k = 0; k < 2; k++)
            {
                // fuori vista o in pausa l'animazione non riscrive le ossa: si riparte da com'erano, se no il braccio si alzerebbe ogni volta di più
                var braccio = m_ossa[k * 3];
                if (m_quanto > 0f && braccio.localRotation.Equals(m_scritto[k])) braccio.localRotation = m_letto[k];
                else m_letto[k] = braccio.localRotation;
            }
            m_quanto = Mathf.MoveTowards(m_quanto, libere ? 1f : 0f, Time.deltaTime * 3f);
            if (m_quanto <= 0f) return;

            var io = transform.parent != null ? transform.parent : transform;
            Vector3 destra = io.right, su = io.up, avanti = io.forward, centro = m_bacino.position;
            for (int k = 0; k < 2; k++)
            {
                Transform braccio = m_ossa[k * 3];
                Vector3 gomito = m_ossa[k * 3 + 1].position, polso = m_ossa[k * 3 + 2].position;
                float lato = Vector3.Dot(braccio.position - centro, destra) >= 0f ? 1f : -1f;
                float fuori = lato * Vector3.Dot(polso - centro, destra), giu = Vector3.Dot((gomito - polso).normalized, su);
                // solo il braccio che pende: chi telefona, gesticola o tiene le braccia conserte non si tocca
                float quanto = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Vicina, Libera, fuori)) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.35f, 0.75f, giu));
                braccio.rotation = Quaternion.AngleAxis(lato * m_apre * quanto * m_quanto, avanti) * braccio.rotation;
                m_scritto[k] = braccio.localRotation;
            }
        }
    }
}
