using System.IO;
using Salento.Core;
using Salento.Missions;
using Salento.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Salento.Editor
{
    /// <summary>Test logico della prima missione e delle armi (batch -nographics, senza render).</summary>
    public static class TempFirstMissionTest
    {
        [MenuItem("Salento/Test/Prova prima missione e armi")]
        public static void Run()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var sunGo = new GameObject("Sole");
            var sun = sunGo.AddComponent<Light>();
            sun.type = LightType.Directional;
            RenderSettings.sun = sun;

            var worldGo = new GameObject("SalentoWorld");
            var world = worldGo.AddComponent<SalentoWorld>();
            world.buildOnAwake = false;
            world.Build();
            SalentoGame.SetHour(18, 30);

            var ta = Resources.Load<TextAsset>("Salento/missions/c1_01_lu_ritornu");
            var m = JsonUtility.FromJson<MissionData>(ta.text);
            Log($"caricata '{m.id}' ({m.title} / {m.dialectTitle}), steps={m.steps.Count}, reward={m.reward}");

            // 1. POI della missione raggiungibili e sensati
            Vector3 startPos = world.FindFreeSpot(world.GetPoi(m.startPoi), 1f);
            Vector3 pastPoi = world.GetPoi("galatina_pasticceria");
            Vector3 gotoPos = world.FindFreeSpot(pastPoi + new Vector3(-6f, 0f, 0f), 1f);
            Vector3 esattoriPos = world.FindFreeSpot(pastPoi + new Vector3(-11f, 0f, -4f), 1.5f);
            Check(startPos != Vector3.zero, "startPoi trovato (Stazione)");
            Check(gotoPos != Vector3.zero, "goto trovato (Pasticceria)");
            float dStaz = Vector3.Distance(startPos, gotoPos);
            Check(dStaz > 40f && dStaz < 800f, $"distanza Stazione->Pasticceria {dStaz:0}m");
            float dEsa = Vector3.Distance(esattoriPos, gotoPos);
            Check(dEsa > 3f && dEsa < 40f, $"esattori a {dEsa:0.0}m dalla Pasticceria");
            Log($"Stazione={startPos} -> Pasticceria={gotoPos} ({dStaz:0}m), esattori={esattoriPos}");

            // 2. Uccio con la Mazza + visual arma in mano
            Looks.CurrentUccioOutfit = "uccio";
            var uccio = Ped.Spawn(0, gotoPos, Quaternion.Euler(0, 0f, 0f));
            Ped.Instance = uccio;
            uccio.Weapon = 336;
            uccio.SyncWeaponVisual();
            Check(FindDeep(uccio.transform, "ArmaInMano") != null, "mazza visuale in mano a Uccio");

            // 3. Zio Cosimo + 2 esattori
            var cosimo = PedAI.Spawn(44, world.FindFreeSpot(pastPoi + new Vector3(-4f, 0f, 2f), 0.8f), Quaternion.Euler(0, 270f, 0f));
            Check(cosimo != null && cosimo.MyPed != null, "Cosimo spawnato");
            var es1 = PedAI.Spawn(124, gotoPos + new Vector3(0.5f, 0f, 1.8f), Quaternion.Euler(0, 180f, 0f));
            var es2 = PedAI.Spawn(125, gotoPos + new Vector3(-1.1f, 0f, 2.1f), Quaternion.Euler(0, 160f, 0f));
            Check(es1 != null && es2 != null, "esattori spawnati");
            es1.StartChasing(uccio);
            es2.StartChasing(uccio);

            // 4. Combattimento mazza: 28 dmg x 4 colpi -> es1 (100 HP) K.O.
            int hits = 0;
            for (int k = 0; k < 6 && !es1.MyPed.IsDead; k++)
            {
                ResetCooldown(uccio);
                if (uccio.Fire((es1.transform.position - uccio.transform.position).normalized)) hits++;
            }
            Check(hits >= 3 && es1.MyPed.IsDead, $"mazza: {hits} colpi, HP={es1.MyPed.Health}, K.O.={es1.MyPed.IsDead}, killMarker={Weapons.LastHitKill}");

            // 5. Pistola a 12m in piazza
            Vector3 shotOrigin = world.FindFreeSpot(world.GetPoi("galatina_piazza"), 1f);
            uccio.transform.position = shotOrigin;
            var target = PedAI.Spawn(124, shotOrigin + new Vector3(0f, 0f, 12f), Quaternion.Euler(0, 180f, 0f));
            Physics.SyncTransforms();
            uccio.Weapon = 346;
            uccio.SyncWeaponVisual();
            int pistol = 0;
            for (int k = 0; k < 8 && !target.MyPed.IsDead; k++)
            {
                ResetCooldown(uccio);
                Vector3 aim = (target.transform.position + Vector3.up * 1.2f) - (uccio.transform.position + Vector3.up * 1.38f);
                if (uccio.Fire(aim)) pistol++;
            }
            Check(target.MyPed.IsDead, $"pistola a 12m: {pistol} colpi, HP={target.MyPed.Health}");

            // 6. Doppietta a 6m: 5 pallini x 16 dmg
            var target2 = PedAI.Spawn(125, shotOrigin + new Vector3(0f, 0f, 6f), Quaternion.Euler(0, 180f, 0f));
            Physics.SyncTransforms();
            uccio.Weapon = 350;
            uccio.SyncWeaponVisual();
            int shot = 0;
            for (int k = 0; k < 8 && !target2.MyPed.IsDead; k++)
            {
                ResetCooldown(uccio);
                Vector3 aim = (target2.transform.position + Vector3.up * 1.2f) - (uccio.transform.position + Vector3.up * 1.38f);
                if (uccio.Fire(aim)) shot++;
            }
            Check(target2.MyPed.IsDead, $"doppietta a 6m: {shot} colpi, HP={target2.MyPed.Health}");

            // 7. Visual di tutte le armi + missione giveWeapon registra il possesso
            int[] weaps = { 336, 346, 350, 352, 357 };
            foreach (int id in weaps)
            {
                uccio.Weapon = id;
                uccio.SyncWeaponVisual();
                Check(FindDeep(uccio.transform, "ArmaInMano") != null, $"visual arma {id} ({Weapons.Get(id).name})");
            }
            uccio.Weapon = 0;
            uccio.SyncWeaponVisual();
            Check(FindDeep(uccio.transform, "ArmaInMano") == null, "pugni: niente visual");

            var save = SalentoSave.Load();
            Check(!save.HasWeapon(336), "save pulito prima del giveWeapon");
            // simula il passo giveWeapon 336
            uccio.Weapon = 336;
            save.OwnWeapon(336);
            Check(save.HasWeapon(336) && !save.HasWeapon(346), "giveWeapon 336 registrato, 346 no");
            Check(Weapons.Order.Length == 6, "6 armi nel ciclo Q/1-6");

            Log(s_failed == 0 ? "TUTTI I TEST PASSATI" : $"{s_failed} TEST FALLITI");
            if (s_failed > 0) EditorApplication.Exit(1);
        }

        static int s_failed;

        static void ResetCooldown(Ped p) =>
            typeof(Ped).GetField("m_nextShot", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(p, -10f);

        static void Check(bool ok, string what)
        {
            if (ok) Log("OK  " + what);
            else { Log("FAIL " + what); s_failed++; }
        }

        static void Log(string msg) => Debug.Log("[M1] " + msg);

        static Transform FindDeep(Transform t, string name)
        {
            if (t.name == name) return t;
            for (int i = 0; i < t.childCount; i++) { var r = FindDeep(t.GetChild(i), name); if (r != null) return r; }
            return null;
        }
    }
}
