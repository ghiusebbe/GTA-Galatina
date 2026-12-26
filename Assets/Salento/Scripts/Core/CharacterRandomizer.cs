using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Randomizzazione deterministica e leggera (zero nuovi Materiali, solo MaterialPropertyBlock)
    /// per dare varietà visiva e comportamentale a pedoni, guidatori e comparse sullo stesso rig UAL di Uccio:
    /// - tinte naturali su vestiti, pelle e capelli;
    /// - micro-variazione altezza e larghezza (piedi sempre a Y=0), e la corporatura (magro, con la pancia, grosso... vedi Corpo.cs);
    /// - moltiplicatore velocità di passo;
    /// - accessori opzionali modulari (prefab in Resources/Salento/Accessori/ o leggeri procedurali) su ossa UAL.
    /// </summary>
    public static class CharacterRandomizer
    {
        static readonly MaterialPropertyBlock s_mpb = new MaterialPropertyBlock();

        static readonly Color[] DefaultClothesTints =
        {
            Color.white,
            new Color(0.93f, 0.90f, 0.85f),
            new Color(0.84f, 0.88f, 0.93f),
            new Color(0.90f, 0.82f, 0.74f),
            new Color(0.81f, 0.86f, 0.78f),
            new Color(0.89f, 0.80f, 0.78f),
            new Color(0.80f, 0.83f, 0.87f),
            new Color(0.91f, 0.87f, 0.78f),
        };

        static readonly Color[] DefaultSkinTints =
        {
            Color.white,
            new Color(0.98f, 0.93f, 0.88f),
            new Color(0.95f, 0.87f, 0.79f),
            new Color(0.91f, 0.81f, 0.70f),
        };

        static readonly Color[] HairTints =
        {
            Color.white,
            new Color(0.88f, 0.85f, 0.82f),
            new Color(0.75f, 0.70f, 0.65f),
            new Color(0.95f, 0.92f, 0.86f),
            new Color(0.65f, 0.63f, 0.62f),
        };

        public struct AppliedProfile
        {
            public float heightScale;
            public float widthScale;
            public float speedScale;
            public string archetypeId;
            /// <summary>Id di andature.json; vuoto = cammina come tutti.</summary>
            public string andatura;
            public bool donna;
        }

        /// <summary>
        /// Applica la personalizzazione (fissa per eroi, casuale per folla/comparse) all'oggetto "Aspetto".
        /// Restituisce il profilo applicato (utile per regolare velocità di camminata e animazione su Ped).
        /// </summary>
        public static AppliedProfile Apply(Transform aspect, int model, CharacterEntry entry, CrowdArchetype archetype, int seed, bool donna = false)
        {
            var profile = new AppliedProfile
            {
                heightScale = 1f,
                widthScale = 1f,
                speedScale = 1f,
                archetypeId = archetype?.id ?? entry?.archetipo ?? "paese",
                donna = donna
            };
            if (aspect == null || model == 0) return profile; // il protagonista mantiene sempre il suo aspetto esatto

            uint rng = Hash((uint)seed ^ (uint)(model * 2654435761u));
            bool randomize = entry == null || entry.randomizza;

            // 1) Altezza e larghezza
            if (entry != null && !randomize)
            {
                profile.heightScale = entry.altezza > 0.5f ? entry.altezza : 1f;
                profile.widthScale = entry.larghezza > 0.5f ? entry.larghezza : 1f;
            }
            else if (archetype != null)
            {
                profile.heightScale = Mathf.Lerp(archetype.scalaMin, archetype.scalaMax, NextFloat(ref rng));
                profile.widthScale = Mathf.Lerp(archetype.larghezzaMin, archetype.larghezzaMax, NextFloat(ref rng));
                profile.speedScale = Mathf.Lerp(archetype.velocitaMin, archetype.velocitaMax, NextFloat(ref rng));
            }
            else
            {
                profile.heightScale = Mathf.Lerp(0.94f, 1.06f, NextFloat(ref rng));
                profile.widthScale = Mathf.Lerp(0.95f, 1.05f, NextFloat(ref rng));
                profile.speedScale = Mathf.Lerp(0.90f, 1.12f, NextFloat(ref rng));
            }
            aspect.localScale = new Vector3(profile.widthScale, profile.heightScale, profile.widthScale);

            // 2) Colori (MaterialPropertyBlock: zero materiali clonati!)
            Color clothesTint = Color.white;
            Color skinTint = Color.white;
            Color hairTint = Color.white;
            bool applyClothes = false, applySkin = false, applyHair = false;

            if (entry != null && CharacterCatalog.TryParseHex(entry.tintaVestiti, out var fixedClothes))
            {
                clothesTint = fixedClothes;
                applyClothes = true;
            }
            else if (randomize)
            {
                clothesTint = PickColor(archetype?.tinteVestiti, DefaultClothesTints, ref rng);
                applyClothes = clothesTint != Color.white;
            }

            if (entry != null && CharacterCatalog.TryParseHex(entry.tintaPelle, out var fixedSkin))
            {
                skinTint = fixedSkin;
                applySkin = true;
            }
            else if (randomize)
            {
                skinTint = PickColor(archetype?.tintePelle, DefaultSkinTints, ref rng);
                applySkin = skinTint != Color.white;
            }

            if (randomize)
            {
                hairTint = HairTints[NextInt(ref rng, HairTints.Length)];
                applyHair = hairTint != Color.white;
            }

            if (applyClothes || applySkin || applyHair)
                ApplyMaterialTints(aspect, applyClothes, clothesTint, applySkin, skinTint, applyHair, hairTint);

            if (entry != null && !string.IsNullOrEmpty(entry.texture)) CambiaTexture(aspect, entry.texture);

            // 3) Accessori opzionali per la folla / comparse randomizzabili
            if (randomize)
                TryAttachAccessories(aspect, profile.archetypeId, ref rng);

            // 4) Come cammina (per ultimo: così colori e accessori di ognuno restano quelli di prima)
            profile.andatura = entry != null && !string.IsNullOrEmpty(entry.andatura) ? entry.andatura
                             : randomize ? Pesca(archetype?.andature, ref rng) : null;

            // 5) La corporatura (dopo l'andatura, sempre per non cambiare chi c'era già)
            var corpo = CharacterCatalog.GetCorporatura(entry != null && !string.IsNullOrEmpty(entry.corporatura) ? entry.corporatura
                                                        : randomize ? Pesca(archetype?.corporature, ref rng) : null);
            if (corpo != null)
            {
                Corpo.Metti(aspect, corpo, new Vector4(NextFloat(ref rng), NextFloat(ref rng), NextFloat(ref rng), NextFloat(ref rng)));
                if (!donna && randomize && Andature.Trova(profile.andatura) == null) profile.andatura = Pesca(corpo.andature, ref rng);
            }

            return profile;
        }

        static readonly Dictionary<string, Texture2D> s_texture = new Dictionary<string, Texture2D>();

        /// <summary>Mette le texture della cartella sui materiali che ne hanno una con lo stesso nome (sempre senza clonare materiali).</summary>
        static void CambiaTexture(Transform aspect, string cartella)
        {
            foreach (var ren in aspect.GetComponentsInChildren<Renderer>())
            {
                var mats = ren.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    var sua = mats[i] != null ? mats[i].mainTexture : null;
                    if (sua == null) continue;
                    string nome = cartella + "/" + sua.name;
                    if (!s_texture.TryGetValue(nome, out var nuova)) s_texture[nome] = nuova = Resources.Load<Texture2D>(nome);
                    if (nuova == null) continue;
                    ren.GetPropertyBlock(s_mpb, i);
                    s_mpb.SetTexture(mats[i].HasProperty("_BaseMap") ? "_BaseMap" : "_MainTex", nuova);
                    ren.SetPropertyBlock(s_mpb, i);
                }
            }
        }

        static void ApplyMaterialTints(Transform aspect, bool applyClothes, Color clothes, bool applySkin, Color skin, bool applyHair, Color hair)
        {
            var renderers = aspect.GetComponentsInChildren<Renderer>();
            for (int r = 0; r < renderers.Length; r++)
            {
                var ren = renderers[r];
                var mats = ren.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    var m = mats[i];
                    if (m == null) continue;
                    string n = m.name.ToLowerInvariant();
                    Color? target = null;

                    if (n.Contains("hair") || n.Contains("capell") || n.Contains("eyebrow") || n.Contains("beard") || n.Contains("barba"))
                    {
                        if (applyHair) target = hair;
                    }
                    else if (n.Contains("head") || n.Contains("skin") || n.Contains("pelle") || n.Contains("face") || n.Contains("viso"))
                    {
                        if (applySkin) target = skin;
                    }
                    else if (n.Contains("eye") || n.Contains("occhi") || n.Contains("teeth") || n.Contains("opacity"))
                    {
                        continue; // non alterare occhi o trasparenze
                    }
                    else
                    {
                        // Rocketbox usa *_body* / *_clothes*, MPFB usa nomi dei capi (shirt, pants, jacket, shoes...)
                        if (applyClothes) target = clothes;
                    }

                    if (!target.HasValue) continue;
                    ren.GetPropertyBlock(s_mpb, i);
                    if (m.HasProperty("_BaseColor")) s_mpb.SetColor("_BaseColor", target.Value);
                    if (m.HasProperty("_Color")) s_mpb.SetColor("_Color", target.Value);
                    ren.SetPropertyBlock(s_mpb, i);
                }
            }
        }

        static void TryAttachAccessories(Transform aspect, string archetypeId, ref uint rng)
        {
            // Occhiali da sole (molto comuni d'estate in Salento, anche per scagnozzi e turisti)
            float glassesChance = archetypeId == "scagnozzo" ? 0.45f
                                : archetypeId == "turista" ? 0.50f
                                : archetypeId == "giovane" ? 0.28f
                                : archetypeId == "anziano" || archetypeId == "anziana" ? 0.12f
                                : 0.20f;
            if (NextFloat(ref rng) < glassesChance)
            {
                var head = FindBone(aspect, "DEF-head", "Head", "Bip01 Head");
                if (head != null) AttachSunglasses(head);
            }

            // Coppola salentina (tipica per anziani e pescatori, rara tra gli altri)
            float hatChance = archetypeId == "anziano" ? 0.45f
                            : archetypeId == "pescatore" ? 0.40f
                            : archetypeId == "turista" ? 0.25f
                            : 0.05f;
            if (NextFloat(ref rng) < hatChance)
            {
                var head = FindBone(aspect, "DEF-head", "Head", "Bip01 Head");
                if (head != null) AttachCap(head, archetypeId == "turista", ref rng);
            }
        }

        static void AttachSunglasses(Transform head)
        {
            var custom = CharacterCatalog.LoadPrefab("Salento/Accessori/occhiali");
            if (custom != null)
            {
                var inst = Object.Instantiate(custom, head, false);
                inst.name = "Acc_Occhiali";
                StripColliders(inst.transform);
                return;
            }
            var root = new GameObject("Acc_Occhiali").transform;
            root.SetParent(head, false);
            root.localPosition = new Vector3(0f, 0.095f, 0.105f);
            var dark = Looks.Material("acc_occhiali", new Color(0.06f, 0.06f, 0.08f));
            var frame = Looks.Material("acc_montatura", new Color(0.14f, 0.12f, 0.10f));
            MakeBox(root, new Vector3(-0.036f, 0f, 0f), new Vector3(0.054f, 0.032f, 0.012f), dark);
            MakeBox(root, new Vector3(0.036f, 0f, 0f), new Vector3(0.054f, 0.032f, 0.012f), dark);
            MakeBox(root, new Vector3(0f, 0.005f, 0f), new Vector3(0.028f, 0.009f, 0.010f), frame);
            MakeBox(root, new Vector3(-0.064f, 0.004f, -0.052f), new Vector3(0.007f, 0.008f, 0.10f), frame);
            MakeBox(root, new Vector3(0.064f, 0.004f, -0.052f), new Vector3(0.007f, 0.008f, 0.10f), frame);
        }

        static void AttachCap(Transform head, bool lightColor, ref uint rng)
        {
            string res = lightColor ? "Salento/Accessori/cappello_paglia" : "Salento/Accessori/coppola";
            var custom = CharacterCatalog.LoadPrefab(res);
            if (custom != null)
            {
                var inst = Object.Instantiate(custom, head, false);
                inst.name = "Acc_Cappello";
                StripColliders(inst.transform);
                return;
            }
            var root = new GameObject("Acc_Coppola").transform;
            root.SetParent(head, false);
            root.localPosition = new Vector3(0f, 0.175f, 0.005f);
            Color col = lightColor
                ? new Color(0.84f, 0.77f, 0.60f)
                : (NextFloat(ref rng) < 0.5f ? new Color(0.24f, 0.23f, 0.22f) : new Color(0.32f, 0.28f, 0.23f));
            var mat = Looks.Material(lightColor ? "acc_paglia" : "acc_coppola", col);
            var crown = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            SalentoWorld.SafeDestroy(crown.GetComponent<Collider>());
            crown.transform.SetParent(root, false);
            crown.transform.localPosition = new Vector3(0f, 0.01f, -0.008f);
            crown.transform.localScale = new Vector3(0.21f, 0.095f, 0.23f);
            crown.GetComponent<MeshRenderer>().sharedMaterial = mat;
            MakeBox(root, new Vector3(0f, -0.018f, 0.095f), new Vector3(0.16f, 0.018f, 0.09f), mat);
        }

        static void MakeBox(Transform parent, Vector3 pos, Vector3 scale, Material mat)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            SalentoWorld.SafeDestroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localScale = scale;
            go.GetComponent<MeshRenderer>().sharedMaterial = mat;
        }

        static void StripColliders(Transform t)
        {
            foreach (var c in t.GetComponentsInChildren<Collider>()) SalentoWorld.SafeDestroy(c);
        }

        static Transform FindBone(Transform root, params string[] names)
        {
            var all = root.GetComponentsInChildren<Transform>();
            for (int n = 0; n < names.Length; n++)
                for (int i = 0; i < all.Length; i++)
                    if (all[i].name == names[n]) return all[i];
            return null;
        }

        static string Pesca(List<AndaturaPeso> lista, ref uint rng)
        {
            int tot = 0;
            if (lista != null) foreach (var a in lista) tot += a.peso;
            if (tot <= 0) return null;
            int k = NextInt(ref rng, tot);
            foreach (var a in lista) if ((k -= a.peso) < 0) return a.id;
            return null;
        }

        static Color PickColor(List<string> hexList, Color[] fallback, ref uint rng)
        {
            if (hexList != null && hexList.Count > 0)
            {
                string hx = hexList[NextInt(ref rng, hexList.Count)];
                if (CharacterCatalog.TryParseHex(hx, out var c)) return c;
            }
            return fallback[NextInt(ref rng, fallback.Length)];
        }

        static uint Hash(uint x)
        {
            x ^= x >> 16; x *= 0x7feb352du;
            x ^= x >> 15; x *= 0x846ca68bu;
            x ^= x >> 16;
            return x == 0 ? 1u : x;
        }

        static uint NextUInt(ref uint state)
        {
            state ^= state << 13;
            state ^= state >> 17;
            state ^= state << 5;
            return state;
        }

        static float NextFloat(ref uint state) => (NextUInt(ref state) & 0x00FFFFFFu) / 16777215f;
        static int NextInt(ref uint state, int max) => max <= 1 ? 0 : (int)(NextUInt(ref state) % (uint)max);
    }
}
