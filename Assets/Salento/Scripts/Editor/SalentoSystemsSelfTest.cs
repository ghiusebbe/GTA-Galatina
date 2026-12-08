using System;
using System.Collections.Generic;
using System.Text;
using Salento.Core;
using Salento.Missions;
using Salento.World;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Self-test automatico end-to-end dei sistemi modulari di GTA-Galatina (eseguibile dal menu
    /// "Salento -> Verifica sistemi (Self-Test)" oppure in batchmode con -executeMethod).
    /// Verifica: PersonaAnimator.Build (2 layer + clip condivise proportion-safe), CharacterCatalog &amp; 22 FBX,
    /// CharacterRandomizer, VehicleCatalog &amp; fisica JSON, SalentoAudio, Boat, VehicleAI e WantedSystem.
    /// </summary>
    public static class SalentoSystemsSelfTest
    {
        [MenuItem("Salento/Verifica sistemi (Self-Test)")]
        public static void RunInteractive()
        {
            bool ok = RunAll(out string report);
            if (ok) Debug.Log(report);
            else Debug.LogError(report);
        }

        public static void RunBatch()
        {
            bool ok = RunAll(out string report);
            Console.WriteLine(report);
            Debug.Log(report);
            EditorApplication.Exit(ok ? 0 : 1);
        }

        static bool RunAll(out string report)
        {
            var sb = new StringBuilder();
            int passed = 0, failed = 0;

            void Check(bool cond, string name, string detail = null)
            {
                if (cond)
                {
                    passed++;
                    sb.AppendLine($"[PASS] {name}" + (string.IsNullOrEmpty(detail) ? "" : $" — {detail}"));
                }
                else
                {
                    failed++;
                    sb.AppendLine($"[FAIL] {name}" + (string.IsNullOrEmpty(detail) ? "" : $" — {detail}"));
                }
            }

            sb.AppendLine("=== SALENTO SYSTEMS SELF-TEST ===");

            // 1) Ricostruisce e verifica Personaggio.controller (2 layer + clip proportion-safe)
            try
            {
                PersonaAnimator.Build();
                var ac = AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Salento/Resources/Salento/Personaggi/Personaggio.controller");
                Check(ac != null, "Personaggio.controller creato");
                if (ac != null)
                {
                    Check(ac.layers.Length == 2, "Controller a 2 layer", $"layers={ac.layers.Length}");
                    Check(ac.layers.Length >= 2 && ac.layers[1].avatarMask != null, "UpperBody AvatarMask collegata",
                        ac.layers.Length >= 2 && ac.layers[1].avatarMask != null ? ac.layers[1].avatarMask.name : "null");

                    var paramNames = new HashSet<string>();
                    foreach (var p in ac.parameters) paramNames.Add(p.name);
                    string[] requiredParams = { "Speed", "CycleOffset", "InCar", "OnMoto", "Talking", "Crouch", "Swimming", "Dead", "Aim", "Armed", "PunchIndex", "Shoot", "Punch", "Hit", "Interact" };
                    bool allParams = true;
                    foreach (var rp in requiredParams) if (!paramNames.Contains(rp)) allParams = false;
                    Check(allParams, "Tutti i 15 parametri Animator presenti", $"trovati={paramNames.Count}");
                }

                var sharedClips = Resources.LoadAll<AnimationClip>("Salento/Personaggi/Clip");
                Check(sharedClips != null && sharedClips.Length >= 15, "Clip UAL condivise estratte", $"count={sharedClips?.Length ?? 0}");

                int badPosCurves = 0;
                if (sharedClips != null)
                {
                    foreach (var c in sharedClips)
                    {
                        foreach (var b in AnimationUtility.GetCurveBindings(c))
                        {
                            if (!b.propertyName.StartsWith("m_LocalPosition")) continue;
                            string leaf = b.path.Contains("/") ? b.path.Substring(b.path.LastIndexOf('/') + 1) : b.path;
                            if (!string.IsNullOrEmpty(b.path) && leaf != "Armature" && leaf != "root" && leaf != "DEF-hips")
                                badPosCurves++;
                        }
                    }
                }
                Check(badPosCurves == 0, "Clip proportion-safe (zero m_LocalPosition non-hips)", $"badCurves={badPosCurves}");
            }
            catch (Exception e)
            {
                Check(false, "PersonaAnimator.Build eccezione", e.ToString());
            }

            // 2) CharacterCatalog + tutti i 22 nuovi FBX Rocketbox
            try
            {
                CharacterCatalog.Reload();
                Check(CharacterCatalog.PlayerOutfits.Length >= 7, "Outfit Uccio caricati da personaggi.json", $"count={CharacterCatalog.PlayerOutfits.Length}");
                Check(CharacterCatalog.PreferUalForCrowd, "Folla unificata UAL attiva");

                string[] expectedCast =
                {
                    "uccio", "mesciu_ninu", "zio_cosimo", "nonna_tetta", "ninetta", "padre_vito",
                    "don_mimmo", "gino", "spada", "carrozzo", "greco", "scarpone",
                    "scagnozzo_01", "scagnozzo_02", "pescatore_01",
                    "folla_uomo_01", "folla_uomo_02", "folla_uomo_03", "folla_anziano_01",
                    "folla_donna_01", "folla_donna_02", "folla_donna_03", "folla_anziana_01", "folla_elegante_01"
                };
                int loadedCast = 0, validMeshes = 0;
                var missing = new List<string>();
                foreach (var cid in expectedCast)
                {
                    var prefab = CharacterCatalog.LoadPrefab("Salento/Personaggi/" + cid);
                    if (prefab != null)
                    {
                        loadedCast++;
                        if (prefab.GetComponentInChildren<SkinnedMeshRenderer>() != null) validMeshes++;
                    }
                    else missing.Add(cid);
                }
                Check(loadedCast == expectedCast.Length, "Tutti i 24 personaggi caricabili da Resources",
                    missing.Count == 0 ? $"{loadedCast}/{expectedCast.Length}" : "mancanti: " + string.Join(", ", missing));
                Check(validMeshes == expectedCast.Length, "Tutti i 24 personaggi hanno SkinnedMeshRenderer", $"{validMeshes}/{expectedCast.Length}");
            }
            catch (Exception e)
            {
                Check(false, "CharacterCatalog eccezione", e.ToString());
            }

            // 3) VehicleCatalog + VehicleSpec data-driven
            try
            {
                int[] sampleModels = { 410, 436, 516, 580, 409, 600, 462, 521, 531, 418, 431 };
                bool allSpecsOk = true;
                foreach (int m in sampleModels)
                {
                    var spec = VehicleSpec.For(VehicleCatalog.GetKind(m), m);
                    if (spec.mass <= 0f || spec.torque <= 0f || spec.maxSpeed <= 0f) allSpecsOk = false;
                }
                var superSpec = VehicleSpec.For("auto", 580);
                var utilSpec = VehicleSpec.For("auto", 410);
                Check(allSpecsOk && superSpec.maxSpeed > utilSpec.maxSpeed, "VehicleSpec letto da veicoli.json",
                    $"Maserotti={superSpec.maxSpeed} m/s vs Pandora={utilSpec.maxSpeed} m/s");
            }
            catch (Exception e)
            {
                Check(false, "VehicleCatalog eccezione", e.ToString());
            }

            // 4) Spawn reale Ped + CharacterRandomizer + Car + VehicleAI + Boat + SalentoAudio (con cleanup)
            var tempObjs = new List<GameObject>();
            try
            {
                var p1 = Ped.Spawn(44, Vector3.zero, Quaternion.identity, 101); // Zio Cosimo
                var p2 = Ped.Spawn(40, Vector3.right * 2f, Quaternion.identity, 202); // Ninetta
                var p3 = Ped.Spawn(280, Vector3.right * 4f, Quaternion.identity, 303); // Maresciallo Greco
                var p4 = Ped.Spawn(14, Vector3.right * 6f, Quaternion.identity, 404); // Folla randomizzata
                var hero = Ped.Spawn(0, Vector3.right * 8f, Quaternion.identity);
                Ped.Instance = hero;
                hero.Weapon = 346;
                hero.SyncWeaponVisual();
                bool outfitSwapped = Looks.SetPlayerOutfit("uccio_camicia");
                var newAsp = hero.transform.Find("Aspetto");
                var oldAsp = hero.transform.Find("Aspetto_Old");
                Transform handWeapon = null;
                foreach (var tr in hero.GetComponentsInChildren<Transform>())
                    if (tr.name == "ArmaInMano" && (oldAsp == null || !tr.IsChildOf(oldAsp))) handWeapon = tr;
                bool weaponOk = outfitSwapped && newAsp != null && handWeapon != null && handWeapon.IsChildOf(newAsp);
                Looks.SetPlayerOutfit("uccio");
                Ped.Instance = null;
                tempObjs.AddRange(new[] { p1.gameObject, p2.gameObject, p3.gameObject, p4.gameObject, hero.gameObject });
                Check(p1 != null && p2 != null && p3 != null && p4 != null, "Spawn Ped (eroi + folla UAL randomizzata)");
                Check(weaponOk, "Cambio vestito Uccio conserva l'arma sulla mano nuova");

                var car = Car.Create(516, new Vector3(10f, 0f, 0f), Quaternion.identity);
                var ai = car.gameObject.AddComponent<VehicleAI>();
                ai.SetPursuit(p1.transform);
                tempObjs.Add(car.gameObject);
                Check(car != null && ai.CurrentMode == VehicleAI.Mode.Pursuit, "Spawn Car (Alfa Remo 157) + VehicleAI Pursuit");

                var gozzo = Boat.Create("gozzo", new Vector3(20f, Boat.WaterY, 0f), Quaternion.identity);
                var moto = Boat.Create("motoscafo", new Vector3(28f, Boat.WaterY, 0f), Quaternion.identity);
                tempObjs.AddRange(new[] { gozzo.gameObject, moto.gameObject });
                Check(gozzo != null && moto != null, "Spawn Boat (Gozzo Salentino + Motoscafo)");

                var sysGo = new GameObject("_SelfTestSystems");
                tempObjs.Add(sysGo);
                var audio = sysGo.AddComponent<SalentoAudio>();
                audio.EnsureInitialized();
                var chatter = sysGo.AddComponent<SalentoChatter>();
                chatter.EnsureInitialized();
                var atmo = sysGo.AddComponent<SalentoAtmosphere>();
                var wanted = sysGo.AddComponent<WantedSystem>();
                Check(audio != null && SalentoAudio.GetClip("pistol") != null && SalentoAudio.GetClip("siren") != null,
                    "SalentoAudio inizializzato (clip procedurali pronte)",
                    $"pistol={SalentoAudio.GetClip("pistol")?.samples ?? 0} campioni, siren={SalentoAudio.GetClip("siren")?.samples ?? 0} campioni");
                Check(chatter != null && chatter.PhraseCount >= 10,
                    "SalentoChatter caricato da frasi_salento.json", $"frasi={chatter?.PhraseCount ?? 0}");
                Check(atmo != null && wanted != null, "SalentoAtmosphere e WantedSystem inizializzati");
            }
            catch (Exception e)
            {
                Check(false, "Test runtime spawn eccezione", e.ToString());
            }
            finally
            {
                foreach (var go in tempObjs)
                    if (go != null) UnityEngine.Object.DestroyImmediate(go);
            }

            sb.AppendLine($"=== RISULTATO: {passed} PASS, {failed} FAIL ===");
            report = sb.ToString();
            return failed == 0;
        }
    }
}
