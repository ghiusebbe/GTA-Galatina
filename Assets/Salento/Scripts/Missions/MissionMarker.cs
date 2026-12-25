using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Segnale luminoso nel mondo: colonna gialla per l'inizio missione, cerchio per le destinazioni,
    /// "freccia" sopra veicoli e nemici (sparisce automaticamente quando il bersaglio muore o viene distrutto).
    /// </summary>
    public class MissionMarker : MonoBehaviour
    {
        public enum Kind { MissionStart, Destination, Vehicle, Enemy, SideMissionStart, Activity, Collectible }

        public Kind kind;
        public Transform follow;
        public string label;
        bool m_wasFollowing;
        Ped m_followPed;
        Car m_followCar;

        static Material s_matStart, s_matDest, s_matEnemy, s_matSide, s_matActivity, s_matCollectible;

        static Material Mat(Kind k)
        {
            switch (k)
            {
                case Kind.Enemy: return s_matEnemy != null ? s_matEnemy : (s_matEnemy = Make(new Color(0.95f, 0.16f, 0.12f, 0.90f), opaque: true));
                case Kind.SideMissionStart: return s_matSide != null ? s_matSide : (s_matSide = Make(new Color(0.32f, 0.88f, 0.35f, 0.55f)));
                case Kind.MissionStart: return s_matStart != null ? s_matStart : (s_matStart = Make(new Color(1f, 0.82f, 0.12f, 0.58f)));
                case Kind.Activity: return s_matActivity != null ? s_matActivity : (s_matActivity = Make(new Color(0.75f, 0.38f, 1f, 0.48f)));
                case Kind.Collectible: return s_matCollectible != null ? s_matCollectible : (s_matCollectible = Make(new Color(1f, 0.68f, 0.12f, 1f), opaque: true));
                default: return s_matDest != null ? s_matDest : (s_matDest = Make(new Color(0.20f, 0.72f, 1f, 0.52f)));
            }
        }

        static Material Make(Color c, bool opaque = false)
        {
            Shader sh = opaque
                ? (Shader.Find("Unlit/Color") ?? Shader.Find("Standard"))
                : (Shader.Find("Sprites/Default") ?? Shader.Find("Unlit/Color") ?? Shader.Find("Standard"));
            var m = new Material(sh);
            m.color = c;
            return m;
        }

        /// <param name="colonna">Falso = solo il cerchio a terra, per un posto dentro una stanza.</param>
        public static MissionMarker Create(Vector3 position, float radius, Kind kind, string label, bool colonna = true)
        {
            var go = new GameObject("Marker " + kind);
            var mk = go.AddComponent<MissionMarker>();
            mk.kind = kind;
            mk.label = label;
            go.transform.position = position;

            if (kind == Kind.Collectible)
            {
                // tamburello dorato sospeso che ruota
                var disc = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                Salento.World.SalentoWorld.SafeDestroy(disc.GetComponent<Collider>());
                disc.transform.SetParent(go.transform, false);
                disc.transform.localScale = new Vector3(0.9f, 0.08f, 0.9f);
                disc.transform.localPosition = Vector3.up * 1.15f;
                disc.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                disc.GetComponent<Renderer>().sharedMaterial = Mat(kind);
                return mk;
            }

            // cerchio a terra
            var ring = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Salento.World.SalentoWorld.SafeDestroy(ring.GetComponent<Collider>());
            ring.transform.SetParent(go.transform, false);
            ring.transform.localScale = new Vector3(radius * 2f, 0.04f, radius * 2f);
            ring.transform.localPosition = Vector3.up * 0.09f;
            ring.GetComponent<Renderer>().sharedMaterial = Faint(kind, 0.32f);

            if (!colonna) return mk;

            // colonna di luce semitrasparente visibile da lontano senza accecare la strada
            var beam = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Salento.World.SalentoWorld.SafeDestroy(beam.GetComponent<Collider>());
            beam.transform.SetParent(go.transform, false);
            float h = kind == Kind.Activity ? 9f
                : (kind == Kind.MissionStart || kind == Kind.SideMissionStart) ? 26f : 48f;
            float w = kind == Kind.Activity ? 0.28f : 0.55f;
            beam.transform.localScale = new Vector3(w, h, w);
            beam.transform.localPosition = Vector3.up * h;
            beam.GetComponent<Renderer>().sharedMaterial = Faint(kind, 0.16f);
            return mk;
        }

        // cerchio e colonna: velo leggero che si vede da lontano ma lascia vedere la piazza dietro
        static readonly System.Collections.Generic.Dictionary<(Kind, float), Material> s_faint =
            new System.Collections.Generic.Dictionary<(Kind, float), Material>();

        static Material Faint(Kind k, float alpha)
        {
            if (s_faint.TryGetValue((k, alpha), out var m) && m != null) return m;
            var c = Mat(k).color;
            m = Make(new Color(c.r, c.g, c.b, alpha));
            m.renderQueue = 3100;   // dopo le vetrine trasparenti
            s_faint[(k, alpha)] = m;
            return m;
        }

        public static MissionMarker Follow(Transform target, Kind kind)
        {
            var go = new GameObject("Marker " + kind);
            var mk = go.AddComponent<MissionMarker>();
            mk.kind = kind;
            mk.follow = target;
            mk.m_wasFollowing = target != null;
            if (target != null)
            {
                mk.m_followPed = target.GetComponent<Ped>();
                mk.m_followCar = target.GetComponent<Car>();
            }
            var arrow = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Salento.World.SalentoWorld.SafeDestroy(arrow.GetComponent<Collider>());
            arrow.transform.SetParent(go.transform, false);
            arrow.transform.localScale = new Vector3(0.48f, 0.48f, 0.48f);
            arrow.transform.localRotation = Quaternion.Euler(45, 0, 45);
            arrow.GetComponent<Renderer>().sharedMaterial = Mat(kind);
            return mk;
        }

        bool m_hidden;

        void LateUpdate()
        {
            // durante le scene i segnalini non devono entrare nell'inquadratura
            if (Salento.Core.PlayerController.CutsceneActive != m_hidden)
            {
                m_hidden = Salento.Core.PlayerController.CutsceneActive;
                foreach (var r in GetComponentsInChildren<Renderer>(true)) r.enabled = !m_hidden;
            }
            if (m_wasFollowing)
            {
                if (follow == null) { Destroy(gameObject); return; }
                // Rimuove subito il segnalino se il nemico è morto o il veicolo è andato distrutto
                if (m_followPed != null && m_followPed.IsDead) { Destroy(gameObject); return; }
                if (m_followCar != null && m_followCar.IsWrecked) { Destroy(gameObject); return; }
                transform.position = follow.position + Vector3.up * (kind == Kind.Vehicle ? 3.2f : 2.35f) + Vector3.up * Mathf.Sin(Time.time * 4f) * 0.2f;
                transform.Rotate(0, 120f * Time.deltaTime, 0, Space.World);
            }
            else if (follow != null)
            {
                transform.position = follow.position + Vector3.up * (kind == Kind.Vehicle ? 3.2f : 2.35f) + Vector3.up * Mathf.Sin(Time.time * 4f) * 0.2f;
                transform.Rotate(0, 120f * Time.deltaTime, 0, Space.World);
            }
            else if (kind == Kind.Collectible && transform.childCount > 0)
            {
                var disc = transform.GetChild(0);
                disc.localPosition = Vector3.up * (1.15f + Mathf.Sin(Time.time * 3f) * 0.18f);
                disc.Rotate(0, 0, 110f * Time.deltaTime, Space.Self);
            }
            else if (kind != Kind.Activity && transform.childCount > 1)
            {
                var beam = transform.GetChild(1);
                var s = beam.localScale;
                float baseW = (kind == Kind.MissionStart || kind == Kind.SideMissionStart) ? 0.50f : 0.55f;
                s.x = s.z = baseW + Mathf.Sin(Time.time * 3f) * 0.12f;
                beam.localScale = s;
            }
        }
    }
}
