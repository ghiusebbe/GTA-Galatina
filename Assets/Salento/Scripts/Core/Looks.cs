using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Aspetto di persone e veicoli: persone CC0 (.glb Scitizia People) e veicoli di Modelli/veicoli.py, in Resources/Salento/Persone e /Veicoli
    /// (veicolo: Veicoli/&lt;model&gt; o Veicoli/&lt;tipo&gt;); se mancano, una forma semplice
    /// fatta di primitive. Stesso schema dei monumenti in LandmarkBuilder.
    /// Prefab di persona: piedi in (0,0,0), alto ~1,75 m, guarda verso +Z; se ha un Animator riceve il float "Speed".
    /// Prefab di veicolo: base in (0,0,0), muso verso +Z; le ruote (se vuoi che girino) si chiamano Ruota0..3
    /// (ant. sx, ant. dx, post. sx, post. dx). Niente collider nei prefab: li mette il codice.
    /// </summary>
    public static class Looks
    {
        static readonly SalentoMaterials s_mat = new SalentoMaterials();

        public static Material Material(string name, Color c) => s_mat.Get(name, c);

        static readonly Color[] Shirts =
        {
            new Color(0.85f, 0.85f, 0.82f), new Color(0.2f, 0.3f, 0.55f), new Color(0.55f, 0.15f, 0.15f), new Color(0.15f, 0.15f, 0.15f),
            new Color(0.35f, 0.5f, 0.3f), new Color(0.8f, 0.65f, 0.35f), new Color(0.45f, 0.35f, 0.6f), new Color(0.9f, 0.5f, 0.4f)
        };
        static readonly Color[] Pants = { new Color(0.2f, 0.22f, 0.3f), new Color(0.15f, 0.15f, 0.15f), new Color(0.45f, 0.4f, 0.32f), new Color(0.3f, 0.3f, 0.32f) };
        static readonly Color[] Skins = { new Color(0.93f, 0.78f, 0.65f), new Color(0.82f, 0.64f, 0.5f), new Color(0.65f, 0.47f, 0.35f) };
        static readonly Color[] Paints =
        {
            new Color(0.9f, 0.9f, 0.88f), new Color(0.7f, 0.1f, 0.1f), new Color(0.15f, 0.25f, 0.5f), new Color(0.2f, 0.2f, 0.22f),
            new Color(0.6f, 0.6f, 0.62f), new Color(0.3f, 0.45f, 0.3f), new Color(0.85f, 0.75f, 0.45f), new Color(0.35f, 0.55f, 0.75f)
        };

        static readonly System.Collections.Generic.Dictionary<string, RuntimeAnimatorController> s_heroCtrls = new();

        /// <summary>Vestiti disponibili per Uccio (letti da Resources/Salento/personaggi.json).</summary>
        public static (string id, string label)[] UccioOutfits => CharacterCatalog.PlayerOutfits;

        public static string CurrentUccioOutfit { get; set; } = "uccio";

        static bool? s_hasSharedClips;

        static RuntimeAnimatorController HeroControllerFor(string resourcePath)
        {
            if (s_heroCtrls.TryGetValue(resourcePath, out var cached)) return cached;
            var baseCtrl = Resources.Load<RuntimeAnimatorController>("Salento/Personaggi/Personaggio");
            if (baseCtrl == null) return null;

            // Se esistono le clip UAL condivise proportion-safe (generate da PersonaAnimator.Build in Personaggi/Clip/),
            // tutti i personaggi UAL (inclusi gli FBX leggeri --solo-mesh) usano direttamente il controller unificato!
            if (!s_hasSharedClips.HasValue)
                s_hasSharedClips = Resources.Load<AnimationClip>("Salento/Personaggi/Clip/Idle_Loop") != null;
            if (s_hasSharedClips.Value)
            {
                s_heroCtrls[resourcePath] = baseCtrl;
                return baseCtrl;
            }

            // Compatibilità prima che venga lanciato "Salento -> Crea animazioni personaggi":
            // usa le clip interne dell'FBX tramite OverrideController se presenti.
            var ownClips = Resources.LoadAll<AnimationClip>(resourcePath);
            if (ownClips != null && ownClips.Length > 0)
            {
                var byName = new System.Collections.Generic.Dictionary<string, AnimationClip>();
                foreach (var c in ownClips)
                    if (c != null && !c.name.StartsWith("__preview__") && !byName.ContainsKey(c.name))
                        byName[c.name] = c;

                var ov = new AnimatorOverrideController(baseCtrl);
                var pairs = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<AnimationClip, AnimationClip>>();
                ov.GetOverrides(pairs);
                bool replacedAny = false;
                for (int i = 0; i < pairs.Count; i++)
                {
                    if (pairs[i].Key != null && byName.TryGetValue(pairs[i].Key.name, out var clip) && clip != pairs[i].Key)
                    {
                        pairs[i] = new System.Collections.Generic.KeyValuePair<AnimationClip, AnimationClip>(pairs[i].Key, clip);
                        replacedAny = true;
                    }
                }
                if (replacedAny)
                {
                    ov.ApplyOverrides(pairs);
                    s_heroCtrls[resourcePath] = ov;
                    return ov;
                }
                Object.Destroy(ov);
            }
            s_heroCtrls[resourcePath] = baseCtrl;
            return baseCtrl;
        }

        /// <summary>Cambia al volo il vestito di Uccio (Ped.Instance) mantenendo posizione e animazioni.</summary>
        public static bool SetPlayerOutfit(string outfit)
        {
            if (string.IsNullOrEmpty(outfit)) outfit = "uccio";
            string res = CharacterCatalog.OutfitResource(outfit);
            if (CharacterCatalog.LoadPrefab(res) == null) return false;
            CurrentUccioOutfit = outfit;
            if (PlayerModel == 0) RebuildPlayerLook();   // se si gioca con Gino il vestito resta da parte per quando torna Uccio
            return true;
        }

        /// <summary>Con chi si gioca: 0 = Uccio, 7 = Gino (dal finale della storia). Vale il "model" di personaggi.json.</summary>
        public static int PlayerModel { get; set; }

        /// <summary>Il nome con cui le missioni chiamano il giocatore nelle battute ("Uccio", "Gino").</summary>
        public static string PlayerName
        {
            get
            {
                if (PlayerModel == 0) return "Uccio";
                var e = CharacterCatalog.GetCharacter(PlayerModel);
                return e != null && !string.IsNullOrEmpty(e.nome) ? e.nome.Split(' ')[0] : "Uccio";
            }
        }

        /// <summary>Cambia il personaggio con cui si gioca (passo "playAs" delle missioni): stesso corpo, altro aspetto.</summary>
        public static bool SetPlayerCharacter(int model)
        {
            if (model < 0) model = 0;
            if (model != 0 && CharacterCatalog.GetCharacter(model) == null) return false;
            if (model == PlayerModel) return true;
            PlayerModel = model;
            RebuildPlayerLook();
            return true;
        }

        static void RebuildPlayerLook()
        {
            var ped = Ped.Instance;
            if (ped == null) return;
            var old = ped.transform.Find("Aspetto");
            if (old != null)
            {
                old.name = "Aspetto_Old";
                SalentoWorld.SafeDestroy(old.gameObject);
            }
            Person(PlayerModel, ped.transform);
            ped.RefreshAnimator();
            // dentro un'auto chiusa il corpo resta nascosto nell'abitacolo
            if (ped.IsInVehicle && !ped.CurrentVehicle.ShowsDriver)
                foreach (var ren in ped.GetComponentsInChildren<Renderer>()) ren.enabled = false;
        }

        public static Transform Person(int model, Transform parent, int variantSeed = 0)
        {
            return Person(model, parent, variantSeed, out _);
        }

        public static Transform Person(int model, Transform parent, int variantSeed, out CharacterRandomizer.AppliedProfile profile)
        {
            profile = new CharacterRandomizer.AppliedProfile { heightScale = 1f, widthScale = 1f, speedScale = 1f };

            // 1) Giocatore (model 0): outfit attivo da personaggi.json
            if (model == 0)
            {
                string outfitRes = CharacterCatalog.OutfitResource(CurrentUccioOutfit);
                var hero = CharacterCatalog.LoadPrefab(outfitRes);
                if (hero != null) return SpawnUalPerson(hero, outfitRes, parent);
            }

            // 2) Personaggio definito in personaggi.json (eroi, comprimari, scagnozzi)
            var entry = CharacterCatalog.GetCharacter(model);
            if (entry != null)
            {
                string chosenRes = null;
                GameObject prefab = CharacterCatalog.LoadPrefab(entry.risorsa);
                if (prefab != null) chosenRes = entry.risorsa;
                else if (!string.IsNullOrEmpty(entry.fallbackRisorsa))
                {
                    prefab = CharacterCatalog.LoadPrefab(entry.fallbackRisorsa);
                    if (prefab != null) chosenRes = entry.fallbackRisorsa;
                }

                var arch = CharacterCatalog.GetArchetype(entry.archetipo);
                // chi è "randomizza" (carabinieri, scagnozzi, paesani) pesca ogni volta una faccia diversa dall'archetipo;
                // senza seme ne sceglie uno a caso, se no tutti i carabinieri sarebbero lo stesso uomo
                if (variantSeed == 0 && entry.randomizza) variantSeed = UnityEngine.Random.Range(1, 1 << 30);
                if (prefab == null || entry.randomizza)
                {
                    var pool = CharacterCatalog.AvailableResources(arch);
                    if (pool != null && pool.Count > 0)
                    {
                        int idx = Mathf.Abs((variantSeed != 0 ? variantSeed : model * 7919) + 31) % pool.Count;
                        chosenRes = pool[idx];
                        prefab = CharacterCatalog.LoadPrefab(chosenRes);
                    }
                }

                if (prefab != null)
                {
                    var t = SpawnUalPerson(prefab, chosenRes, parent);
                    profile = CharacterRandomizer.Apply(t, model, entry, arch, variantSeed != 0 ? variantSeed : model * 9973);
                    profile.donna = CharacterCatalog.Donna(chosenRes);
                    return t;
                }
            }

            // 3) Folla unificata UAL (stessa qualità di Uccio) quando abilitata in personaggi.json
            int h = Mathf.Abs((variantSeed != 0 ? variantSeed : model) * 7919 + 13);
            if (CharacterCatalog.PreferUalForCrowd)
            {
                var arch = CharacterCatalog.PickCrowdArchetype(h);
                var pool = CharacterCatalog.AvailableResources(arch);
                if (pool != null && pool.Count > 0)
                {
                    string res = pool[(h / 7) % pool.Count];
                    var prefabUal = CharacterCatalog.LoadPrefab(res);
                    if (prefabUal != null)
                    {
                        var t = SpawnUalPerson(prefabUal, res, parent);
                        profile = CharacterRandomizer.Apply(t, model, null, arch, h);
                        profile.donna = CharacterCatalog.Donna(res);
                        return t;
                    }
                }
            }

            // 4) Fallback legacy (Scitizia People in Resources/Salento/Persone)
            var legacy = PersonPrefab(model, h);
            if (legacy != null)
            {
                var t = Spawn(legacy, parent);
                var anim = t.GetComponentInChildren<Animator>() ?? t.gameObject.AddComponent<Animator>();
                if (anim.runtimeAnimatorController == null)
                    anim.runtimeAnimatorController = Resources.Load<RuntimeAnimatorController>("Salento/Persone/Persona");
                anim.applyRootMotion = false;
                profile = CharacterRandomizer.Apply(t, model, entry, null, h);
                return t;
            }

            var root = new GameObject("Aspetto").transform;
            root.SetParent(parent, false);
            var skin = Mat("pelle" + h % Skins.Length, Skins[h % Skins.Length]);
            var shirt = Mat("maglia" + h % Shirts.Length, Shirts[(h / 3) % Shirts.Length]);
            var pants = Mat("pantaloni" + h % Pants.Length, Pants[(h / 5) % Pants.Length]);
            Prim(PrimitiveType.Cube, root, new Vector3(-0.1f, 0.42f, 0), new Vector3(0.16f, 0.84f, 0.18f), pants);
            Prim(PrimitiveType.Cube, root, new Vector3(0.1f, 0.42f, 0), new Vector3(0.16f, 0.84f, 0.18f), pants);
            Prim(PrimitiveType.Cube, root, new Vector3(0, 1.15f, 0), new Vector3(0.44f, 0.62f, 0.24f), shirt);
            Prim(PrimitiveType.Cube, root, new Vector3(-0.29f, 1.12f, 0), new Vector3(0.12f, 0.6f, 0.14f), shirt);
            Prim(PrimitiveType.Cube, root, new Vector3(0.29f, 1.12f, 0), new Vector3(0.12f, 0.6f, 0.14f), shirt);
            Prim(PrimitiveType.Sphere, root, new Vector3(0, 1.6f, 0), new Vector3(0.26f, 0.28f, 0.26f), skin);
            Prim(PrimitiveType.Cube, root, new Vector3(0, 1.62f, 0.12f), new Vector3(0.1f, 0.05f, 0.04f), Mat("occhi", new Color(0.1f, 0.1f, 0.1f)));
            return root;
        }

        static Transform SpawnUalPerson(GameObject prefab, string resourcePath, Transform parent)
        {
            var t = Spawn(prefab, parent);
            var anim = t.GetComponentInChildren<Animator>() ?? t.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = HeroControllerFor(resourcePath);
            anim.applyRootMotion = false;
            return t;
        }

        public static Transform Vehicle(int model, VehicleSpec s, Transform parent)
        {
            var prefab = Resources.Load<GameObject>("Salento/Veicoli/" + model) ?? Resources.Load<GameObject>("Salento/Veicoli/" + s.kind);
            if (prefab != null)
            {
                var t = Spawn(prefab, parent);
                PolishVehicle(t);
                Tint(t, "vernice", Paints[Random.Range(0, Paints.Length)]);   // ogni auto il suo colore
                VehicleCustomizer.ApplyDefaults(t);                          // nasconde Mod_Opt_* sui mezzi di serie
                return t;
            }

            int h = Mathf.Abs(model * 104729 + 7);
            var root = new GameObject("Aspetto").transform;
            root.SetParent(parent, false);
            var paint = Mat("vernice" + h % Paints.Length, Paints[h % Paints.Length]);
            var glass = Mat("vetro_auto", new Color(0.25f, 0.35f, 0.4f));
            var tyre = Mat("gomma", new Color(0.08f, 0.08f, 0.08f));
            Vector3 z = s.size;
            float r = s.wheelRadius, floor = r + 0.15f;

            switch (s.kind)
            {
                case "moto":
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + 0.25f, 0), new Vector3(0.35f, 0.4f, 1.3f), paint);
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + 0.5f, -0.3f), new Vector3(0.3f, 0.12f, 0.6f), tyre); // sella
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + 0.75f, 0.6f), new Vector3(0.7f, 0.05f, 0.05f), tyre); // manubrio
                    break;
                case "trattore":
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + 0.4f, 0.6f), new Vector3(0.9f, 0.9f, 1.8f), Mat("trattore", new Color(0.75f, 0.35f, 0.1f)));
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + 0.6f, -0.6f), new Vector3(0.5f, 0.2f, 0.5f), tyre);
                    break;
                default:
                {
                    float bodyH = s.kind == "auto" ? z.y * 0.45f : z.y * 0.55f;
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + bodyH / 2, 0), new Vector3(z.x, bodyH, z.z), paint);
                    // abitacolo: corto sulle auto, lungo su furgoni e bus, solo davanti su camion e ape
                    float cabLen = s.kind == "auto" ? z.z * 0.5f : s.kind == "camion" || s.kind == "ape" ? Mathf.Min(2f, z.z * 0.4f) : z.z * 0.92f;
                    float cabZ = s.kind == "camion" || s.kind == "ape" ? z.z / 2 - cabLen / 2 - 0.05f : s.kind == "auto" ? -0.2f : -0.05f;
                    float cabH = z.y - floor - bodyH;
                    Prim(PrimitiveType.Cube, root, new Vector3(0, floor + bodyH + cabH / 2, cabZ), new Vector3(z.x * 0.92f, cabH, cabLen), glass);
                    Prim(PrimitiveType.Cube, root, new Vector3(0, z.y - 0.04f, cabZ), new Vector3(z.x * 0.94f, 0.08f, cabLen * 0.96f), paint);
                    if (s.kind == "camion")
                        Prim(PrimitiveType.Cube, root, new Vector3(0, floor + bodyH + 0.6f, -1.1f), new Vector3(z.x, 1.2f, z.z - cabLen - 0.4f), Mat("cassone", new Color(0.45f, 0.4f, 0.35f)));
                    // fari
                    var light = Mat("faro_auto", new Color(1f, 0.95f, 0.8f));
                    Prim(PrimitiveType.Cube, root, new Vector3(-z.x * 0.35f, floor + bodyH * 0.6f, z.z / 2), new Vector3(0.25f, 0.12f, 0.04f), light);
                    Prim(PrimitiveType.Cube, root, new Vector3(z.x * 0.35f, floor + bodyH * 0.6f, z.z / 2), new Vector3(0.25f, 0.12f, 0.04f), light);
                    break;
                }
            }
            // ruote (le muove Car tramite i nomi Ruota0..3)
            for (int i = 0; i < 4; i++)
            {
                var w = new GameObject("Ruota" + i).transform;
                w.SetParent(root, false);
                var t = Prim(PrimitiveType.Cylinder, w, Vector3.zero, new Vector3(r * 2, s.kind == "moto" ? 0.06f : 0.12f, r * 2), tyre);
                t.localRotation = Quaternion.Euler(0, 0, 90);
            }
            return root;
        }

        static GameObject[] s_people;

        /// <summary>
        /// Corpo della persona: Persone/&lt;model&gt; se esiste (0 = "giocatore"), altrimenti un tipo a caso ma fisso
        /// per quel numero fra quelli in Resources/Salento/Persone (uomo, donna, nonna, anziano, prete...).
        /// </summary>
        static GameObject PersonPrefab(int model, int h)
        {
            var exact = Resources.Load<GameObject>("Salento/Persone/" + (model == 0 ? "giocatore" : model.ToString()));
            if (exact != null) return exact;
            if (s_people == null)
                s_people = System.Array.FindAll(Resources.LoadAll<GameObject>("Salento/Persone"),
                    g => g.name != "giocatore" && g.name != "animazioni" && g.GetComponentInChildren<SkinnedMeshRenderer>() != null);
            return s_people.Length > 0 ? s_people[h % s_people.Length] : null;
        }

        /// <summary>Vernicia la carrozzeria di un veicolo (vernice*, o fallback bianco_auto*/verde_fse* su mezzi speciali).</summary>
        static readonly string[] s_bodyPaints = { "vernice", "blu_cc", "azzurro_ps", "giallo_taxi", "bianco_auto", "verde_fse", "arancio_trattore" };

        public static void Paint(Transform t, Color c)
        {
            // le livree (carabinieri, polizia) hanno la carrozzeria di un colore fisso e il tetto o la banda bianchi
            foreach (var paint in s_bodyPaints)
                if (Tint(t, paint, c) > 0) return;
        }

        /// <summary>Il colore che ha adesso la carrozzeria (quello dato con Paint, altrimenti quello del materiale).</summary>
        public static Color PaintOf(Transform t)
        {
            foreach (var paint in s_bodyPaints)
                if (TryGetTint(t, paint, out var c)) return c;
            return Color.gray;
        }

        /// <summary>Il colore che hanno adesso i cerchioni.</summary>
        public static Color WheelPaintOf(Transform t) => TryGetTint(t, "cerchione", out var c) ? c : new Color(0.80f, 0.82f, 0.84f);

        /// <summary>Il modello ha i cerchioni come materiale a sé: solo così si possono verniciare.</summary>
        public static bool HaCerchioni(Transform t) => TryGetTint(t, "cerchione", out _);

        static bool TryGetTint(Transform t, string prefix, out Color c)
        {
            c = Color.white;
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    if (mats[i] == null || !mats[i].name.StartsWith(prefix)) continue;
                    r.GetPropertyBlock(s_mpb, i);
                    c = s_mpb.isEmpty ? mats[i].color : s_mpb.GetColor("_Color");
                    return true;
                }
            }
            return false;
        }

        /// <summary>Vernicia i cerchioni (materiali "cerchione*") senza creare materiali nuovi.</summary>
        public static void PaintWheels(Transform t, Color c) => Tint(t, "cerchione", c);

        static readonly MaterialPropertyBlock s_mpb = new MaterialPropertyBlock();

        /// <summary>Imposta luci di stop sui fanali posteriori (emissione rossa intensa in frenata).</summary>
        public static void SetBrakeLights(Transform t, bool on)
        {
            Color col = on ? new Color(1.0f, 0.14f, 0.08f) : new Color(0.62f, 0.08f, 0.06f);
            Color em = on ? new Color(1.4f, 0.12f, 0.05f) : new Color(0.18f, 0.02f, 0.01f);
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    if (mats[i] == null || !mats[i].name.StartsWith("fanale_rosso")) continue;
                    r.GetPropertyBlock(s_mpb, i);
                    s_mpb.SetColor("_Color", col);
                    s_mpb.SetColor("_EmissionColor", em);
                    r.SetPropertyBlock(s_mpb, i);
                }
            }
        }

        static readonly System.Collections.Generic.HashSet<Material> s_polished = new();

        /// <summary>Dà riflessi realistici ai materiali dei veicoli FBX (carrozzeria lucida, vetri, cerchi in lega, dischi freno, gomme opache).</summary>
        static void PolishVehicle(Transform t)
        {
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null || !s_polished.Add(m)) continue;
                    string n = m.name;
                    if (n.StartsWith("vernice") || n.StartsWith("bianco_auto") || n.StartsWith("verde_fse")
                        || n.StartsWith("blu_cc") || n.StartsWith("azzurro_ps") || n.StartsWith("rosso_cc") || n.StartsWith("giallo_taxi")
                        || n.StartsWith("arancio_trattore") || n.StartsWith("blu_trattore"))
                    {
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.28f);
                        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 0.72f);
                    }
                    else if (n.StartsWith("vetro_auto"))
                    {
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.16f);
                        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 0.90f);
                    }
                    else if (n.StartsWith("cerchione") || n.StartsWith("cromo") || n.StartsWith("disco_freno"))
                    {
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.80f);
                        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", n.StartsWith("disco_freno") ? 0.62f : 0.82f);
                    }
                    else if (n.StartsWith("pinza_rossa"))
                    {
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.35f);
                        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 0.70f);
                    }
                    else if (n.StartsWith("gomma") || n.StartsWith("plastica") || n.StartsWith("interni") || n.StartsWith("griglia_nera") || n.StartsWith("telone"))
                    {
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0f);
                        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", n.StartsWith("plastica") ? 0.24f : 0.12f);
                    }
                    else if (n.StartsWith("luce_blu"))
                    {
                        m.EnableKeyword("_EMISSION");
                        if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", new Color(0.15f, 0.45f, 1.35f));
                    }
                    else if (n.StartsWith("fanale_rosso"))
                    {
                        m.EnableKeyword("_EMISSION");
                        if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", new Color(0.18f, 0.02f, 0.01f));
                    }
                    else if (n.StartsWith("fanale") || n.StartsWith("retromarcia"))
                    {
                        m.EnableKeyword("_EMISSION");
                        if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", new Color(0.35f, 0.32f, 0.22f));
                    }
                }
            }
        }

        /// <summary>Ricolora i materiali il cui nome inizia per "prefix" (es. "vernice", "maglia") anche sui moduli opzionali disattivi.</summary>
        static int Tint(Transform t, string prefix, Color c)
        {
            int hits = 0;
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    if (mats[i] == null || !mats[i].name.StartsWith(prefix)) continue;
                    r.GetPropertyBlock(s_mpb, i);
                    s_mpb.SetColor("_Color", c);
                    s_mpb.SetColor("_BaseColor", c);
                    r.SetPropertyBlock(s_mpb, i);
                    hits++;
                }
            }
            return hits;
        }

        static Transform Spawn(GameObject prefab, Transform parent)
        {
            var t = Object.Instantiate(prefab, parent, false).transform;
            t.name = "Aspetto";
            foreach (var c in t.GetComponentsInChildren<Collider>()) SalentoWorld.SafeDestroy(c);
            return t;
        }

        static Material Mat(string name, Color c) => s_mat.Get(name, c);

        static Transform Prim(PrimitiveType type, Transform parent, Vector3 pos, Vector3 scale, Material m)
        {
            var go = GameObject.CreatePrimitive(type);
            Object.Destroy(go.GetComponent<Collider>());
            var t = go.transform;
            t.SetParent(parent, false);
            t.localPosition = pos;
            t.localScale = scale;
            go.GetComponent<MeshRenderer>().sharedMaterial = m;
            return t;
        }
    }
}
