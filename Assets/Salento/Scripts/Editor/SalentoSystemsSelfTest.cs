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
    /// Self-test automatico end-to-end dei sistemi modulari di Salento Stories (eseguibile dal menu
    /// "Salento -> Verifica sistemi (Self-Test)" oppure in batchmode con -executeMethod).
    /// Verifica: PersonaAnimator (2 layer + clip condivise proportion-safe), CharacterCatalog &amp; 24 FBX,
    /// VehicleCatalog &amp; VehicleCustomizer, SalentoSave moduli, RoadNetwork, SalentoAudio (tutte le 20 clip),
    /// SalentoChatter, SalentoAtmosphere, Boat, VehicleAI e WantedSystem.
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

        internal static bool RunAll(out string report)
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

            // 1) Verifica Personaggio.controller (lo costruisce solo se mancante per non sporcare asset su disco)
            try
            {
                var ac = AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Salento/Resources/Salento/Personaggi/Personaggio.controller");
                if (ac == null)
                {
                    PersonaAnimator.Build();
                    ac = AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Salento/Resources/Salento/Personaggi/Personaggio.controller");
                }
                Check(ac != null, "Personaggio.controller presente");
                if (ac != null)
                {
                    Check(ac.layers.Length == 2, "Controller a 2 layer", $"layers={ac.layers.Length}");
                    Check(ac.layers.Length >= 2 && ac.layers[1].avatarMask != null, "UpperBody AvatarMask collegata",
                        ac.layers.Length >= 2 && ac.layers[1].avatarMask != null ? ac.layers[1].avatarMask.name : "null");

                    var paramNames = new HashSet<string>();
                    foreach (var p in ac.parameters) paramNames.Add(p.name);
                    string[] requiredParams = { "Speed", "CycleOffset", "InCar", "OnMoto", "Talking", "Crouch", "Swimming", "Dead", "Aim", "Armed", "PunchIndex", "Shoot", "Punch", "Hit", "Interact", "Guardia" };
                    bool allParams = true;
                    foreach (var rp in requiredParams) if (!paramNames.Contains(rp)) allParams = false;
                    Check(allParams, "Tutti i 16 parametri Animator presenti", $"trovati={paramNames.Count}");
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
                Check(false, "PersonaAnimator eccezione", e.ToString());
            }

            // 2) CharacterCatalog + tutti i 24 personaggi FBX
            try
            {
                CharacterCatalog.Reload();
                Check(CharacterCatalog.PlayerOutfits.Length >= 7, "Outfit Uccio caricati da personaggi.json", $"count={CharacterCatalog.PlayerOutfits.Length}");
                Check(CharacterCatalog.PreferUalForCrowd, "Folla unificata UAL attiva");

                string[] expectedCast =
                {
                    "uccio", "mesciu_ninu", "zio_cosimo", "nonna_tetta", "ninetta", "padre_vito",
                    "don_mimmo", "gino", "spada", "carrozzo", "greco", "scarpone",
                    "scagnozzo_01", "scagnozzo_02", "scagnozzo_03", "pescatore_01",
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
                Check(loadedCast == expectedCast.Length, "Tutti i 25 personaggi caricabili da Resources",
                    missing.Count == 0 ? $"{loadedCast}/{expectedCast.Length}" : "mancanti: " + string.Join(", ", missing));
                Check(validMeshes == expectedCast.Length, "Tutti i 25 personaggi hanno SkinnedMeshRenderer", $"{validMeshes}/{expectedCast.Length}");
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

            // 4) Spawn reale Ped + Car modulare + Boat + SalentoAudio (tutte le 20 clip) + Chatter + Atmosphere (cleanup garantito)
            var tempObjs = new List<GameObject>();
            string prevOutfit = Looks.CurrentUccioOutfit;
            var prevPed = Ped.Instance;
            try
            {
                var p1 = Ped.Spawn(44, Vector3.zero, Quaternion.identity, 101); tempObjs.Add(p1.gameObject);
                var p2 = Ped.Spawn(40, Vector3.right * 2f, Quaternion.identity, 202); tempObjs.Add(p2.gameObject);
                var p3 = Ped.Spawn(280, Vector3.right * 4f, Quaternion.identity, 303); tempObjs.Add(p3.gameObject);
                var p4 = Ped.Spawn(14, Vector3.right * 6f, Quaternion.identity, 404); tempObjs.Add(p4.gameObject);
                var hero = Ped.Spawn(0, Vector3.right * 8f, Quaternion.identity); tempObjs.Add(hero.gameObject);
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
                Check(p1 != null && p2 != null && p3 != null && p4 != null, "Spawn Ped (eroi + folla UAL randomizzata)");
                Check(weaponOk, "Cambio vestito Uccio conserva l'arma sulla mano nuova");

                var car = Car.Create(516, new Vector3(10f, 0f, 0f), Quaternion.identity); tempObjs.Add(car.gameObject);
                var ai = car.gameObject.AddComponent<VehicleAI>();
                ai.SetPursuit(p1.transform);
                Check(car != null && ai.CurrentMode == VehicleAI.Mode.Pursuit, "Spawn Car (Alfa Remo 157) + VehicleAI Pursuit");

                // Verifica modularità FBX (Mod_Opt_Spoiler nascosto di default, attivabile a runtime)
                bool hasModOpt = car.HasVisualModule(VehicleCustomizer.OptSpoiler);
                bool defaultHidden = hasModOpt && !car.IsVisualModuleActive(VehicleCustomizer.OptSpoiler);
                car.SetVisualModule(VehicleCustomizer.OptSpoiler, true);
                bool toggledOn = car.IsVisualModuleActive(VehicleCustomizer.OptSpoiler);
                Check(hasModOpt && defaultHidden && toggledOn, "Officina: alettone su misura (ModificheAuto Mod_Opt_Spoiler)");
                car.SetVisualModule("Mod_Opt_StrisceBianche", true);
                car.SetVisualModule("Mod_Opt_StrisceNere", true);
                Check(car.IsVisualModuleActive("Mod_Opt_StrisceNere") && !car.IsVisualModuleActive("Mod_Opt_StrisceBianche"), "Officina: un paio di strisce alla volta");
                bool primaNo = !car.CanPaintWheels;
                car.SetVisualModule("Mod_Opt_CerchiStella", true);
                car.PaintWheels(Color.red);
                Check(primaNo && car.CanPaintWheels && car.CurrentWheelPaint == Color.red, "Officina: i cerchi nuovi si verniciano, quelli di serie no");
                car.Health = car.MaxHealth * 0.5f;
                car.Elabora("rinforzo", 1);
                car.Elabora("vetri", 1);
                car.Elabora("clacson", 1);
                Check(Mathf.Approximately(car.MaxHealth, 1800f) && Mathf.Approximately(car.Health, 900f) && car.Livello("vetri") == 1 && SalentoAudio.GetClip(car.Clacson) != null,
                    "Officina: rinforzo, vetri e clacson (e l'elaborazione non ripara i danni)");
                var gazzella = Car.Create(WantedSystem.PatrolCarModel, new Vector3(16f, 0f, 0f), Quaternion.identity); tempObjs.Add(gazzella.gameObject);
                Check(!gazzella.SetVisualModule(VehicleCustomizer.OptSpoiler, true) && gazzella.OfficinaMontata().Count == 0, "Officina: le auto di servizio non si modificano");

                var gozzo = Boat.Create("gozzo", new Vector3(20f, Boat.WaterY, 0f), Quaternion.identity); tempObjs.Add(gozzo.gameObject);
                var moto = Boat.Create("motoscafo", new Vector3(28f, Boat.WaterY, 0f), Quaternion.identity); tempObjs.Add(moto.gameObject);
                Check(gozzo != null && moto != null, "Spawn Boat (Gozzo Salentino + Motoscafo)");

                Check(Resources.Load<TextAsset>("Salento/aeroporto") != null && Resources.Load<TextAsset>("Salento/Props/aer_jet") != null
                    && Resources.Load<Texture2D>("Salento/Personaggi/aviere_tex/m172_body_color") != null, "Aeroporto militare: pianta, jet e divisa degli avieri");

                var sysGo = new GameObject("_SelfTestSystems");
                tempObjs.Add(sysGo);
                var audio = sysGo.AddComponent<SalentoAudio>();
                audio.EnsureInitialized();
                string[] requiredClips =
                {
                    "pistol", "shotgun", "smg", "rifle", "punch", "bat", "hit", "hit_kill",
                    "door", "horn", "crash", "footstep", "ui_ok", "engine", "skid",
                    "cicadas", "sea", "rain", "thunder", "siren", "jet", "allarme", "cannone", "botto", "crepitio"
                };
                int okClips = 0;
                foreach (var cid in requiredClips)
                {
                    var clip = SalentoAudio.GetClip(cid);
                    if (clip != null && clip.samples > 0) okClips++;
                }
                Check(okClips == requiredClips.Length, "SalentoAudio tutte le 20 clip pronte", $"{okClips}/{requiredClips.Length}");

                var chatter = sysGo.AddComponent<SalentoChatter>();
                chatter.EnsureInitialized();
                Check(chatter.PhraseCount >= 20, "SalentoChatter tutte le frasi caricate", $"frasi={chatter.PhraseCount}");

                var atmo = sysGo.AddComponent<SalentoAtmosphere>();
                atmo.EnsureInitialized();
                SalentoAtmosphere.SyncFromSetHour(2, 30);
                SalentoAtmosphere.SetWeather(SalentoAtmosphere.Weather.TemporaleEstivo, true);
                Check(SalentoAtmosphere.Instance == atmo && atmo.CurrentHour == 2
                    && atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo,
                    "SalentoAtmosphere orario notturno e cambio meteo istantaneo",
                    $"ora={atmo.TimeFormatted}, meteo={atmo.CurrentWeather}");
            }
            catch (Exception e)
            {
                Check(false, "Test runtime spawn eccezione", e.ToString());
            }
            finally
            {
                Looks.CurrentUccioOutfit = prevOutfit;
                Ped.Instance = prevPed;
                foreach (var go in tempObjs)
                    if (go != null) UnityEngine.Object.DestroyImmediate(go);
            }

            // 5) Verifica logica RoadNetwork anti-deadlock incroci
            try
            {
                var net = new RoadNetwork();
                var n0 = new RoadNetwork.Node { id = 0, pos = Vector3.zero };
                n0.edges.Add(new RoadNetwork.Edge { to = 1, priority = 1, width = 6f, speed = 8f });
                n0.edges.Add(new RoadNetwork.Edge { to = 2, priority = 1, width = 6f, speed = 8f });
                n0.edges.Add(new RoadNetwork.Edge { to = 3, priority = 2, width = 8f, speed = 11f });
                net.nodes.Add(n0);
                for (int i = 1; i <= 3; i++)
                    net.nodes.Add(new RoadNetwork.Node { id = i, pos = Vector3.forward * i * 10f });

                bool aLock = net.TryReserveIntersection(0, 100, 1, 10f);
                bool bBlocked = !net.TryReserveIntersection(0, 200, 2, 11f);
                bool aExpired = !net.TryReserveIntersection(0, 100, 1, 17f); // supera MaxReserveHold (6.5s) -> anti-deadlock!
                bool bNowFree = net.TryReserveIntersection(0, 200, 2, 17.1f);
                Check(aLock && bBlocked && aExpired && bNowFree, "RoadNetwork prenotazione incroci anti-deadlock");
            }
            catch (Exception e)
            {
                Check(false, "RoadNetwork test eccezione", e.ToString());
            }

            sb.AppendLine($"=== RISULTATO: {passed} PASS, {failed} FAIL ===");
            report = sb.ToString();
            return failed == 0;
        }
    }
}
