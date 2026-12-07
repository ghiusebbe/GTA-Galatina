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
    /// Veicoli: FBX da Blender con gli assi convertiti all'import.
    /// </summary>
    public class PersonaAnimator : AssetPostprocessor
    {
        const string Folder = "Assets/Salento/Resources/Salento/Persone/";
        const string Clips = Folder + "Clip/";
        const string Controller = Folder + "Persona.controller";
        const string Source = Folder + "giocatore.glb";   // tutti hanno le stesse ossa e le stesse clip

        public override uint GetVersion() => 3;

        void OnPreprocessModel()
        {
            if (assetPath.StartsWith("Assets/Salento/Resources/Salento/Veicoli/"))
                ((ModelImporter)assetImporter).bakeAxisConversion = true;   // FBX da Blender: niente rotazioni sulla radice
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
                var copy = Object.Instantiate(c);
                var s = AnimationUtility.GetAnimationClipSettings(copy);
                s.loopTime = true;
                AnimationUtility.SetAnimationClipSettings(copy, s);
                AssetDatabase.DeleteAsset(Clips + c.name + ".anim");
                AssetDatabase.CreateAsset(copy, Clips + c.name + ".anim");
            }
            AnimationClip Clip(string n) => AssetDatabase.LoadAssetAtPath<AnimationClip>(Clips + n + ".anim");

            // 3. controller
            AssetDatabase.DeleteAsset(Controller);
            var ac = AnimatorController.CreateAnimatorControllerAtPath(Controller);
            ac.AddParameter("Speed", AnimatorControllerParameterType.Float);
            ac.AddParameter("InCar", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Aim", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Punch", AnimatorControllerParameterType.Trigger);
            var sm = ac.layers[0].stateMachine;

            // a piedi: fermo -> cammina -> corre, secondo la velocità (m/s)
            var move = ac.CreateBlendTreeInController("A piedi", out var tree);
            tree.blendParameter = "Speed";
            tree.useAutomaticThresholds = false;
            tree.AddChild(Clip("parado"), 0f);
            tree.AddChild(Clip("andar"), 1.6f);
            tree.AddChild(Clip("correr"), 5.5f);
            sm.defaultState = move;

            var aim = State(sm, "Mira", Clip("apontar"));
            var drive = State(sm, "Guida", Clip("sentar"));
            var punch = State(sm, "Pugno", Clip("empurrar"));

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

            AssetDatabase.SaveAssets();
            Debug.Log($"[Salento] {Controller} creato con {source.Length} animazioni");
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
