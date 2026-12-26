using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Salento.Core;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Pipeline animazioni di Salento Stories:
    /// - Personaggi (Uccio, cast e folla Rocketbox/MPFB sullo scheletro Quaternius UAL):
    ///   estrae le clip da uccio.fbx rimuovendo le curve m_LocalPosition sulle ossa diverse da root/DEF-hips,
    ///   cosi' TUTTI i personaggi (alti, bassi, uomini, donne, anziani, anche esportati con --solo-mesh)
    ///   condividono le stesse clip senza deformare spalle/collo.
    ///   Costruisce Personaggio.controller a 2 layer:
    ///     Layer 0 (Base): locomozione (Idle/Walk/Jog/Sprint + CycleOffset), Parla, Accovacciato, Guida, Moto, Morto.
    ///     Layer 1 (UpperBody con AvatarMask): ArmaPronta, Mira, Sparo, PugnoJab/Cross, Colpito, Interagisci.
    /// - Fallback legacy Scitizia People (Resources/Salento/Persone/*.glb) -> Persona.controller.
    /// </summary>
    public class PersonaAnimator : AssetPostprocessor
    {
        const string Folder = "Assets/Salento/Resources/Salento/Persone/";
        const string Clips = Folder + "Clip/";
        const string Controller = Folder + "Persona.controller";
        const string Source = Folder + "giocatore.glb";

        const string Heroes = "Assets/Salento/Resources/Salento/Personaggi/";
        const string HeroClips = Heroes + "Clip/";
        const string HeroMaskPath = Heroes + "UpperBody.mask";
        const string HeroController = Heroes + "Personaggio.controller";
        const string HeroSource = Heroes + "uccio.fbx";
        /// <summary>Tutte le clip sullo scheletro UAL (Tools/libreria_animazioni.py + esporta_animazioni.py): fuori da Resources,
        /// servono solo per estrarre in Personaggi/Clip quelle che uccio.fbx non ha.</summary>
        const string AnimLibrary = "Assets/Salento/Animazioni/animazioni.fbx";

        public override uint GetVersion() => 14;

        void OnPreprocessModel()
        {
            if (assetPath.StartsWith("Assets/Salento/Resources/Salento/Veicoli/") || assetPath.StartsWith(Heroes) || assetPath == AnimLibrary)
                ((ModelImporter)assetImporter).bakeAxisConversion = true;   // FBX da Blender: niente rotazioni sulla radice
            if (assetPath.StartsWith(Heroes) || assetPath == AnimLibrary)
                ((ModelImporter)assetImporter).animationType = ModelImporterAnimationType.Generic;
            // 41 forme del viso per personaggio: con le normali ogni forma pesava su tutti i vertici (7-15 MB a testa,
            // 330 MB in tutto). Senza, restano solo i vertici che si muovono davvero; la bocca si muove uguale.
            if (assetPath.StartsWith(Heroes))
                ((ModelImporter)assetImporter).importBlendShapeNormals = ModelImporterNormals.None;
        }

        void OnPostprocessModel(GameObject modello)
        {
            if (!assetPath.StartsWith(Heroes)) return;
            foreach (var r in modello.GetComponentsInChildren<SkinnedMeshRenderer>(true)) LuceSulCorpo(r.sharedMesh);
        }

        /// <summary>
        /// Le forme arrivano senza normali (vedi sopra). Per la bocca va bene, ma una pancia di dieci centimetri resterebbe in luce come se fosse
        /// piatta: alle sole forme del corpo (Tools/corporature.py) si rifanno qui. Ogni normale gira quanto gira la superficie, così le pieghe restano.
        /// </summary>
        static void LuceSulCorpo(Mesh mesh)
        {
            int quante = mesh != null ? mesh.blendShapeCount : 0;
            if (quante == 0 || !Corpo.Forma(mesh.GetBlendShapeName(quante - 1))) return;
            Vector3[] v = mesh.vertices, n = mesh.normals;
            if (n.Length != v.Length) return;
            // dove finisce una texture i vertici sono doppi: contano come uno, se no si vedrebbe la cucitura
            var punti = new Dictionary<Vector3, int>();
            var punto = new int[v.Length];
            for (int i = 0; i < v.Length; i++)
                if (!punti.TryGetValue(v[i], out punto[i])) { punto[i] = punti.Count; punti.Add(v[i], punto[i]); }
            var facce = mesh.triangles;

            Vector3[] Superficie(Vector3[] p)
            {
                var s = new Vector3[punti.Count];
                for (int i = 0; i < facce.Length; i += 3)
                {
                    int a = facce[i], b = facce[i + 1], c = facce[i + 2];
                    Vector3 f = Vector3.Cross(p[b] - p[a], p[c] - p[a]);       // lunga quanto è grande la faccia: le piccole contano meno
                    s[punto[a]] += f; s[punto[b]] += f; s[punto[c]] += f;
                }
                return s;
            }

            var prima = Superficie(v);
            var forme = new List<(string nome, float peso, Vector3[] dove, Vector3[] luce)>();
            for (int s = 0; s < quante; s++)
                for (int k = 0; k < mesh.GetBlendShapeFrameCount(s); k++)
                {
                    var dove = new Vector3[v.Length];
                    mesh.GetBlendShapeFrameVertices(s, k, dove, null, null);
                    Vector3[] luce = null;
                    if (Corpo.Forma(mesh.GetBlendShapeName(s)))
                    {
                        var dopo = Superficie(v.Select((p, i) => p + dove[i]).ToArray());
                        luce = new Vector3[v.Length];
                        for (int i = 0; i < v.Length; i++)
                        {
                            Vector3 a = prima[punto[i]].normalized, b = dopo[punto[i]].normalized;
                            if (a == Vector3.zero || b == Vector3.zero || Vector3.Angle(a, b) < 0.5f) continue;
                            luce[i] = Quaternion.FromToRotation(a, b) * n[i] - n[i];
                        }
                    }
                    forme.Add((mesh.GetBlendShapeName(s), mesh.GetBlendShapeFrameWeight(s, k), dove, luce));
                }
            mesh.ClearBlendShapes();
            foreach (var f in forme) mesh.AddBlendShapeFrame(f.nome, f.peso, f.dove, f.luce, null);
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Heroes)) return;   // Personaggi/<nome>_tex/*.png scritte da rig_ual.py
            var ti = (TextureImporter)assetImporter;
            ti.maxTextureSize = LatoTexture(assetPath);
            if (Path.GetFileName(assetPath).ToLower().Contains("norm")) ti.textureType = TextureImporterType.NormalMap;
        }

        /// <summary>
        /// Lato massimo in gioco (il PNG resta com'è). A 480 righe, nel primo piano dei dialoghi, 512 e 1024 sono uguali; a 256 si
        /// sfocano i fregi e le mostrine dei carabinieri. Quindi 512 per volti e vestiti di chi parla; 256 per la folla,
        /// per rilievi e riflessi (norm, specular) e per gli oggetti piccoli.
        /// </summary>
        static int LatoTexture(string path)
        {
            string f = Path.GetFileName(path).ToLower();
            bool piccola = path.Contains("/folla_") || f.Contains("norm") || f.Contains("specular") || f.Contains("pistol") || f.Contains("equipment");
            return piccola ? 256 : 512;
        }

        void OnPreprocessAnimation()
        {
            if (!assetPath.StartsWith(Heroes) && assetPath != AnimLibrary) return;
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
            BuildLegacyPeople();
            BuildUnifiedHeroes();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        static void BuildLegacyPeople()
        {
            if (!Directory.Exists(Folder)) return;
            foreach (var path in Directory.GetFiles(Folder, "*.glb").Select(p => p.Replace('\\', '/')))
            {
                var so = new SerializedObject(AssetImporter.GetAtPath(path));
                var method = so.FindProperty("importSettings.animationMethod");
                if (method == null || method.intValue == 2) continue;
                method.intValue = 2;   // GLTFast.AnimationMethod.Mecanim
                so.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            }

            var source = AssetDatabase.LoadAllAssetsAtPath(Source).OfType<AnimationClip>().ToArray();
            if (source.Length == 0) return;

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

            MakeLegacyController(Controller,
                new[] { (Clip("parado"), 0f), (Clip("andar"), 1.6f), (Clip("correr"), 5.5f) },
                Clip("apontar"), Clip("sentar"), Clip("empurrar"));
            Debug.Log($"[Salento] {Controller} ({source.Length} clip legacy) creato");
        }

        static void BuildUnifiedHeroes()
        {
            // prima quelle di uccio.fbx (le stesse di sempre), poi le nuove della libreria
            var rawClips = AssetDatabase.LoadAllAssetsAtPath(HeroSource)
                .Concat(AssetDatabase.LoadAllAssetsAtPath(AnimLibrary)).OfType<AnimationClip>()
                .Where(c => c != null && !c.name.StartsWith("__preview__")).ToArray();
            if (rawClips.Length == 0)
            {
                Debug.LogWarning("[Salento] Nessuna animazione trovata in " + HeroSource);
                return;
            }

            // 1. Estrae le clip UAL condivise, rimuovendo m_LocalPosition dalle ossa non-hips
            //    cosi' ogni corporatura (Rocketbox/MPFB) conserva le proprie proporzioni senza deformarsi.
            Directory.CreateDirectory(HeroClips);
            var shared = new Dictionary<string, AnimationClip>();
            foreach (var src in rawClips)
            {
                string cleanName = System.Text.RegularExpressions.Regex.Replace(src.name, @"\.\d+$", "");
                if (shared.ContainsKey(cleanName)) continue;
                var copy = CreateProportionSafeClip(src, cleanName);
                string dstPath = HeroClips + cleanName + ".anim";
                AssetDatabase.DeleteAsset(dstPath);
                AssetDatabase.CreateAsset(copy, dstPath);
                shared[cleanName] = AssetDatabase.LoadAssetAtPath<AnimationClip>(dstPath);
            }

            AnimationClip Get(string name, string fallback = null)
            {
                if (shared.TryGetValue(name, out var c)) return c;
                if (!string.IsNullOrEmpty(fallback) && shared.TryGetValue(fallback, out var fb)) return fb;
                return null;
            }

            AnimationClip DeiGesti(string id)
            {
                var g = Salento.Core.Gesti.Trova(id);
                var c = g != null ? AssetDatabase.LoadAssetAtPath<AnimationClip>(HeroClips + g.clip + ".anim") : null;
                if (c != null) return c;
                Debug.LogWarning("[Salento] Manca la clip del gesto " + id);
                return null;
            }

            // 2. AvatarMask per UpperBody (busto, braccia, collo, testa)
            var upperMask = BuildUpperBodyMask();

            // 3. Controller modulare a 2 layer
            AssetDatabase.DeleteAsset(HeroController);
            var ac = AnimatorController.CreateAnimatorControllerAtPath(HeroController);

            ac.AddParameter("Speed", AnimatorControllerParameterType.Float);
            ac.AddParameter("Guardia", AnimatorControllerParameterType.Float);
            ac.AddParameter("CycleOffset", AnimatorControllerParameterType.Float);
            ac.AddParameter("InCar", AnimatorControllerParameterType.Bool);
            ac.AddParameter("OnMoto", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Talking", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Crouch", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Swimming", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Dead", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Aim", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Armed", AnimatorControllerParameterType.Bool);
            ac.AddParameter("PunchIndex", AnimatorControllerParameterType.Int);
            ac.AddParameter("Shoot", AnimatorControllerParameterType.Trigger);
            ac.AddParameter("Punch", AnimatorControllerParameterType.Trigger);
            ac.AddParameter("Hit", AnimatorControllerParameterType.Trigger);
            ac.AddParameter("Interact", AnimatorControllerParameterType.Trigger);
            ac.AddParameter("Airborne", AnimatorControllerParameterType.Bool);
            ac.AddParameter("Morte", AnimatorControllerParameterType.Int);

            // --- LAYER 0: BASE (gambe + stati full-body) ---
            var sm = ac.layers[0].stateMachine;

            var move = ac.CreateBlendTreeInController("A piedi", out var tree, 0);
            tree.blendParameter = "Speed";
            tree.useAutomaticThresholds = false;
            var idle = Get("Idle_Loop") ?? throw new Exception("[Salento] manca Idle_Loop in " + HeroSource);
            var walk = Get("Walk_Loop", "Idle_Loop");
            var jog = Get("Jog_Fwd_Loop", "Walk_Loop");
            var sprint = Get("Sprint_Loop", "Jog_Fwd_Loop");
            // da fermo: rilassato, o in guardia (Idle_Loop) per chi ha un'arma in pugno o si batte. La mira è fatta sulla guardia: sulle altre gambe punterebbe di lato
            var fermo = tree.CreateBlendTreeChild(0f);
            fermo.name = "Fermo";
            fermo.blendParameter = "Guardia";
            fermo.useAutomaticThresholds = false;
            fermo.AddChild(DeiGesti("Fermo") ?? idle, 0f);
            fermo.AddChild(idle, 1f);
            tree.AddChild(walk, 1.6f);
            tree.AddChild(jog, 3.2f);
            tree.AddChild(sprint, 5.5f);
            move.cycleOffsetParameterActive = true;
            move.cycleOffsetParameter = "CycleOffset";
            sm.defaultState = move;

            var talkClip = Get("Idle_Talking_Loop", "Idle_Loop");
            var talk = State(sm, "Parla", talkClip);
            talk.cycleOffsetParameterActive = true;
            talk.cycleOffsetParameter = "CycleOffset";

            var crouch = ac.CreateBlendTreeInController("Accovacciato", out var crouchTree, 0);
            crouchTree.blendParameter = "Speed";
            crouchTree.useAutomaticThresholds = false;
            crouchTree.AddChild(Get("Crouch_Idle_Loop", "Idle_Loop"), 0f);
            crouchTree.AddChild(Get("Crouch_Fwd_Loop", "Walk_Loop"), 1.6f);

            var swim = ac.CreateBlendTreeInController("Nuoto", out var swimTree, 0);
            swimTree.blendParameter = "Speed";
            swimTree.useAutomaticThresholds = false;
            swimTree.AddChild(Get("Swim_Idle_Loop", "Idle_Loop"), 0f);
            swimTree.AddChild(Get("Swim_Fwd_Loop", "Walk_Loop"), 2.2f);

            var drive = State(sm, "Guida", Get("Driving_Loop", "Sitting_Idle_Loop"));
            var moto = State(sm, "Moto", Get("Sitting_Idle_Loop", "Driving_Loop"));
            var dead = State(sm, "Morto", Get("Death01", "Idle_Loop"));

            // Transizioni Base Layer
            var toTalk = Go(move, talk, "Talking", true, 0.2f);
            toTalk.AddCondition(AnimatorConditionMode.Less, 0.25f, "Speed");
            Go(talk, move, "Talking", false, 0.2f);
            var talkMove = talk.AddTransition(move);
            talkMove.hasExitTime = false; talkMove.duration = 0.15f;
            talkMove.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");

            Go(move, crouch, "Crouch", true, 0.15f);
            Go(crouch, move, "Crouch", false, 0.15f);

            Go(move, swim, "Swimming", true, 0.2f);
            Go(crouch, swim, "Swimming", true, 0.2f);
            Go(swim, move, "Swimming", false, 0.2f);

            foreach (var st in new[] { move, talk, crouch, swim })
            {
                var toCar = Go(st, drive, "InCar", true, 0.12f);
                toCar.AddCondition(AnimatorConditionMode.IfNot, 0, "OnMoto");
                var toMoto = Go(st, moto, "InCar", true, 0.12f);
                toMoto.AddCondition(AnimatorConditionMode.If, 0, "OnMoto");
            }
            Go(drive, move, "InCar", false, 0.15f);
            Go(moto, move, "InCar", false, 0.15f);

            // Salto / caduta: stacco -> in aria -> atterraggio (Airborne lo imposta Ped)
            var jStart = State(sm, "Salto", Get("Jump_Start", "Idle_Loop"));
            var jLoop = State(sm, "InAria", Get("Jump_Loop", "Idle_Loop"));
            var jLand = State(sm, "Atterra", Get("Jump_Land", "Idle_Loop"));
            Go(move, jStart, "Airborne", true, 0.08f);
            Go(crouch, jStart, "Airborne", true, 0.08f);
            var startToLoop = jStart.AddTransition(jLoop);
            startToLoop.hasExitTime = true; startToLoop.exitTime = 0.85f; startToLoop.duration = 0.1f;
            Go(jStart, jLand, "Airborne", false, 0.06f);
            Go(jLoop, jLand, "Airborne", false, 0.06f);
            var landToMove = jLand.AddTransition(move);
            landToMove.hasExitTime = true; landToMove.exitTime = 0.55f; landToMove.duration = 0.15f;
            Go(jLand, jStart, "Airborne", true, 0.08f);   // salto subito dopo l'atterraggio
            foreach (var st in new[] { jStart, jLoop, jLand })
            {
                Go(st, swim, "Swimming", true, 0.2f);
                var toCar = Go(st, drive, "InCar", true, 0.12f);
                toCar.AddCondition(AnimatorConditionMode.IfNot, 0, "OnMoto");
                var toMoto = Go(st, moto, "InCar", true, 0.12f);
                toMoto.AddCondition(AnimatorConditionMode.If, 0, "OnMoto");
            }

            // due modi di morire: Morte 0 si accascia, 1 vola all'indietro (Hit_Knockback finisce a terra)
            var deadBack = State(sm, "MortoIndietro", Get("Hit_Knockback", "Death01"));
            int nMorte = 0;
            foreach (var d in new[] { dead, deadBack })
            {
                var toDead = sm.AddAnyStateTransition(d);
                toDead.hasExitTime = false;
                toDead.duration = 0.12f;
                toDead.canTransitionToSelf = false;
                toDead.AddCondition(AnimatorConditionMode.If, 0, "Dead");
                toDead.AddCondition(AnimatorConditionMode.Equals, nMorte++, "Morte");
                Go(d, move, "Dead", false, 0.2f); // respawn del giocatore
            }

            // Pose da fermo (Ped.Gesto): ci si entra con CrossFade dal codice, si esce appena si cammina
            foreach (var (nome, clip) in new[] { ("Telefono", "Idle_TalkingPhone_Loop"), ("Braccia", "Idle_FoldArms_Loop"),
                ("Fuma", "Fumare_Loop"), ("Gesticola", "Gesto_Pigna_Loop"), ("Guarda", "Guarda_Loop"), ("Riparati", "Ripararsi_Loop"),
                ("Arrabbiato", "Arrabbiato_Loop"), ("Triste", "Triste_Loop"), ("Disperato", "Disperato_Loop"), ("Ride", "Ride_Loop"),
                ("Implora", "Implora_Loop"), ("No", "Idle_No_Loop") })
            {
                var c = Get(clip);
                if (c == null) continue;
                var st = State(sm, nome, c);
                st.cycleOffsetParameterActive = true;
                st.cycleOffsetParameter = "CycleOffset";
                var t = st.AddTransition(move);
                t.hasExitTime = false; t.duration = 0.25f;
                t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                Go(st, drive, "InCar", true, 0.12f);
            }

            // Mosse una volta sola (Ped.Gesto): finita la clip si torna a piedi (o al posto di guida)
            AnimatorState Colpo(string nome, string clip, AnimatorState poi, float uscita = 0.9f)
            {
                var c = Get(clip);
                if (c == null) return null;
                var st = State(sm, nome, c);
                ExitTo(st, poi, uscita, 0.15f);
                return st;
            }
            Colpo("Calcio", "Calcio", move, 0.85f);
            Colpo("Sorpreso", "Sorpreso", move, 0.95f);
            Colpo("Spallucce", "Spallucce", move, 0.95f);
            Colpo("Si", "Yes", move, 0.9f);
            Colpo("Gancio", "Melee_Hook", move, 0.85f);
            Colpo("Mazzata", "Sword_Regular_A", move, 0.8f);
            Colpo("Scavalca", "ClimbUp_1m_RM", move, 0.92f);
            Colpo("Rotola", "Roll", move, 0.85f);
            Colpo("Esci", "Esci_Auto", move, 0.92f);
            Colpo("ScendeMoto", "Scende_Moto", move, 0.92f);
            Colpo("Entra", "Entra_Auto", drive, 0.95f);
            Colpo("SaleMoto", "Sale_Moto", moto, 0.95f);
            Colpo("Atterrato", "Hit_Knockback", Colpo("Rialzati", "LayToIdle", move, 0.9f) ?? move, 0.97f);

            // I gesti (gesti.json): le clip non vengono da un FBX, le scrive Tools/gesti_rocketbox.py, che fa al controller queste stesse cose
            foreach (var g in Salento.Core.Gesti.Tutti)
            {
                if (g.chi == "fermo") continue;                       // è già dentro "A piedi"
                var c = DeiGesti(g.id);
                if (c == null) continue;
                if (g.chi == "posa")                                  // lo stato c'è già: stessa posa, su gambe normali
                {
                    foreach (var figlio in sm.states) if (figlio.state.name == g.id) figlio.state.motion = c;
                    continue;
                }
                var st = State(sm, g.id, c);
                if (g.Mossa) { ExitTo(st, move, 0.9f, 0.15f); continue; }
                if (g.chi == "attesa") ExitTo(st, move, 1f - 0.3f / g.durata, 0.3f);
                var t = st.AddTransition(move);
                t.hasExitTime = false; t.duration = 0.25f;
                t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                Go(st, drive, "InCar", true, 0.12f);
            }

            // --- LAYER 1: UPPER BODY (mira, sparo, pugno, hit, interazione senza fermare le gambe!) ---
            var upperLayer = new AnimatorControllerLayer
            {
                name = "UpperBody",
                defaultWeight = 1f,
                blendingMode = AnimatorLayerBlendingMode.Override,
                avatarMask = upperMask,
                stateMachine = new AnimatorStateMachine { name = "UpperBody", hideFlags = HideFlags.HideInHierarchy }
            };
            AssetDatabase.AddObjectToAsset(upperLayer.stateMachine, ac);
            ac.AddLayer(upperLayer);
            var usm = upperLayer.stateMachine;

            var empty = State(usm, "Vuoto", null);
            usm.defaultState = empty;
            var armed = State(usm, "ArmaPronta", Get("Pistol_Idle_Loop", "Pistol_Aim_Neutral"));
            var aim = State(usm, "Mira", Get("Pistol_Aim_Neutral", "Pistol_Idle_Loop"));
            var shoot = State(usm, "Sparo", Get("Pistol_Shoot", "Pistol_Aim_Neutral"));
            var jab = State(usm, "PugnoJab", Get("Punch_Jab"));
            var cross = State(usm, "PugnoCross", Get("Punch_Cross", "Punch_Jab"));
            var hit = State(usm, "Colpito", Get("Hit_Chest", "Hit_Head"));
            var interact = State(usm, "Interagisci", Get("Interact", "PickUp_Table"));

            // Vuoto <-> ArmaPronta <-> Mira
            var toArmed = Go(empty, armed, "Armed", true, 0.14f);
            toArmed.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            toArmed.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            toArmed.AddCondition(AnimatorConditionMode.IfNot, 0, "Swimming");
            toArmed.AddCondition(AnimatorConditionMode.IfNot, 0, "Aim");
            Go(armed, empty, "Armed", false, 0.14f);
            Go(armed, empty, "InCar", true, 0.1f);
            Go(armed, empty, "Swimming", true, 0.1f);
            Go(armed, empty, "Dead", true, 0.1f);

            foreach (var st in new[] { empty, armed })
            {
                var toAim = Go(st, aim, "Aim", true, 0.1f);
                toAim.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
                toAim.AddCondition(AnimatorConditionMode.IfNot, 0, "Swimming");
                toAim.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            }
            var aimToArmed = Go(aim, armed, "Aim", false, 0.12f);
            aimToArmed.AddCondition(AnimatorConditionMode.If, 0, "Armed");
            var aimToEmpty = Go(aim, empty, "Aim", false, 0.12f);
            aimToEmpty.AddCondition(AnimatorConditionMode.IfNot, 0, "Armed");
            Go(aim, empty, "InCar", true, 0.1f);
            Go(aim, empty, "Swimming", true, 0.1f);
            Go(aim, empty, "Dead", true, 0.1f);

            // Trigger UpperBody (da AnyState filtrati su !InCar e !Dead)
            var tShoot = usm.AddAnyStateTransition(shoot);
            tShoot.hasExitTime = false; tShoot.duration = 0.04f; tShoot.canTransitionToSelf = true;
            tShoot.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
            tShoot.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            tShoot.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            ExitTo(shoot, aim, 0.78f, 0.08f, ("Aim", true));
            ExitTo(shoot, armed, 0.78f, 0.1f, ("Aim", false), ("Armed", true));
            ExitTo(shoot, empty, 0.78f, 0.1f, ("Aim", false), ("Armed", false));

            var tJab = usm.AddAnyStateTransition(jab);
            tJab.hasExitTime = false; tJab.duration = 0.05f; tJab.canTransitionToSelf = true;
            tJab.AddCondition(AnimatorConditionMode.If, 0, "Punch");
            tJab.AddCondition(AnimatorConditionMode.Equals, 0, "PunchIndex");
            tJab.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            tJab.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            ExitTo(jab, empty, 0.72f, 0.1f);

            var tCross = usm.AddAnyStateTransition(cross);
            tCross.hasExitTime = false; tCross.duration = 0.05f; tCross.canTransitionToSelf = true;
            tCross.AddCondition(AnimatorConditionMode.If, 0, "Punch");
            tCross.AddCondition(AnimatorConditionMode.Equals, 1, "PunchIndex");
            tCross.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            tCross.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            ExitTo(cross, empty, 0.72f, 0.1f);

            var tHit = usm.AddAnyStateTransition(hit);
            tHit.hasExitTime = false; tHit.duration = 0.05f; tHit.canTransitionToSelf = true;
            tHit.AddCondition(AnimatorConditionMode.If, 0, "Hit");
            tHit.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            tHit.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            ExitTo(hit, aim, 0.75f, 0.1f, ("Aim", true));
            ExitTo(hit, empty, 0.75f, 0.12f, ("Aim", false));

            var tInteract = usm.AddAnyStateTransition(interact);
            tInteract.hasExitTime = false; tInteract.duration = 0.08f; tInteract.canTransitionToSelf = false;
            tInteract.AddCondition(AnimatorConditionMode.If, 0, "Interact");
            tInteract.AddCondition(AnimatorConditionMode.IfNot, 0, "InCar");
            tInteract.AddCondition(AnimatorConditionMode.IfNot, 0, "Dead");
            ExitTo(interact, empty, 0.85f, 0.12f);

            // In auto o morto: UpperBody torna sempre a Vuoto
            foreach (var st in new[] { shoot, jab, cross, hit, interact })
            {
                Go(st, empty, "Dead", true, 0.06f);
                Go(st, empty, "InCar", true, 0.06f);
            }

            Debug.Log($"[Salento] {HeroController} a 2 layer creato con {shared.Count} clip UAL condivise (proportion-safe).");
        }

        /// <summary>
        /// Clona una clip UAL eliminando m_LocalPosition sulle ossa diverse da root/DEF-hips
        /// cosi' la stessa clip funziona su qualsiasi proporzione corporea senza deformare spalle/collo.
        /// </summary>
        static AnimationClip CreateProportionSafeClip(AnimationClip src, string cleanName)
        {
            var copy = new AnimationClip { name = cleanName, frameRate = src.frameRate };
            var bindings = AnimationUtility.GetCurveBindings(src);
            foreach (var b in bindings)
            {
                bool isPos = b.propertyName.StartsWith("m_LocalPosition");
                if (isPos && !IsRootOrHipsPath(b.path)) continue;
                // clip *_RM: lo spostamento lo fa Ped (scavalcare), la radice resta ferma
                if (isPos && cleanName.EndsWith("_RM") && (b.path.EndsWith("/root") || b.path == "root")) continue;
                var curve = AnimationUtility.GetEditorCurve(src, b);
                if (curve != null) AnimationUtility.SetEditorCurve(copy, b, curve);
            }
            var settings = AnimationUtility.GetAnimationClipSettings(src);
            settings.loopTime = cleanName.Contains("_Loop");
            AnimationUtility.SetAnimationClipSettings(copy, settings);
            return copy;
        }

        static bool IsRootOrHipsPath(string path)
        {
            if (string.IsNullOrEmpty(path)) return true;
            string leaf = path.Contains("/") ? path.Substring(path.LastIndexOf('/') + 1) : path;
            return leaf == "Armature" || leaf == "root" || leaf == "DEF-hips";
        }

        /// <summary>Costruisce UpperBody.mask dalla gerarchia reale di uccio.fbx (attiva da DEF-spine.001 in su).</summary>
        static AvatarMask BuildUpperBodyMask()
        {
            AssetDatabase.DeleteAsset(HeroMaskPath);
            var mask = new AvatarMask();
            var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(HeroSource);
            if (fbx != null)
            {
                var paths = new List<string>();
                CollectPaths(fbx.transform, "", paths);
                mask.transformCount = paths.Count;
                for (int i = 0; i < paths.Count; i++)
                {
                    string p = paths[i];
                    bool upper = p.Contains("DEF-spine") || p.Contains("DEF-neck") || p.Contains("DEF-head")
                              || p.Contains("DEF-shoulder") || p.Contains("DEF-upper_arm") || p.Contains("DEF-forearm")
                              || p.Contains("DEF-hand") || p.Contains("DEF-f_") || p.Contains("DEF-thumb");
                    mask.SetTransformPath(i, p);
                    mask.SetTransformActive(i, upper);
                }
            }
            AssetDatabase.CreateAsset(mask, HeroMaskPath);
            return AssetDatabase.LoadAssetAtPath<AvatarMask>(HeroMaskPath);
        }

        static void CollectPaths(Transform t, string prefix, List<string> outPaths)
        {
            foreach (Transform child in t)
            {
                string path = string.IsNullOrEmpty(prefix) ? child.name : prefix + "/" + child.name;
                outPaths.Add(path);
                CollectPaths(child, path, outPaths);
            }
        }

        static void MakeLegacyController(string path, (AnimationClip clip, float speed)[] feet, Motion aimClip, Motion driveClip, Motion punchClip)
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

        static AnimatorStateTransition Go(AnimatorState from, AnimatorState to, string param, bool value, float duration = 0.15f)
        {
            var t = from.AddTransition(to);
            t.hasExitTime = false;
            t.duration = duration;
            t.AddCondition(value ? AnimatorConditionMode.If : AnimatorConditionMode.IfNot, 0, param);
            return t;
        }

        static void ExitTo(AnimatorState from, AnimatorState to, float exitTime, float duration, params (string param, bool val)[] conds)
        {
            var t = from.AddTransition(to);
            t.hasExitTime = true;
            t.exitTime = exitTime;
            t.duration = duration;
            foreach (var (p, v) in conds)
                t.AddCondition(v ? AnimatorConditionMode.If : AnimatorConditionMode.IfNot, 0, p);
        }
    }
}
