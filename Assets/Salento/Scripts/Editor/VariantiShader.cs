using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.EditorTools
{
    /// <summary>
    /// Quando si costruisce l'eseguibile, scarta le versioni degli shader che il gioco non usa mai. Lo Standard sta fra gli shader
    /// "sempre inclusi" (il codice lo cerca per nome), e lì Unity ne compila tutte le combinazioni: decine di migliaia, per ore,
    /// anche nel cloud dove i minuti sono contati (Docs/Salento/PROVE_CLOUD.md).
    /// Se una cosa si vede nell'editor ma non nel gioco costruito, il primo sospetto è qui.
    /// </summary>
    public class VariantiShader : IPreprocessBuildWithReport, IPreprocessShaders, IPostprocessBuildWithReport
    {
        /// <summary>Cose che nel gioco non ci sono: luci cotte, nebbia che non sia lineare, luci con la sagoma (cookie).</summary>
        static readonly HashSet<string> s_mai = new HashSet<string>
        {
            "LIGHTMAP_ON", "DIRLIGHTMAP_COMBINED", "DYNAMICLIGHTMAP_ON", "LIGHTMAP_SHADOW_MIXING", "SHADOWS_SHADOWMASK",
            "FOG_EXP", "FOG_EXP2", "POINT_COOKIE", "DIRECTIONAL_COOKIE",
        };

        /// <summary>Le scelte del materiale nello Standard: restano quelle dei modelli importati e quelle che accende il codice.</summary>
        static readonly string[] s_scelte =
        {
            "_NORMALMAP", "_ALPHATEST_ON", "_ALPHABLEND_ON", "_ALPHAPREMULTIPLY_ON", "_EMISSION", "_METALLICGLOSSMAP", "_DETAIL_MULX2",
            "_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A", "_SPECULARHIGHLIGHTS_OFF", "_GLOSSYREFLECTIONS_OFF", "_PARALLAXMAP",
        };

        /// <summary>Accese dal codice (EnableKeyword in SalentoMaterials, Lampioni, Looks): una nuova va aggiunta anche qui.</summary>
        static readonly string[] s_dalCodice = { "_NORMALMAP", "_ALPHATEST_ON", "_ALPHABLEND_ON", "_EMISSION", "_DETAIL_MULX2" };

        static HashSet<string> s_maiStandard;   // s_mai più le scelte che nessun materiale usa
        static long s_viste, s_tenute;
        static double s_inizio;

        public int callbackOrder => 0;

        public void OnPreprocessBuild(BuildReport report)
        {
            s_viste = s_tenute = 0;
            s_inizio = EditorApplication.timeSinceStartup;
            PreparaStandard();
        }

        static void PreparaStandard()
        {
            var usate = new HashSet<string>(s_dalCodice);
            foreach (var path in AssetDatabase.FindAssets("t:Material", new[] { "Assets" }).Select(AssetDatabase.GUIDToAssetPath).Distinct())
                foreach (var m in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>())
                    if (m.shader != null && m.shader.name == "Standard") usate.UnionWith(m.shaderKeywords);
            s_maiStandard = new HashSet<string>(s_mai);
            s_maiStandard.UnionWith(s_scelte.Where(k => !usate.Contains(k)));
            Debug.Log("[Costruzione] Standard, scelte tenute: " + string.Join(" ", s_scelte.Where(usate.Contains)));
        }

        public void OnProcessShader(Shader shader, ShaderSnippetData snippet, IList<ShaderCompilerData> data)
        {
            bool standard = shader.name == "Standard";
            if (standard && s_maiStandard == null) PreparaStandard();
            var mai = standard ? s_maiStandard : s_mai;

            // la telecamera è Forward; il secondo SubShader dello Standard è per schede video più vecchie di quelle che servono
            bool passata = snippet.passType == PassType.Deferred || standard && snippet.pass.SubshaderIndex > 0;
            // Unity rifà ogni shader per tre fasce di schede, ma un PC con DirectX 11 sta sempre nella terza
            bool fasce = data.Count > 0 && data[0].buildTarget == BuildTarget.StandaloneWindows64 && data.Any(d => d.graphicsTier == GraphicsTier.Tier3);

            int tenute = 0;
            for (int i = 0; i < data.Count; i++)
            {
                if (passata || fasce && data[i].graphicsTier != GraphicsTier.Tier3 || Usa(data[i].shaderKeywordSet, mai)) continue;
                data[tenute++] = data[i];
            }
            s_viste += data.Count;
            s_tenute += tenute;
            for (int i = data.Count - 1; i >= tenute; i--) data.RemoveAt(i);   // dal fondo: levarle in mezzo sarebbe lentissimo
        }

        static bool Usa(ShaderKeywordSet set, HashSet<string> parole)
        {
            foreach (var k in set.GetShaderKeywords()) if (parole.Contains(k.name)) return true;
            return false;
        }

        public void OnPostprocessBuild(BuildReport report)
        {
            Debug.Log($"[Costruzione] shader: compilate {s_tenute} versioni su {s_viste}; tempo {(EditorApplication.timeSinceStartup - s_inizio) / 60:0} minuti");
        }
    }
}
