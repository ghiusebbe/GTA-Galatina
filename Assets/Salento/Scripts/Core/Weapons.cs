using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Armi del Salento: 0 pugni, 336 mazza, 346 pistola, 350 doppietta, 352 mitraglietta, 357 fucile da caccia.
    /// Include modelli 3D leggeri attaccati alla mano destra del personaggio, scia proiettile, lampo di bocca
    /// e feedback hitmarker per l'HUD.
    /// </summary>
    public static class Weapons
    {
        public struct Weapon
        {
            public string name;
            public float damage, range, interval;
            public int pellets;
            public float spread;
            /// <summary>Rinculo: di quanti gradi il colpo alza la visuale del giocatore (poi torna giù da sola).</summary>
            public float recoil;
            /// <summary>Scossa della visuale a ogni colpo, da 0 (niente) a 1 (fortissima).</summary>
            public float shake;
            /// <summary>Il colpo scoppia: raggio in metri (0 = proiettile normale).</summary>
            public float blast;
            /// <summary>Solo per i colpi che scoppiano: quante volte vale il danno contro auto e moto.</summary>
            public float vehicles;
            public bool IsFirearm => range > 3f;
        }

        /// <summary>Il cannone del jet (Core/Cannone): non si porta in mano, quindi non è in Order.</summary>
        public const int Cannone = 900;

        public static readonly int[] Order = { 0, 336, 346, 350, 352, 357 };

        static readonly Dictionary<int, Weapon> s_list = new Dictionary<int, Weapon>
        {
            { 0,   new Weapon { name = "Pugni",            damage = 12, range = 1.8f, interval = 0.45f, pellets = 1, spread = 0f } },
            { 336, new Weapon { name = "Mazza",            damage = 28, range = 2.4f, interval = 0.62f, pellets = 1, spread = 0f } },
            { 346, new Weapon { name = "Pistola",          damage = 22, range = 65f,  interval = 0.32f, pellets = 1, spread = 0.012f, recoil = 1.6f, shake = 0.40f } },
            { 350, new Weapon { name = "Doppietta",        damage = 16, range = 24f,  interval = 0.95f, pellets = 5, spread = 0.065f, recoil = 3.4f, shake = 0.70f } },
            { 352, new Weapon { name = "Mitraglietta",     damage = 10, range = 48f,  interval = 0.09f, pellets = 1, spread = 0.032f, recoil = 0.45f, shake = 0.30f } },
            { 357, new Weapon { name = "Fucile da caccia", damage = 75, range = 150f, interval = 1.15f, pellets = 1, spread = 0.004f, recoil = 2.8f, shake = 0.60f } },
            // due colpi per una persona, quattro per incendiare un'auto (1000 di vita), tre per un jet fermo
            { Cannone, new Weapon { name = "Cannone", damage = 90, range = 900f, interval = 0.08f, pellets = 1, spread = 0.003f, shake = 0.22f, blast = 3.5f, vehicles = 3f } },
        };

        public static Weapon Get(int id) => s_list.TryGetValue(id, out var w) ? w : s_list[346];
        public static bool IsFirearm(int id) => Get(id).IsFirearm;

        /// <summary>Dal finestrino dell'auto si spara solo con pistola e mitraglietta (con doppietta e fucile non ci si gira).</summary>
        public static bool CanDriveBy(int id) => id == 346 || id == 352;

        // feedback hitmarker per l'HUD del giocatore
        public static float LastHitTime { get; private set; } = -10f;
        public static bool LastHitKill { get; private set; }

        public static void RecordPlayerHit(bool kill)
        {
            LastHitTime = Time.time;
            LastHitKill = kill;
            SalentoAudio.PlayHit(kill);
        }

        static Material s_tracerMat;

        /// <summary>Scia del proiettile, visibile per un attimo.</summary>
        public static void Tracer(Vector3 from, Vector3 to)
        {
            if (s_tracerMat == null)
            {
                var sh = Shader.Find("Sprites/Default") ?? Shader.Find("Unlit/Color") ?? Shader.Find("Standard");
                s_tracerMat = new Material(sh) { color = new Color(1f, 0.92f, 0.52f, 0.9f) };
            }
            var go = new GameObject("Sparo");
            var lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = s_tracerMat;
            lr.startWidth = 0.035f;
            lr.endWidth = 0.012f;
            lr.positionCount = 2;
            lr.SetPosition(0, from);
            lr.SetPosition(1, to);
            if (Application.isPlaying) Object.Destroy(go, 0.06f);
            else Object.DestroyImmediate(go);
        }

        /// <summary>Lampo di bocca rapido davanti all'arma, con un filo di fumo (Core/Effetti).</summary>
        public static void MuzzleFlash(Vector3 pos, Vector3 dir)
        {
            if (!Application.isPlaying) return;
            Effetti.Lampo(pos, dir);
        }

        /// <summary>Monta il modello 3D dell'arma sulla mano destra del personaggio (o la rimuove se pugni).</summary>
        public static void AttachVisual(Transform pedRoot, int weaponId)
        {
            if (pedRoot == null) return;
            // rinomina prima di distruggere: Destroy è differito, e una seconda chiamata nello stesso frame
            // ritroverebbe la vecchia arma lasciando in mano due modelli
            Transform old;
            while ((old = FindDeep(pedRoot, "ArmaInMano")) != null)
            {
                old.name = "ArmaInMano_Old";
                Salento.World.SalentoWorld.SafeDestroy(old.gameObject);
            }
            if (weaponId == 0) return;

            Transform hand = FindRightHand(pedRoot);
            var root = new GameObject("ArmaInMano").transform;
            bool firearm = IsFirearm(weaponId);
            if (hand != null)
            {
                root.SetParent(hand, false);
                if (firearm)
                {
                    // in Quaternius UAL l'asse +Y di DEF-hand.R punta in avanti lungo il braccio teso
                    root.localPosition = new Vector3(0.01f, 0.08f, 0.02f);
                    root.localRotation = Quaternion.Euler(-90f, 0f, 0f);
                }
                else
                {
                    root.localPosition = new Vector3(0f, 0.07f, 0.02f);
                    root.localRotation = Quaternion.Euler(0f, 0f, -90f);
                }
            }
            else
            {
                root.SetParent(pedRoot, false);
                root.localPosition = new Vector3(0.26f, 1.05f, 0.25f);
                root.localRotation = Quaternion.identity;
            }

            var metal = Looks.Material("arma_metallo", new Color(0.18f, 0.19f, 0.22f));
            var dark = Looks.Material("arma_nera", new Color(0.09f, 0.09f, 0.10f));
            var wood = Looks.Material("arma_legno", new Color(0.45f, 0.28f, 0.14f));

            // NB: PrimitiveType.Cylinder in Unity è alto 2m (scale.y = mezza lunghezza!)
            switch (weaponId)
            {
                case 336: // Mazza di legno (~72 cm)
                    Part(PrimitiveType.Cylinder, root, new Vector3(0f, 0.30f, 0f), new Vector3(0.052f, 0.34f, 0.052f), Quaternion.identity, wood);
                    Part(PrimitiveType.Cylinder, root, new Vector3(0f, 0.03f, 0f), new Vector3(0.036f, 0.09f, 0.036f), Quaternion.identity, dark);
                    break;
                case 346: // Pistola (~22 cm)
                    Part(PrimitiveType.Cube, root, new Vector3(0f, 0.03f, 0.08f), new Vector3(0.036f, 0.052f, 0.22f), Quaternion.identity, metal);
                    Part(PrimitiveType.Cube, root, new Vector3(0f, -0.045f, 0.0f), new Vector3(0.032f, 0.11f, 0.052f), Quaternion.Euler(14f, 0f, 0f), dark);
                    break;
                case 350: // Doppietta (~82 cm totali: calcio legno + doppia canna)
                    Part(PrimitiveType.Cube, root, new Vector3(0f, -0.01f, -0.14f), new Vector3(0.044f, 0.08f, 0.26f), Quaternion.Euler(8f, 0f, 0f), wood);
                    Part(PrimitiveType.Cube, root, new Vector3(0f, 0.01f, 0.06f), new Vector3(0.048f, 0.06f, 0.18f), Quaternion.identity, wood);
                    Part(PrimitiveType.Cylinder, root, new Vector3(-0.015f, 0.028f, 0.30f), new Vector3(0.025f, 0.26f, 0.025f), Quaternion.Euler(90f, 0f, 0f), metal);
                    Part(PrimitiveType.Cylinder, root, new Vector3(0.015f, 0.028f, 0.30f), new Vector3(0.025f, 0.26f, 0.025f), Quaternion.Euler(90f, 0f, 0f), metal);
                    break;
                case 352: // Mitraglietta compatta (~38 cm)
                    Part(PrimitiveType.Cube, root, new Vector3(0f, 0.025f, 0.11f), new Vector3(0.048f, 0.075f, 0.34f), Quaternion.identity, dark);
                    Part(PrimitiveType.Cube, root, new Vector3(0f, -0.075f, 0.14f), new Vector3(0.030f, 0.15f, 0.042f), Quaternion.Euler(10f, 0f, 0f), metal);
                    Part(PrimitiveType.Cube, root, new Vector3(0f, -0.045f, -0.01f), new Vector3(0.032f, 0.10f, 0.048f), Quaternion.Euler(15f, 0f, 0f), dark);
                    break;
                default: // 357 Fucile da caccia (~98 cm totali)
                    Part(PrimitiveType.Cube, root, new Vector3(0f, -0.01f, -0.16f), new Vector3(0.042f, 0.082f, 0.28f), Quaternion.Euler(6f, 0f, 0f), wood);
                    Part(PrimitiveType.Cube, root, new Vector3(0f, 0.01f, 0.10f), new Vector3(0.040f, 0.056f, 0.26f), Quaternion.identity, wood);
                    Part(PrimitiveType.Cylinder, root, new Vector3(0f, 0.028f, 0.36f), new Vector3(0.022f, 0.32f, 0.022f), Quaternion.Euler(90f, 0f, 0f), metal);
                    break;
            }
        }

        static void Part(PrimitiveType type, Transform parent, Vector3 pos, Vector3 scale, Quaternion rot, Material mat)
        {
            var go = GameObject.CreatePrimitive(type);
            Salento.World.SalentoWorld.SafeDestroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localRotation = rot;
            go.transform.localScale = scale;
            go.GetComponent<MeshRenderer>().sharedMaterial = mat;
        }

        static Transform FindRightHand(Transform root)
        {
            foreach (var name in new[] { "DEF-hand.R", "hand_r", "RightHand", "mixamorig:RightHand", "Hand_R", "hand.R" })
            {
                var t = FindDeep(root, name);
                if (t != null) return t;
            }
            return null;
        }

        static Transform FindDeep(Transform t, string name)
        {
            if (t.name == "Aspetto_Old") return null; // ignora vecchio modello in distruzione al cambio vestito
            if (t.name == name) return t;
            for (int i = 0; i < t.childCount; i++)
            {
                var r = FindDeep(t.GetChild(i), name);
                if (r != null) return r;
            }
            return null;
        }
    }
}
