using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Persone: i .glb di "Scitizia People" (CC0) in Resources/Salento/Persone, importati da glTFast.
    /// Build() li fa importare con animazioni Mecanim, copia le clip con il loop attivo in Persone/Clip
    /// e crea Persona.controller collegato ai parametri di Ped (Speed, InCar, Aim, Punch). La caduta la fa Ped.
    /// Personaggi della storia: FBX in Resources/Salento/Personaggi (Tools/persona_mpfb.py + Tools/rig_ual.py),
    /// tutti con lo scheletro e le clip della Universal Animation Library di Quaternius -> Personaggio.controller.
    /// Veicoli: FBX da Blender con gli assi convertiti all'import.
    /// </summary>
    public class PersonaAnimator : AssetPostprocessor
    {
        const string Folder = "Assets/Salento/Resources/Salento/Persone/";
        const string Clips = Folder + "Clip/";
        const string Controller = Folder + "Persona.controller";
        const string Source = Folder + "giocatore.glb";   // tutti hanno le stesse ossa e le stesse clip
        const string Heroes = "Assets/Salento/Resources/Salento/Personaggi/";
        const string HeroController = Heroes + "Personaggio.controller";
        const string HeroSource = Heroes + "uccio.fbx";

        public override uint GetVersion() => 10;

        void OnPreprocessModel()
        {
            if (assetPath.StartsWith("Assets/Salento/Resources/Salento/Veicoli/") || assetPath.StartsWith(Heroes))
                ((ModelImporter)assetImporter).bakeAxisConversion = true;   // FBX da Blender: niente rotazioni sulla radice
            if (assetPath.StartsWith(Heroes))
                ((ModelImporter)assetImporter).animationType = ModelImporterAnimationType.Generic;
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Heroes)) return;   // Personaggi/<nome>_tex/*.png scritte da rig_ual.py
            var ti = (TextureImporter)assetImporter;
            ti.maxTextureSize = 1024;
            if (Path.GetFileName(assetPath).ToLower().Contains("norm")) ti.textureType = TextureImporterType.NormalMap;
        }

        void OnPreprocessAnimation()
        {
            if (!assetPath.StartsWith(Heroes)) return;
            var mi = (ModelImporter)assetImporter;
            var clips = mi.defaultClipAnimations;
            foreach (var c in clips)
            {
                c.name = System.Text.RegularExpressions.Regex.Replace(c.name, @"\.\d+$", "");   // Blender esporta "Walk_Loop.001"
                c.loopTime = c.name.Contains("_Loop");   // Walk_Loop, Jog_Fwd_Loop...
            }
            mi.clipAnimations = clips;
        }

        [MenuItem("Salento/Crea animazioni personaggi")]
        public static void Build()
        {
            // 1. glTFast: animazioni Mecanim (di serie sono "Legacy")
            foreach (var path in Directory.GetFiles(Folder, "*.glb").Select(p => p.Replace('\\', '/')))
            {
                var so = new SerializedObject(AssetImporter.GetAtPath(path));
                var method = so.FindProperty("importSettings.animationMethod");
                if (method == null || method.intValue == 2) continue;
                method.intValue = 2;   // GLTFast.AnimationMethod.Mecanim
                so.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            }

            // 2. copie delle clip con il loop (quelle dentro il .glb non si possono modificare)
            var source = AssetDatabase.LoadAllAssetsAtPath(Source).OfType<AnimationClip>().ToArray();
            if (source.Length == 0) { Debug.LogError("[Salento] Nessuna animazione in " + Source); return; }
            Directory.CreateDirectory(Clips);
            foreach (var c in source)
            {
                var copy = UnityEngine.Object.Instantiate(c);
                var s = AnimationUtility.GetAnimationClipSettings(copy);
                s.loopTime = true;
                AnimationUtility.SetAnimationClipSettings(copy, s);
                AssetDatabase.DeleteAsset(Clips + c.name + ".anim");
                AssetDatabase.CreateAsset(copy, Clips + c.name + ".anim");
            }
            AnimationClip Clip(string n) => AssetDatabase.LoadAssetAtPath<AnimationClip>(Clips + n + ".anim");

            // 3. controller
            MakeController(Controller, new[] { (Clip("parado"), 0f), (Clip("andar"), 1.6f), (Clip("correr"), 5.5f) },
                Clip("apontar"), Clip("sentar"), Clip("empurrar"));

            // 4. personaggi della storia (le clip con il loop le imposta OnPreprocessAnimation)
            var hero = AssetDatabase.LoadAllAssetsAtPath(HeroSource).OfType<AnimationClip>()
                .Where(c => !c.name.StartsWith("__preview__")).ToArray();
            AnimationClip H(string n) => hero.FirstOrDefault(c => c.name == n) ?? throw new Exception("[Salento] manca la clip " + n + " in " + HeroSource);
            if (hero.Length == 0) Debug.LogWarning("[Salento] Nessuna animazione in " + HeroSource);
            else MakeController(HeroController,
                new[] { (H("Idle_Loop"), 0f), (H("Walk_Loop"), 1.6f), (H("Jog_Fwd_Loop"), 3.2f), (H("Sprint_Loop"), 5.5f) },
                H("Pistol_Aim_Neutral"), H("Driving_Loop"), H("Punch_Jab"));

            AssetDatabase.SaveAssets();
            Debug.Log($"[Salento] {Controller} ({source.Length} animazioni) e {HeroController} ({hero.Length}) creati");
        }

        /// <summary>Controller collegato a Ped: blend tree a piedi secondo Speed (m/s), mira, guida, pugno.</summary>
        static void MakeController(string path, (AnimationClip clip, float speed)[] feet, Motion aimClip, Motion driveClip, Motion punchClip)
        {
            AssetDatabase.DeleteAsset(path);
            var ac = AnimatorController.CreateAnimatorControllerAtPath(path);
            ac.AddParameter("Speed", AnimatorControllerParameterType.Float);
            ac.AddParameter("InCar", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Aim", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Punch", AnimatorControllerParameterType.Trigger);
            var sm = ac.layers[0].stateMachine;

            var move = ac.CreateBlendTreeInController("A piedi", out var tree);
            tree.blendParameter = "Speed";
            tree.useAutomaticThresholds = false;
            foreach (var (clip, speed) in feet) tree.AddChild(clip, speed);
            sm.defaultState = move;

            var aim = State(sm, "Mira", aimClip);
            var drive = State(sm, "Guida", driveClip);
            var punch = State(sm, "Pugno", punchClip);

            Go(move, aim, "Aim", true); Go(aim, move, "Aim", false);
            foreach (var st in new[] { move, aim })
            {
                Go(st, drive, "InCar", true);
                var t = st.AddTransition(punch);
                t.hasExitTime = false; t.duration = 0.05f;
                t.AddCondition(AnimatorConditionMode.If, 0, "Punch");
            }
            Go(drive, move, "InCar", false);
            var back = punch.AddTransition(move);
            back.hasExitTime = true; back.exitTime = 0.5f; back.duration = 0.1f;
        }

        static AnimatorState State(AnimatorStateMachine sm, string name, Motion m)
        {
            var s = sm.AddState(name);
            s.motion = m;
            return s;
        }

        static void Go(AnimatorState from, AnimatorState to, string param, bool value)
        {
            var t = from.AddTransition(to);
            t.hasExitTime = false;
            t.duration = 0.15f;
            t.AddCondition(value ? AnimatorConditionMode.If : AnimatorConditionMode.IfNot, 0, param);
        }
    }
}
