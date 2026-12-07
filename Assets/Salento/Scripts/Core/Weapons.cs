using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Armi. Gli id sono quelli già usati nelle missioni (campo "weapon"): 336 mazza, 346 pistola,
    /// 350 doppietta, 352 mitraglietta, 357 fucile da caccia. 0 = pugni.
    /// </summary>
    public static class Weapons
    {
        public struct Weapon
        {
            public string name;
            public float damage, range, interval;
        }

        static readonly Dictionary<int, Weapon> s_list = new Dictionary<int, Weapon>
        {
            { 0,   new Weapon { name = "Pugni",            damage = 8,  range = 1.6f, interval = 0.5f } },
            { 336, new Weapon { name = "Mazza",            damage = 25, range = 2.2f, interval = 0.7f } },
            { 346, new Weapon { name = "Pistola",          damage = 20, range = 60,   interval = 0.35f } },
            { 350, new Weapon { name = "Doppietta",        damage = 55, range = 18,   interval = 1f } },
            { 352, new Weapon { name = "Mitraglietta",     damage = 9,  range = 45,   interval = 0.09f } },
            { 357, new Weapon { name = "Fucile da caccia", damage = 70, range = 150,  interval = 1.2f } },
        };

        public static Weapon Get(int id) => s_list.TryGetValue(id, out var w) ? w : s_list[346];

        static Material s_tracerMat;

        /// <summary>Scia del proiettile, visibile per un attimo.</summary>
        public static void Tracer(Vector3 from, Vector3 to)
        {
            if (s_tracerMat == null) s_tracerMat = new Material(Shader.Find("Sprites/Default")) { color = new Color(1f, 0.9f, 0.5f, 0.8f) };
            var go = new GameObject("Sparo");
            var lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = s_tracerMat;
            lr.startWidth = 0.03f;
            lr.endWidth = 0.01f;
            lr.SetPosition(0, from);
            lr.SetPosition(1, to);
            Object.Destroy(go, 0.05f);
        }
    }
}
