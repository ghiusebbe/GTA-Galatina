using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Segnale luminoso nel mondo: colonna gialla per l'inizio missione, cerchio per le destinazioni,
    /// "freccia" sopra veicoli e nemici.
    /// </summary>
    public class MissionMarker : MonoBehaviour
    {
        public enum Kind { MissionStart, Destination, Vehicle, Enemy, SideMissionStart, Activity, Collectible }

        public Kind kind;
        public Transform follow;
        public string label;
        bool m_wasFollowing;

        static Material s_matStart, s_matDest, s_matEnemy, s_matSide, s_matActivity, s_matCollectible;

        static Material Mat(Kind k)
        {
            switch (k)
            {
                case Kind.Enemy: return s_matEnemy != null ? s_matEnemy : (s_matEnemy = Make(new Color(0.9f, 0.15f, 0.1f)));
                case Kind.SideMissionStart: return s_matSide != null ? s_matSide : (s_matSide = Make(new Color(0.35f, 0.85f, 0.35f)));
                case Kind.MissionStart: return s_matStart != null ? s_matStart : (s_matStart = Make(new Color(1f, 0.8f, 0.1f)));
                case Kind.Activity: return s_matActivity != null ? s_matActivity : (s_matActivity = Make(new Color(0.75f, 0.35f, 1f)));
                case Kind.Collectible: return s_matCollectible != null ? s_matCollectible : (s_matCollectible = Make(new Color(1f, 0.65f, 0.1f)));
                default: return s_matDest != null ? s_matDest : (s_matDest = Make(new Color(0.2f, 0.7f, 1f)));
            }
        }

        static Material Make(Color c)
        {
            var sh = Shader.Find("Unlit/Color") ?? Shader.Find("Standard");
            var m = new Material(sh);
            m.color = c;
            return m;
        }

        public static MissionMarker Create(Vector3 position, float radius, Kind kind, string label)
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
            ring.transform.localScale = new Vector3(radius * 2f, 0.05f, radius * 2f);
            ring.transform.localPosition = Vector3.up * 0.1f;
            ring.GetComponent<Renderer>().sharedMaterial = Mat(kind);

            // colonna di luce visibile da lontano (più bassa per le attività)
            var beam = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Salento.World.SalentoWorld.SafeDestroy(beam.GetComponent<Collider>());
            beam.transform.SetParent(go.transform, false);
            float h = kind == Kind.Activity ? 10f
                : (kind == Kind.MissionStart || kind == Kind.SideMissionStart) ? 30f : 60f;
            float w = kind == Kind.Activity ? 0.3f : 0.6f;
            beam.transform.localScale = new Vector3(w, h, w);
            beam.transform.localPosition = Vector3.up * h;
            beam.GetComponent<Renderer>().sharedMaterial = Mat(kind);
            return mk;
        }

        public static MissionMarker Follow(Transform target, Kind kind)
        {
            var go = new GameObject("Marker " + kind);
            var mk = go.AddComponent<MissionMarker>();
            mk.kind = kind;
            mk.follow = target;
            mk.m_wasFollowing = target != null;
            var arrow = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Salento.World.SalentoWorld.SafeDestroy(arrow.GetComponent<Collider>());
            arrow.transform.SetParent(go.transform, false);
            arrow.transform.localScale = new Vector3(0.5f, 0.5f, 0.5f);
            arrow.transform.localRotation = Quaternion.Euler(45, 0, 45);
            arrow.GetComponent<Renderer>().sharedMaterial = Mat(kind);
            return mk;
        }

        void LateUpdate()
        {
            if (m_wasFollowing)
            {
                if (follow == null) { Destroy(gameObject); return; }
                transform.position = follow.position + Vector3.up * (kind == Kind.Vehicle ? 3.2f : 2.4f) + Vector3.up * Mathf.Sin(Time.time * 4f) * 0.2f;
                transform.Rotate(0, 120f * Time.deltaTime, 0, Space.World);
            }
            else if (follow != null)
            {
                transform.position = follow.position + Vector3.up * (kind == Kind.Vehicle ? 3.2f : 2.4f) + Vector3.up * Mathf.Sin(Time.time * 4f) * 0.2f;
                transform.Rotate(0, 120f * Time.deltaTime, 0, Space.World);
            }
            else if (kind == Kind.Collectible && transform.childCount > 0)
            {
                var disc = transform.GetChild(0);
                disc.localPosition = Vector3.up * (1.15f + Mathf.Sin(Time.time * 3f) * 0.18f);
                disc.Rotate(0, 0, 110f * Time.deltaTime, Space.Self);
            }
            else if (kind != Kind.MissionStart && kind != Kind.SideMissionStart && kind != Kind.Activity && transform.childCount > 1)
            {
                var beam = transform.GetChild(1);
                var s = beam.localScale;
                s.x = s.z = 0.6f + Mathf.Sin(Time.time * 3f) * 0.15f;
                beam.localScale = s;
            }
        }
    }
}
